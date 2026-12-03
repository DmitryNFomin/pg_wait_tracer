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
    'final_point_count_before_stop', 'late_span_watermark_boundary',
    'final_zero_call_count_before_stop',
)
W = 83886081
EP = 100663297


def class_number(family):
    # 23 and 25 remain reserved for the unreachable word-only and split-only
    # faults. 27 supplies the second independently deciding count population.
    return {'final_point_count_before_stop': 24, 'late_span_watermark_boundary': 26,
            'final_zero_call_count_before_stop': 27}.get(family, CLASSES.index(family) + 1)


def witnesses():
    paths = sorted(p for p in (Path(__file__).parent / 'witnesses').glob('*.json') if not p.name.endswith('.answers.json'))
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


def fixture(name, blocks, actual_stop=900):
    # Actual-finish exercises remain distinct from live synthetic-stop paths.
    blocks = copy.deepcopy(blocks)
    blocks += [data(dict(kind=73, flags=16), dict(kind=78, flags=16, ts=actual_stop, end=actual_stop, pre1=actual_stop)),
               dict(type='FINAL', close_status='OK', write_errors=0)]
    records = [r for b in blocks for r in b.get('records', [])]
    edges = [r['ts'] for r in records if r['kind'] == 60]
    edges += [b['W'] for b in blocks if b['type'] == 'CLEAN']
    return dict(id=name, description='Round-two feature relation',
                container=dict(id=name, description=name, blocks=blocks),
                snapshots=list(range(len(blocks) + 1)),
                windows=cases.evidence_windows(records, actual_stop, edges), source_disposition='live')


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
                        if v & 4:
                            if raw < 0:
                                loss['seq'], main[-1]['seq'] = q, q + 1
                            # Zero extent cannot be newly delivered at old h:
                            # deliver it with the stores before the first cut.
                            blocks = [data(*main, loss), cut(200),
                                      data(store(q + 2, 320)), cut(300), cut(600)]
                        else:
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
    c = class_number(history.family)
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
        26: lambda r: r['kind'] == 20,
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
    elif c in (24, 27):
        # Preserve every checkpoint and count record. Only move the actual stop
        # past the published count, so final-tail count retention is decisive.
        terminal = next(r for r in all_records if r['kind'] == 78)
        terminal.update(ts=900, end=900, pre1=900)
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
    return f, ('W' if c in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 16, 20, 21, 26) else 'A' if c in (11, 13, 14) else 'F')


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
            raw_relation = (-1, 0, 1)[v % 3]
            stamp_relation = (-1, 0, 1)[v // 2]
            records = [r for b in blocks for r in b.get('records', [])]
            if tag == 'anchor':
                span = next(r for r in records if r['kind'] == 20)
                # Prior cut has h at the first store, W at the next cut.
                first_store = next(r for r in records if r['kind'] == 1)
                span['ts'] = first_store['ts'] + raw_relation
                span['end'] = 400 + stamp_relation
                records[-1]['ts'] = 450
            elif tag in ('old-h', 'latch'):
                fail = next(r for r in records if r['kind'] == 60)
                fail['ts'] += raw_relation
                closing = [r for r in records if r['kind'] == 1][-1]
                closing['ts'] = 400 + stamp_relation
            elif tag == 'loss-anchor':
                span = next(r for r in records if r['kind'] == 61)
                # Latest-read anchor is 10; the first watermark is 15.
                span['ts'] = 10 + raw_relation
                span['end'] = 15 + stamp_relation
                next(b for b in blocks if b['type'] == 'CLEAN')['W'] = 15
            elif tag == 'priority':
                # Point-only sequence faults cannot independently cross raw and
                # observation stamps. Translate their equal stamps together.
                point = next(r for r in records if r.get('pid') and r.get('seq'))
                delta = 200 + stamp_relation - point['ts']
                for r in records:
                    if r.get('pid') and r.get('seq'):
                        if r.get('ts', 0):
                            r['ts'] += delta
                        if r.get('end', 0) and r['kind'] in (20, 22, 30, 31, 32, 50, 53, 54, 61, 62, 63, 66, 67, 68):
                            r['end'] += delta
            else:
                # Exit crossing remains; the successor now starts at exit+1
                # in three distinct histories per class (slack-one witness).
                exit_stamp = 20 + 10 * v
                records[1].update(ts=exit_stamp + raw_relation, end=exit_stamp + 10 + stamp_relation)
                next(b for b in blocks if b['type'] == 'CLEAN')['W'] = exit_stamp + 10
                records[2].update(ts=exit_stamp, end=exit_stamp)
                records[3].update(ts=exit_stamp + (1 if v < 3 else 2),
                                  end=exit_stamp + (1 if v < 3 else 2))
            if sum(b['type'] == 'CLEAN' for b in blocks) < 3:
                blocks.append(cut(600))
            blocks[0]['records'].append(dict(kind=2, pid=10000, ts=80,
                                            end=90000000 + c * 100 + v, val=0))
            result.append(cases.History(name, CLASSES[c-1], raw_relation, stamp_relation, v, fixture(name, blocks)))
    for c in (3, 12):
        for v in range(6):
            name = f'x{c:02}-exit-plus-one-v{v}'
            exit_stamp = 100 + v * 5
            predecessor = [store(1, 50), cases.point(50, exit_stamp, 2)]
            successor = call(1, exit_stamp + 1, exit_stamp + 1 if c == 12 else 300 + v % 3 - 1)
            if c == 12:
                blocks = [data(*predecessor, successor), cut(200), data(store(2, 350))]
            else:
                blocks = [data(*predecessor), cut(200), data(successor, store(2, 350))]
            blocks += [cut(300), cut(600)]
            result.append(cases.History(name, CLASSES[c-1], 0, v % 3 - 1, v, fixture(name, blocks)))
    return result


def chunk_histories():
    """Long transport histories: >12 KiB in W, A and container modes.

    Several lifetimes, many records and a complete long text message; these
    additions leave all pre-existing history bytes untouched.
    """
    result = []
    for v in range(8):
        name = f'chunk-long-v{v}'
        records = cases.text_records(4096, v)
        for pid in (71, 72, 73):
            records += [store(1, 50, pid=pid), store(2, 100, W, pid=pid),
                        store(3, 150, pid=pid)]
        records += [dict(kind=2, pid=9000 + v, ts=80, end=i, val=0) for i in range(80)]
        blocks = [data(*records), cut(200), data(store(4, 350, pid=71)),
                  cut(400), cut(600)]
        f = fixture(name, blocks)
        result.append(cases.History(name, CLASSES[5], 0, 0, v, f, text_length=4096))
    return result


def round4_histories():
    """Counts at actual T-1/T/T+1 and delayed spans at h/W boundaries.

    Classes 24/27 keep all occupation pending in an open store while publishing
    final point/zero-call counts. An admitted actual stop before the count must
    warn solely through preservation's old-count subset check. The h-setting
    failure crosses the first W; subsequent cuts publish it in all relations.

    Class 26's live late-record refusals do not earn depth. Removing the span
    changes W at an admitted checkpoint or the admitted actual finish.
    """
    result = []
    for c, family in ((24, 'final_point_count_before_stop'), (27, 'final_zero_call_count_before_stop')):
        for raw in (-1, 0, 1):
            for stamp in (-1, 0, 1):
                for v in range(8):
                    name = f'g{c}-r{raw:+}-s{stamp:+}-v{v}'
                    count = (cases.point(32, 120, 2, val=W + v % 2) if c == 24
                             else call(2, 120, 120))
                    records = [store(1, 100, W), count, cases.failure(3, 200 + stamp, 3),
                               dict(kind=2, pid=10000, ts=80, end=c * 1000000 +
                                    (raw + 1) * 10000 + (stamp + 1) * 1000 + v, val=0)]
                    blocks = [data(*records), cut(200), cut(400), cut(600)]
                    result.append(cases.History(name, family, raw, stamp, v,
                                               fixture(name, blocks, actual_stop=120 + raw)))
    for raw in (-1, 0, 1):
        for stamp in (-1, 0, 1):
            for v in range(8):
                name = f'g26-r{raw:+}-s{stamp:+}-v{v}'
                records = [store(1, 90), store(2, 150)]
                records.append(dict(kind=2, pid=10000, ts=80, end=26000000 +
                                    (raw + 1) * 10000 + (stamp + 1) * 1000 + v, val=0))
                span = call(3, 150 + raw, 200 + stamp)
                span['val'] += v % 2
                blocks = [data(*records), cut(200), data(span, store(4, 350)),
                          cut(400), cut(600)]
                result.append(cases.History(name, 'late_span_watermark_boundary', raw, stamp, v, fixture(name, blocks)))
    return result

# Per-class byte identities of the round-two corpus, before authorised changes.
ROUND2_CLASS_HASHES = {'conformant_calls_points': 'b8cb70f66410a97967aac59fd90f86af36a57eb6d9c8c813bed101ac1db0664f', 'overlapping_calls_stores': '63f7ffc5d1bd7dfcb2f83add86a4069860f92886f68471f40fbbb18cf3ff53b9', 'permutations_pid_reuse_late_exits': '05880fa9e512e7b9bd31e31b113f399239715e1952e50a24a5f1bac5e49de76f', 'equal_stamp_multiplicity_ambiguity': 'a5960b104cce24ce96ae441a6517f74366e6e2642d4ac40d6f11f994246f2de4', 'combined_sequence_faults_priority': '22dd4692a29f6fe0927c9c39849da64529af483bc49e248ff63b13fc4d48688f', 'interleaved_long_text': 'b777150619dfbbf36c64ac2258c3c0a961b3379e2ab791bf35028ee45aef6db1', 'duplicated_failure_candidates': 'd099b11243113775845eb5876e72ddc3cf1ed44a22b36a9ec2c4d54515f4bd7a', 'same_word_stores_retry_provenance': '7376f1b008a10a64d1ba1db993ad50a878a9f4d4d571962edbf9bdab9b7c701a', 'old_hook4_kind61_closures': '5b0719b3ce2000a12fd057b87c971f80e88d6208dd9d8bd01b0773f46f40f3a0', 'kind68_address_gaps': '35cc589ab076fc999c3a209f462239206220d1903488fe6f2274f2c647bee4ca', 'raw_only_62_63_conflicts': 'db518215a38adc1bd34483df96ed3d1a9abfdacf3e47e8e905080bfd44941f6d', 'zero_length_touching_supports': '905eda4ccd1a8afb1b4407ba2bcffaeda1be461b10be3fe458cfcc132f74b307', 'absent_agreeing_conflicting_snapshots': '3be6f66a9cf703a782f7f0f04562a6986fbad161a716cbb5705659f091d9563d', 'maximum_width_arithmetic': '582baeee541ac120a8c828d9a98e5c963fb86c57a82f3178e53868a4fe3b81fc', 'first_store_latest_read_raw_only': '2bbbe0ebe676f97c365fdf23e9d72a858b0e29296cce40baaed7518523a9e28c', 'silent_lifetimes_latches_warned_finishes': '43a24dd2b43f65659df1b166ad2f54259a1fb869c7efba1fd723ae2658142722', 'kind61_equal_h_closing_store': '8f50e2936a14eb5939937a27b68d6bb0d518991fb90a65aa52e458ef451f4fc9', 'nonhook4_h_scheduler_resegmentation': '7256e1a6d8ddfe1499f1f2f1391ac5b834d2cbbeee05a786f4fb722725d6d4af', 'raw_first_store_anchor_overlap': 'cc1d4c7119f68f810357f09baea5d03c2af158f5506a1b9b85f3663d704e5ab5', 'call_overlap_above_h_across_cuts': 'e09adafd6d4c6e6c022d9f99787893b19df3f0208c9333adf75a3ad34b0ee7d0', 'second_outcome_at_h': 'a2601025726e623c5aa5f11888396b597100e2693df8f287e1b78fca5ddbd727', 'multipid_direct_and_preservation': '514e7d7d4ae81b238df36a528f7967ec63a24eebe285990fcb24edea3ef6fca8'}
