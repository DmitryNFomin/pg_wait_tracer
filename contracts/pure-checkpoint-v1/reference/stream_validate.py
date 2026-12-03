#!/usr/bin/env python3
"""Plain reference evaluator for pure-stream-v1, contract draft r3."""

import argparse
import bisect
import collections
import json
import pathlib
import re
import struct
import sys


# Section 3: all eleven unsigned, little-endian wire fields, with no padding.
FIELDS = ('ts', 'end', 'pre0', 'pre1', 'slp0', 'slp1',
          'pid', 'val', 'seq', 'kind', 'flags')
WIDTHS = (64, 64, 64, 64, 64, 64, 32, 32, 32, 16, 16)
WIRE = struct.Struct('<6Q3I2H')
ACCOUNTING = ('pre0', 'pre1', 'slp0', 'slp1')
SEQUENCED = {1, 20, 22, 30, 31, 32, 50, 53, 54, 60, 61,
             62, 63, 65, 66, 67, 68}
DIAGNOSTICS = {2, 40, 41, 42, 64}
PROCESS = SEQUENCED | DIAGNOSTICS
RUN = {69, 70, 71, 72, 73, 77, 78, 79}
SPANS = {20, 22, 53, 54, 61, 62, 63, 66, 68}
SYSCALLS = {17, 18, 232, 295, 296, 426}

# Sections 4-6: masks authorize bits, not arbitrary combinations of them.
# Section 5.3 (r3 clarification): kinds 2/41 permit no bits; nonzero flags
# therefore produce RESERVED_FLAG, ahead of any field-combination fault.
MASKS = {
    1: 24 | 64, 20: 24 | 128 | 256 | 512,
    22: 24 | 4 | 128 | 256 | 512,
    30: 24, 31: 24, 32: 24, 50: 24,
    53: 24 | 32 | 2048 | 256 | 512,
    54: 24 | 32 | 2048 | 256 | 512,
    60: 24, 61: 24, 62: 24, 63: 24, 65: 24,
    66: 24 | 32 | 4 | 256 | 512 | 1024, 67: 24, 68: 24,
    2: 0, 40: 1, 41: 0, 42: 0, 64: 16,
    69: 16, 70: 16, 71: 19, 72: 19,
    73: 16, 77: 16, 78: 48, 79: 16,
}

# Section 7: collect independent faults, then select strictly by this order.
REASONS = (
    'MALFORMED_INPUT', 'UNKNOWN_KIND', 'RESERVED_FLAG',
    'FIELD_COMBINATION', 'UNFINISHED', 'TERMINAL_DUPLICATE',
    'TERMINAL_NOT_LAST', 'WRITER_STATUS_UNKNOWN', 'WRITER_CLOSE_FAILED',
    'WRITE_ERROR', 'RUN_INVALID_RECORD', 'ADMISSION_REFUSED',
    'PROGRAM_SKIPPED', 'SETTINGS_CHANGED', 'SETTING_UNSAFE',
    'TERMINAL_FAILED', 'LIFETIME_AMBIGUOUS', 'LIFETIME_STRUCTURE',
    'SEQUENCE_DUPLICATE', 'SEQUENCE_REGRESSION', 'SEQUENCE_GAP', 'FIRST_FLAG',
)


class Ambiguous(Exception):
    """An unspecified interpretation must never silently become a rule."""


class Malformed(Exception):
    pass


def invalid(reason):
    # Section 9: invalid runs expose exactly these two keys.
    return {'status': 'INVALID', 'reason': reason}


def uint(value, bits):
    # Sections 3 and 11: bool is not an integer input; do not coerce or truncate.
    return type(value) is int and 0 <= value < (1 << bits)


def writer_inputs(close_status, write_errors):
    # Section 2: both inputs are mandatory; only the count may be null.
    return (type(close_status) is str
            and close_status in ('OK', 'ERROR', 'UNKNOWN')
            and (write_errors is None or uint(write_errors, 64)))


def payload(record):
    # Sections 3 and 6.1: retain the physical byte order of the four words.
    return struct.pack('<4Q', *(record[name] for name in ACCOUNTING))


def fixture_bytes(scenario):
    """Section 11 adapter; no record grammar is validated in this function."""
    if not isinstance(scenario, dict):
        raise Malformed()
    if not all(name in scenario for name in ('id', 'description', 'inputs', 'records')):
        raise Malformed()
    inputs = scenario['inputs']
    if (not isinstance(inputs, dict)
            or 'writer_close_status' not in inputs
            or 'writer_write_errors' not in inputs):
        raise Malformed()
    close_status = inputs['writer_close_status']
    write_errors = inputs['writer_write_errors']
    if not writer_inputs(close_status, write_errors):
        raise Malformed()
    if not isinstance(scenario['records'], list):
        raise Malformed()
    chunks = []
    for given in scenario['records']:
        if not isinstance(given, dict) or 'kind' not in given:
            raise Malformed()
        if set(given) - set(FIELDS) - {'text'}:
            raise Malformed()
        record = dict.fromkeys(FIELDS, 0)
        for name, bits in zip(FIELDS, WIDTHS):
            if name in given:
                if not uint(given[name], bits):
                    raise Malformed()
                record[name] = given[name]
        # Section 11: shorthand is ASCII, short, NUL-free and mutually exclusive
        # with every explicit payload word, including explicit zero words.
        if 'text' in given:
            if (record['kind'] not in (70, 71, 72)
                    or any(name in given for name in ACCOUNTING)
                    or type(given['text']) is not str):
                raise Malformed()
            try:
                raw = given['text'].encode('ascii')
            except UnicodeEncodeError:
                raise Malformed() from None
            if len(raw) > 31 or b'\0' in raw:
                raise Malformed()
            words = struct.unpack('<4Q', raw.ljust(32, b'\0'))
            record.update(zip(ACCOUNTING, words))
        chunks.append(WIRE.pack(*(record[name] for name in FIELDS)))
    return b''.join(chunks), close_status, write_errors


def observation_stamp(record):
    # Section 8: interval closure is the ordering stamp, never an address.
    return record['end'] if record['kind'] in SPANS else record['ts']


def validate_bytes(data, close_status, write_errors):
    """Validate only wire bytes and the two external writer inputs."""
    # Sections 2-3: malformed framing and writer evidence take first priority.
    if (not isinstance(data, bytes) or len(data) % WIRE.size
            or not writer_inputs(close_status, write_errors)):
        return invalid('MALFORMED_INPUT')
    records = [dict(zip(FIELDS, row)) for row in WIRE.iter_unpack(data)]
    faults = set()

    def require(condition, reason='FIELD_COMBINATION'):
        if not condition:
            faults.add(reason)

    def zero(record, *names):
        require(all(record[name] == 0 for name in names))

    def point(record):
        # Section 5: raw point snapshots have matching accounting endpoints.
        require(record['pre0'] == record['pre1'])
        require(record['slp0'] == record['slp1'])

    for record in records:
        kind = record['kind']
        flags = record['flags']
        val = record['val']
        ts = record['ts']
        end = record['end']
        if kind not in PROCESS | RUN:
            # Sections 5.3, 6 and 7: all unlisted kinds are unknown.
            faults.add('UNKNOWN_KIND')
            continue
        require(flags & ~MASKS[kind] == 0, 'RESERVED_FLAG')
        # Sections 4, 5 and 5.3: kind-scoped first flags and sequence classes.
        if kind in PROCESS:
            require(record['pid'] > 0)
            if kind in SEQUENCED:
                require(record['seq'] >= 1)
                require(bool(flags & 16))
                require(bool(flags & 8) == (record['seq'] == 1), 'FIRST_FLAG')
            else:
                require(record['seq'] == 0)
                require(flags in ((0, 1) if kind == 40 else
                                  (16,) if kind == 64 else (0,)))
        else:
            # Section 6: no process identity on run metadata.
            zero(record, 'pid', 'seq')
            if kind in (71, 72):
                require(flags in (17, 18))
            elif kind == 78:
                require(flags == (16 if val == 0 else 48))
            else:
                require(flags == 16)

        # Section 5.1: field-order checks are only prescribed for span kinds.
        if kind in SPANS:
            require(0 < ts <= end)
        if flags & 256:
            require(val == 0)

        # Section 5.1: kinds with point accounting and equal time fields.
        if kind in (1, 30, 31, 32, 50, 67):
            point(record)
        if kind in (30, 31, 32, 50, 67):
            require(ts == end)
        if kind in (30, 31, 62):
            require(val == 0)
        if kind == 50:
            require(val in (0, 1, 2))
        if kind in (20, 22):
            # Section 5.1 (r3 clarification): joint absence is permitted;
            # kind 22's successful entry read needs no exit-read/unknown bit.
            require(not (flags & 128 and flags & 256))
        if kind in (20, 53, 66) and not flags & 256:
            require(val != 0)
        if kind in (22, 54) and not flags & 256:
            require(val >> 24 == 10)
        if kind in (53, 54):
            require(flags & (32 | 2048) == (32 | 2048))
        if kind == 61:
            require(val in (1, 2, 3))
            zero(record, 'slp1')
        if kind == 63:
            require(val >> 24 != 10)
        if kind == 65:
            require(record['seq'] == 1)
            require(val in (1, 2))
            zero(record, 'end', *ACCOUNTING)
            # Sections 5.1 and 7 (r3 clarification): missing flag 8 alone is
            # FIRST_FLAG. Independent ADMISSION_REFUSED still takes priority;
            # seq other than 1 is separately FIELD_COMBINATION above.
        if kind == 66:
            require(bool(flags & 32))
            if flags & 4 and not flags & 256:
                require(val >> 24 == 10)
        if kind == 67:
            require(val in SYSCALLS)
        if kind == 68:
            require(val in (1, 2, 3))
            if val in (1, 2):
                point(record)
            if val == 3:
                zero(record, *ACCOUNTING)

        if kind == 60:
            # Section 5.2: decode diagnostic bit fields as integers only.
            hook = val & 255
            stage = (val >> 8) & 255
            injected = bool(val & (1 << 17))
            zero_store = bool(val & (1 << 18))
            birth_stamp = bool(val & (1 << 19))
            state = record['slp0'] & 255
            syscall = (record['slp0'] >> 8) & 4095
            ordinal = record['slp0'] >> 20
            require((hook, stage) in {(1, 2), (2, 2), (3, 2),
                                             (4, 4), (5, 4), (6, 6)})
            require(val & ((1 << 16) | 0xfff00000) == 0)
            require(record['pre0'] >= (1 << 63))
            require(state in (0, 1, 2))
            require(syscall in SYSCALLS | {0})
            if hook == 1:
                require(syscall == 232)
            if hook in (2, 6):
                require(syscall in SYSCALLS - {232})
            if hook not in (1, 2):
                require(ordinal == 0)
            if hook in (1, 2, 3, 4, 5):
                require(end != 0 and end == record['slp1'])
            if not birth_stamp:
                require(record['pre1'] > 0)
            if zero_store:
                require(injected and (hook, stage) == (4, 4))
            if injected:
                require(record['pre0'] == 18446744073709551602)
                require(not birth_stamp and record['pre1'] > 0)

        # Section 5.3: test diagnostics consume no sequence; preserve duplicates.
        if kind in (2, 40, 41, 42):
            zero(record, *ACCOUNTING)
        if kind in (40, 41, 42):
            require(ts == end)
            require(val == 0)
        if kind == 64:
            require(val in (0, 1, 2))
            zero(record, 'slp0', 'slp1')

        # Section 6: all unassigned run-level fields are zero.
        if kind == 69:
            zero(record, 'ts', 'val')
            require(end > 0)
            require(end == (record['pre1'] - record['pre0']) % (1 << 64))
            require(b'\0' in payload(record)[16:])
        if kind == 70:
            zero(record, 'ts', 'end', 'val')
            require(payload(record) == b'skip counter unavailable'.ljust(32, b'\0'))
        if kind in (71, 72):
            zero(record, 'ts')
            if kind == 71:
                require(val in (1, 2, 3, 4))
            else:
                require(val == 0)
        if kind == 73:
            zero(record, 'ts', 'val', *ACCOUNTING)
        if kind == 77:
            zero(record, *ACCOUNTING)
            require(0 <= val <= 15)
            if val in (13, 14, 15):
                require(end == 0)
        if kind == 78:
            require(ts == end and record['pre1'] >= ts)
            require(val in (0, 1, 2))
            zero(record, 'slp0', 'slp1')
        if kind == 79:
            require(ts == end)
            zero(record, 'val', *ACCOUNTING)

    # Section 6.1: independently assemble each key, permitting interleaving and
    # repeated completed messages. Never overwrite an earlier message.
    active = {}
    messages = collections.defaultdict(list)
    for record in records:
        if record['kind'] not in (71, 72):
            continue
        key = (record['kind'], record['val'], record['flags'] & 3)
        expected, prefix = active.get(key, (0, b''))
        require(record['end'] == expected)
        raw = payload(record)
        nul = raw.find(b'\0')
        if nul >= 0:
            require(not any(raw[nul:]))
            messages[key].append(prefix + raw[:nul])
            active.pop(key, None)
        else:
            active[key] = (expected + 32, prefix + raw)
    require(not active)

    # Section 6.2 (r3 clarification): ftrace syntax is a local restriction,
    # independently collected before setting-change and safety conditions.
    for phase in (1, 2):
        for value in messages.get((71, 1, phase), []):
            require(re.fullmatch(rb'[+-]?[0-9]+', value) is not None)

    # Section 6.2: compare bytes, with no trimming or inferred missing phases.
    for category in (1, 3):
        start = messages.get((71, category, 1), [])
        stop = messages.get((71, category, 2), [])
        values = start + stop
        require(len(set(values)) <= 1, 'SETTINGS_CHANGED')
        permitted = {b'1'} if category == 1 else {b'none', b'voluntary'}
        for value in values:
            require(value in permitted, 'SETTING_UNSAFE')

    # Section 6.3: the sole new category is exactly one early, fixed record.
    opt_ins = [i for i, record in enumerate(records)
               if record['kind'] == 71 and record['val'] == 4]
    require(len(opt_ins) <= 1)
    for index in opt_ins:
        record = records[index]
        require(record['end'] == 0 and record['flags'] == 17)
        require(payload(record) == b'nice=-10;optin=1'.ljust(32, b'\0'))
        require(not any(r['kind'] in PROCESS | {79} for r in records[:index]))

    # Sections 6-7: evaluate terminal-bound fields only for a single terminal.
    terminals = [(i, r) for i, r in enumerate(records) if r['kind'] == 78]
    require(bool(terminals), 'UNFINISHED')
    require(len(terminals) <= 1, 'TERMINAL_DUPLICATE')
    terminal = terminals[0][1] if len(terminals) == 1 else None
    if terminal is not None:
        require(terminals[0][0] == len(records) - 1, 'TERMINAL_NOT_LAST')
        for record in records:
            kind = record['kind']
            if kind in (53, 54) or (kind in (61, 68) and record['val'] == 3):
                require(record['end'] == terminal['ts'])
            if kind in (77, 79):
                require(record['ts'] == terminal['ts'])

    # Sections 2 and 7: optional evidence is fatal only as expressly specified.
    require(close_status != 'UNKNOWN' and write_errors is not None,
            'WRITER_STATUS_UNKNOWN')
    require(close_status != 'ERROR', 'WRITER_CLOSE_FAILED')
    require(not write_errors and not any(r['pre0'] for _, r in terminals),
            'WRITE_ERROR')
    require(not any(r['kind'] == 72 for r in records), 'RUN_INVALID_RECORD')
    require(not any(r['kind'] == 65 for r in records), 'ADMISSION_REFUSED')
    require(not any(r['kind'] == 69 for r in records), 'PROGRAM_SKIPPED')
    require(not any(r['val'] for _, r in terminals), 'TERMINAL_FAILED')

    # Section 8: resolve identity from the entire stream, never append order.
    exits = collections.defaultdict(list)
    for record in records:
        if record['kind'] == 50:
            exits[record['pid']].append(record['ts'])
    ambiguous_pids = set()
    for pid, stamps in exits.items():
        stamps.sort()
        if len(set(stamps)) != len(stamps):
            ambiguous_pids.add(pid)
    for record in records:
        if (record['kind'] in SEQUENCED - {50} and record['seq'] == 1
                and record['ts'] in exits.get(record['pid'], ())):
            ambiguous_pids.add(record['pid'])
    require(not ambiguous_pids, 'LIFETIME_AMBIGUOUS')
    groups = collections.defaultdict(list)
    for position, record in enumerate(records):
        if record['kind'] not in PROCESS or record['pid'] in ambiguous_pids:
            continue
        index = bisect.bisect_left(exits[record['pid']], record['ts'])
        groups[(record['pid'], index)].append((position, record))

    lifetimes = []
    for (pid, index), observations in sorted(groups.items()):
        stamps = exits[pid]
        exit_stamp = stamps[index] if index < len(stamps) else None
        sequenced = [r for _, r in observations if r['kind'] in SEQUENCED]
        sequence_values = [r['seq'] for r in sequenced]
        # Section 8 items 1-4: gaps, duplicates, regression and first flags are
        # independent; equal observation stamps do not imply regression.
        # Section 8 item 1: only positive sequences participate in duplicate
        # checks; seq=0 on sequenced kinds is already a local field fault.
        positive_values = [s for s in sequence_values if s > 0]
        require(len(set(positive_values)) == len(positive_values),
                'SEQUENCE_DUPLICATE')
        positive = sorted(set(positive_values))
        require(not positive or (positive[0] == 1 and positive[-1] == len(positive)),
                'SEQUENCE_GAP')
        by_sequence = collections.defaultdict(list)
        for record in sequenced:
            if record['seq'] > 0:
                by_sequence[record['seq']].append(observation_stamp(record))
        earlier_max = None
        for sequence in sorted(by_sequence):
            values = by_sequence[sequence]
            require(earlier_max is None or earlier_max <= min(values),
                    'SEQUENCE_REGRESSION')
            earlier_max = max(values + ([] if earlier_max is None else [earlier_max]))
        # Section 8 items 5-6: a missing final exit is not synthesized. Exact
        # exit-bound comparisons depend on an existing lifetime exit stamp.
        for record in sequenced:
            kind = record['kind']
            if kind == 50:
                require(record['seq'] == max(sequence_values), 'LIFETIME_STRUCTURE')
            if exit_stamp is not None:
                if kind in SPANS:
                    require(record['end'] <= exit_stamp, 'LIFETIME_STRUCTURE')
                if ((kind == 66 and record['flags'] & 1024)
                        or (kind in (61, 68) and record['val'] == 2)):
                    require(record['end'] == exit_stamp, 'LIFETIME_STRUCTURE')
        # Sections 8-9: order all observations, retaining unsequenced ties.
        observations.sort(key=lambda item: (
            observation_stamp(item[1]),
            0 if item[1]['kind'] in SEQUENCED else 1,
            item[1]['seq'], item[0]))
        lifetimes.append({'pid': pid, 'lifetime_index': index,
                          'exit_stamp': exit_stamp,
                          'observations': [r for _, r in observations]})

    # Sections 7 and 9: discard every projection when any fault applies.
    for reason in REASONS:
        if reason in faults:
            return invalid(reason)
    return {
        'status': 'VALID', 'lifetimes': lifetimes,
        'run': {'writer_close_status': close_status,
                'writer_write_errors': write_errors,
                'nice_opt_in': bool(opt_ins),
                'test_only_kinds_present': any(r['kind'] in DIAGNOSTICS for r in records),
                'records': [r for r in records if r['kind'] in RUN]},
    }


def read_scenario(path):
    # Section 11: malformed fixtures return without ever invoking the decoder.
    scenario = None
    try:
        scenario = json.loads(pathlib.Path(path).read_text(encoding='utf-8'),
                              parse_constant=lambda value: (_ for _ in ()).throw(Malformed()))
        data, close_status, write_errors = fixture_bytes(scenario)
    except (OSError, UnicodeError, ValueError, Malformed):
        return scenario, invalid('MALFORMED_INPUT'), None
    return scenario, validate_bytes(data, close_status, write_errors), data


def json_output(result):
    # Task item 1 and section 9: exact integer JSON tokens, sorted object keys.
    return json.dumps(result, sort_keys=True, separators=(',', ':'), allow_nan=False)


def summary(result, data):
    # Task item 2: summarize record counts from bytes, without salvaged lifetimes.
    count = 0
    kinds = collections.Counter()
    if data is not None and len(data) % WIRE.size == 0:
        for row in WIRE.iter_unpack(data):
            count += 1
            kinds[row[9]] += 1
    lifetime_count = len(result.get('lifetimes', []))
    reason = ' ' + result['reason'] if result['status'] == 'INVALID' else ''
    counts = ','.join(str(k) + ':' + str(kinds[k]) for k in sorted(kinds))
    return (f"{result['status']}{reason} records={count} "
            f"lifetimes={lifetime_count} kinds={{{counts}}}")


class InputParser(argparse.ArgumentParser):
    def error(self, message):
        # Sections 2-3: missing mandatory writer inputs are malformed input.
        raise Malformed()


def main(argv=None):
    parser = InputParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--scenario')
    mode.add_argument('--stream')
    mode.add_argument('--all', metavar='DIRECTORY')
    parser.add_argument('--close-status')
    parser.add_argument('--write-errors')
    parser.add_argument('--summary', action='store_true',
                        help='count emitted lifetimes (zero for INVALID)')
    try:
        args = parser.parse_args(argv)
        if args.all:
            results = pathlib.Path('results')
            results.mkdir(exist_ok=True)
            count = 0
            for path in sorted(pathlib.Path(args.all).glob('*.json')):
                scenario, result, _ = read_scenario(path)
                identifier = scenario.get('id') if isinstance(scenario, dict) else None
                if (type(identifier) is not str or not identifier
                        or pathlib.Path(identifier).name != identifier
                        or identifier in ('.', '..')):
                    raise Ambiguous(
                        '"writes results/<id>.json": two readings for an id that '
                        'is not a filename: reject the fixture, or escape the id; '
                        'no encoding or rejection rule is specified.')
                (results / (identifier + '.json')).write_text(json_output(result) + '\n',
                                                            encoding='utf-8')
                count += 1
            print('DONE', count)
            return 0
        if args.scenario:
            _, result, data = read_scenario(args.scenario)
        else:
            data = None
            try:
                data = pathlib.Path(args.stream).read_bytes()
                if args.write_errors == 'null':
                    write_errors = None
                elif (args.write_errors is not None
                      and re.fullmatch(r'[0-9]+', args.write_errors)):
                    write_errors = int(args.write_errors)
                else:
                    raise Malformed()
                result = validate_bytes(data, args.close_status, write_errors)
            except (OSError, ValueError, Malformed):
                result = invalid('MALFORMED_INPUT')
        print(summary(result, data) if args.summary else json_output(result))
        return 0
    except Malformed:
        print(json_output(invalid('MALFORMED_INPUT')))
        return 0
    except Ambiguous as error:
        print('AMBIGUOUS:', error)
        return 3


if __name__ == '__main__':
    sys.exit(main())
