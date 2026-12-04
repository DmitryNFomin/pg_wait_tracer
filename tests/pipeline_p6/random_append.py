"""Composed append histories, following the independent reviewer's episode model.

Only input and checkpoint schedules are generated here. Expected complete W/A
and live objects come from the pinned independent references in the P0 rig.
"""
from collections import Counter, defaultdict
import copy
import hashlib
import json
from pathlib import Path
import random
import struct
import subprocess
import tempfile
import zlib
from pipeline_p0 import derived
from pipeline_p0.oracle import Frozen, References
from pipeline_p6 import rig, cases, mutants
from pipeline_p0.protocol import equal, first_difference, InfrastructureError

MAX = 2**64 - 1
RESULT_FIELDS = ('actual', 'accounting', 'comparison', 'cumulative', 'cumulative_segments',
                 'trailing', 'trailing_segments')
W1, W2, W3 = 0x05000001, 0x05000002, 0x0A000001
def rec(kind, ts, val=0, end=None, flags=16, **extra):
    r = dict(kind=kind, pid=7, ts=ts, seq=1, flags=flags, end=ts if end is None else end, val=val); r.update(extra); return r
def failure(hook, ts):
    stage = 2 if hook < 4 else 6 if hook == 6 else 4
    return rec(60, ts, hook | stage << 8, end=4096, pre0=2**64-14, pre1=1, slp1=4096,
               slp0=(232 if hook == 1 else 17 if hook == 2 else 0) << 8)
def episode(rng, t, state):
    """Returns (records, new_t, tags). Episodes are time-disjoint unless 'overlap' is chosen."""
    k = rng.choices(['call', 'call0', 'call22', 'p32', 'retry', 'cont', 'store', 'store0', 'hook4', 'hook1',
                     'raw62', 'raw63', 'snap', 'k61', 'overlap', 'callstore'],
                    weights=[8, 6, 3, 4, 3, 3, 10, 4, 8, 2, 3, 2, 3, 4, 1, 6])[0]
    w = rng.choice([W1, W1, W2])
    d = rng.randint(1, 6)
    if k == 'call': return [rec(20, t, w, t+d)], t+d, k
    if k == 'call0': return [rec(20, t, w, t)], t, k
    if k == 'call22': return [rec(22, t, W3, t+d)], t+d, k
    if k == 'p32': return [rec(32, t, w)], t, k
    if k == 'retry':
        return [rec(20, t, 0, t+3, flags=272), rec(30, t+3), rec(20, t+8, 0, t+11, flags=272), rec(30, t+11),
                rec(20, t+18, 0, t+23, flags=272)], t+23, k
    if k == 'cont':
        return [rec(20, t, w, t+3), rec(66, t+8, w, t+13, flags=48), rec(30, t+13), rec(32, t+18, w)], t+18, k
    if k == 'store': state['store'] = True; return [rec(1, t, w, end=4096)], t, k
    if k == 'store0': state['store'] = False; return [rec(1, t, 0, end=4096)], t, k
    if k == 'hook4': return [failure(4, t)], t, k
    if k == 'hook1': return [failure(1, t), rec(20, t, w, t+d, flags=144)], t+d, k
    if k == 'raw62': return [rec(62, t, 0, t+d)], t+d, k
    if k == 'raw63': return [rec(63, t, w, t+d)], t+d, k
    if k == 'snap':
        a, b = rng.randint(1, 3), rng.randint(1, 3)
        return [rec(20, t, w, t+d, pre0=a, pre1=a+b, slp0=a, slp1=a+1)], t+d, k
    if k == 'k61': return [rec(61, t, 1, t+d)], t+d, k
    if k == 'overlap':  # call starting inside the previous call
        return [rec(20, t, w, t+4), rec(20, t+1, w, t+6)], t+6, k
    if k == 'callstore':
        return [rec(1, t, w, end=4096), rec(20, t+1, w, t+1+d), rec(1, t+2+d, 0, end=4096)], t+2+d, k
def history(rng):
    t = rng.randrange(1000, 100000)
    if rng.random() < 0.15: t += 2**62
    records, tags, state = [], Counter(), {}
    for _ in range(rng.randint(3, 12)):
        gap = rng.choice([0, 1, 2, 3, 5, 10, 40]) if rng.random() > 0.12 else rng.choice([60000000000, 70000000000, 59999999999])
        rs, t, k = episode(rng, t + gap, state)
        tags[k] += 1; records += rs
    if rng.random() < 0.6:
        last = rng.choice(['store', 'hook4', 'k61', 'callstore', 'none', 'none'])
        if last == 'store':
            records.append(rec(1, t+1, rng.choice([W1, W2]), end=4096)); t += 1
        elif last == 'hook4':
            records.append(failure(4, t+1)); t += 1
        elif last == 'k61':
            records.append(rec(61, t+1, 1, t+1+rng.randint(0, 3))); t = records[-1]['end']
        elif last == 'callstore':
            records += [rec(1, t+1, W1, end=4096), rec(20, t+2, W1, t+4)]; t += 4
        tags['exit_after_'+last] += 1
        t += rng.choice([0, 1, 2, 5, 60000000000])
        records.append(rec(50, t, 1)); tags['exit'] += 1
    # sequence numbers in observation-stamp order (stable)
    records.sort(key=lambda r: derived.stamp(r))
    for i, r in enumerate(records, 1):
        r['seq'] = i; r['flags'] = (r['flags'] & ~8) | (8 if i == 1 else 0)
        if r['kind'] in (1, 30, 31, 32, 50, 67):
            r['pre1'] = r.get('pre0', 0); r['slp1'] = r.get('slp0', 0)
    return records, tags
def models_for(refs, records, label, rng):
    last = max(derived.stamp(r) for r in records) + 2
    fixture = dict(id=label, description='review', records=records + [dict(kind=73, flags=16), dict(kind=78, flags=16, ts=last, end=last, pre1=last)],
                   inputs=dict(writer_close_status='OK', writer_write_errors=0), windows=[[0, MAX]])
    raw, close, errors = refs.S.fixture_bytes(fixture)
    up = refs.S.validate_bytes(raw, close, errors)
    if up['status'] != 'VALID': return None, 'grammar:' + str(up['reason'])
    physical = [dict(raw=raw[at:at+64], ordinal=at//64, position=at, fields=dict(zip(derived.FIELDS, derived.WIRE.unpack(raw[at:at+64])))) for at in range(0, len(raw), 64)]
    groups = defaultdict(list)
    for r in physical:
        if r['fields']['pid']: groups[derived.stamp(r['fields'])].append(r['ordinal'])
    stamps = sorted(groups)
    selected, models, cursor, index = set(), [], None, 0
    i = 0
    while i < len(stamps):
        take = rng.choice([1, 1, 1, 2, 3])
        chunk = stamps[i:i+take]; i += take
        for s in chunk: selected.update(groups[s])
        W = chunk[-1] + 1
        cur = rng.choice(['W', 'W', 'lag', 'mid'])
        if cursor is None or cur == 'W': cursor = W
        elif cur == 'mid': cursor = cursor + (W - cursor)//2
        prefix = b''.join(r['raw'] for r in physical if r['ordinal'] in selected) + refs.F.synthetic(73) + refs.F.synthetic(78, W)
        index += 1
        model = refs.F.make_model(prefix, ('OK', 0), physical, selected, checkpoint=index, cursor=cursor)
        if model['admission_reason'] is not None: return None, 'admission:' + str(model['admission_reason'])
        model['boundary'] = W
        models.append(model)
        nxt = stamps[i] if i < len(stamps) else last
        if nxt > W and rng.random() < 0.6:   # chains of silent context moves
            # Observation stamps select the next span, but its raw start can
            # already be the current stop. Sample that boundary as well as an
            # interior cut; uniform sampling alone almost never hits it across
            # a multi-second gap. Episodes and the choice of cut stay random.
            at, previous = W, model
            for _ in range(rng.randint(1, 4)):
                if at >= nxt:
                    break
                interior = at + rng.randint(1, min(nxt-at, rng.choice([1, 2, 5, 60000000001])))
                starts = [r['fields']['ts'] for r in physical if r['ordinal'] in groups[nxt]
                          and at < r['fields']['ts'] <= nxt]
                # Selection is stamp < W: landing on nxt keeps its entire
                # equal-stamp group unselected until the following append.
                W2_ = rng.choice([interior, nxt, nxt-1] + starts*2)
                if W2_ <= at:
                    W2_ = nxt
                m2 = rig.advance_boundary(refs, previous, W2_, rng.random() < 0.5)
                if m2['cursor'] is not None and m2['cursor'] >= cursor: cursor = m2['cursor']
                models.append(m2); at, previous = W2_, m2
    key = min(models[-1]['prepared']) if models[-1]['prepared'] else None
    if key is None: return None, 'nokey'
    models = [m for m in models if key in m['prepared']]
    if len(models) < 2: return None, 'short'
    # The driver has 32 slots. Preserve both ends and the real selected set of
    # each retained state; never relabel an early prefix as a complete one.
    if len(models) > 31:
        keep = sorted({0, len(models)-1} | set(rng.sample(range(1, len(models)-1), 29)))
        models = [models[i] for i in keep]
    final = refs.F.make_model(raw, ('OK', 0), physical, selected, cursor=models[-1]['cursor'])
    if final['admission_reason'] is not None: return None, 'final:' + str(final['admission_reason'])
    final['boundary'] = last
    models.append(final)
    return (key, models), None

def regression_models(refs, fixture):
    records = fixture['records']
    last = fixture['states'][-1]['W']
    raw, _, _ = refs.S.fixture_bytes(dict(id=fixture['id'], description='Review regression input', windows=[[0, MAX]], records=records + fixture.get('run_records', [dict(kind=73, flags=16)]) + [
        dict(kind=78, flags=16, ts=last, end=last, pre1=last)],
        inputs=dict(writer_close_status='OK', writer_write_errors=0)))
    physical = [dict(raw=raw[at:at+64], ordinal=at//64, position=at,
        fields=dict(zip(derived.FIELDS, derived.WIRE.unpack(raw[at:at+64]))))
        for at in range(0, len(raw), 64)]
    models = []
    for index, state in enumerate(fixture['states']):
        selected = set(state['selected'])
        prefix = raw if state['finished'] else (b''.join(r['raw'] for r in physical
            if r['ordinal'] in selected) + refs.F.synthetic(73) + refs.F.synthetic(78, state['W']))
        model = refs.F.make_model(prefix, ('OK', 0), physical, selected,
            checkpoint=None if state['finished'] else index+1, cursor=state['Sc'])
        if model['admission_reason'] is not None:
            raise InfrastructureError('regression admission ' + fixture['id'] + ': ' + model['admission_reason'])
        model['boundary'] = state['W']
        models.append(model)
    return (fixture['pid'], fixture['lifetime']), models


def packet_for(key, models, base, windows=None):
    windows = rig.append_windows(models, key) if windows is None else windows
    packet = struct.pack('<4Q', *key, len(models), len(windows))
    packet += b''.join(struct.pack('<2Q', *w) for w in windows)
    packet += b''.join(rig.state_packet(m, key, base) for m in models)
    return windows, packet


def execute(binary, packet):
    run = subprocess.run([str(binary), '--p6-append-history'], input=packet,
        capture_output=True, cwd=binary.parent, timeout=120)
    if run.returncode or run.stderr:
        raise InfrastructureError('random append execution (not a kill): ' + run.stderr.decode(errors='replace'))
    return json.loads(run.stdout)


def control_job(label, packet, answer, measurements, eligible):
    numerical = json.dumps([{k: step[k] for k in RESULT_FIELDS if k in step}
        for step in answer['steps']], sort_keys=True, separators=(',', ':')).encode()
    return (label, packet, dict(steps=[{k: step[k] for k in
        ('before', 'actual', 'batch', 'range_keys')} for step in answer['steps']],
        numerical=zlib.compress(numerical, 1), measurements=measurements), eligible)


def check_history(p3, refs, key, models, windows, answer, base, label):
    equal(len(models)-1, len(answer['steps']), 'random append transition inventory ' + label)
    measurements, full = [], []
    base_records = len(models[0]['prepared'][key]['raw']['observations'])
    cow_generation = False
    for index, step in enumerate(answer['steps']):
        before, model = models[index:index+2]
        where = label + ':' + str(index)
        equal(0, step['range_diffs'], 'RANDOM_RANGE complete range replay ' + where)
        equal(0, step['range_invalid'], 'RANDOM_RANGE membership and original IDs ' + where)
        equal(0, step['project_mismatch'], 'RANDOM_PROJECT fresh B ' + where)
        equal(False, step['comparison_audit_mismatch'], 'random comparison versus audit ' + where)
        equal(step['before'], step['trusted_again'], 'random trusted survival ' + where)
        equal(step['batch'], step['actual'], 'RANDOM_REPLAY complete fresh B ' + where)
        rig.check_local_prepared(p3, refs, model, key, step['actual'])
        equal(rig.independent_range_keys(step['actual'], model, key, windows, base),
              step['range_keys'], 'RANDOM_RANGE independent dependency closure ' + where)
        expected = [dict(scenario='append', window_index=w, status='OK', reason=None,
            missing_wake=model['wake'], lifetimes=[refs.A.query_lifetime(
                model['prepared'][key]['base'], model['wake'], list(window))])
            for w, window in enumerate(windows)]
        equal(expected, step['accounting'], 'random independent complete window objects ' + where)
        direct = rig.direct_ordinal(refs, before, model, key)
        comparison = dict(identity_equal=True, preserved=refs.F.preservation(
            rig.local_model(before, key), rig.local_model(model, key)),
            first_direct_ordinal=None if direct is None else direct+base)
        equal(comparison, step['comparison'], 'random preservation diagnostics ' + where)
        if model['checkpoint'] is not None:
            for field, window in (('cumulative', [0, model['stop']]),
                    ('trailing', [max(0, model['stop']-60000000000), model['stop']])):
                targets, _ = refs.F.project(model, window, 'append', 0)
                target = dict(next(t for t in targets if (t['pid'], t['lifetime_index']) == key))
                segments = target.pop('segments')
                equal(target, step[field], 'random independent live summary ' + field + ' ' + where)
                equal(segments, step[field+'_segments'], 'random independent live segments ' + field + ' ' + where)
            cases.append_refresh_assertion(step['refresh_work'], len(model['prepared'][key]['raw']['observations']))
        selected = [o for o in model['process'] - before['process'] if model['assignments'][o] == key]
        n = len(model['prepared'][key]['raw']['observations'])
        t = cases.append_changed_pending(step['before'], step['actual'],
            dict(h=before['prepared'][key]['h'], Sc=before['cursor'], W=before['stop']),
            dict(h=model['prepared'][key]['h'], Sc=model['cursor'], W=model['stop']))
        measurements.append(dict(label=where, family='random', route=step['route'], reason=step['route_reason'],
            rows=step['frontier_rows'], departures=sorted(cases.append_departures(before, model, key)),
            work=step['work'], d=len(selected), t=t, n=n,
            bound=128*(len(selected)+t+1)*cases.logarithm(n+2)+8*step['work'][2]))
        representations = step['before'], step['actual']
        raw_sizes = [len(m['prepared'][key]['raw']['observations']) for m in (before, model)]
        old_base = base_records
        direct = cases.audit_direct_sizes(refs,before,model,key,cow_generation)
        cow_generation = step['route']!='NEEDS_BATCH'
        if step['route'] == 'NEEDS_BATCH':
            base_records = raw_sizes[1]
        full.append(dict(N=where, direct=direct, Z=[len(items) for items in representations],
            R=raw_sizes, I=[raw_sizes[0]-old_base, raw_sizes[1]-base_records],
            P=[sum(len(i['value']['source_seqs']) for i in items if i['tag'] == 1) for items in representations],
            replay=step['full_replay_work'], output=step['full_replay_output'], audit=step['full_audit_work']))
    equal(0, answer['used'], 'random cleanup ' + label)
    return measurements, full


@rig.isolated_references
def suite(work, binary, args, p3, count=600, controls=None, work_gate=True):
    frozen = Frozen(rig.ROOT, args)
    rng = random.Random(args.seed)
    digest = hashlib.sha256()
    corpus_digest = hashlib.sha256()
    tags, skipped, routes, context = Counter(), Counter(), Counter(), Counter()
    measurements, full, jobs = [], [], []
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-random-oracle-') as name:
        refs = References(frozen.copy_tree(Path(name)/'expected', readonly=True))
        regressions = sorted((Path(__file__).parent/'repros').glob('*.json'))
        regression_kinds = Counter()
        for path in regressions:
            refs.clear()
            fixture = json.loads(path.read_text())
            regression_kinds[fixture['defect']] += 1
            key, models = regression_models(refs, fixture)
            windows, packet = packet_for(key, models, 1 << 40)
            answer = execute(binary, packet)
            m, f = check_history(p3, refs, key, models, windows, answer, 1 << 40, path.stem)
            measurements.extend(m);full.extend(f)
            if controls and fixture['defect'] == 'APPEND_WORK':
                # Preserve the old generator's separating input when the
                # default distribution changes. No expected output is pinned.
                jobs.append(control_job(path.stem, packet, answer, m, set()))
        print('APPEND_REGRESSIONS packets=' + str(len(regressions)) + ' kinds=' +
              json.dumps(dict(regression_kinds), sort_keys=True) + ' differences=0', flush=True)
        made = attempts = 0
        while made < count:
            attempts += 1
            if attempts > count*4:
                raise InfrastructureError('random append insufficient admitted histories ' + str(skipped))
            records, episodes = history(rng)
            refs.clear()
            label = 'random:' + str(args.seed) + ':' + str(attempts)
            got, why = models_for(refs, copy.deepcopy(records), label, rng)
            if got is None:
                skipped[why] += 1
                continue
            key, models = got
            chain = 0
            for before, after in zip(models, models[1:]):
                if before['process'] == after['process'] and before['boundary'] != after['boundary']:
                    chain += 1
                    context['empty_moves'] += 1
                    context['max_chain'] = max(context['max_chain'], chain)
                    context['jumps_ge_60s'] += after['boundary']-before['boundary'] >= 60000000000
                    next_stamp = min((derived.stamp(r['fields']) for o, r in enumerate(after['records'])
                                      if r['fields']['pid'] and o not in after['process']), default=None)
                    context['lands_on_next_stamp'] += after['boundary'] == next_stamp
                else:
                    chain = 0
            base = (1 << 40) if attempts & 1 else 0
            windows, packet = packet_for(key, models, base)
            answer = execute(binary, packet)
            m, f = check_history(p3, refs, key, models, windows, answer, base, label)
            measurements.extend(m);full.extend(f)
            routes.update(step['route'] for step in answer['steps'])
            tags.update(episodes)
            corpus_digest.update(packet)
            numerical = json.dumps([{k: step[k] for k in RESULT_FIELDS if k in step}
                for step in answer['steps']], sort_keys=True, separators=(',', ':')).encode()
            digest.update(numerical)
            if controls:
                eligible = set()
                if any(step.get('cumulative', {}).get('coverage', {}).get('end_kind') == 'exit' and
                       any(i['tag'] == 1 and i['value']['timing_source'] == 'store_probe' and
                           i['value']['end_status'] == 'unknown_at_stop' for i in step['before'])
                       for step in answer['steps']):
                    eligible.add('B3')
                for step in answer['steps']:
                    masks = [i['value'] for i in step['actual'] if i['tag'] == 3]
                    zero = {i['observation_id'] for i in step['actual'] if i['tag'] == 2
                        and i['value']['interval'][0] == i['value']['interval'][1]
                        and any(l < i['value']['interval'][0] < r for l, r in masks)}
                    if any(i['tag'] == 7 and i['observation_id'] in zero and
                           i['value']['category'] == 'completed_waits' for i in step['actual']):
                        eligible.add('B1')
                if any(a['process'] == b['process'] and a['stop'] != b['stop']
                       for a, b in zip(models[:-2], models[1:-1])):
                    eligible.add('B2')
                # Keep only the independently checked representation for the
                # planted-defect controls, not every rendered window object.
                jobs.append(control_job(label, packet, answer, m, eligible))
            made += 1
            if made % 100 == 0:
                print('RANDOM_APPEND_PROGRESS histories=' + str(made) + ' transitions=' + str(sum(routes.values())), flush=True)
        frozen.verify_unchanged()
    print('RANDOM_APPEND histories=' + str(made) + ' seed=' + str(args.seed) + ' transitions=' + str(sum(routes.values())) +
          ' differences=0 hash=' + digest.hexdigest() + ' corpus_hash=' + corpus_digest.hexdigest() +
          ' routes=' + json.dumps(dict(routes), sort_keys=True), flush=True)
    print('RANDOM_EPISODES ' + json.dumps(dict(tags), sort_keys=True), flush=True)
    print('RANDOM_CONTEXT ' + json.dumps(dict(context), sort_keys=True), flush=True)
    print('RANDOM_SKIPPED ' + json.dumps(dict(skipped), sort_keys=True), flush=True)
    print('RANDOM_RANGE_REFERENCE PASS transitions=' + str(sum(routes.values())) +
          ' selection=independent_W_A_objects values=exact_fresh_B_bytes', flush=True)
    print('RANDOM_LIVE_REFERENCE PASS transitions=' + str(sum(routes.values())) +
          ' summaries_and_segments=cumulative_and_trailing after=EVERY_APPEND oracle=independent_F', flush=True)
    cases.append_route_assertion(measurements)
    print('RANDOM_APPEND_ROUTE PASS ordinary_B=0 mandatory_B=retained', flush=True)
    ready = [m for m in measurements if m['route'] == 'READY']
    worst = max(ready, key=lambda m: sum(m['work'])/m['bound'])
    print('RANDOM_APPEND_WORK_WORST ' + json.dumps(worst, sort_keys=True), flush=True)
    if controls:
        controls(jobs)
    if work_gate:
        cases.append_work_assertion(measurements)
        print('RANDOM_APPEND_WORK PASS bound=128(d+t+1)ceil(log2(n+2))+8p', flush=True)
        replay_worst = max((dict(sample, generation=i, work=sum(values),
            bound=3*sample['Z'][i]+8*sample['P'][i]+64)
            for sample in full for i, values in enumerate(sample['replay'])),
            key=lambda sample: sample['work']/sample['bound'])
        audit_worst = max((dict(sample, work=sum(sample['audit']),
            bound=cases.full_audit_bound(sample)) for sample in full),
            key=lambda sample: sample['work']/sample['bound'])
        for label, sample in (('REPLAY', replay_worst), ('AUDIT', audit_worst)):
            print('RANDOM_FULL_' + label + '_WORST ' + json.dumps(sample, sort_keys=True), flush=True)
        cases.full_replay_assertion(full)
        cases.full_audit_assertion(full)
        print('RANDOM_FULL_REPLAY_AUDIT PASS replay_bound=3Z+8P+64 audit_bound=3Z+8P+3R+15I+4Q+64+J', flush=True)
    return measurements, full


def defect_controls(work, jobs, binaries):
    """Use generated histories, never the pinned regressions, to kill each defect.

    Candidate and fresh B must both execute successfully. Match the precise
    wrong field at the marked transition; unrelated differences are not kills.
    """
    for defect, binary in binaries.items():
        killed = None
        for label, packet, clean, eligible in jobs:
            if defect not in eligible:
                continue
            actual = execute(binary, packet)
            equal(0, actual['used'], 'control cleanup ' + defect)
            equal(len(clean['steps']), len(actual['steps']), 'control transition inventory ' + defect)
            verified = json.loads(zlib.decompress(clean['numerical']))
            for index, (expected, changed) in enumerate(zip(clean['steps'], actual['steps'])):
                if not changed['mutant_reached'] or changed['route'] != 'READY':
                    continue
                if first_difference(expected['before'], changed['before']) is not None:
                    continue
                equal(expected['batch'], changed['batch'], 'control independent verified B ' + defect)
                if defect == 'B3':
                    target = verified[index].get('cumulative')
                    wrong = changed.get('cumulative')
                    if target is None or wrong is None:
                        continue
                    def pending(summary):
                        return next(row['ns'] for row in summary['rows'] if row['class'] == 'pending')
                    intended = ('OPEN_STORE_FRAGMENT' not in target['labels'] and
                        'OPEN_STORE_FRAGMENT' in wrong['labels'] and pending(wrong) > pending(target))
                    if not intended:
                        continue
                    equal(expected['actual'], changed['actual'], 'B3 complete replay unaffected')
                    equal(verified[index]['cumulative_segments'], changed['cumulative_segments'],
                          'B3 complete live segments unaffected')
                    killed = label + ':' + str(index)
                    decision = mutants.semantic_decision('RANDOM_DEFECT_CONTROL B3',
                        'independent_F_live_summary_pending_and_labels', executed=True,
                        reached=changed['mutant_reached'], expected_witness=killed, actual_witness=killed,
                        baseline_equal=True, different=first_difference(target, wrong) is not None,
                        intended_difference=intended)
                    break
                before = [i['value'] for i in expected['actual'] if i['tag'] == (7 if defect == 'B1' else 6)]
                after = [i['value'] for i in changed['actual'] if i['tag'] == (7 if defect == 'B1' else 6)]
                if first_difference(before, after) is None:
                    continue
                if defect == 'B1':
                    # The exact stamped completion becomes unattributed.
                    from collections import Counter
                    def categories(items):
                        return Counter((v['category'], v['stamp'], v['word']) for v in items)
                    removed = categories(before)-categories(after)
                    added = categories(after)-categories(before)
                    intended = any(cat == 'completed_waits' and
                        added[('unattributed_completions', stamp, word)] == amount
                        for (cat, stamp, word), amount in removed.items())
                else:
                    # The same segment loses its extended right edge.
                    by_start = {tuple(v['interval'])[0]: v for v in after}
                    intended = any(v['interval'][0] in by_start and
                        by_start[v['interval'][0]]['interval'][1] < v['interval'][1] for v in before)
                if intended and changed['project_mismatch']:
                    killed = label + ':' + str(index)
                    decision = mutants.semantic_decision('RANDOM_DEFECT_CONTROL ' + defect,
                        'completed_waits_category' if defect == 'B1' else 'extended_segment_end',
                        executed=True, reached=changed['mutant_reached'],
                        expected_witness=killed, actual_witness=label + ':' + str(index),
                        baseline_equal=first_difference(expected['batch'], changed['batch']) is None,
                        different=first_difference(before, after) is not None, intended_difference=intended)
                    break
            if killed:
                break
        if killed is None:
            raise AssertionError('RANDOM_DEFECT_CONTROL ' + defect + ' SURVIVED')
        print(decision + ' witness=' + killed +
              ' execution=OK source=random_composition fresh_B_and_independent=equal', flush=True)


def work_control(jobs, binary):
    ranked = sorted(jobs, key=lambda job: max((sum(m['work'])/m['bound']
        for m in job[2]['measurements'] if m['route'] == 'READY'), default=0), reverse=True)
    for label, packet, clean, _ in ranked:
        if not any(m['route'] == 'READY' for m in clean['measurements']):
            continue
        actual = execute(binary, packet)
        equal(0, actual['used'], 'append work control cleanup')
        expected = json.loads(zlib.decompress(clean['numerical']))
        observed = [{k: step[k] for k in RESULT_FIELDS if k in step} for step in actual['steps']]
        equal(expected, observed, 'append work control complete independent-verified objects')
        altered = []
        for m, old, step in zip(clean['measurements'], clean['steps'], actual['steps']):
            equal(old['before'], step['before'], 'append work control trusted input')
            equal(old['batch'], step['batch'], 'append work control fresh B')
            equal(old['range_keys'], step['range_keys'], 'append work control independent range closure')
            equal(0, step['range_diffs'], 'append work control complete range')
            equal(0, step['range_invalid'], 'append work control range membership')
            equal(0, step['project_mismatch'], 'append work control project')
            equal(False, step['comparison_audit_mismatch'], 'append work control comparison audit')
            altered.append(dict(m, work=step['work'],
                bound=128*(m['d']+m['t']+1)*cases.logarithm(m['n']+2)+8*step['work'][2]))
        witness = next((i for i, m in enumerate(altered) if m['route'] == 'READY'
                        and sum(m['work']) > m['bound']), None)
        if witness is None:
            continue
        row = altered[witness]
        print(mutants.counter_decision('CONTROL-append-write-fragments', altered,
            cases.append_work_assertion, 'APPEND_WORK', executed=True,
            reached=actual['steps'][witness]['mutant_reached'], numerical_equal=True,
            expected_witness=row['label'], actual_witness=label+':'+str(witness)) +
            ' witness=' + row['label'] + ' work=' + str(sum(row['work'])) +
            ' bound=' + str(row['bound']) + ' complete_objects=equal', flush=True)
        return
    raise AssertionError('CONTROL-append-write-fragments SURVIVED')


def range_control(jobs, binary):
    """A shared candidate/B omission must fail the separate set oracle."""
    for label, packet, clean, _ in jobs:
        actual = execute(binary, packet)
        equal(0, actual['used'], 'range control cleanup')
        expected = json.loads(zlib.decompress(clean['numerical']))
        observed = [{k: step[k] for k in RESULT_FIELDS if k in step} for step in actual['steps']]
        equal(expected, observed, 'range control complete independent W/A and numerical objects')
        for index, (old, step) in enumerate(zip(clean['steps'], actual['steps'])):
            equal(old['before'], step['before'], 'range control trusted input')
            equal(old['batch'], step['batch'], 'range control fresh full B')
            if old['range_keys'] == step['range_keys'] or step['range_diffs']:
                continue
            if not step['query_mutant_reached']:
                raise AssertionError('range control unrelated or unreached difference')
            equal(0, step['range_invalid'], 'range control original ordering and IDs')
            print('RANDOM_RANGE_CONTROL KILLED assertion=independent_dependency_closure witness=' +
                  label+':'+str(index)+' execution=OK complete_W_A_and_figures=equal shared_B_omission=true', flush=True)
            return
    raise AssertionError('independent range closure control SURVIVED')
