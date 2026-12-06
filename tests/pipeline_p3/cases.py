"""Independent P3 histories. No evaluator or product output generates inputs.

The reviewed P2 random grammar supplies process interleavings, not expected
answers. P3 adds independent cumulative pairs, run evidence, extreme domains,
arbitrary windows and paired feature-removal histories.
"""
import copy
import importlib.util
from pathlib import Path
import random

MAX = 2**64-1
SPANS = {20, 22, 53, 54, 61, 62, 63, 66, 68}
POINTS = {1, 30, 31, 32, 50, 67}
SNAP_SPANS = {20, 22, 53, 54, 62, 63, 66}
WORD = 0x05000001


def grammar():
    path = Path(__file__).resolve().parents[1] / 'pipeline_p2/cases.py'
    spec = importlib.util.spec_from_file_location('p3_independent_random_grammar', path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def record(kind, ts, end=None, val=0, flags=16, **fields):
    return dict(kind=kind, ts=ts, end=ts if end is None else end, val=val, flags=flags, **fields)


def fixture(rows, stop=400, windows=None, name='feature'):
    rows = copy.deepcopy(rows)
    seq = 0
    for r in rows:
        r.setdefault('pid', 7)
        if r['kind'] not in {2, 40, 41, 42, 64}:
            seq += 1
            r['seq'] = seq
            r['flags'] = r.get('flags', 16) | (8 if seq == 1 else 0)
    return dict(id=name, description='independently generated accounting history',
                inputs=dict(writer_close_status='OK', writer_write_errors=0),
                records=rows + [dict(kind=73, flags=16), dict(record(78, stop), pre1=stop)],
                windows=windows if windows is not None else [[0, stop]])


def feature_pairs():
    # Finished recording, no F/as-of substitutions. The first 62 is a
    # non-overlapping transition anchor, then the store overlaps a later call.
    anchor = fixture([record(62, 8, 12), record(1, 20, 4096, WORD),
                      record(20, 30, 35, WORD+1), record(1, 40, 4096)], stop=60,
                     name='anchor-membership')
    control = copy.deepcopy(anchor)
    control['id'] = 'anchor-membership-no-call'
    control['records'] = [r for r in control['records'] if r['kind'] != 20]
    for i, r in enumerate(r for r in control['records'] if r.get('pid')):
        r['seq'] = i+1
    predecessor = fixture([record(62, 10, 20), record(2, 22, 4096, flags=0),
                           record(67, 25, val=232)], stop=30, name='predecessor-end')
    no_span = copy.deepcopy(predecessor)
    no_span['id'] = 'predecessor-point'
    no_span['records'][0] = dict(record(30, 10, flags=24), pid=7, seq=1)
    empty = fixture([record(1, 5, 4096), record(1, 10, 4096, WORD),
                     record(61, 15, 15, 1), record(1, 15, 4096, WORD), record(1, 20, 4096)],
                    stop=25, name='empty-barrier')
    no_empty = copy.deepcopy(empty)
    no_empty['id'] = 'empty-barrier-removed'
    no_empty['records'] = [r for r in no_empty['records'] if r['kind'] != 61]
    for i, r in enumerate(r for r in no_empty['records'] if r.get('pid')):
        r['seq'] = i+1
    masked = fixture([record(1, 5, 4096), record(1, 10, 4096, WORD),
                      record(1, 20, 4096), record(68, 8, 22, 1)], stop=25,
                     windows=[[20, 21]], name='original-mask-completion')
    for r in masked['records']:
        if r['kind'] == 1:
            r['flags'] |= 64
    unmasked = copy.deepcopy(masked)
    unmasked['id'] = 'original-mask-removed'
    unmasked['records'] = [r for r in unmasked['records'] if r['kind'] != 68]
    return [(anchor, control), (predecessor, no_span), (empty, no_empty), (masked, unmasked)]


def lexical_words():
    return fixture([record(1, 5, 4096), record(1, 10, 4096, 9),
                    record(1, 20, 4096, 10), record(1, 30, 4096)], stop=40, name='numeric-row-order')


def wide_sum():
    return fixture([record(20, 1, (1 << 33)+17, WORD, pre1=(1 << 32)+3, slp1=7)],
                   stop=(1 << 33)+18, name='wide-component-sums')


def overflow_delta(extra=0):
    # The mathematical sum exceeds uint64 but wraps to 0 or a small number.
    # MAX+MAX would wrap to a still-large value and cannot separate R24.
    return fixture([record(20, 1, 10, WORD, pre1=2**63, slp1=2**63+extra)],
                   stop=12, windows=[[1, 10], [10, 11], [2, 9]],
                   name=f'delta-sum-wraps-small-{extra}')


def exit_word_stamp():
    return fixture([record(20, 7, 13, WORD, flags=144, pre1=2, slp1=3)],
                   stop=15, windows=[[7, 13], [13, 14]], name='exit-read-count-stamp')


def reason3_endpoint():
    return fixture([record(30, 10), record(68, 10, 20, 3)], stop=20,
                   windows=[[10, 20]], name='reason3-missing-right-snapshot')


def dense(count):
    return fixture([record(62 if i % 4 == 0 else 20, 10, 20, 0 if i % 4 == 0 else WORD+i % 3)
                    for i in range(count)], stop=25, name=f'dense-{count}', windows=[[0, 26], [13, 18], [20, 21]])


def long_sources(count=130):
    return fixture([record(1, 1, 4096)] + [record(1, i+2, 4096, WORD) for i in range(count)] +
                   [record(1, count+2, 4096)], stop=count+5, name='chunked-store-provenance')


def scale_fixture(shape, count):
    rows = []
    for i in range(count):
        ts = 3*i+2
        if shape == 'same_store':
            r = record(1, ts, 4096, 0 if i in (0, count-1) else WORD)
        elif shape in ('calls', 'words'):
            r = record(20, ts, ts+1, WORD+i if shape == 'words' else WORD)
        else:
            k = (20, 61, 30, 1)[i % 4]
            r = record(k, ts, ts+1 if k in (20, 61) else 4096 if k == 1 else ts,
                       WORD if k == 20 else 1 if k == 61 else 0)
        r.update(pid=7, seq=i+1, flags=24 if i == 0 else 16)
        rows.append(r)
    stop = count*3+10
    rows.extend([dict(kind=73, flags=16), dict(record(78, stop), pre1=stop)])
    return dict(id='scale', description='independent large stream construction', records=rows,
                inputs=dict(writer_close_status='OK', writer_write_errors=0), windows=[[0, stop+1]])


def generated(seed, total):
    if total not in (4096, 65536):
        raise ValueError('P3 requires 4096 or 65536 generated streams')
    count_valid = total*7//8
    process = grammar().RandomizedLifetimes(seed)
    rng = random.Random(seed ^ 0xA307)
    pairs = [f for pair in feature_pairs() for f in pair] + [lexical_words(), wide_sum(), overflow_delta(), overflow_delta(3),
                                                          exit_word_stamp(), reason3_endpoint(), wake_local(), oversized_window(),
                                                          post_boundary(), first67_earlier_span(), reason2_conflict()]
    for serial in range(total):
        f = process.stream(serial)
        f['id'] = f'accounting-random-{serial}'
        rows = f['records']
        # Cumulative values range independently from stamps. Same-stamp
        # records can agree, conflict, regress or exceed interval lengths.
        mode = serial % 7
        base = MAX-4096 if mode == 6 else 0

        def cumulative(t):
            if mode in (0, 6):
                return base+t//4, base+t//5
            if mode == 1:
                return base, base
            if mode == 2:
                return base+rng.randrange(16), base+rng.randrange(16)
            if mode == 3:
                return 1000000-t, 1000000-t
            if mode == 4:
                return t*2, t
            return (MAX if rng.randrange(2) else 0), (MAX if rng.randrange(2) else 0)

        for r in rows:
            k = r['kind']
            if k in SNAP_SPANS:
                r['pre0'], r['slp0'] = cumulative(r['ts'])
                r['pre1'], r['slp1'] = cumulative(r['end'])
            elif k in POINTS or k == 68 and r['val'] in (1, 2):
                p, s = cumulative(r['end'] if k == 68 else r['ts'])
                r.update(pre0=p, pre1=p, slp0=s, slp1=s)
        wake = serial % 6
        metadata = ([] if wake == 0 else [dict(kind=73, flags=16, end=0 if wake < 3 else rng.randrange(1, 5))])
        if wake >= 4:
            metadata.append(dict(kind=73, flags=16, end=0 if wake == 4 else 3))
        f['records'][-1:-1] = metadata
        if serial % 11 == 0:
            # Legitimate run settings and diagnostic counters, physically
            # interleaved before the terminal, retain their exact grammar.
            f['records'][-1:-1] = [dict(kind=71, flags=phase, val=1, text='1') for phase in (17, 18)]
        if serial % 13 == 0:
            f['records'][-1:-1] = [dict(kind=77, flags=16, ts=f['records'][-1]['ts'], end=0, val=3)]
        if serial % 29 == 0:
            f['records'].insert(0, dict(kind=71, flags=17, val=4, text='nice=-10;optin=1'))
            stop = f['records'][-1]['ts']
            f['records'][-1:-1] = [dict(kind=79, flags=16, ts=stop, end=stop),
                                   dict(kind=70, flags=16, text='skip counter unavailable')]
        if serial % 31 == 0:
            f['records'][-1:-1] = [dict(kind=71, flags=phase, val=3, text='none') for phase in (17, 18)]
        if serial % 19 == 0:
            maximum = max([r.get('ts', 0) for r in rows] +
                          [r.get('end', 0) for r in rows if r['kind'] in SPANS | {78}])
            offset = MAX-maximum-rng.randrange(0, 16)
            for r in f['records']:
                k = r['kind']
                if r.get('pid') or k in (77, 78, 79):
                    r['ts'] += offset
                    if k in SPANS | (POINTS-{1}) | {40, 41, 42, 78, 79}:
                        r['end'] += offset
                    if k == 78:
                        r['pre1'] += offset
        stamps = sorted({r.get('ts', 0) for r in f['records'] if r.get('pid')} |
                        {r.get('end', 0) for r in f['records'] if r['kind'] in SPANS | {78}})
        left, right = sorted(rng.sample(stamps, 2)) if len(stamps) > 1 else (0, 1)
        f['windows'] = [[0, MAX], [left, right] if left < right else [0, 1]]
        edge = rng.choice(stamps)
        if edge < MAX:
            f['windows'].append([edge, edge+1])
        if serial % 9 == 0:
            f['windows'].append(rng.choice(([True, 3], [0, 0], [4, 2], [0, MAX+1], [0, 1, 2], None)))
        if serial < len(pairs):
            f = copy.deepcopy(pairs[serial])
            f['id'] = f'accounting-random-{serial}'
        if serial >= count_valid:
            # Combined upstream faults; an invalid window cannot hide them.
            f['windows'].append([False, True])
            choice = serial % 8
            if choice == 0:
                f['records'][-1:-1] = [dict(kind=69, flags=16, end=1, pre1=1)]
                f['inputs']['writer_write_errors'] = 1
            elif choice == 1:
                f['records'][0]['flags'] |= 4096
                f['inputs']['writer_write_errors'] = 1
            elif choice == 2:
                f['records'].pop()
                f['inputs']['writer_close_status'] = 'ERROR'
            elif choice == 3:
                f['inputs'].update(writer_close_status='ERROR', writer_write_errors=1)
            elif choice == 4:
                f['records'][-1:-1] = [dict(kind=72, flags=17, text='invalid diagnostic')]
            elif choice == 5:
                f['records'][0]['pid'] = 0
                f['records'].pop()
            elif choice == 6:
                f['records'][-1].update(val=1, flags=48)
                f['inputs']['writer_write_errors'] = 1
            else:
                f['records'][-1:-1] = [dict(kind=65, pid=9999, flags=24, seq=1, ts=1, val=1)]
        yield serial < count_valid, f


# Additional independent separating histories; expected objects come only
# from the immutable S -> W -> A chain in the runner.
def wake_local():
    f = fixture([record(30, 15, pre0=1, pre1=1),
                 record(20, 10, 20, WORD, pre1=2)], stop=20,
                windows=[[10, 20], [15, 20], [10, 21]], name='wake-multiple-segments')
    next(r for r in f['records'] if r['kind'] == 73)['end'] = 1
    return f


def oversized_window():
    return fixture([], stop=0, windows=[[0, MAX+11]], name='oversized-wraps-valid')


def post_boundary():
    f = fixture([record(30, 5), record(20, 20, 30, WORD)], stop=10,
                windows=[[20, 31], [5, 31]], name='post-boundary-return')
    f['records'][-1]['pre1'] = 30
    return f


def first67_earlier_span():
    return fixture([record(67, 10, val=232), record(20, 5, 15, WORD), record(50, 20)],
                   stop=20, windows=[[5, 20], [5, 10]], name='first67-later-span-earlier-start')


def reason2_conflict():
    return fixture([record(20, 10, 20, WORD, pre1=1),
                    record(68, 25, 30, 2, pre0=2, pre1=2), record(50, 30, pre0=3, pre1=3)],
                   stop=40, windows=[[10, 31], [20, 30]], name='reason2-exit-snapshot-conflict')


def hostile_relations(seed=202612023, total=64):
    """Independent multi-fault relations and edge-adjacent query histories.

    Cross empty/positive barriers, agreeing/conflicting pairs, narrow raw/W
    overlaps, unknown words/ownership, late evidence, extreme deltas and all
    wake states. Physical permutations and source chunks are runner relations.
    """
    rng = random.Random(seed ^ 0xD33)
    for serial in range(total):
        delta = rng.randrange(1, 4)
        rows = [record(1, 5, 4096), record(1, 10, 4096, WORD),
                record(61, 15, 15 if serial % 2 else 20, 1),
                record(1, 15, 4096, WORD), record(1, 20, 4096),
                record(20, 21, 30, WORD+1, pre1=2**63, slp1=2**63+delta),
                record(62, 25, 35), record(30, 38),
                record(31, 38, pre0=serial % 2, pre1=serial % 2),
                record(68, 39, 45 if serial % 2 else 70, 1 if serial % 2 else 3), record(67, 50, val=232),
                record(20, 52, 53, flags=272), record(20, 55, 65, WORD+2),
                record(66, 65, 66, WORD+3, flags=48), record(32, 67, val=WORD+4),
                record(53, 68, 70, WORD+5, flags=2096),
                record(20, 70, 70, WORD+6), record(50, 70)]
        # Sequence follows the actual observation stamps; ts may still reach
        # backward for spans. The helper adds only the first-sequence flag.
        rows.sort(key=lambda r: (r['end'] if r['kind'] in SPANS else r['ts'], r['kind'] == 50, r['kind']))
        f = fixture(rows, stop=70, name=f'hostile-r2-{serial}')
        wakes = [r for r in f['records'] if r['kind'] == 73]
        if serial % 4 == 0:
            f['records'].remove(wakes[0])
        elif serial % 4 == 2:
            wakes[0]['end'] = 1
        elif serial % 4 == 3:
            f['records'].insert(-1, dict(kind=73, flags=16, end=2))
        offset = MAX-80 if serial % 8 == 0 else serial*100
        for r in f['records']:
            if r.get('pid') or r['kind'] == 78:
                r['ts'] += offset
                if r['kind'] in SPANS | (POINTS-{1}) | {78}:
                    r['end'] += offset
                if r['kind'] == 78:
                    r['pre1'] += offset
        edges = sorted({r['ts'] for r in f['records'] if r.get('pid')} |
                       {r['end'] for r in f['records'] if r['kind'] in SPANS | {78}})
        windows = [[0, MAX]]
        for edge in edges:
            for left, right in ((edge-1, edge), (edge, edge+1), (edge-1, edge+1)):
                if 0 <= left < right <= MAX:
                    windows.append([left, right])
        windows += [[offset, offset+4], [offset+75, offset+76], [True, 3], [3, 3], [4, 2]]
        f['windows'] = windows
        # Distinguish the raw byte inputs even when the relation choices agree.
        f['records'].insert(-1, dict(kind=77, flags=16, ts=70+offset, end=serial, val=0))
        yield f
