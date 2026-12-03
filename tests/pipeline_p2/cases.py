"""Independent byte fixtures and deterministic differential/hostile histories.

No product or reference evaluator is imported here. Encoding reuses only the
reviewed A1 logical/wire boundary supplied explicitly by the runner.
"""
import copy
import random

U64 = 2**64 - 1


def record(kind, ts, end=None, val=0, flags=16, **fields):
    return dict(kind=kind, ts=ts, end=ts if end is None else end,
                val=val, flags=flags, **fields)


def failure(ts, hook=1, opcode=232):
    stage = {1: 2, 2: 2, 3: 2, 4: 4, 5: 4, 6: 6}[hook]
    return record(60, ts, end=4096, val=hook | stage << 8,
                  pre0=U64-13, pre1=1, slp0=opcode << 8, slp1=4096)


def fixture(records, stop=1000, pid=7):
    records = copy.deepcopy(records)
    sequence = 0
    for r in records:
        r.setdefault('pid', pid)
        if r['kind'] not in (2, 40, 41, 42, 64):
            sequence += 1
            r['seq'] = sequence
            r['flags'] = r.get('flags', 16) | (8 if sequence == 1 else 0)
    records.append(record(78, stop))
    return dict(id='generated', description='independent byte history', records=records,
                inputs=dict(writer_close_status='OK', writer_write_errors=0))


def transform(source, rng, serial, extreme=False):
    """Change exact times, words, PIDs and delivery, preserving S relations."""
    result = copy.deepcopy(source)
    scale = rng.choice((1, 2, 7, 17))
    offset = serial*100003 + rng.randrange(1000)
    spans = {20, 22, 53, 54, 61, 62, 63, 66, 68}
    process = {1, 2, 20, 22, 30, 31, 32, 40, 41, 42, 50, 53, 54, 60, 61, 62, 63, 64, 66, 67, 68}
    if extreme:
        maximum = max([r.get('ts', 0) for r in result['records']] +
                      [r.get('end', 0) for r in result['records'] if r['kind'] in spans | {78}])
        offset = U64 - maximum*scale - rng.randrange(32)
    word_delta = rng.randrange(1, 20000)
    for r in result['records']:
        k = r['kind']
        if k in process | {77, 78, 79}:
            r['ts'] = r.get('ts', 0)*scale + offset
            if k in spans | {30, 31, 32, 40, 41, 42, 50, 67, 77, 78, 79}:
                r['end'] = r.get('end', 0)*scale + offset
            if k == 78:
                r['pre1'] = r.get('pre1', 0)*scale + offset
                if r['pre1'] < r['ts']:
                    r['pre1'] = r['ts']
        if r.get('pid'):
            r['pid'] += 100 + serial*19
        if k in {1, 2, 20, 22, 32, 53, 54, 63, 66} and r.get('val', 0):
            # Keep the word's class; equality relations change together.
            r['val'] = (r['val'] & 0xff000000) | ((r['val'] + word_delta) & 0xffffff)
    # Canonical S ordering is independent of physical process delivery.
    process_records = [r for r in result['records'] if r.get('pid', 0)]
    run_records = [r for r in result['records'] if not r.get('pid', 0)]
    rng.shuffle(process_records)
    result['records'] = process_records + run_records
    result['id'] = f'generated-{serial}'
    return result


def generated(seed, total):
    if total != 4608:
        raise ValueError('round 1 requires exactly 4096 valid and 512 invalid histories')
    rng = random.Random(seed)
    word = 0x05000001
    templates = [[] for _ in range(8)]
    # 1. Endpoint/word/family variants, including genuine zero-length calls.
    for k in (20, 22, 53, 54, 66):
        for unknown in (False, True):
            flags = 16 | (256 if unknown else 0) | (32 if k in (53, 54, 66) else 0)
            if k in (53, 54):
                flags |= 2048
            val = 0 if unknown else (0x0a000002 if k in (22, 54) else word)
            end = 1000 if k in (53, 54) else 20
            templates[0].append(fixture([record(k, 10, end, val, flags)]))
    templates[0].append(fixture([record(20, 10, 10, word)]))
    # 2. Retry/latch state: clearing, transparent failures, repeated retries.
    for finish in (31, 32):
        for h in (1, 2, 3, 5, 6):
            seq = [record(20, 10, 20, word), record(30, 21), record(30, 22),
                   failure(23, h, 17 if h in (2, 6) else 232),
                   record(finish, 24, val=word if finish == 32 else 0), record(20, 30, 40, word)]
            templates[1].append(fixture(seq))
    templates[1].extend([fixture([record(66, 10, 20, word, 48), record(30, 20), record(32, 21, val=word)]),
                         fixture([record(30, 10), record(32, 11, val=word)])])
    # 3. Complete candidate multiplicities, including raw-only competitors.
    for ambiguous in (0, 1, 2):
        for h, k, val in ((1, 20, 0), (2, 22, 0), (1, 62, 0), (2, 63, word)):
            seq = [failure(10, h, 232 if h == 1 else rng.choice((17, 18, 295, 296, 426)))]
            if ambiguous == 1:
                seq.append(failure(10, h, 232 if h == 1 else 17))
            seq.append(record(k, 10, 20, val, 272 if k in (20, 22) else 16))
            if ambiguous == 2:
                seq.append(record(k, 10, 21, val, 272 if k in (20, 22) else 16))
            templates[2].append(fixture(seq))
    # 4. First reads, unknown starts, changed and redundant stores.
    for anchor_kind in (None, 2, 32, 62):
        for first in (0, word):
            seq = []
            if anchor_kind is not None:
                seq.append(record(anchor_kind, 5, 6 if anchor_kind == 62 else (4096 if anchor_kind == 2 else 5),
                                  0, 0 if anchor_kind == 2 else 16))
            seq += [record(1, 10, 4096, first), record(1, 20, 8192, word, 80),
                    record(1, 21, 4096, word), record(1, 30, 4096, word+1), record(1, 40, 4096, 0)]
            templates[3].append(fixture(seq))
    # 5. Inclusive barriers/half-open loss eligibility and coalesced failures.
    for loss in (61, 68):
        for length in (0, 10, 20):
            seq = [record(1, 1, 4096), record(1, 2, 4096, word), failure(10, 4),
                   record(loss, 10, 10+length, 1), record(1, 10+length, 4096, 0, 80),
                   record(1, 31, 4096, word, 80), record(1, 40, 4096)]
            templates[4].append(fixture(seq))
    # 6. Admitted call/store/raw-only conflicts, touching and empty supports.
    for k in (20, 22, 53, 54, 62, 63, 66):
        for start, end in ((5, 25), (20, 20), (20, 30)):
            flags = 16 | (2080 if k in (53, 54) else 32 if k == 66 else 0)
            if k in (53, 54):
                end = 1000
            val = 0 if k == 62 else 0x0a000002 if k in (22, 54) else word
            # Emission order: raw starts may precede the store, endpoints may not regress.
            seq = [record(1, 1, 4096), record(1, 2, 4096, word), record(1, 20, 4096),
                   record(k, start, end, val, flags)]
            templates[5].append(fixture(seq))
    # 7. Cross-PID ties, raw-only lifetimes, reuse and physically late exits.
    for variant in range(8):
        source = fixture([record(20, 10, 20, word), record(50, 30)])
        source['records'][-1:-1] = [dict(record(32, 40, val=word, flags=24), pid=7, seq=1),
                                   dict(record(2, 20, 4096, flags=0), pid=99),
                                   dict(record(32, 20, val=word+variant, flags=24), pid=100, seq=1)]
        templates[6].append(source)
    # 8. Provenance chunks and exact uint64 stamps; include >4096 sources.
    for n in (1, 2, 31, 32, 33, 128):
        templates[7].append(fixture([record(1, 1, 4096)] +
                            [record(1, i+2, 4096, word) for i in range(n)] +
                            [record(1, n+2, 4096)], stop=n+100))
    valid = []
    for category in range(8):
        for i in range(512):
            source = templates[category][i % len(templates[category])]
            if category == 7 and i == 511:
                source = fixture([record(1, 1, 4096)] +
                                 [record(1, j+2, 4096, word) for j in range(4096)] +
                                 [record(1, 4098, 4096)], stop=4200)
            valid.append((category, transform(source, rng, category*512+i, category == 7 and i % 2 == 0)))
    invalid = []
    for i in range(512):
        source = transform(templates[i % 8][i % len(templates[i % 8])], rng, 4096+i)
        # Two simultaneous faults, not isolated single-fault validation probes.
        mode = i % 8
        if mode == 0:
            source['records'][0]['kind'] = 999
            source['inputs']['writer_close_status'] = 'ERROR'
        elif mode == 1:
            source['records'][0]['flags'] |= 4096
            source['inputs']['writer_write_errors'] = 1
        elif mode == 2:
            source['records'].pop()
            source['inputs']['writer_close_status'] = 'ERROR'
        elif mode == 3:
            source['inputs'].update(writer_close_status='ERROR', writer_write_errors=1)
        elif mode == 4:
            source['records'].append(copy.deepcopy(source['records'][-1]))
            source['inputs']['writer_close_status'] = 'UNKNOWN'
        elif mode == 5:
            source['records'][0]['pid'] = 0
            source['records'].pop()
        elif mode == 6:
            source['records'][-1].update(val=1, flags=48)
            source['inputs']['writer_write_errors'] = 1
        else:
            source['records'].append(dict(kind=65, pid=90000+i, ts=1, seq=1, flags=24, val=1))
            source['records'][-2]['val'] = 1
            source['records'][-2]['flags'] = 48
            # Terminal must be physically last; admission has priority over that
            # semantic failure only after structural terminal priority is checked.
        invalid.append(source)
    return valid, invalid


RANDOM_SEED = 202612023


class RandomizedLifetimes:
    """Sequence-clock lifetimes with independently randomized raw supports.

    Equal observation stamps and retroactive span starts are deliberate. Small
    directed prefixes sample rare rule boundaries; the rest of each lifetime
    mixes individual kinds and episode/triple/store-run productions freely.
    No evaluator is consulted to generate or admit a stream.
    """
    anchors = ('2', '20_entry', '20_exit', '22_entry', '22_exit', '32', '62', '63', '66')
    rejections = ('hook1', 'hook2', 'hook3', 'hook4', 'hook5',
                  'flag128', 'flag256', 'flag512', 'kind67', 'kind61', 'kind68')

    def __init__(self, seed=RANDOM_SEED):
        self.rng = random.Random(seed)

    def lifetime(self, base, mode):
        rng = self.rng
        clock = base + rng.randrange(1, 4)
        word = rng.choice((5, 6, 8, 9)) << 24 | rng.randrange(1, 20)
        rows = []

        def put(kind, ts=None, end=None, val=0, flags=16, **fields):
            rows.append(record(kind, clock if ts is None else ts, end, val, flags, **fields))

        def step():
            nonlocal clock
            clock += rng.choice((0, 0, 1, 1, 2))

        def span(kind, flags=16, val=None):
            # Closure clock is monotone, starts vary independently: nesting,
            # overlapping calls and stores, and empty supports all occur.
            start = rng.randint(max(base+1, clock-rng.randrange(0, 9)), clock)
            if val is None:
                val = 0 if flags & 256 or kind == 62 else (0x0a000001 if kind in (22, 54) else word)
            put(kind, start, clock, val, flags)

        # First-store anchors cover each successful read's actual timestamp.
        if mode < len(self.anchors):
            label = self.anchors[mode]
            kind = int(label.split('_')[0])
            prior = 0x0a000001 if kind == 22 else 0 if kind == 62 else word+1
            flags = 0 if kind == 2 else 48 if kind == 66 else 16
            if label.endswith('exit'):
                flags |= 128
            if label.endswith('exit'):
                put(kind, end=clock+1, val=prior, flags=flags)
                clock += 1
            else:
                put(kind, end=4096 if kind == 2 else clock, val=prior, flags=flags)
            clock += rng.randrange(1, 4)
            put(1, end=4096, val=word)
            step()
            put(1, end=4096)
        elif mode < len(self.anchors)+len(self.rejections):
            cause = self.rejections[mode-len(self.anchors)]
            anchor_time = clock
            put(2, end=4096, flags=0, val=word+1 if cause in ('flag128', 'flag512') else 0)
            if cause.startswith('hook'):
                rows.append(failure(clock, int(cause[-1]), 17 if cause == 'hook2' else 232))
            elif cause.startswith('flag'):
                flags = int(cause[4:])
                # Exit-read succeeds at the anchor stamp, yet its implicit
                # entry failure disqualifies that inclusive anchor window.
                put(20, end=clock, val=0 if flags == 256 else word+1, flags=16|flags)
            elif cause == 'kind67':
                put(67, val=17)
            else:
                put(int(cause[4:]), end=anchor_time, val=1)
            clock += rng.randrange(1, 4)
            put(1, end=4096, val=word)
            put(1, end=4096)
        elif mode == 20:
            h = rng.choice((1, 2))
            rows.append(failure(clock, h, 17 if h == 2 else 232))
            span(20 if h == 1 else 22, 272)
            span(62 if h == 1 else 63, val=0 if h == 1 else word)
        elif mode == 21:
            # The later-emitted extent contains the earlier on-store stamp.
            # Eligibility depends on the complete lifetime, not delivery order.
            put(1, end=4096, val=word, flags=80)
            put(61, end=clock+1, val=1)
            clock += 1
            put(1, end=4096)
        else:
            # Unknown pending ownership, followed by an otherwise joinable call.
            put(20, end=clock, val=word, flags=528)
            step()
            put(30)
            step()
            put(20, end=clock, val=word)

        for _ in range(rng.randint(12, 100)):
            step()
            choice = rng.randrange(24)
            if choice < 6:
                kind = rng.choice((20, 22, 62, 63, 66))
                flags = 48 if kind == 66 else 16
                if kind in (20, 22, 66):
                    flags |= rng.choice((0, 0, 128 if kind != 66 else 0, 256, 512))
                    if kind == 66:
                        flags |= rng.choice((0, 4))
                value = 0 if kind == 62 or flags & 256 else 0x0a000001 if kind == 22 or flags & 4 else word
                span(kind, flags, value)
            elif choice < 9:
                put(1, end=rng.choice((4096, 8192)), val=rng.choice((0, word, word, word+1)),
                    flags=rng.choice((16, 80)))
            elif choice < 12:
                kind = rng.choice((30, 31, 32))
                put(kind, val=word if kind == 32 and rng.randrange(3) else 0)
            elif choice < 14:
                h = rng.randint(1, 6)
                rows.append(failure(clock, h, rng.choice((17, 18, 295, 296, 426)) if h in (2, 6) else 232))
            elif choice < 16:
                span(rng.choice((61, 68)), val=1)
            elif choice == 16:
                put(2, ts=rng.randint(base+1, clock), end=4096,
                    val=rng.choice((0, word, word+1)), flags=0)
            elif choice == 17:
                put(67, val=rng.choice((17, 232, 426)))
            elif choice == 18:
                # Eligible bounded continuation triple, often at equal stamps.
                span(66, 48, word)
                put(30)
                step()
                put(32, val=word)
            elif choice == 19:
                put(20, end=clock, val=word)
                step()
                put(30)
                step()
                put(20, end=clock, val=word)
            elif choice == 20:
                for _ in range(rng.randint(2, 12)):
                    put(1, end=4096, val=word)
                    step()
            elif choice == 21:
                h = rng.choice((1, 2))
                for _ in range(rng.randint(1, 3)):
                    rows.append(failure(clock, h, 17 if h == 2 else 232))
                for _ in range(rng.randint(1, 3)):
                    span(rng.choice((20, 62) if h == 1 else (22, 63)), 272 if h == 1 else 272)
                    if rows[-1]['kind'] in (62, 63):
                        rows[-1]['flags'] = 16
                        rows[-1]['val'] = 0 if rows[-1]['kind'] == 62 else word
            elif choice == 22:
                kind = rng.choice((40, 41, 42, 64))
                put(kind, end=clock, flags=16 if kind == 64 else 0)
            else:
                span(20, 272, 0)
        return rows, clock

    def stream(self, serial):
        rng = self.rng
        records = []
        last = 0
        for pid in range(1, rng.randint(1, 4)+1):
            base = 1
            for life in range(rng.randint(1, 3)):
                rows, clock = self.lifetime(base, (serial+pid+life) % 23)
                # Closed lifetimes allow PID reuse; the final lifetime also
                # samples open-at-stop calls and loss extents ending at stop.
                exiting = life < 1 or rng.randrange(2)
                if exiting:
                    clock += 1
                    rows.append(record(50, clock))
                elif rng.randrange(3) == 0:
                    rows.append(record(rng.choice((53, 54)), clock, 1000000,
                                       0, 16|32|2048|256))
                sequence = 0
                for r in rows:
                    r['pid'] = pid
                    if r['kind'] not in (2, 40, 41, 42, 64):
                        sequence += 1
                        r['seq'] = sequence
                        r['flags'] |= 8 if sequence == 1 else 0
                records.extend(rows)
                last = max(last, clock)
                if not exiting:
                    break
                base = clock + rng.randint(2, 5)
        stop = last + rng.randrange(1, 4)
        # Stop precedes every observation in some admitted streams. Open calls
        # then cannot be used, since their span endpoint is prescribed by S.
        if serial % 17 == 0 and not any(r['kind'] in (53, 54) for r in records):
            stop = 0
        for r in records:
            if r['kind'] in (53, 54):
                r['end'] = stop
        rng.shuffle(records)
        records.append(dict(record(78, stop), pre1=stop))
        return dict(id=f'randomized-{serial}', description='sequence-clock random interleavings',
                    records=records, inputs=dict(writer_close_status='OK', writer_write_errors=0))


def scale_fixture(shape, count):
    if shape == 'indexed_conflicts':
        if count % 8:
            raise ValueError('indexed_conflicts needs groups of eight')
        rows = []
        for group in range(count // 8):
            t = group*16
            rows += [record(1,t+1,4096), failure(t+2),
                     record(1,t+3,4096,0x05000001), record(20,t+2,t+6,0,272),
                     record(1,t+7,4096), record(61,t+8,t+9,1), failure(t+10),
                     record(32,t+11,val=0x05000001)]
        result = fixture(rows, stop=count*3+10)
        result['records'][-1]['pre1'] = count*3+10
        return dict(result, id=f'scale-{shape}-{count}')
    rows = []
    seq = 0
    for i in range(count):
        kind = 20 if shape == 'calls' else 1 if i % 2 or i == count-1 else 2
        r = record(kind, i*3+2, i*3+3 if kind == 20 else 4096,
                   0 if shape != 'calls' and i in (0, count-1) else 0x05000001,
                   0 if kind == 2 else 16)
        r['pid'] = 7
        if kind != 2:
            seq += 1
            r['seq'] = seq
            r['flags'] |= 8 if seq == 1 else 0
        rows.append(r)
    stop = count*3+10
    rows.append(dict(record(78, stop), pre1=stop))
    return dict(id=f'scale-{shape}-{count}', description='conforming scale lifetime', records=rows,
                inputs=dict(writer_close_status='OK', writer_write_errors=0))


def exit_stamp_witness():
    """Independent M89 separator: the intervening read agrees with the store,
    but the later exit read disagrees. Stamping it at entry reverses anchoring.
    No frozen fixture is copied or changed.
    """
    word = 0x05000071
    result = fixture([failure(5), record(2, 7, 4096, word, 0),
                      record(20, 5, 10, word+1, 144),
                      record(1, 20, 4096, word), record(1, 30, 4096)])
    result['records'][-1]['pre1'] = 1000
    result['id'] = 'exit-stamp'
    return result


def barrier_tie_witness():
    word = 0x05000071
    result = fixture([record(1, 1, 4096), record(1, 2, 4096, word),
                      record(1, 10, 4096, word+1), failure(10, 4), record(1, 20, 4096)])
    result['records'][-1]['pre1'] = 1000
    result['id'] = 'barrier-tie'
    return result

HOSTILE_SEED = 202612022


class HostileRelations:
    """Independent, bounded non-linear relations; no oracle imports.

    Per-case RNG state permits replay/sharding without changing input bytes.
    Large tie/capacity cases are sparse and mostly raw-only, so the naive
    reference remains small even when a lifetime has thousands of records.
    """
    def stream(self, serial):
        rng = random.Random((HOSTILE_SEED << 32) + serial)
        word = 0x05000001 + rng.randrange(10000)
        shape = serial % 6
        n = rng.randrange(8, 41)
        if shape == 0:
            # Nested starts, equal/increasing completion stamps: deep support
            # intersections, including raw-only competitors and empty spans.
            rows = [record(20 if i % 4 else 62, n-i, 3*n+i,
                           word if i % 4 else 0) for i in range(n)]
        elif shape == 1:
            h = rng.choice((1, 2))
            rows = [failure(10, h, 232 if h == 1 else rng.choice((17, 18, 295, 296, 426)))
                    for _ in range(n)]
            rows += [record(20 if h == 1 else 22, 10, 20+i, 0, 272)
                     for i in range(rng.randrange(4, 17))]
        elif shape == 2:
            rows = [record(1, 1, 4096), record(1, 2, 4096, word)]
            for i in range(n):
                t = 4*i+3
                rows += [record(rng.choice((61, 68)), t, t+1, 1),
                         failure(t, 4), record(1, t+1, 4096, word+i+1, 80),
                         record(1, t+2, 4096)]
            # A late-delivered call traverses the old loss closures as well as
            # many later fragments. No old barrier belongs to a new base set.
            rows += [record(20, 2, 4*n+6, word)]
        elif shape == 3:
            stores = 2049 if serial % 384 == 3 else rng.randrange(40, 161)
            rows = [record(1, 1, 4096)]
            rows += [record(1, i+2, 4096, word) for i in range(stores)]
            rows += [record(1, stores+2, 4096)]
            rows += [record(20, 2, stores+3+i, word) for i in range(rng.randrange(2, 9))]
        elif shape == 4:
            power = rng.randrange(3, 10)
            delta = (-1, 0, 1)[(serial // 6) % 3]
            count = 2**power + delta
            rows = [record(20, 1, 10, word), record(20, 5, 11, word+1)]
            rows += [record(2, 10, 4096+i*4, word, 0) for i in range(count-2)]
        else:
            count = 2048 + rng.randrange(2049) if serial % 768 == 5 else rng.randrange(32, 129)
            rows = [record(2, 10, 4096+i*4, word, 0) for i in range(count-8)]
            rows += [record(32, 10, val=word+i) for i in range(8)]
        # Sequence clocks follow each shape's construction; unsequenced reads
        # remain independent of it. Vary scale, offset, PID, words and delivery.
        stop = max([r['ts'] for r in rows] +
                   [r['end'] for r in rows if r['kind'] in (20, 22, 61, 62, 63, 66, 68)]) + 10
        rows.sort(key=lambda r: r['end'] if r['kind'] in (20, 22, 61, 62, 63, 66, 68) else r['ts'])
        source = fixture(rows, stop=stop)
        source['records'][-1]['pre1'] = stop
        result = transform(source, rng, serial, extreme=serial % 29 == 0)
        result['id'] = f'hostile-{serial}'
        return result
