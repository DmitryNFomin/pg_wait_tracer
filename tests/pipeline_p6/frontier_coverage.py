"""Result-derived normal/exception/removal witnesses for the corrected frontier.

Every predicate below inspects a complete, independently verified C result.
Input removal keeps the cut schedule and renumbers only positive sequences.
Neither row reach bits nor an upstream refusal count as coverage.
"""
import copy
import hashlib
import json
import tempfile
from pathlib import Path
from pipeline_p0 import derived
from pipeline_p0.oracle import Frozen, References
from pipeline_p0.protocol import equal, InfrastructureError
from pipeline_p6 import rig, random_append, cases, audited_coverage as c

W = c.WORD
point, store, failure = c.point, c.store, c.failure


def history(name, records, cuts=None, stop=None):
    if cuts is None:
        cuts = sorted({derived.stamp(r)+1 for r in records})
    return c.fixture('matrix-'+name, records, cuts, stop)


def without(fixture, predicate, name):
    return c.removed(fixture, predicate, 'matrix-remove-'+name)


def values(result, tag, boundary=None):
    selected = result['prepared'].values() if boundary is None else [result['prepared'].get(boundary, [])]
    return [item['value'] for items in selected for item in items if item['tag'] == tag]


def obs(result, predicate):
    return any(predicate(o) for o in values(result, 1))


def count(result, category, stamp=None):
    return any(v['category'] == category and (stamp is None or v['stamp'] == stamp)
               for v in values(result, 7))


def segment(result, predicate):
    return any(predicate(v) for v in values(result, 6))


def live(result, predicate):
    return any(predicate(s) for step in result['steps'].values()
               for key in ('cumulative', 'trailing') if (s := step.get(key)) is not None)


def query(result, predicate):
    return any(predicate(a, life) for step in [list(result['steps'].values())[-1]]
               for a in step['accounting'] if a['status'] == 'OK' for life in a['lifetimes'])


def reason(result, name):
    return live(result, lambda s: any(name in r['scheduler']['reasons'] for r in s['rows']))


def inventory():
    """Each row has two rule outcomes and an input-removal of its normal feature."""
    seed = store(1, 1)
    calls = history('calls', [seed, point(20, 10, 2, W, 20), point(20, 30, 3, W, 40)])
    zero = history('zero-call', [seed, point(20, 10, 2, W, 10), store(30, 3)])
    points = history('points', [seed, point(32, 10, 2, W), store(30, 3)])
    bounded = history('bounded', [seed, point(66, 10, 2, W, 20, flags=48), store(30, 3)])
    unknown = history('unknown', [seed, point(20, 10, 2, 0, 20, flags=272), store(30, 3)])
    bound_unknown = history('bounded-unknown', [seed, point(66, 10, 2, 0, 20, flags=304), store(30, 3)])
    retries = history('retry', [seed, point(20, 10, 2, W, 20), point(30, 20, 3),
                      point(20, 30, 4, W, 40), point(30, 40, 5), point(20, 50, 6, W, 60)])
    mismatch = copy.deepcopy(retries);mismatch['id'] += '-different-word';mismatch['records'][3]['val'] = W+1
    transparent = history('transparent', [seed, point(20, 10, 2, W, 20), point(30, 20, 3),
                          failure(1, 25, 4), point(32, 30, 5, W)])
    nontransparent = history('nontransparent', [seed, point(20, 10, 2, W, 20), point(30, 20, 3),
                             store(25, 4), point(32, 30, 5, W)])
    triple = history('triple', [seed, point(66, 10, 2, W, 20, flags=48), point(30, 20, 3), point(32, 30, 4, W), store(40, 5)])
    no_triple = copy.deepcopy(triple);no_triple['id'] += '-mismatch';no_triple['records'][3]['val'] = W+1
    reads = history('read-anchor', [point(20,1,1,W,2), point(62, 5, 2, 0, 10), store(20, 3, W), store(30, 4)])
    same_read = copy.deepcopy(reads);same_read['id'] += '-same-word';same_read['records'][1].update(kind=63, val=W)
    closed = history('store-close', [seed, store(10, 2, W), store(30, 3)])
    barrier = history('store-barrier', [seed, store(10, 2, W), failure(4, 20, 3), store(30, 4)])
    exiting = history('store-exit', [seed, store(10, 2, W), point(50, 20, 3, 1)], [2, 11, 21, 31], 32)
    stopped = history('store-stop', [seed, store(10, 2, W)], [2, 11, 21, 31], 32)
    loss = history('loss-known', [seed, store(100, 2, W), store(150, 3), point(61, 150, 4, 1, 300), store(320, 5)],
                   [2, 101, 151, 301, 321])
    loss_unknown = history('loss-unknown', [store(100, 1, W), store(150, 2), point(61, 150, 3, 1, 300), store(320, 4)],
                           [101, 151, 301, 321])
    overlap = history('call-overlap', [seed, point(20, 10, 2, W, 20), point(20, 15, 3, W, 25)], [2, 26])
    touching = history('call-touch', [seed, point(20, 10, 2, W, 20), point(20, 20, 3, W, 25)], [2, 26])
    store_overlap = history('store-call-overlap', [seed, store(10, 2, W), point(20, 15, 3, W, 20), store(30, 4)])
    store_touch = history('store-call-touch', [seed, store(10, 2, W), store(15, 3), point(20, 15, 4, W, 20)])
    unmatched = history('unmatched-exit', [seed, point(20, 5, 2, W, 10), point(67, 20, 3, 232), store(30, 4)])
    first67 = history('first-unmatched-exit', [point(67, 20, 1, 232), store(30, 2)])
    unique = history('unique-failure', [seed, failure(1, 10, 2), point(20, 10, 3, W, 10, flags=144), store(30, 4)])
    multiple = history('second-outcome', [seed, failure(1, 10, 2), point(20, 10, 3, W, 10, flags=144),
                       point(62, 10, 4, 0, 20), store(30, 5)])
    masked = history('masked-completion', [seed, failure(4, 10, 2), point(20, 20, 3, W, 25), store(30, 4)])
    masked0 = history('empty-masked-completion', [seed, failure(4, 10, 2), point(20, 20, 3, W, 20), store(30, 4)])
    horizon = history('transient-h', [store(50, 1), failure(3, 100, 2), store(200, 3, pre0=10, slp0=20),
                       store(300, 4, pre0=10, slp0=20)], [51, 101, 201, 301])
    genuine = history('genuine-h', [store(50, 1), store(100, 2), store(200, 3, pre0=10, slp0=20),
                       store(300, 4, pre0=10, slp0=20)], [51, 101, 201, 301])
    snapshots = history('conflicting-pairs', [seed, point(20, 10, 2, W, 20),
                        point(20, 20, 3, W, 25, pre0=1, pre1=1), store(30, 4)])
    duplicate = copy.deepcopy(snapshots);duplicate['id'] += '-duplicate';duplicate['records'][2].update(pre0=0, pre1=0)
    silent = history('silent-movement', [seed, point(20, 10, 2, W, 20)], [2, 21, 25, 31], 32)
    no_silent = copy.deepcopy(silent);no_silent['id'] += '-no-empty-cut';no_silent['states'] = [s for s in no_silent['states'] if s['W'] not in (25, 31)]
    open_call = history('actual-open-call', [seed, point(53, 10, 2, W, 40, flags=2096)], [2], 40)
    open_unknown = history('actual-open-unknown', [seed, point(54, 10, 2, 0, 40, flags=2352)], [2], 40)

    rows = []
    def add(row, normal, exception, removed, feature, outcome, description):
        rows.append((row, normal, exception, removed, feature, outcome, description))
    call_feature = lambda r: obs(r, lambda o: o['timing_source']=='kernel_call' and o['kind']=='completed_kernel_call')
    store_anchor = lambda r: obs(r, lambda o: o['timing_source']=='store_probe' and o['observed_at']==20 and o['start']==20 and 2 in o['source_seqs'])
    retry_feature = lambda r: obs(r, lambda o: o['id']==4 and o['episode']==2)
    retry_source = lambda r: obs(r, lambda o: o['timing_source']=='kernel_call' and 3 in o['source_seqs'] and 'retry' in o['notes'])
    point_retry = lambda r: obs(r, lambda o: o['timing_source']=='kernel_call' and o['observed_at']==10 and 'latch_completion' in o['notes'] and 5 in o['source_seqs'])
    continuation = lambda r: obs(r, lambda o: o['observed_at']==10 and o['source_seqs']==[2,3,4] and 'latch_completion' in o['notes'])
    close_feature = lambda r: obs(r, lambda o: o['timing_source']=='store_probe' and o['observed_at']==10 and o['end']==30 and 3 in o['source_seqs'])
    exit_feature = lambda r: obs(r, lambda o: o['timing_source']=='store_probe' and o['end_upper']==20 and o['end_status']=='unobserved_bounded')
    loss_feature = lambda r: any(s['route_reason']=='kind61' for s in r['steps'].values()) and count(r,'ends_not_observed',150)
    conflict = lambda r: obs(r, lambda o: 'store_call_overlap' in o['notes'])
    overlap_feature = lambda r: any(sum('call_overlap' in o['notes'] for o in c.of_tag(r, boundary, 1))==2 for boundary in r['prepared'])
    raw67 = lambda r: any(i['tag']==2 and i['raw_ordinal'] is not None and i['value']['interval']==[10,20] for items in r['prepared'].values() for i in items)
    silent_feature = lambda r: 25 in r['steps'] and r['models'][21]['process']==r['models'][25]['process'] and segment(r,lambda s:s['interval']==[20,25])
    horizon_feature = lambda r: any(s['route_reason']=='O1_only_old_h' for s in r['steps'].values()) and segment(r,lambda s:s['interval']==[50,200] and s['cpu']==120)
    snapshot_conflict = lambda r: 'SNAPSHOT_CONFLICT' in values(r,9)
    add('W R06', calls, zero, without(calls,lambda x:x['kind']==20,'calls'), call_feature,
        lambda r: obs(r,lambda o:o['kind']=='completed_kernel_call' and o['duration_ns']==0), 'positive and legitimate zero calls')
    add('W R07', unique, multiple, without(unique,lambda x:x['kind']==60,'failure'),
        lambda r: obs(r,lambda o:o['id']==3 and 2 in o['source_seqs']),
        lambda r: obs(r,lambda o:o['observed_at']==10 and o['call_seq'] is not None and 2 not in o['source_seqs']) and count(r,'completed_waits'), 'unique match and second user revoke association')
    add('W R08', reads, same_read, without(reads,lambda x:x['kind']==62,'raw-read'), store_anchor,
        lambda r: obs(r,lambda o:o['timing_source']=='store_probe' and o['observed_at']==20 and o['start'] is None), 'raw 62 anchor and equal-word non-anchor')
    add('W R09', bounded, bound_unknown, without(bounded,lambda x:x['kind']==66,'bounded'),
        lambda r: obs(r,lambda o:o['kind']=='end_not_observed' and o['end'] is None and o['end_upper']==20),
        lambda r: obs(r,lambda o:o['kind']=='end_not_observed' and o['word']=='unknown' and o['end_upper']==20), 'bounded known and unknown words retain upper bound')
    add('W R10', open_call, open_unknown, without(open_call,lambda x:x['kind']==53,'open-call'),
        lambda r: obs(r,lambda o:o['timing_source']=='kernel_call' and o['kind']=='open_at_stop' and o['end'] is None),
        lambda r: obs(r,lambda o:o['timing_source']=='kernel_call' and o['kind']=='open_at_stop' and o['word']=='unknown'), 'actual finish is not a return')
    add('W R11', retries, mismatch, without(retries,lambda x:x['kind']==30,'episode'), retry_feature,
        lambda r: obs(r,lambda o:o['id']==4 and o['episode']==4), 'ancient episode identity and word mismatch')
    add('W R12', retries, mismatch, without(retries,lambda x:x['kind']==30,'retry-source'), retry_source,
        lambda r: obs(r,lambda o:o['id']==4 and o['episode']==4), 'retry source annotations and mismatch break')
    add('W R13', transparent, nontransparent, without(transparent,lambda x:x['kind']==30,'nearest-retry'), point_retry,
        lambda r: obs(r,lambda o:o['kind']=='point' and o['observed_at']==30 and o['no_kernel_wait']), 'transparent failure and nontransparent predecessor')
    add('W R14', triple, no_triple, without(triple,lambda x:x['kind']==32,'triple'), continuation,
        lambda r: obs(r,lambda o:o['kind']=='point' and o['observed_at']==30), 'exact triple and differing-word point')
    add('W R15', reads, same_read, without(reads,lambda x:x['kind']==62,'first-store-anchor'), store_anchor,
        lambda r: obs(r,lambda o:o['timing_source']=='store_probe' and o['observed_at']==20 and o['start'] is None), 'retained first-store start and unknown-start exception')
    add('W R16', closed, barrier, without(closed,lambda x:x['kind']==1 and x['ts']==30,'close-source'), close_feature,
        lambda r: obs(r,lambda o:o['observed_at']==10 and o['end_status']=='unobserved' and o['end'] is None), 'observed store closure and hook-4 interruption')
    add('W R17', exiting, stopped, without(exiting,lambda x:x['kind']==50,'exit'), exit_feature,
        lambda r: obs(r,lambda o:o['timing_source']=='store_probe' and o['kind']=='open_at_stop' and o['end'] is None), 'exit upper bound and silent actual stop')
    add('W R18', loss, loss_unknown, without(loss,lambda x:x['kind']==61,'loss'), loss_feature,
        lambda r: loss_feature(r) and r['steps'][301]['comparison']['preserved'], 'kind-61 full replacement with known and unknown start')
    add('W R19', store_overlap, store_touch, without(store_overlap,lambda x:x['kind']==20,'store-conflict'), conflict,
        lambda r: not conflict(r) and obs(r,lambda o:o['timing_source']=='kernel_call' and o['ownership']=='kernel'), 'strict store overlap and touching supports')
    add('W R20', overlap, touching, without(overlap,lambda x:x['seq']==3,'call-conflict'), overlap_feature,
        lambda r: not overlap_feature(r) and sum(o['ownership']=='kernel' for o in values(r,1))>=2, 'symmetric call overlap and touching supports')
    add('W R21', unmatched, first67, without(unmatched,lambda x:x['kind']==67,'accounting-only'), raw67,
        lambda r: any(v['interval']==[20,20] for v in values(r,2)), 'accounting-only predecessor extent and first unmatched exit')
    add('W R22', silent, exiting, no_silent, silent_feature,
        lambda r: any(v['boundary']==20 for v in values(r,0)), 'silent extension and exit-bounded envelope')
    add('A R05', silent, exiting, no_silent,
        lambda r: silent_feature(r) and any(v['boundary']==25 for v in values(r,0)),
        lambda r: any(v['boundary']==20 for v in values(r,0)), 'silent b advance and finite exit')
    # Query features are removed from the query input, preserving all evidence.
    exterior = copy.deepcopy(calls);exterior['id']+='-exterior';exterior['windows']=[[0,50]]
    interior = copy.deepcopy(calls);interior['id']+='-interior';interior['windows']=[[10,20]]
    cut = copy.deepcopy(calls);cut['id']+='-cut';cut['windows']=[[11,19]]
    add('A R06', exterior, cut, interior,
        lambda r: query(r,lambda a,l:l['coverage']['outside_envelope_ns']>0),
        lambda r: query(r,lambda a,l:l['coverage']['outside_envelope_ns']==0 and l['coverage']['window_ns']==8), 'exterior and interior window geometry')
    add('A R07', unmatched, first67, without(unmatched,lambda x:x['kind']==67,'67-support'), raw67,
        lambda r: any(v['interval']==[20,20] for v in values(r,2)), '67 predecessor and no predecessor')
    add('A R08', masked, masked0, without(masked,lambda x:x['kind']==60,'mask'),
        lambda r: count(r,'unattributed_completions',25) and bool(values(r,3)),
        lambda r: count(r,'completed_waits',20) and bool(values(r,3)), 'whole original mask and zero-length exception')
    add('A R09', closed, store_overlap, without(closed,lambda x:x['kind']==1 and x['val']==W,'store-support'),
        lambda r: segment(r,lambda s:s['interval']==[10,30] and s['class']=='named_wait'),
        lambda r: segment(r,lambda s:s['class']=='ownership_not_established'), 'whole store support and conflict remainders')
    add('A R10', horizon, genuine, without(horizon,lambda x:x['kind']==60,'transient-h'), horizon_feature,
        lambda r: not horizon_feature(r) and any(v[0]==100 for v in values(r,4)), 'O1-only removal and genuine boundary retention')
    add('A R11', snapshots, duplicate, without(snapshots,lambda x:x['kind']==20 and x['ts']==20,'distinct-pair'), snapshot_conflict,
        lambda r: not snapshot_conflict(r) and any(v[0]==20 for v in values(r,5)), 'distinct conflicting and duplicate equal pairs')
    wake_positive = copy.deepcopy(calls);wake_positive['id']+='-positive-wake';wake_positive['run_records']=[dict(kind=73,flags=16,end=1)]
    wake_absent = copy.deepcopy(calls);wake_absent['id']+='-absent-wake';wake_absent['run_records']=[]
    add('A R12', wake_positive, wake_absent, calls,
        lambda r: query(r,lambda a,l:a['missing_wake']['state']=='positive'),
        lambda r: query(r,lambda a,l:a['missing_wake']['state']=='absent'), 'actual positive and absent wake withhold triples; live synthetic zero')
    add('A R13', snapshots, duplicate, without(snapshots,lambda x:x['kind']==20 and x['ts']==20,'snapshot-adjacency'), lambda r: snapshot_conflict(r) and reason(r,'SNAPSHOT_CONFLICT'),
        lambda r: not snapshot_conflict(r) and segment(r,lambda s:not s['reasons']), 'conflicted and unique snapshot adjacency')
    add('A R14', cut, interior, interior,
        lambda r: query(r,lambda a,l:any('WINDOW_CUT' in x['scheduler']['reasons'] for x in l['classes'] if isinstance(x,dict) and 'scheduler' in x)),
        lambda r: query(r,lambda a,l:l['coverage']['window_ns']==10), 'cut segment and whole-segment query')
    mixed = copy.deepcopy(calls);mixed['id']+='-mixed-split';mixed['windows']=[[10,35]]
    whole = copy.deepcopy(calls);whole['id']+='-whole-split';whole['windows']=[[10,40]]
    no_cut_call = without(mixed,lambda x:x['kind']==20 and x['ts']==30,'aggregate-cut-call')
    no_cut_call['windows'] = mixed['windows']
    add('A R15', mixed, whole, no_cut_call,
        lambda r: query(r,lambda a,l:any(x['class']=='named_wait' and x['ns']==15 and
            x['scheduler']['split_ns']==10 and x['scheduler']['measured']['on_cpu_ns']==10 and
            x['scheduler']['total']['on_cpu_ns'] is None for x in l['classes'])),
        lambda r: query(r,lambda a,l:any(x['class']=='named_wait' and x['ns']==20 and
            x['scheduler']['total']['on_cpu_ns']==20 for x in l['classes'])),
        'whole plus clipped contributions preserve measured subtotal and withhold total')
    add('A R16', cut, exterior, interior,
        lambda r: query(r,lambda a,l:l['coverage']['window_ns']==8),
        lambda r: query(r,lambda a,l:l['coverage']['outside_envelope_ns']>0), 'arbitrary interior crossing and exterior range')
    add('A R17', masked, masked0, without(masked,lambda x:x['kind']==60,'completion-mask'),
        lambda r: count(r,'unattributed_completions',25), lambda r: count(r,'completed_waits',20), 'positive support masks and legitimate zero count')
    add('A R18', points, triple, without(points,lambda x:x['kind']==32,'point-count'),
        lambda r: count(r,'point_events',10), lambda r: continuation(r) and not count(r,'point_events',30), 'point observed_at and triple-consumed point')
    add('A R19', unknown, bound_unknown, without(unknown,lambda x:x['kind']==20,'unclassified-count'),
        lambda r: count(r,'unclassified_calls',20), lambda r: count(r,'ends_not_observed',20), 'unknown completion and bounded unknown disposition')
    add('A R20', exiting, stopped, without(exiting,lambda x:x['kind']==50,'interruption-count'),
        lambda r: count(r,'ends_not_observed',20), lambda r: count(r,'open_at_stop',32), 'original exit stamp and actual stop open count')
    add('A R21', points, points, without(points,lambda x:x['kind']==32,'count-finality'),
        lambda r: live(r,lambda s:s['counts']['observed']['point_events']==1 and s['counts']['final']['point_events']==0),
        lambda r: live(r,lambda s:s['counts']['final']['point_events']==1), 't=h observed and t<h final')
    outside_qualification = copy.deepcopy(snapshots)
    outside_qualification['id']+='-outside-query';outside_qualification['windows']=[[1,2]]
    outside_duplicate = copy.deepcopy(duplicate)
    outside_duplicate['id']+='-outside-query';outside_duplicate['windows']=[[1,2]]
    add('A R22', outside_qualification, outside_duplicate,
        without(outside_qualification,lambda x:x['kind']==20 and x['ts']==20,'qualification'),
        lambda r: snapshot_conflict(r) and query(r,lambda a,l:'SNAPSHOT_CONFLICT' in l['qualifications']),
        lambda r: not snapshot_conflict(r) and query(r,lambda a,l:'SNAPSHOT_CONFLICT' not in l['qualifications']),
        'whole-lifetime qualification survives an unrelated outside query')
    equal(list(cases.FRONTIER_ROWS), [row[0] for row in rows], 'coverage row inventory')
    return rows


@rig.isolated_references
def suite(work, binary, args, p3):
    frozen = Frozen(Path(__file__).resolve().parents[2], args)
    measured, full, cache = [], [], {}
    digest = hashlib.sha256()
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-matrix-oracle-') as name:
        refs = References(frozen.copy_tree(Path(name)/'expected', readonly=True))
        def run(f):
            canonical = json.dumps(f, sort_keys=True)
            if canonical in cache:
                return cache[canonical]
            refs.clear()
            key, models = random_append.regression_models(refs, f)
            models = [m for m in models if key in m['prepared']]
            if len(models)<2:
                raise InfrastructureError('frontier removal lacks local transition '+f['id'])
            windows, packet = random_append.packet_for(key, models, 1<<40, f.get('windows'))
            answer = random_append.execute(binary, packet)
            m, z = random_append.check_history(p3, refs, key, models, windows, answer, 1<<40, f['id'])
            measured.extend(m);full.extend(z)
            prepared = {models[0]['boundary']: answer['steps'][0]['before']}
            prepared.update({model['boundary']: step['actual'] for model,step in zip(models[1:],answer['steps'])})
            result = dict(fixture=f, prepared=prepared, models={m['boundary']:m for m in models},
                          steps={m['boundary']:s for m,s in zip(models[1:],answer['steps'])})
            digest.update(json.dumps([{k:s[k] for k in random_append.RESULT_FIELDS if k in s}
                                     for s in answer['steps']],sort_keys=True,separators=(',',':')).encode())
            cache[canonical] = result
            return result
        for row, normal, exception, removed, feature, outcome, description in inventory():
            a,b,control = run(normal),run(exception),run(removed)
            equal(True,feature(a),row+' reached normal result: '+description)
            equal(True,outcome(b),row+' reached exception result: '+description)
            equal(False,feature(control),row+' input removal removes intended feature')
            print('FRONTIER_ROW '+row+' normal='+normal['id']+' exception='+exception['id']+
                  ' removal='+removed['id']+' reached_results=PASS complete_independent_W_A_F_B=equal',flush=True)
        frozen.verify_unchanged()
    cases.append_route_assertion(measured);cases.append_work_assertion(measured)
    cases.full_replay_assertion(full);cases.full_audit_assertion(full)
    print('FRONTIER rows=35 uncovered=0 normal=35 exception=35 input_removal=35 histories='+str(len(cache))+
          ' differences=0 hash='+digest.hexdigest(),flush=True)
