"""Deterministic opaque records; only this caller defines numeric sort keys."""
import random
import struct

DEFAULT_LIMIT = 1073741824
WIDTHS = (1, 8, 64, 96, 257)
CLASSES = ('empty-singleton', 'sorted', 'reverse', 'all-equal',
           'duplicate-heavy', 'alternating-extremes', 'composite', 'equal-groups')


def case(name, records=(), width=64, capacity=128, fan_in=16, mode=1, **options):
    value = dict(name=name, records=list(records), width=width,
                 buffer_bytes=capacity*(width+8), fan_in=fan_in, mode=mode,
                 limit=DEFAULT_LIMIT, alloc_fail=0, alloc_rc=1,
                 fault_kind=0, fault_index=0, fault_mode=0, api=0, replays=3)
    value.update(options)
    return value


def key(record, mode):
    if mode == 0:
        return (record[0],)
    return struct.unpack('<Q' if mode == 1 else '<QQ', record[:8 if mode == 1 else 16])


def record(width, first, second=0, serial=0, rng=None):
    data = bytearray(rng.getrandbits(8) for _ in range(width)) if rng else bytearray(width)
    if width == 1:
        data[0] = first & 255
    else:
        data[:8] = struct.pack('<Q', first)
        if width >= 16:
            data[8:16] = struct.pack('<Q', second)
            data[16:24] = struct.pack('<Q', serial)
    return bytes(data)


def generated(seed, count):
    if count <= 0 or count % 8:
        raise AssertionError('generation must be nonempty and balanced over eight classes')
    rng = random.Random(seed)
    per_class = count//8
    for category, label in enumerate(CLASSES):
        for variant in range(per_class):
            width = WIDTHS[variant % 5]
            mode = 0 if width == 1 else 1 if width == 8 else 1+variant % 2
            n = (variant % 2 if category == 0 else
                 rng.randrange(97, 194) if category == 7 else rng.randrange(2, 98))
            keys = []
            for i in range(n):
                maximum = 255 if width == 1 else 2**64-1
                if category == 3:
                    first, second = maximum, 4
                elif category == 4:
                    first, second = rng.randrange(4), rng.randrange(2)
                elif category == 5:
                    first, second = (0 if i % 2 else maximum), i % 3
                elif category == 7:
                    first, second = (i//32) % 3, 0
                else:
                    first, second = rng.getrandbits(8 if width == 1 else 64), rng.getrandbits(64)
                keys.append(record(width, first, second, i, rng))
            if category == 1:
                keys.sort(key=lambda r: key(r, mode))
            if category == 2:
                keys.sort(key=lambda r: key(r, mode), reverse=True)
            if category == 4 and len(keys) >= 4:
                keys[1] = keys[0]  # exact duplicate, alongside equal-key distinct payloads
                keys[3] = keys[0]
            capacity = (2, 7, 128, 256)[variant % 4]
            yield case(f'{label}-{variant:03}', keys, width, capacity,
                       (2, 3, 16)[variant % 3], mode,
                       buffer_bytes=capacity*(width+8)+variant % 3)


def witnesses():
    r = lambda k, i=0: record(64, k, serial=i)
    spill = case('multipass', [r(i % 7, i) for i in range(137)], capacity=2, fan_in=2)
    equal = case('stable-ties', [r(7, i) for i in range(41)], capacity=2, fan_in=3)
    duplicate = case('duplicates', [r(3), r(3), r(1), r(1), r(3)])
    signed = case('unsigned-keys', [r(2**64-1), r(0), r(2**63), r(1), r(2**63-1)])
    final = case('final-run', [r(9), r(5), r(2), r(7), r(1)], capacity=2, fan_in=2)
    tail = case('merge-tail', [r(k, i) for i, k in enumerate((0, 7, 1, 9, 2, 8, 3, 6, 4))],
                capacity=2, fan_in=3)
    fault = case('fault-sweep', [r((i*7) % 11, i) for i in range(33)], capacity=2, fan_in=3,
                 replays=2)
    zero_write = dict(final, name='zero-write', fault_kind=3, fault_index=1,
                      fault_mode=3, api=10, replays=0)
    zero_read = dict(final, name='truncated-read', fault_kind=7, fault_index=1,
                     fault_mode=3, replays=1)
    refusal = dict(final, name='allocator-refusal', alloc_fail=1, alloc_rc=1)
    accounting = dict(final, name='accounted-buffer')
    ordinal32 = dict(equal, name='ordinal-32-boundary', api=24)
    offset32 = case('offset-32-probe', [], api=23, replays=0)
    sparse = dict(spill, name='offset-32-sort', api=22)
    return {c['name']: c for c in (spill, equal, duplicate, signed, final, tail, fault,
                                   zero_write, zero_read, refusal, accounting,
                                   ordinal32, offset32, sparse)}


def encode(c):
    fields = ('width', 'buffer_bytes', 'fan_in', 'mode')
    header = [c[k] for k in fields] + [len(c['records'])]
    header += [c[k] for k in ('limit', 'alloc_fail', 'alloc_rc', 'fault_kind',
                             'fault_index', 'fault_mode', 'api', 'replays')]
    if any(len(r) != c['width'] for r in c['records']):
        raise ValueError('record width differs from configured width')
    return struct.pack('<13Q', *header) + b''.join(c['records'])


def expected(c):
    return b''.join(sorted(c['records'], key=lambda r: key(r, c['mode']))).hex()
