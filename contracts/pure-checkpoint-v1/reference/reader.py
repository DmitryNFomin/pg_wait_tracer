#!/usr/bin/env python3
"""Naive byte reader and fixture encoder for pure-checkpoint-v1 r4."""

import argparse
import copy
import functools
import json
import pathlib
import re
import struct
import sys
import zlib

import stream_validate as S


# R02, R03, R09: closed wire vocabularies and the six baseline families.
MAGIC = b'PGWTCP1\n'
TYPES = {'DATA': 1, 'CLEAN': 2, 'FAILED': 3, 'FINAL': 4}
ENUMS = {
    'mechanism': {'NONE': 0, 'MAP_IN_MAP': 1},
    'barrier': {'OK': 0, 'ERROR': 1, 'NOT_RUN': 2},
    'update': {'OK': 0, 'ERROR': 1, 'NOT_RUN': 2},
    'audit': {'OK': 0, 'ERROR': 1, 'NOT_RUN': 2},
    'inventory': {'OK': 0, 'UNAVAILABLE': 1, 'CHANGED': 2},
    'class': {'CLEAN': 0, 'NOT_COMPLETED': 1, 'PERSISTENT': 2},
    'status': {'NONE': 0, 'OK': 1, 'ERROR': 2},
    'close_status': {'UNKNOWN': 0, 'OK': 1, 'ERROR': 2},
}
REASONS = (
    '', 'BASELINE_INVALID', 'BARRIER_UNQUALIFIED', 'BARRIER_FAILED',
    'INVENTORY_UNAVAILABLE', 'INVENTORY_CHANGED', 'COUNTER_UNAVAILABLE',
    'COUNTER_DISCONTINUITY', 'RECORD_LOSS', 'ADMISSION_REFUSED',
    'STORE_SITE_MISSING', 'POINTER_COVERAGE_UNKNOWN', 'POINTER_ZERO_GUARD',
    'POINTER_TRACKING_FAILED', 'PROGRAM_SKIPPED', 'SETTINGS_UNAVAILABLE',
    'SETTINGS_CHANGED', 'SETTING_UNSAFE', 'READER_ERROR', 'WRITE_ERROR',
    'DRAIN_INCOMPLETE', 'SYNC_FAILED', 'STREAM_PREFIX_INVALID', 'ADDRESS_GAP',
    'MISSING_WAKE', 'PREVIOUS_FAILURE', 'BARRIER_AUDIT_FAILED',
    'READER_EVIDENCE_UNAVAILABLE', 'WRITER_EVIDENCE_UNAVAILABLE',
)
PERSISTENT = {1, 2, 5, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18,
              19, 21, 25, 26}
LOSS_FAMILIES = (0, 1, 3, 4, 7, 8)
TIMES = ('barrier_begin', 'barrier_end', 'positions_begin', 'positions_end',
         'drain_end', 'evidence_begin', 'evidence_end')
DIGESTS = ('recorder', 'loader', 'postgres', 'sites', 'kernel', 'qualification')


class Malformed(Exception):
    """R19: a fixture cannot be encoded faithfully."""


class Schema(Exception):
    """R02-R06: bytes violate a structural requirement."""


class Ambiguous(Exception):
    """TASK: do not choose an unspecified interpretation."""


def require(condition):
    if not condition:
        raise Schema()


def uint(value, bits):
    # R02, R19: never coerce booleans, truncate, wrap, or use floats.
    if not S.uint(value, bits):
        raise Malformed()
    return value.to_bytes(bits // 8, 'little')


def enum(value, name, bits=8):
    # R19: names must be recognized; unknown numeric values remain encodable.
    if type(value) is str:
        if value not in ENUMS[name]:
            raise Malformed()
        value = ENUMS[name][value]
    return uint(value, bits)


def sample(value, bits=64):
    # R02: unavailable has a zero value on the wire.
    return b'\0' + bytes(bits // 8) if value is None else b'\1' + uint(value, bits)


def hex_bytes(value, width=None):
    # R19: identity strings and corruption bytes are exact lowercase hex.
    if (type(value) is not str or len(value) % 2
            or re.fullmatch('[0-9a-f]*', value) is None
            or (width is not None and len(value) != 2 * width)):
        raise Malformed()
    return bytes.fromhex(value)


def shape(value, keys):
    if type(value) is not dict or set(value) != set(keys):
        raise Malformed()


def array(value):
    if type(value) is not list:
        raise Malformed()
    return value


def replacements(value, changes):
    # R19: existing, nonoverlapping JSON Pointer paths, in ASCII order.
    if type(changes) is not dict:
        raise Malformed()
    paths = []
    for path in changes:
        if type(path) is not str or not path.startswith('/'):
            raise Malformed()
        if any(ord(c) > 127 for c in path) or re.search(r'~(?![01])', path):
            raise Malformed()
        parts = tuple(p.replace('~1', '/').replace('~0', '~')
                      for p in path[1:].split('/'))
        if any(parts[:len(old)] == old or old[:len(parts)] == parts for old in paths):
            raise Malformed()
        paths.append(parts)
    for path in sorted(changes):
        parts = [p.replace('~1', '/').replace('~0', '~') for p in path[1:].split('/')]
        obj = value
        for i, part in enumerate(parts):
            if type(obj) is list:
                if re.fullmatch(r'0|[1-9][0-9]*', part) is None:
                    raise Malformed()
                key = int(part)
                if key >= len(obj):
                    raise Malformed()
            elif type(obj) is dict and part in obj:
                key = part
            else:
                raise Malformed()
            if i == len(parts) - 1:
                obj[key] = copy.deepcopy(changes[path])
            else:
                obj = obj[key]
    return value


def descriptor_defaults():
    # R19 (r4): each digest repeats its own byte, 03 through 08;
    # expanded descriptor defaults never consult environmental identities.
    d = dict(capture_id='01' * 16, boot_id='02' * 16, clock=1,
             anchor_mono=0, anchor_realtime=1000000000, qualified=1,
             mechanism='MAP_IN_MAP', tracing_applicable=1, initialization=1,
             reader_baseline=0, writer_baseline=0, settings=[1, 0, 1])
    d.update({name: f'{i:02x}' * 32 for i, name in enumerate(DIGESTS, 3)})
    d['cpus'] = [dict(id=i, online=1, counters=[0] * 9) for i in range(2)]
    d['rings'] = [dict(id=i + 1, cpu=i, capacity=4096, producer=0, consumer=0)
                  for i in range(2)]
    d['programs'] = [dict(id=10 + i, digest=f'{9+i:02x}' * 32, skip=0)
                     for i in range(2)]
    return d


def encode_descriptor(d):
    # R02, R03, R19: encode widths and types, leaving encodable schema faults.
    shape(d, descriptor_defaults())
    out = hex_bytes(d['capture_id'], 16) + hex_bytes(d['boot_id'], 16)
    out += b''.join(hex_bytes(d[k], 32) for k in DIGESTS)
    out += uint(d['clock'], 32) + uint(d['anchor_mono'], 64) + uint(d['anchor_realtime'], 64)
    out += uint(d['qualified'], 8) + enum(d['mechanism'], 'mechanism')
    out += uint(d['tracing_applicable'], 8) + uint(d['initialization'], 8)
    out += uint(d['reader_baseline'], 64) + sample(d['writer_baseline'])
    out += b''.join(sample(v) for v in array(d['settings']))
    out += b''.join(uint(len(array(d[k])), 32) for k in ('cpus', 'rings', 'programs'))
    for c in d['cpus']:
        shape(c, ('id', 'online', 'counters'))
        out += uint(c['id'], 32) + uint(c['online'], 8)
        out += b''.join(sample(v) for v in array(c['counters']))
    for r in d['rings']:
        shape(r, ('id', 'cpu', 'capacity', 'producer', 'consumer'))
        out += b''.join(uint(r[k], bits) for k, bits in
                        (('id', 32), ('cpu', 32), ('capacity', 64),
                         ('producer', 64), ('consumer', 64)))
    for p in d['programs']:
        shape(p, ('id', 'digest', 'skip'))
        out += uint(p['id'], 32) + hex_bytes(p['digest'], 32) + sample(p['skip'])
    return out


def loss_baselines(d):
    # R03, R09: null propagates; summation is exact, with no u64 wrap.
    sums = []
    for family in LOSS_FAMILIES:
        values = [c['counters'][family] for c in d['cpus']]
        sums.append(None if None in values else sum(values))
    return sums


def receipt(previous):
    # R06, R14, R19: this is a receipt for the preceding checkpoint.
    return dict(checkpoint=previous, status='OK' if previous else 'NONE',
                duration_ns=1 if previous else None)


def encode_receipt(r):
    shape(r, ('checkpoint', 'status', 'duration_ns'))
    return uint(r['checkpoint'], 64) + enum(r['status'], 'status') + sample(r['duration_ns'])


def checkpoint_defaults(d, block, ordinal, offset, previous, assigned):
    # R19 (r4): intervals run from W through W+6. Only S process kinds
    # advance the cumulative round robin; DATA/checkpoint boundaries do not.
    w = block['W']
    uint(w, 64)
    cp = dict(checkpoint=ordinal, W=w, B=offset, previous_checkpoint=previous,
              barrier='OK', update='OK', audit='OK', inventory='OK',
              reader_errors=0, writer_errors=0, settings=copy.deepcopy(d['settings']),
              audit_before=ordinal - 1, audit_after=ordinal,
              loss=loss_baselines(d), missing_wake=[c['counters'][2] for c in d['cpus']],
              skips=[p['skip'] for p in d['programs']], prior_sync=receipt(previous),
              reasons=copy.deepcopy(block.get('reasons', [])),
              **{'class': block.get('class', 'CLEAN' if block['type'] == 'CLEAN' else 'PERSISTENT')})
    cp.update(zip(TIMES, range(w, w + 7)))
    cp['rings'] = []
    for i, r in enumerate(d['rings']):
        count = assigned // len(d['rings']) + (i < assigned % len(d['rings']))
        cp['rings'].append(dict(target=r['producer'] + count * 72,
                                reached=r['consumer'] + count * 72))
    return cp


def encode_checkpoint(c):
    # R03, R19: actual array lengths determine the emitted length.
    shape(c, ('checkpoint', 'W', 'B', 'previous_checkpoint', *TIMES,
              'barrier', 'update', 'audit', 'inventory', 'class',
              'reader_errors', 'writer_errors', 'settings', 'audit_before',
              'audit_after', 'loss', 'prior_sync', 'missing_wake', 'skips', 'rings', 'reasons'))
    out = b''.join(uint(c[k], 64) for k in ('checkpoint', 'W', 'B', 'previous_checkpoint', *TIMES))
    out += b''.join(enum(c[k], k) for k in ('barrier', 'update', 'audit', 'inventory', 'class'))
    out += sample(c['reader_errors']) + sample(c['writer_errors'])
    out += b''.join(sample(v) for v in array(c['settings']))
    out += sample(c['audit_before']) + sample(c['audit_after'])
    out += b''.join(sample(v, 128) for v in array(c['loss']))
    out += encode_receipt(c['prior_sync']) + uint(len(array(c['reasons'])), 32)
    out += b''.join(sample(v) for v in array(c['missing_wake']))
    out += b''.join(sample(v) for v in array(c['skips']))
    for r in array(c['rings']):
        shape(r, ('target', 'reached'))
        out += sample(r['target']) + sample(r['reached'])
    for reason in c['reasons']:
        if type(reason) is str:
            if reason not in REASONS[1:]:
                raise Malformed()
            reason = REASONS.index(reason)
        out += uint(reason, 16)
    return out


def encode_final(f):
    # R03, R14, R19: FINAL has exactly this fixed wire layout.
    shape(f, ('close_status', 'write_errors', 'data_end', 'record_count', 'stream_crc', 'prior_sync'))
    return (enum(f['close_status'], 'close_status') + sample(f['write_errors'])
            + uint(f['data_end'], 64) + uint(f['record_count'], 64)
            + uint(f['stream_crc'], 32) + encode_receipt(f['prior_sync']))


def crc(data):
    # R04: zlib implements CRC-32/ISO-HDLC, including initial/final XOR.
    return zlib.crc32(data)


def checked(data):
    return data + uint(crc(data), 32)


def encode_frame(payload, kind, sequence, offset, previous_offset, previous_crc):
    # R03, R04: all physical references derive from the emitted extents.
    return checked(struct.pack('<IHHQQQII', len(payload) + 44, kind,
                               2 if kind in (2, 3) else 1, sequence, offset,
                               previous_offset, previous_crc, 0) + payload)


def target_position(target, extents):
    # R19: positions always resolve against the original encoding.
    if type(target) is not dict:
        raise Malformed()
    if set(target) == {'header', 'at', 'delta'} and target['header'] is True:
        unit = 0
    elif set(target) == {'block', 'at', 'delta'} and S.uint(target['block'], 64):
        unit = target['block'] + 1
    else:
        raise Malformed()
    if unit >= len(extents) or type(target['delta']) is not int:
        raise Malformed()
    start, end = extents[unit]
    bases = {'START': start, 'PAYLOAD': start + (24 if unit == 0 else 40),
             'CRC': end - 4, 'END': end}
    if type(target['at']) is not str or target['at'] not in bases:
        raise Malformed()
    return bases[target['at']] + target['delta'], start, end


def fixture_bytes(fixture):
    """R19 encoder. Its output, and only its output, enters read_bytes()."""
    if (type(fixture) is not dict
            or not {'id', 'description', 'blocks'} <= set(fixture)
            or set(fixture) - {'id', 'description', 'blocks', 'descriptor', 'duplicate', 'corrupt', 'truncate'}
            or type(fixture['id']) is not str or type(fixture['description']) is not str):
        raise Malformed()
    d = descriptor_defaults()
    if 'descriptor' in fixture:
        shape(fixture['descriptor'], ('set',))
        replacements(d, fixture['descriptor']['set'])
    raw_d = encode_descriptor(d)
    header = checked(MAGIC + struct.pack('<HHIII', 1, 1, len(raw_d) + 28, len(raw_d), 0) + raw_d)
    units = [header]
    previous_offset = previous_checkpoint = ordinal = assigned = 0
    offset = len(header)
    previous_crc = crc(header[:-4])
    stream = b''
    for sequence, block in enumerate(array(fixture['blocks']), 1):
        if type(block) is not dict or type(block.get('type')) is not str or block['type'] not in TYPES:
            raise Malformed()
        name = block['type']
        mandatory = {'DATA': {'records'}, 'CLEAN': {'W'}, 'FAILED': {'W', 'reasons'},
                     'FINAL': {'close_status', 'write_errors'}}[name] | {'type'}
        optional = {'set'} | ({'class'} if name in ('CLEAN', 'FAILED') else set())
        if not mandatory <= set(block) or set(block) - mandatory - optional:
            raise Malformed()
        if ('class' in block and (type(block['class']) is not str
                                or block['class'] not in ENUMS['class'])
                or name == 'FINAL' and (type(block['close_status']) is not str
                                       or block['close_status'] not in ENUMS['close_status'])):
            raise Malformed()
        if name == 'DATA':
            # R19 (r4), R05: an empty records array encodes a 44-byte DATA
            # frame; its BLOCK_SCHEMA verdict belongs to the byte reader.
            try:
                payload, _, _ = S.fixture_bytes(dict(id='', description='', records=block['records'],
                                                    inputs=dict(writer_close_status='OK', writer_write_errors=0)))
                # R19: replacement paths address the expanded payload, including
                # omitted-zero fields, rather than fixture shorthand metadata.
                expanded = [dict(zip(S.FIELDS, row)) for row in S.WIRE.iter_unpack(payload)]
                data = replacements({'records': expanded}, block.get('set', {}))
                payload, _, _ = S.fixture_bytes(dict(id='', description='', records=data['records'],
                                                    inputs=dict(writer_close_status='OK', writer_write_errors=0)))
            except S.Malformed:
                raise Malformed() from None
            stream += payload
            assigned += sum(row[9] in S.PROCESS for row in S.WIRE.iter_unpack(payload))
        elif name in ('CLEAN', 'FAILED'):
            ordinal += 1
            try:
                c = checkpoint_defaults(d, block, ordinal, offset, previous_checkpoint, assigned)
            except (IndexError, TypeError, ZeroDivisionError):
                raise Malformed() from None
            replacements(c, block.get('set', {}))
            payload = encode_checkpoint(c)
            previous_checkpoint = offset
        else:
            f = dict(close_status=block['close_status'], write_errors=block['write_errors'],
                     data_end=offset, record_count=len(stream) // 64, stream_crc=crc(stream),
                     prior_sync=receipt(previous_checkpoint))
            payload = encode_final(replacements(f, block.get('set', {})))
        frame = encode_frame(payload, TYPES[name], sequence, offset, previous_offset, previous_crc)
        units.append(frame)
        previous_offset, offset, previous_crc = offset, offset + len(frame), crc(frame[:-4])

    # R19: duplication precedes corruption; neither repairs successor links.
    extents = []
    position = 0
    for unit in units:
        extents.append((position, position + len(unit)))
        position += len(unit)
    if 'duplicate' in fixture:
        dup = fixture['duplicate']
        shape(dup, ('source', 'target'))
        source, target = dup['source'], dup['target']
        if (not S.uint(source, 64) or not S.uint(target, 64) or source == target
                or source + 1 >= len(units) or target + 1 >= len(units)
                or len(units[source + 1]) != len(units[target + 1])):
            raise Malformed()
        units[target + 1] = units[source + 1]
    data = b''.join(units)
    if 'corrupt' in fixture:
        corruption = fixture['corrupt']
        shape(corruption, ('target', 'bytes', 'repair'))
        pos, start, end = target_position(corruption['target'], extents)
        replacement = hex_bytes(corruption['bytes'])
        if not start <= pos <= pos + len(replacement) <= end or corruption['repair'] not in ('SELF', 'NONE'):
            raise Malformed()
        data = data[:pos] + replacement + data[pos + len(replacement):]
        if corruption['repair'] == 'SELF':
            data = data[:end - 4] + uint(crc(data[start:end - 4]), 32) + data[end:]
    if 'truncate' in fixture:
        truncation = fixture['truncate']
        k = target_position(truncation, extents)[0] if type(truncation) is dict else truncation
        if type(k) is not int or not 0 <= k <= len(data):
            raise Malformed()
        data = data[:k]
    return data


class Cursor:
    # R02, R03: bounds are checked before every read; arrays are bounded first.
    def __init__(self, data):
        self.data = data
        self.offset = 0

    def take(self, n):
        require(0 <= n <= len(self.data) - self.offset)
        value = self.data[self.offset:self.offset + n]
        self.offset += n
        return value

    def u(self, bits):
        return int.from_bytes(self.take(bits // 8), 'little')

    def sample(self, bits=64):
        available, value = self.u(8), self.u(bits)
        require(available in (0, 1) and (available or value == 0))
        return value if available else None

    def end(self):
        require(self.offset == len(self.data))


def decode_descriptor(data):
    # R02, R03, R05: structural descriptor validity, not clean certification.
    c = Cursor(data)
    d = dict(capture_id=c.take(16), boot_id=c.take(16))
    d.update({name: c.take(32) for name in DIGESTS})
    d.update(clock=c.u(32), anchor_mono=c.u(64), anchor_realtime=c.u(64))
    for k in ('qualified', 'mechanism', 'tracing_applicable', 'initialization'):
        d[k] = c.u(8)
        require(d[k] in (0, 1))
    d['reader_baseline'], d['writer_baseline'] = c.u(64), c.sample()
    d['settings'] = [c.sample() for _ in range(3)]
    counts = [c.u(32) for _ in range(3)]
    nc, nr, np = counts
    require(1 <= nc <= 256 and 1 <= nr <= 256 and 1 <= np <= 4096)
    require(len(data) == 304 + nc * 86 + nr * 32 + np * 45)
    d['cpus'] = [dict(id=c.u(32), online=c.u(8), counters=[c.sample() for _ in range(9)])
                 for _ in range(nc)]
    d['rings'] = [dict(id=c.u(32), cpu=c.u(32), capacity=c.u(64), producer=c.u(64), consumer=c.u(64))
                  for _ in range(nr)]
    d['programs'] = [dict(id=c.u(32), digest=c.take(32), skip=c.sample()) for _ in range(np)]
    c.end()
    require(d['clock'] == 1 and any(d['capture_id']) and any(d['boot_id']))
    require(all(any(d[k]) for k in DIGESTS[:4]))
    if d['qualified']:
        require(d['mechanism'] == 1 and all(any(d[k]) for k in DIGESTS[4:]))
    else:
        require(d['mechanism'] == 0 and not any(d['kernel']) and not any(d['qualification']))
    require(d['settings'][1] is None or d['settings'][1] <= 3)
    require(d['tracing_applicable'] or d['settings'][2] is None)
    for key in ('cpus', 'rings', 'programs'):
        ids = [e['id'] for e in d[key]]
        require(ids == sorted(set(ids)))
        require(all(0 <= i <= 255 if key == 'cpus' else i > 0 for i in ids))
    require(all(cpu['online'] in (0, 1) for cpu in d['cpus']))
    cpu_ids = {cpu['id'] for cpu in d['cpus']}
    require(nc == nr and {r['cpu'] for r in d['rings']} == cpu_ids)
    for ring in d['rings']:
        cap = ring['capacity']
        require(ring['id'] == ring['cpu'] + 1 and cap >= 4096 and cap & (cap - 1) == 0)
        require(ring['producer'] == ring['consumer'] and ring['producer'] % 8 == 0)
    return d


def decode_receipt(c):
    # R03, R06: all receipt encodings are checked even when not usable.
    r = dict(checkpoint=c.u(64), status=c.u(8), duration_ns=c.sample())
    require(r['status'] in (0, 1, 2))
    return r


def valid_receipt(r, previous):
    # R06, R14: exact NONE for no predecessor; otherwise known completion.
    if previous == 0:
        return r == dict(checkpoint=0, status=0, duration_ns=None)
    return r['checkpoint'] == previous and r['status'] in (1, 2) and r['duration_ns'] is not None


def decode_checkpoint(payload, d, kind, ordinal, offset, previous, max_w):
    # R06: body schema is evaluated after frame acceptance.
    c = Cursor(payload)
    cp = {k: c.u(64) for k in ('checkpoint', 'W', 'B', 'previous_checkpoint', *TIMES)}
    for k in ('barrier', 'update', 'audit', 'inventory', 'class'):
        cp[k] = c.u(8)
        require(cp[k] in (0, 1, 2))
    cp['reader_errors'], cp['writer_errors'] = c.sample(), c.sample()
    cp['settings'] = [c.sample() for _ in range(3)]
    cp['audit_before'], cp['audit_after'] = c.sample(), c.sample()
    cp['loss'] = [c.sample(128) for _ in range(6)]
    cp['prior_sync'] = decode_receipt(c)
    n = c.u(32)
    base = 280 + 9 * len(d['cpus']) + 9 * len(d['programs']) + 18 * len(d['rings'])
    require(n <= 28 and len(payload) == base + 2 * n)
    cp['missing_wake'] = [c.sample() for _ in d['cpus']]
    cp['skips'] = [c.sample() for _ in d['programs']]
    cp['rings'] = [dict(target=c.sample(), reached=c.sample()) for _ in d['rings']]
    cp['reasons'] = [c.u(16) for _ in range(n)]
    c.end()
    require(all(1 <= r <= 28 for r in cp['reasons']))
    require(cp['reasons'] == sorted(set(cp['reasons'])))
    require((kind == 2 and n == 0) or (kind == 3 and n > 0))
    require(cp['checkpoint'] == ordinal and cp['B'] == offset and cp['previous_checkpoint'] == previous)
    times = [cp['W']] + [cp[k] for k in TIMES]
    require(cp['W'] > max_w and times == sorted(times))
    require(valid_receipt(cp['prior_sync'], previous))
    require(cp['settings'][1] is None or cp['settings'][1] <= 3)
    require(d['tracing_applicable'] or cp['settings'][2] is None)
    require(all(v is None or v <= len(d['cpus']) * ((1 << 64) - 1) for v in cp['loss']))
    return cp


def barrier_consistent(c):
    # R07: only the five explicitly allowed evidence tuples are consistent.
    b, u, a = c['barrier'], c['update'], c['audit']
    before, after = c['audit_before'], c['audit_after']
    known_before, known_after = before is not None, after is not None
    return ((b, u, a) == (0, 0, 0) and known_before and known_after and after > before
            or (b, u, a) == (1, 1, 2) and known_before and not known_after
            or (b, u, a) == (1, 2, 1) and not known_before and not known_after
            or (b, u, a) == (1, 0, 1) and known_before and (not known_after or after <= before)
            or (b, u, a) == (2, 2, 2) and not known_before and not known_after)


def required_settings(d):
    return range(3 if d['tracing_applicable'] else 2)


def safe_setting(index, value):
    return value in (0, 1) if index == 1 else value == 1


def writer_reasons(d, c, history, writer_failed):
    # R09: derive every reason independently, then use numeric order and class.
    reasons = set()
    baseline = loss_baselines(d) + [p['skip'] for p in d['programs']]
    current = c['loss'] + c['skips']
    if (not d['initialization'] or any(v is None or v != 0 for v in baseline[:6])
            or any(v is None for v in baseline[6:]) or d['reader_baseline'] != 0
            or d['writer_baseline'] is None or d['writer_baseline'] != 0
            or any(d['settings'][i] is None or not safe_setting(i, d['settings'][i])
                   for i in required_settings(d))):
        reasons.add(1)
    if not d['qualified']:
        reasons.add(2)
    if c['barrier'] in (1, 2):
        reasons.add(3)
    if c['inventory'] == 1:
        reasons.add(4)
    if c['inventory'] == 2:
        reasons.add(5)
    if any(v is None for v in current):
        reasons.add(6)
    for value, base, last in zip(current, baseline, history['counters']):
        if value is not None and any(old is not None and value < old for old in (base, last)):
            reasons.add(7)
    for i, (value, base) in enumerate(zip(c['loss'], baseline[:6])):
        if value is not None and base is not None and value > base:
            reasons.add(8 + i)
    if any(v is not None and b is not None and v > b for v, b in zip(c['skips'], baseline[6:])):
        reasons.add(14)
    for i in required_settings(d):
        value, base = c['settings'][i], d['settings'][i]
        if value is None:
            reasons.add(15)
        else:
            if base is not None and value != base:
                reasons.add(16)
            if not safe_setting(i, value):
                reasons.add(17)
    if c['reader_errors'] is not None and c['reader_errors'] > 0:
        reasons.add(18)
    if (c['writer_errors'] is not None and d['writer_baseline'] is not None
            and c['writer_errors'] != d['writer_baseline']):
        reasons.add(19)
    for i, ring in enumerate(c['rings']):
        target, reached = ring['target'], ring['reached']
        if (target is None or reached is None or target % 8 or reached % 8 or reached < target):
            reasons.add(20)
        for key, initial in (('target', 'producer'), ('reached', 'consumer')):
            value = ring[key]
            if value is not None and any(old is not None and value < old
                                         for old in (d['rings'][i][initial], history['rings'][i][key])):
                reasons.add(7)
    if c['prior_sync']['status'] == 2:
        reasons.add(21)
    if writer_failed:
        reasons.add(25)
    if c['audit'] == 1:
        reasons.add(26)
    if c['reader_errors'] is None:
        reasons.add(27)
    if c['writer_errors'] is None:
        reasons.add(28)
    return sorted(reasons), 2 if reasons & PERSISTENT else 1 if reasons else 0


# R08, R12: the unchanged upstream library collects faults internally but exposes
# only the first whole-run refusal. Observe its existing fault sets, without
# modifying it, synthesizing records, or maintaining a second S grammar.
_UPSTREAM_LINES = pathlib.Path(__file__).with_name('stream_validate.py').read_text().splitlines()
_LOCAL_END = next(i for i, line in enumerate(_UPSTREAM_LINES, 1) if line == '    active = {}')
_TEXT_END = next(i for i, line in enumerate(_UPSTREAM_LINES, 1) if line.startswith('    terminals = ['))


@functools.lru_cache(maxsize=16384)
def stream_faults(data):
    # R08: collect local, text/metadata, and all applicable S faults separately.
    observed = {}
    def trace(frame, event, arg):
        if frame.f_code is not S.validate_bytes.__code__:
            return None
        if event == 'line' and frame.f_lineno in (_LOCAL_END, _TEXT_END):
            observed['local' if frame.f_lineno == _LOCAL_END else 'text'] = frozenset(frame.f_locals['faults'])
        if event == 'return':
            observed['all'] = frozenset(frame.f_locals['faults'])
        return trace
    previous_trace = sys.gettrace()
    sys.settrace(trace)
    try:
        S.validate_bytes(data, 'OK', 0)
    finally:
        sys.settrace(previous_trace)
    return observed['local'], observed['text'], observed['all']


@functools.lru_cache(maxsize=16384)
def locally_valid(raw):
    # R12: no trusted process stamp comes from malformed local grammar.
    return not stream_faults(raw)[0]


def record(raw, ordinal, position):
    # R01, R13: physical global ordinal and unchanged decoded S fields.
    return dict(raw=raw, ordinal=ordinal, position=position,
                fields=dict(zip(S.FIELDS, S.WIRE.unpack(raw))))


def selected_records(records, offset, w):
    # R13: exact complete-byte-before-B and strict observation-stamp membership.
    process, run = [], []
    for r in records:
        f = r['fields']
        if r['position'] + 64 > offset:
            continue
        if f['kind'] in S.PROCESS and S.observation_stamp(f) < w:
            process.append(r['ordinal'])
        if f['kind'] in S.RUN:
            run.append(r['ordinal'])
    return process, run


@functools.lru_cache(maxsize=16384)
def prefix_valid(data, w):
    # R08: inspect all preceding local/text grammar, then the selected lifetimes.
    if stream_faults(data)[1]:
        return False
    chosen = []
    for start in range(0, len(data), 64):
        raw = data[start:start + 64]
        f = dict(zip(S.FIELDS, S.WIRE.unpack(raw)))
        if f['kind'] in S.RUN or f['kind'] in S.PROCESS and S.observation_stamp(f) < w:
            chosen.append(raw)
    ignored = {'UNFINISHED', 'WRITER_STATUS_UNKNOWN', 'WRITER_CLOSE_FAILED'}
    return not (stream_faults(b''.join(chosen))[2] - ignored)


def initial_result(stop='HEADER_TRUNCATED'):
    # R16, R19: the closed initial object also represents malformed fixtures.
    return dict(prefix=dict(end=0, blocks=0, stop=stop, error_offset=0),
                last_clean=None, split_checked_through=None,
                certificate=dict(status='NOT_CHECKED', reason=None, witness_record=None, invalidated_checkpoints=[]),
                failure=None, not_completed=dict(count=0, since=None, reason=None),
                cut=dict(checkpoint=None, process_records=[], run_records=[]),
                disposition='NO_FINAL_EVIDENCE', activity='UNKNOWN', durability='UNOBSERVABLE', stream=None)


def decode_final(payload, offset, stream, previous_checkpoint, valid_checkpoints, records):
    # R14: a rejected FINAL supplies no external writer evidence.
    require(len(payload) == 48)
    c = Cursor(payload)
    f = dict(close_status=c.u(8), write_errors=c.sample(), data_end=c.u(64), record_count=c.u(64), stream_crc=c.u(32))
    f['prior_sync'] = decode_receipt(c)
    c.end()
    require(f['close_status'] in (0, 1, 2))
    require(f['data_end'] == offset and f['record_count'] == len(stream) // 64 and f['stream_crc'] == crc(stream))
    require(valid_receipt(f['prior_sync'], previous_checkpoint))
    counts = [cp['writer_errors'] for cp in valid_checkpoints if cp['writer_errors'] is not None]
    counts += [r['fields']['pre0'] for r in records
               if r['fields']['kind'] == 78 and locally_valid(r['raw'])]
    require(f['write_errors'] is None or all(f['write_errors'] >= count for count in counts))
    return f


def read_bytes(data):
    """R01: stateless evaluation of one immutable byte string, with no fixture."""
    result = initial_result()
    prefix = result['prefix']
    def stop(reason, offset):
        prefix.update(stop=reason, error_offset=None if reason == 'EOF' else offset)
    # R05: header checks in the specified precedence order.
    if len(data) < 24:
        return result
    if data[:8] != MAGIC:
        stop('HEADER_MAGIC', 0)
        return result
    major, minor, h, length_d, reserved = struct.unpack('<HHIII', data[8:24])
    if (major, minor) != (1, 1):
        stop('HEADER_VERSION', 0)
        return result
    if h != 28 + length_d or not 28 <= h <= 1048576 or reserved:
        stop('HEADER_SCHEMA', 0)
        return result
    if len(data) < h:
        return result
    header_crc = int.from_bytes(data[h - 4:h], 'little')
    if crc(data[:h - 4]) != header_crc:
        stop('HEADER_CRC', 0)
        return result
    try:
        d = decode_descriptor(data[24:h - 4])
    except Schema:
        stop('HEADER_SCHEMA', 0)
        return result
    prefix['end'] = h

    # R01, R06, R09-R12: independent histories and latches.
    stream = b''
    records, claims, candidates, valid_checkpoints, faults = [], [], [], [], []
    ordinal = previous_checkpoint = max_w = 0
    previous_offset, previous_crc = 0, header_crc
    writer_failed = reader_failed = False
    missing_baseline = [cpu['counters'][2] for cpu in d['cpus']]
    split_open = None not in missing_baseline
    history = dict(counters=loss_baselines(d) + [p['skip'] for p in d['programs']],
                   rings=[dict(target=r['producer'], reached=r['consumer']) for r in d['rings']])
    final = None
    while True:
        # R05: stop at the first framing fault; never search for another frame.
        b = prefix['end']
        if b == len(data):
            stop('EOF', b)
            break
        if final is not None:
            stop('TRAILING_BYTES', b)
            break
        if len(data) - b < 40:
            stop('BLOCK_TRUNCATED', b)
            break
        length, kind, version, sequence, self_offset, predecessor, predecessor_crc, reserved = struct.unpack('<IHHQQQII', data[b:b + 40])
        if not 44 <= length <= 16777216:
            stop('BLOCK_LENGTH', b)
            break
        if len(data) - b < length:
            stop('BLOCK_TRUNCATED', b)
            break
        e = b + length
        checksum = int.from_bytes(data[e - 4:e], 'little')
        if crc(data[b:e - 4]) != checksum:
            stop('BLOCK_CRC', b)
            break
        payload = data[b + 40:e - 4]
        if (kind not in (1, 2, 3, 4) or version != (2 if kind in (2, 3) else 1)
                or reserved or kind == 1 and (len(payload) % 64 or not 1 <= len(payload) // 64 <= 65536)):
            stop('BLOCK_SCHEMA', b)
            break
        if sequence != prefix['blocks'] + 1:
            stop('BLOCK_SEQUENCE', b)
            break
        if (self_offset, predecessor, predecessor_crc) != (b, previous_offset, previous_crc):
            stop('BLOCK_LINK', b)
            break
        if kind == 4:
            try:
                final = decode_final(payload, b, stream, previous_checkpoint, valid_checkpoints, records)
            except Schema:
                stop('FINAL_SCHEMA', b)
                break
        prefix.update(end=e, blocks=sequence)
        previous_offset, previous_crc = b, checksum
        if kind == 1:
            # R01, R10: only accepted DATA contributes records and split evidence.
            for start in range(0, len(payload), 64):
                r = record(payload[start:start + 64], len(records), b + 40 + start)
                records.append(r)
                if r['fields']['kind'] == 73 and r['fields']['end'] > 0 and locally_valid(r['raw']):
                    split_open = False
            stream += payload
        elif kind in (2, 3):
            # R05, R06: acceptance and physical ordinal precede body validation.
            ordinal += 1
            if kind == 2:
                claims.append(ordinal)
            cp = None
            reason = None
            try:
                cp = decode_checkpoint(payload, d, kind, ordinal, b, previous_checkpoint, max_w)
            except Schema:
                reason = 'CHECKPOINT_SCHEMA'
            previous_checkpoint = b
            if cp is not None:
                max_w = cp['W']
                derived, derived_class = writer_reasons(d, cp, history, writer_failed)
                if (not barrier_consistent(cp) or cp['class'] != derived_class
                        or kind == 2 and derived or kind == 3 and cp['reasons'] != derived):
                    reason = 'CHECKPOINT_EVIDENCE'
            if reason:
                # R11, R12: semantic faults latch certification, not framing.
                faults.append((ordinal, 0 if reason == 'CHECKPOINT_SCHEMA' else 1, -1, 0, reason, None))
                reader_failed = True
                if result['failure'] is None:
                    result['failure'] = dict(checkpoint=ordinal, W_attempt=None if reason == 'CHECKPOINT_SCHEMA' else cp['W'],
                                             **{'class': 'PERSISTENT'}, reasons=[reason])
                result['not_completed'] = dict(count=0, since=None, reason=None)
                continue

            # R09, R10: only semantically valid evidence updates sample history.
            valid_checkpoints.append(cp)
            for i, value in enumerate(cp['loss'] + cp['skips']):
                if value is not None:
                    history['counters'][i] = value
            for old, current in zip(history['rings'], cp['rings']):
                for key in ('target', 'reached'):
                    if current[key] is not None:
                        old[key] = current[key]
            if any(value is None or value != base for value, base in zip(cp['missing_wake'], missing_baseline)):
                split_open = False
            if cp['class'] == 1:
                # R11: trailing NOT_COMPLETED streak survives DATA and FINAL.
                streak = result['not_completed']
                if streak['count'] == 0:
                    streak['since'] = cp['W']
                streak['count'] += 1
                streak['reason'] = REASONS[derived[0]]
            else:
                result['not_completed'] = dict(count=0, since=None, reason=None)
            if cp['class'] == 2:
                writer_failed = True
                if result['failure'] is None:
                    result['failure'] = dict(checkpoint=ordinal, W_attempt=cp['W'],
                                             **{'class': 'PERSISTENT'}, reasons=[REASONS[r] for r in derived])
            elif kind == 2:
                # R08: stream-prefix failure is reader-only and not a writer failure.
                candidate = dict(checkpoint=ordinal, block=sequence, offset=b, end=e, W=cp['W'])
                candidates.append((candidate, split_open, not writer_failed and not reader_failed))
                if not prefix_valid(stream, cp['W']):
                    faults.append((ordinal, 3, -1, 0, 'STREAM_PREFIX_INVALID', None))

    # R12: evaluate trusted record contradictions against every candidate.
    for candidate, _, _ in candidates:
        for r in records:
            f = r['fields']
            if f['kind'] not in S.PROCESS or not locally_valid(r['raw']):
                continue
            if r['position'] >= candidate['end'] and S.observation_stamp(f) < candidate['W']:
                faults.append((candidate['checkpoint'], 2, r['ordinal'], 0, 'LATE_RECORD', r['ordinal']))
            if f['kind'] == 68 and f['ts'] < candidate['W']:
                faults.append((candidate['checkpoint'], 2, r['ordinal'], 1, 'ADDRESS_GAP', r['ordinal']))
    first_bad = min(faults) if faults else None
    if first_bad:
        result['certificate'].update(status='CERTIFICATE_INVALID', reason=first_bad[4], witness_record=first_bad[5],
                                     invalidated_checkpoints=[n for n in claims if n >= first_bad[0]])
    surviving = [(c, split) for c, split, eligible in candidates
                 if eligible and (first_bad is None or c['checkpoint'] < first_bad[0])]
    # R10, R13, R16: greatest surviving cursors and unrenumbered cut ordinals.
    if surviving:
        last = surviving[-1][0]
        result['last_clean'] = last
        eligible_split = [c['W'] for c, split in surviving if split]
        result['split_checked_through'] = max(eligible_split) if eligible_split else None
        process, run = selected_records(records, last['offset'], last['W'])
        result['cut'] = dict(checkpoint=last['checkpoint'], process_records=process, run_records=run)
        if first_bad is None:
            result['certificate']['status'] = 'CHECKED'
    # R14-R16: upstream whole-stream verdict is never replaced by checkpoint status.
    if final is None:
        close_status, write_errors = 'UNKNOWN', None
    else:
        result['disposition'] = 'FINAL_EVIDENCE_PRESENT'
        close_status = {0: 'UNKNOWN', 1: 'OK', 2: 'ERROR'}[final['close_status']]
        write_errors = final['write_errors']
    verdict = S.validate_bytes(stream, close_status, write_errors)
    result['stream'] = dict(status=verdict['status'], reason=verdict.get('reason'))
    return result


def json_output(result):
    # R16: sorted keys, exact integer tokens, no floating point or extra keys.
    return json.dumps(result, sort_keys=True, separators=(',', ':'), allow_nan=False)


def read_scenario(path):
    # R19: malformed fixtures return before entering the byte reader.
    fixture = None
    try:
        fixture = json.loads(pathlib.Path(path).read_text(encoding='utf-8'),
                             parse_constant=lambda _: (_ for _ in ()).throw(Malformed()))
        data = fixture_bytes(fixture)
    except (OSError, UnicodeError, ValueError, Malformed):
        return fixture, None, initial_result('MALFORMED_FIXTURE')
    return fixture, data, read_bytes(data)


def scenario_paths(directory):
    # TASK: numeric filename ordering, never label-dependent evaluation.
    paths = list(pathlib.Path(directory).glob('*.json'))
    def key(path):
        match = re.match(r'[0-9]+', path.name)
        if not match:
            raise Ambiguous('"numeric filename order": a nonnumeric filename could be rejected or sorted lexically.')
        return int(match[0]), path.name
    return sorted(paths, key=key)


def write_results(directory):
    # TASK: closed results/<id>.json objects, one for every scenario.
    destination = pathlib.Path(__file__).parent / 'results'
    destination.mkdir(exist_ok=True)
    count = 0
    for path in scenario_paths(directory):
        fixture, _, result = read_scenario(path)
        identifier = fixture.get('id') if type(fixture) is dict else None
        if (type(identifier) is not str or not identifier or pathlib.Path(identifier).name != identifier
                or identifier in ('.', '..')):
            raise Ambiguous('"writes results/<id>.json": an unusable id could be rejected or escaped; no escaping rule is supplied.')
        (destination / (identifier + '.json')).write_text(json_output(result) + '\n')
        count += 1
    return count


def comparable_prefix(result):
    # R18 P15: only stop and error_offset may differ at an accepted boundary.
    result = copy.deepcopy(result)
    del result['prefix']['stop']
    del result['prefix']['error_offset']
    return result


def rebatched_fixture(fixture):
    # R18 P04: preserve records on each side of every checkpoint and FINAL.
    # Physical mutation instructions and explicit physical references disallow
    # this fixture-level transformation; payload evidence itself is retained.
    if any(k in fixture for k in ('duplicate', 'corrupt', 'truncate')):
        return None
    physical = {'B', 'previous_checkpoint', 'checkpoint', 'data_end', 'record_count', 'stream_crc'}
    for block in fixture['blocks']:
        if block['type'] == 'DATA' and (not block['records'] or block.get('set')):
            return None
        for path in block.get('set', {}):
            if path.split('/')[1] in physical or path.startswith('/prior_sync'):
                return None
    variant = copy.deepcopy(fixture)
    blocks, pending = [], []
    def flush():
        if pending:
            # Split multi-record runs; join adjacent one-record DATA runs.
            if len(pending) == 1 and len(pending[0]['records']) > 1:
                blocks.extend(dict(type='DATA', records=[r]) for r in pending[0]['records'])
            elif len(pending) > 1:
                records = [r for block in pending for r in block['records']]
                blocks.extend(dict(type='DATA', records=records[i:i + 65536])
                              for i in range(0, len(records), 65536))
            else:
                blocks.extend(pending)
            pending.clear()
    for block in variant['blocks']:
        if block['type'] == 'DATA':
            pending.append(block)
        else:
            flush()
            blocks.append(block)
    flush()
    if blocks == variant['blocks']:
        return None
    variant['blocks'] = blocks
    return variant


def rebatch_projection(result):
    # R18 P04: offsets, frame counts, and CRCs are intentionally not compared.
    return dict(cut=result['cut'], W=None if result['last_clean'] is None else result['last_clean']['W'],
                split=result['split_checked_through'], stream=result['stream'])


def accepted_frames(data, result):
    # R18: property inspection uses only already accepted byte extents.
    if result['stream'] is None:
        return None, None, []
    h = int.from_bytes(data[12:16], 'little')
    header = data[:h]
    d = decode_descriptor(data[24:h - 4])
    frames = []
    b, ordinal, previous, max_w = h, 0, 0, 0
    while b < result['prefix']['end']:
        length, kind = struct.unpack('<IH', data[b:b + 6])
        frame = dict(kind=kind, payload=data[b + 40:b + length - 4], b=b, end=b + length, cp=None)
        if kind in (2, 3):
            ordinal += 1
            frame['ordinal'] = ordinal
            try:
                frame['cp'] = decode_checkpoint(frame['payload'], d, kind, ordinal, b, previous, max_w)
                max_w = frame['cp']['W']
            except Schema:
                pass
            previous = b
        frames.append(frame)
        b += length
    return header, d, frames


def rebuild(header, frames, physical_payload=False):
    # R18: regenerate framing; optionally regenerate physical payload references
    # when a metamorphic transformation changes frame extents.
    offset, previous, previous_cp = len(header), 0, 0
    previous_crc = crc(header[:-4])
    units = [header]
    for sequence, frame in enumerate(frames, 1):
        payload = frame['payload']
        kind = frame['kind']
        if physical_payload and kind in (2, 3) and len(payload) >= 276:
            payload = (payload[:16] + uint(offset, 64) + uint(previous_cp, 64)
                       + payload[32:258] + uint(previous_cp, 64) + payload[266:])
        if physical_payload and kind == 4 and len(payload) == 48:
            payload = payload[:10] + uint(offset, 64) + payload[18:30] + uint(previous_cp, 64) + payload[38:]
        unit = encode_frame(payload, kind, sequence, offset, previous, previous_crc)
        units.append(unit)
        if kind in (2, 3):
            previous_cp = offset
        previous, offset, previous_crc = offset, offset + len(unit), crc(unit[:-4])
    return b''.join(units)


def relabel_clean(header, frames, index):
    # R18 P07/P12: retain evidence, replace the label, class and reason list.
    altered = copy.deepcopy(frames)
    frame = altered[index]
    p = frame['payload']
    n = int.from_bytes(p[276:280], 'little')
    frame['kind'] = 2
    frame['payload'] = p[:92] + b'\0' + p[93:276] + bytes(4) + p[280:len(p) - 2 * n]
    return read_bytes(rebuild(header, altered, physical_payload=True))


def independent_stream(data, result):
    # R18 P05: independently extract DATA and FINAL from accepted framing only.
    if result['stream'] is None:
        return None
    h = int.from_bytes(data[12:16], 'little')
    stream, close, errors = b'', 'UNKNOWN', None
    b = h
    while b < result['prefix']['end']:
        length, kind = struct.unpack('<IH', data[b:b + 6])
        payload = data[b + 40:b + length - 4]
        if kind == 1:
            stream += payload
        if kind == 4:
            close = {0: 'UNKNOWN', 1: 'OK', 2: 'ERROR'}[payload[0]]
            errors = int.from_bytes(payload[2:10], 'little') if payload[1] else None
        b += length
    expected = S.validate_bytes(stream, close, errors)
    return dict(status=expected['status'], reason=expected.get('reason'))


class IncrementalReader:
    # R18 P01: deliberately naive incremental adapter; retains exact immutable
    # input bytes and recomputes rather than presuming a torn frame is final.
    def __init__(self):
        self.data = bytearray()

    def feed(self, chunk):
        self.data.extend(chunk)

    def result(self):
        return read_bytes(bytes(self.data))


def properties(directory):
    # R18: counts include only applicable containers. Prefixes counts byte
    # prefixes or metamorphic evaluations, as appropriate to the property.
    stats = {f'P{i:02}': dict(containers=0, prefixes=0, violations=0) for i in range(1, 21)}
    for path in scenario_paths(directory):
        fixture, data, result = read_scenario(path)
        if data is None:
            continue
        used = set()
        def check(name, condition):
            if name not in used:
                stats[name]['containers'] += 1
                used.add(name)
            stats[name]['prefixes'] += 1
            stats[name]['violations'] += not condition

        # R18 P01/P02/P05/P06/P15: every byte prefix, zero through complete EOF.
        incremental = IncrementalReader()
        boundary_results = {}
        boundary_streams = {}
        before = None
        fixed_fault = None
        for k in range(len(data) + 1):
            if k:
                incremental.feed(data[k - 1:k])
            actual = read_bytes(data[:k])
            check('P01', actual == incremental.result())
            b = actual['prefix']['end']
            if b not in boundary_results:
                boundary_results[b] = comparable_prefix(read_bytes(data[:b]))
                boundary_streams[b] = independent_stream(data[:b], read_bytes(data[:b]))
            check('P15', comparable_prefix(actual) == boundary_results[b])
            check('P05', actual['stream'] == boundary_streams[b])
            if before is not None and actual['certificate']['status'] != 'CERTIFICATE_INVALID':
                old_w = before['last_clean']['W'] if before['last_clean'] else 0
                new_w = actual['last_clean']['W'] if actual['last_clean'] else 0
                monotone = new_w >= old_w and all(set(before['cut'][key]) <= set(actual['cut'][key])
                                                for key in ('process_records', 'run_records'))
                if before['failure'] is not None:
                    monotone = monotone and new_w == old_w and actual['cut'] == before['cut']
                check('P02', monotone)
            if fixed_fault is not None:
                check('P06', actual == fixed_fault)
            elif actual['prefix']['stop'] not in ('EOF', 'HEADER_TRUNCATED', 'BLOCK_TRUNCATED'):
                fixed_fault = actual
                check('P06', True)
            before = actual

        # R18 P04: only transformations with the property's preconditions.
        variant = rebatched_fixture(fixture)
        if variant is not None:
            changed = read_bytes(fixture_bytes(variant))
            check('P04', rebatch_projection(result) == rebatch_projection(changed))

        header, d, frames = accepted_frames(data, result)
        if header is None:
            continue
        all_records = []
        claims = []
        sound_candidates = []
        prior = read_bytes(header)
        for index, frame in enumerate(frames):
            current = read_bytes(data[:frame['end']])
            if frame['kind'] == 1:
                for start in range(0, len(frame['payload']), 64):
                    all_records.append(record(frame['payload'][start:start + 64], len(all_records), frame['b'] + 40 + start))
            if frame['kind'] == 2:
                claims.append(frame['ordinal'])
            c = frame['cp']
            if c is not None:
                # R18 P03/P18: no reader fault implies semantic validity for
                # this accepted checkpoint; inspect its wire class directly.
                if current['certificate']['status'] != 'CERTIFICATE_INVALID':
                    if frame['kind'] == 3:
                        check('P03', all(current[key] == prior[key]
                                         for key in ('last_clean', 'split_checked_through', 'cut')))
                    streak = current['not_completed']
                    if c['class'] == 1:
                        old = prior['not_completed']
                        expected = dict(count=old['count'] + 1,
                                        since=old['since'] if old['count'] else c['W'],
                                        reason=REASONS[c['reasons'][0]])
                    else:
                        expected = dict(count=0, since=None, reason=None)
                    check('P18', streak == expected)
                if current['last_clean'] and current['last_clean']['checkpoint'] == frame['ordinal']:
                    sound_candidates.append(current['last_clean'])
                # R18 P07: equal skip sums cannot conceal component changes.
                baseline = [p['skip'] for p in d['programs']]
                values = c['skips']
                if (frame['kind'] == 3 and None not in baseline and None not in values
                        and sum(values) == sum(baseline) and values != baseline):
                    changed = relabel_clean(header, frames, index)
                    check('P07', changed['last_clean'] is None or changed['last_clean']['checkpoint'] < frame['ordinal'])
                # R18 P12: positive loss evidence precludes a usable CLEAN.
                if loss_baselines(d) == [0] * 6 and any(c['loss'][i] is not None and c['loss'][i] > 0 for i in (0, 3, 5)):
                    changed = relabel_clean(header, frames, index)
                    check('P12', changed['last_clean'] is None or changed['last_clean']['checkpoint'] < frame['ordinal'])
            # R18 P16: semantic faults remain accepted, reset the streak, and
            # permanently exclude their CLEAN claim and subsequent claims.
            failure = current['failure']
            if (frame['kind'] in (2, 3) and failure is not None
                    and failure['checkpoint'] == frame['ordinal']
                    and failure['reasons'][0] in ('CHECKPOINT_SCHEMA', 'CHECKPOINT_EVIDENCE')):
                check('P16', current['prefix']['end'] == frame['end']
                      and current['prefix']['blocks'] == index + 1
                      and current['not_completed']['count'] == 0
                      and (result['last_clean'] is None or result['last_clean']['checkpoint'] < frame['ordinal']))
            prior = current

        # R18 P10/P11: trusted process stamps at or below each sound W.
        for candidate in sound_candidates:
            at_candidate = read_bytes(data[:candidate['end']])
            for r in all_records:
                f = r['fields']
                if f['kind'] not in S.PROCESS or not locally_valid(r['raw']):
                    continue
                stamp = S.observation_stamp(f)
                if stamp == candidate['W']:
                    check('P10', r['ordinal'] not in at_candidate['cut']['process_records'])
                if r['position'] >= candidate['end'] and stamp < candidate['W']:
                    invalidated = result['certificate']['invalidated_checkpoints']
                    check('P11', all(n in invalidated for n in claims if n >= candidate['checkpoint'])
                          and (result['last_clean'] is None or result['last_clean']['checkpoint'] < candidate['checkpoint']))

        # R18 P08: change only descriptor ordinary pointer assignments.
        changed_header = bytearray(header)
        for i, cpu in enumerate(d['cpus']):
            for family in (5, 6):
                value = cpu['counters'][family]
                pos = 24 + 304 + i * 86 + 5 + family * 9
                changed_header[pos:pos + 9] = sample(0 if value is None else (value + 1) % (1 << 64))
        changed_header = checked(bytes(changed_header[:-4]))
        changed = read_bytes(rebuild(changed_header, frames))
        check('P08', all(changed[key] == result[key] for key in
                         ('certificate', 'failure', 'last_clean', 'cut', 'split_checked_through')))

        # R18 P09: changing missing-wake evidence preserves delivery results;
        # a first difference followed by restored baselines never reopens split.
        schema_frames = [i for i, frame in enumerate(frames) if frame['cp'] is not None]
        if schema_frames:
            changed_frames = copy.deepcopy(frames)
            baselines = [cpu['counters'][2] for cpu in d['cpus']]
            for sequence, i in enumerate(schema_frames):
                payload = changed_frames[i]['payload']
                values = baselines.copy()
                if sequence == 0:
                    values[0] = None if baselines[0] is not None else 0
                samples = b''.join(sample(v) for v in values)
                changed_frames[i]['payload'] = payload[:280] + samples + payload[280 + len(samples):]
            changed = read_bytes(rebuild(header, changed_frames))
            check('P09', all(changed[key] == result[key] for key in ('certificate', 'failure', 'last_clean', 'cut'))
                  and changed['split_checked_through'] is None)

        # R18 P13: terminal alone supplies UNKNOWN/null; changing only accepted
        # FINAL close evidence cannot retract an earlier certificate.
        for i, frame in enumerate(frames):
            if frame['kind'] == 4:
                no_final = read_bytes(data[:frame['b']])
                changed_frames = copy.deepcopy(frames)
                p = frame['payload']
                changed_frames[i]['payload'] = b'\2' + p[1:]
                changed = read_bytes(rebuild(header, changed_frames))
                check('P13', no_final['disposition'] == 'NO_FINAL_EVIDENCE'
                      and no_final['stream'] == independent_stream(data[:frame['b']], no_final)
                      and changed['last_clean'] == result['last_clean']
                      and changed['disposition'] == 'FINAL_EVIDENCE_PRESENT')

        # R18 P14: repair only the mutated frame's checksum, retaining its wrong
        # sequence/link. Check every accepted physical frame, not just DATA.
        for frame in frames:
            for field_offset, width, expected in ((8, 8, 'BLOCK_SEQUENCE'),
                                                  (16, 8, 'BLOCK_LINK'),
                                                  (32, 4, 'BLOCK_LINK')):
                start, end = frame['b'], frame['end']
                unit = bytearray(data[start:end])
                unit[field_offset] ^= 1
                unit[-4:] = uint(crc(unit[:-4]), 32)
                changed = read_bytes(data[:start] + bytes(unit) + data[end:])
                check('P14', changed['prefix']['stop'] == expected and changed['prefix']['end'] == start)

        # R18 P17: append a complete baseline attempt after incomplete or
        # persistent evidence, using nonregressing ring positions. Restrict to
        # EOF containers without FINAL and to an otherwise valid stream prefix.
        if (result['prefix']['stop'] == 'EOF' and result['disposition'] == 'NO_FINAL_EVIDENCE'
                and frames and result['certificate']['status'] != 'CERTIFICATE_INVALID'
                and (result['not_completed']['count'] or result['failure'] is not None)):
            checkpoints = [frame for frame in frames if frame['cp'] is not None]
            if checkpoints:
                latest = checkpoints[-1]
                w = max(frame['cp']['W'] for frame in checkpoints) + 1
                stream = b''.join(frame['payload'] for frame in frames if frame['kind'] == 1)
                stamps = [S.observation_stamp(r['fields']) for r in all_records if r['fields']['kind'] in S.PROCESS]
                w = max([w] + [stamp + 1 for stamp in stamps])
                if w + 6 < (1 << 64) and prefix_valid(stream, w):
                    c = checkpoint_defaults(d, dict(type='CLEAN', W=w), latest['ordinal'] + 1,
                                            len(data), latest['b'], 0)
                    for j, ring in enumerate(c['rings']):
                        positions = [0, d['rings'][j]['producer'], d['rings'][j]['consumer']]
                        positions += [v for cp in checkpoints for v in cp['cp']['rings'][j].values() if v is not None]
                        position = (max(positions) + 7) // 8 * 8
                        ring['target'] = ring['reached'] = position
                    if all(ring['target'] < (1 << 64) for ring in c['rings']):
                        appended = encode_frame(encode_checkpoint(c), 2, len(frames) + 1, len(data),
                                                frames[-1]['b'], int.from_bytes(data[-4:], 'little'))
                        changed = read_bytes(data + appended)
                        if result['failure'] is None:
                            check('P17', changed['last_clean'] is not None
                                  and changed['last_clean']['checkpoint'] == c['checkpoint'])
                        else:
                            check('P17', changed['last_clean'] == result['last_clean'])

        # R18 P19: force the sum beyond u64 using each descriptor's actual CPU
        # count, then encode and decode it as a valid wide sample.
        widened = copy.deepcopy(d)
        for cpu in widened['cpus']:
            cpu['counters'][0] = (1 << 64) - 1
        c = checkpoint_defaults(widened, dict(type='CLEAN', W=1), 1, len(header), 0, 0)
        payload = encode_checkpoint(c)
        expected_sum = len(d['cpus']) * ((1 << 64) - 1)
        check('P19', c['loss'][0] == expected_sum
              and payload[156] == 1 and int.from_bytes(payload[157:173], 'little') == expected_sum)

        # R18 P20: raw descriptors remain eligible for ordinary stream validation.
        if not d['qualified'] and not any(frame['kind'] in (2, 3) for frame in frames):
            check('P20', result['stream'] == independent_stream(data, result))

    for name in stats:
        values = stats[name]
        print(name + ' ' + ' '.join(f'{key}={value}' for key, value in values.items()))
    return stats


def main(argv=None):
    # TASK: three executable modes; ambiguity is an explicit exit status 3.
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--scenario')
    mode.add_argument('--all')
    mode.add_argument('--properties')
    args = parser.parse_args(argv)
    try:
        if args.scenario:
            print(json_output(read_scenario(args.scenario)[2]))
        elif args.all:
            print('DONE', write_results(args.all))
        else:
            stats = properties(args.properties)
            return int(any(value['violations'] for value in stats.values()))
        return 0
    except Ambiguous as error:
        print('AMBIGUOUS:', error)
        return 3


if __name__ == '__main__':
    sys.exit(main())
