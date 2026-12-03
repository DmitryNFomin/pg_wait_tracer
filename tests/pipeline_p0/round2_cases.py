"""Additive round-two corpus. The round-one generator remains byte-for-byte intact."""
import copy
import hashlib
from collections import Counter
from pathlib import Path

from . import cases
from .protocol import loads, dumps, InfrastructureError

CLASSES = cases.CLASSES + (
    'kind61_equal_h_closing_store', 'nonhook4_h_scheduler_resegmentation',
    'raw_first_store_anchor_overlap', 'call_overlap_above_h_across_cuts',
    'second_outcome_at_h', 'multipid_direct_and_preservation',
)
W = 83886081
EP = 100663297


def witnesses():
    paths = sorted((Path(__file__).parent / 'witnesses').glob('*.json'))
    inventory = hashlib.sha256()
    payloads = []
    for path in paths:
        raw = path.read_bytes()
        inventory.update(path.name.encode() + b'\0' + raw)
        payloads.append(raw.decode('utf-8'))
    if len(paths) != 19 or inventory.hexdigest() != '5e19aa4d9ee7c807a7a937f1344d16b23748e1feef7e416c638eb18f06c8b5fb':
        raise InfrastructureError('fixed witness inventory/hash mismatch')
    return [loads(raw) for raw in payloads]


def witness(prefix):
    return copy.deepcopy(next(f for f in witnesses() if f['id'].split('-')[0] == prefix))


def probe_variants(originals):
    result = []
    for h in originals:
        h = copy.deepcopy(h)
        h.name += '-early-close'
        h.fixture['id'] = h.fixture['container']['id'] = h.name
        pid = 4000 + cases.CLASSES.index(h.family)
        for block in h.fixture['container']['blocks']:
            for r in block.get('records', []):
                if r.get('pid') == pid:
                    if r['kind'] == 1:
                        # The alternate probe agrees at h; its two spans both
                        # close below W2. The secondary probe promotes a below-h
                        # start to h to exercise later successful publication.
                        r.update(pre0=(h.variant >> 1) & 1, pre1=(h.variant >> 1) & 1)
                    elif r.get('seq') == 2:
                        r['end'] = 350
                    elif r.get('seq') == 3:
                        r['end'] = 360 + h.stamp_relation
                        r['ts'] = max(150, r['ts'])
                        r.update(pre0=(h.variant >> 1) & 1, pre1=(h.variant >> 1) & 1)
        records = [r for b in h.fixture['container']['blocks'] for r in b.get('records', [])]
        stop = next(r['ts'] for r in records if r['kind'] == 78)
        edges = [r['ts'] for r in records if r['kind'] == 60]
        edges += [b['W'] for b in h.fixture['container']['blocks'] if b['type'] == 'CLEAN']
        h.fixture['windows'] = cases.evidence_windows(records, stop, edges)
        result.append(h)
    return result


def store(seq, ts, word=0, **extra):
    return cases.point(1, ts, seq, val=word, **extra)


def call(seq, start, end, **extra):
    return dict(kind=20, pid=7, seq=seq, flags=24 if seq == 1 else 16,
                ts=start, end=end, val=EP, **extra)


def data(*records):
    return dict(type='DATA', records=list(records))


def cut(stamp):
    return dict(type='CLEAN', W=stamp)


def fixture(name, blocks):
    # Actual-finish exercises remain distinct from live synthetic-stop paths.
    blocks = copy.deepcopy(blocks)
    blocks += [data(dict(kind=73, flags=16), dict(kind=78, flags=16, ts=900, end=900, pre1=900)),
               dict(type='FINAL', close_status='OK', write_errors=0)]
    records = [r for b in blocks for r in b.get('records', [])]
    edges = [r['ts'] for r in records if r['kind'] == 60]
    edges += [b['W'] for b in blocks if b['type'] == 'CLEAN']
    return dict(id=name, description='Round-two feature relation',
                container=dict(id=name, description=name, blocks=blocks),
                snapshots=list(range(len(blocks) + 1)),
                windows=cases.evidence_windows(records, 900, edges), source_disposition='live')


def frontier():
    histories = []
    for c in range(17, 23):
        for raw in (-1, 0, 1):
            for stamp in (-1, 0, 1):
                for v in range(16 if c == 17 else 8):
                    name = f'g{c:02}-r{raw:+}-s{stamp:+}-v{v}'
                    if c == 17:
                        observed = not (v & 1)
                        main = [store(1, 90), store(2, 100, W)] if observed else [store(1, 100, W)]
                        q = len(main) + 1
                        main += [store(q, 150, (0, W + 1, 0)[(v // 2) % 3],
                                       flags=80 if (v // 2) % 3 == 2 else 16)]
                        # A boundary below h belongs to the same fragment.
                        if v & 8:
                            main.insert(-1, store(q, 130, W))
                            main[-1]['seq'] += 1
                            q += 1
                        end = 150 + raw if v & 4 else 300 + stamp
                        loss = cases.point(61, 150 + raw, q + 1, end=end,
                                           val=1, pre0=1, pre1=1, slp0=1)
                        blocks = [data(*main), cut(200), data(loss, store(q + 2, max(320, end))), cut(300), cut(600)]
                    elif c == 18:
                        hook = (1, 2, 3, 5, 6)[v % 5]
                        fail = cases.failure(hook, 100 + raw, 2)
                        if hook == 6:
                            fail.update(val=6 | (6 << 8), slp0=17 << 8)
                        blocks = [data(store(1, 50), fail), cut(150), cut(175),
                                  data(store(3, 300 + stamp, pre0=10, pre1=10, slp0=20, slp1=20),
                                       store(4, 450, pre0=10, pre1=10, slp0=20, slp1=20)), cut(300), cut(600)]
                    elif c == 19:
                        anchor = dict(kind=62 + v % 2, pid=7, seq=1, flags=24, ts=95, end=100)
                        blocks = [data(anchor), cut(125), data(store(2, 140, W))]
                        if v & 2:
                            blocks += [cut(200 + i * 5) for i in range(1 + v // 4)]
                            # CLEAN watermarks must strictly advance.
                            for i, b in enumerate(blocks[3:]):
                                b['W'] = 200 + i * 5
                        blocks += [data(call(3, (140 if v & 2 else 100) + raw, 300 + stamp), store(4, 350)), cut(300), cut(600)]
                    elif c == 20:
                        blocks = [data(store(1, 90), call(2, 100, 150)), cut(200)]
                        a = call(3, 210, 260)
                        b = call(4, (260 if v & 1 else 150) + raw, 300 + stamp)
                        blocks += ([data(a), cut(270), data(b, store(5, 350))] if v & 1
                                   else [data(a, b, store(5, 350))])
                        blocks += [cut(300), cut(600)]
                    elif c == 21:
                        fail = copy.deepcopy(witness('w7')['container']['blocks'][0]['records'][1])
                        blocks = [data(store(1, 90), fail, call(3, 150, 150, **{})), cut(200),
                                  data(call(4, 150 + raw, 300 + stamp), store(5, 350)), cut(300), cut(600)]
                        blocks[0]['records'][2]['flags'] |= 128
                        blocks[2]['records'][0]['flags'] |= 128
                    else:
                        blocks = copy.deepcopy(witness('w1d')['container']['blocks'])
                        blocks[3]['W'] = 300
                        extra = blocks[2]['records']
                        # Newly appearing pids precede the failing lifetime's data.
                        for pid in range(9, 9 + (v % 2 if v & 4 else v % 3)):
                            extra.insert(0, store(1, 250 + pid, pid=pid))
                        extra[-2]['ts'] = 150 + raw
                        extra[-2]['end'] = 300 + stamp
                        extra[-1]['ts'] = 350
                        if v & 4:
                            # A direct failure in pid 6 accompanies pid 7's
                            # preservation failure, after the unrelated pid.
                            blocks[0]['records'] += [store(1, 100, pid=6), store(2, 150, pid=6)]
                            extra += [dict(kind=20, pid=6, seq=3, flags=16, ts=149, end=320, val=EP)]
                        blocks += [cut(600)]
                    # Physical distinctness without changing the feature cross.
                    blocks[0]['records'].append(dict(kind=2, pid=7 if c == 22 else 10000, ts=80,
                        end=c * 100000 + (raw + 1) * 10000 + (stamp + 1) * 1000 + v, val=0))
                    histories.append(cases.History(name, CLASSES[c-1], raw, stamp, v, fixture(name, blocks)))
    return histories


def negative(history):
    """Remove defining records or break the defining relation, retaining probe bytes.

    Return a named evaluated result domain; no record-presence predicate qualifies
    a history as deep. The runner must observe a W/A/F result difference.
    """
    f = copy.deepcopy(history.fixture)
    c = CLASSES.index(history.family) + 1
    blocks = f['container']['blocks']
    all_records = [r for b in blocks for r in b.get('records', [])]
    target = lambda r: r.get('pid', 0) < 1000
    feature_before = dumps(blocks)
    tied = Counter((r.get('pid'), r.get('end') if r['kind'] in (20, 22, 53, 54, 61, 62, 63, 66, 68) else r.get('ts')) for r in all_records if target(r))
    remove = {
        1: lambda r: r['kind'] == 32,
        2: lambda r: r['kind'] == 1,
        3: lambda r: r['kind'] == 50,
        4: lambda r: r['kind'] == 50 and tied[(r['pid'], r['ts'])] > 1,
        7: lambda r: r['kind'] == 60,
        9: lambda r: r['kind'] == 61,
        10: lambda r: r['kind'] == 68,
        11: lambda r: r['kind'] == 62,
        12: lambda r: r['kind'] == 20 and r.get('ts') == r.get('end'),
        15: lambda r: r['kind'] in (2, 32, 68),
        16: lambda r: r.get('pid') == 9,
        17: lambda r: r['kind'] == 61,
        18: lambda r: r['kind'] == 60,
        19: lambda r: r['kind'] in (62, 63),
        21: lambda r: r['kind'] == 20 and r.get('seq') == 4,
        22: lambda r: r['kind'] == 61 or r.get('pid') == 6 and r.get('seq') == 3,
    }.get(c)
    if remove:
        for b in blocks:
            if 'records' in b:
                b['records'] = [r for r in b['records'] if not (target(r) and remove(r))]
    elif c == 20:
        # Break overlap while retaining both calls and their completed count.
        first = next(r for r in all_records if r.get('pid') == 7 and r.get('seq') == 3)
        second = next(r for r in all_records if r.get('pid') == 7 and r.get('seq') == 4)
        second['ts'] = max(second['ts'], first['end'] + 1)
    elif c == 5:
        # Break the duplicate/regression relation by repairing sequence numbers.
        pass
    elif c == 6:
        # Duplicate a chunk of one text key: violates ordered chunk assembly.
        for b in blocks:
            text = next((r for r in b.get('records', []) if r['kind'] == 71), None)
            if text:
                b['records'].insert(0, copy.deepcopy(text))
                break
    elif c == 8:
        seen = set()
        for b in blocks:
            kept = []
            for r in b.get('records', []):
                key = (r.get('pid'), r['kind'], r.get('ts'), r.get('val'))
                if target(r) and (r['kind'] == 30 or r['kind'] == 1 and key in seen):
                    continue
                seen.add(key)
                kept.append(r)
            if 'records' in b:
                b['records'] = kept
    elif c in (13, 14):
        for r in all_records:
            if target(r) and r['kind'] not in (71, 72, 73, 77, 78, 79):
                if c == 13:
                    if r['kind'] in (1, 20, 22, 30, 31, 32, 50, 53, 54, 62, 63, 66, 67) or r['kind'] == 68 and r.get('val') in (1, 2):
                        r.update(pre0=0, pre1=0, slp0=0, slp1=0)
                else:
                    for field in ('pre0', 'pre1', 'slp0', 'slp1'):
                        if r.get(field, 0) > 1000:
                            r[field] = 0
    feature_changed = feature_before != dumps(blocks)
    # Deletion cannot qualify merely by manufacturing a sequence gap. Preserve
    # physical order while repairing positive sequences in each lifetime.
    if c not in (6, 13, 14):
        by_pid = {}
        for b in blocks:
            for r in b.get('records', []):
                if target(r) and r.get('seq', 0):
                    by_pid.setdefault(r['pid'], []).append(r)
        for records in by_pid.values():
            # Sequence is semantic order; physical delivery may be permuted.
            for q, r in enumerate(sorted(records, key=lambda r: (r['seq'], r.get('ts', 0))), 1):
                r['seq'] = q
                r['flags'] = (r.get('flags', 16) & ~8) | (8 if q == 1 else 0)
    if c != 5 and not feature_changed:
        f = None
    return f, ('W' if c in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 16, 20, 21) else 'A' if c in (11, 13, 14) else 'F')


def separation_extensions(fixtures):
    """Small cross-feature compositions for faults thin in the original corpus.

    These are additional byte histories, never replacements for original rows.
    Their class feature stays present; a second feature supplies the fault's
    missing intersection (for example snapshot acquisition plus an O1-only h).
    """
    result = []
    specifications = [(2, 'anchor', 'w16'), (13, 'old-h', 'w2'),
                      (18, 'latch', 'w2'), (9, 'loss-anchor', 'W90'),
                      (4, 'priority', 'S163'), (3, 'exit-span', None),
                      (12, 'touch-exit-span', None)]
    for c, tag, base in specifications:
        for v in range(6):
            name = f'x{c:02}-{tag}-v{v}'
            if base and base.startswith('w'):
                f = witness(base)
                blocks = f['container']['blocks']
                if tag == 'latch':
                    blocks.insert(2, dict(type='CLEAN', W=175, set={'/missing_wake/0': 1}))
            elif base:
                f = cases.find(fixtures, base[0], base[1:])
                records = [r for r in f['records'] if r['kind'] not in (73, 78)]
                blocks = [data(*records), cut(200), cut(400), cut(600)]
            else:
                records = [cases.point(1, 5, 1), call(2, 10, 30), cases.point(50, 20, 3),
                           cases.point(32, 40, 1)]
                if c == 12:
                    records += [dict(kind=20, pid=17, seq=1, flags=24, ts=30, end=30, val=W)]
                blocks = [data(*records), cut(200), cut(400), cut(600)]
            blocks = copy.deepcopy(blocks)
            if sum(b['type'] == 'CLEAN' for b in blocks) < 3:
                blocks.append(cut(600))
            blocks[0]['records'].append(dict(kind=2, pid=10000, ts=80,
                                            end=90000000 + c * 100 + v, val=0))
            result.append(cases.History(name, CLASSES[c-1], 0, 0, v, fixture(name, blocks)))
    return result
