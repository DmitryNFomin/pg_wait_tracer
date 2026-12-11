"""Reduced qualification witnesses for unfinished scale shapes."""
import json
import tempfile
import os
from pipeline_p6 import mutants
from pathlib import Path
from pipeline_p0.oracle import Frozen, References
from pipeline_p0.protocol import equal
from pipeline_p6 import rig, cases, random_append, audited_coverage as coverage
import random


@rig.isolated_references
def indexed_geometry(args, masks):
    """Check the closed scale formula against independent F on two block counts."""
    frozen = Frozen(Path(__file__).resolve().parents[2], args)
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-index-geometry-') as name:
        refs = References(frozen.copy_tree(Path(name)/'expected', readonly=True))
        for n in (100, 102):
            refs.clear()
            records = []
            for i in range(n):
                ts = 6*(i//2)+(4 if i%2 else 2) if masks else 3*i+2
                records.append(dict(kind=68 if masks and i%2 else 20,
                    pid=7, seq=i+1, flags=16 if i else 24, ts=ts,
                    end=ts+(1 if masks else 3), val=1 if masks and i%2 else coverage.WORD))
            W = 60000000010+3*n
            records.append(dict(kind=20, pid=7, seq=n+1, flags=16,
                ts=W+2, end=W+3, val=coverage.WORD))
            fixture = dict(id='indexed-geometry', pid=7, lifetime=0, records=records,
                states=[dict(W=W, Sc=W, finished=False, selected=list(range(n))),
                    dict(W=W+10, Sc=W+10, finished=False, selected=list(range(n+1))),
                    dict(W=W+11, Sc=W+10, finished=True, selected=list(range(n+1)))])
            key, models = random_append.regression_models(refs, fixture)
            for trailing, window in ((False, [0,W+10]), (True, [W+10-60000000000,W+10])):
                projected, _ = refs.F.project(models[1], window, 'indexed-geometry', 0)
                target = dict(next(t for t in projected if (t['pid'],t['lifetime_index']) == key))
                target.pop('segments')
                formula = cases.mask_scale_answer(n, trailing) if masks else cases.append_scale_answer(n, trailing, touching=True)
                equal(target, formula, 'independent F indexed scale geometry')
        frozen.verify_unchanged()
    print('INDEX_GEOMETRY PASS shape='+('masks_snapshots' if masks else 'touching_calls')+
          ' counts=100,102 oracle=independent_F complete_cumulative_and_trailing=equal', flush=True)


@rig.isolated_references
def batch_geometry(args, loss=False):
    frozen = Frozen(Path(__file__).resolve().parents[2], args)
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-horizon-geometry-') as name:
        refs = References(frozen.copy_tree(Path(name)/'expected', readonly=True))
        for n in ((100,104) if loss else (100,102)):
            refs.clear()
            if loss:
                records = []
                for i in range(n):
                    ts = 3*i+2
                    records.append(coverage.point(61 if i%4==2 else 1,ts,i+1,
                        coverage.WORD if i%4==1 else 1 if i%4==2 else 0,
                        ts+1 if i%4==2 else 4096))
            else:
                records = [coverage.store(1,1)]+[coverage.failure(3,2*i+1,i+1) for i in range(1,n+1)]
            records[0]['flags'] = 24
            W = 60000000010+3*n
            rounds = 3 if loss else 1
            if loss:
                records += [coverage.point(61,W+2+10*j,n+j+1,1,W+3+10*j) for j in range(3)]
            states = [dict(W=W+10*j,Sc=W+10*j,finished=False,selected=list(range(n+j)))
                      for j in range(rounds+1)]
            end = W+10*rounds
            states.append(dict(W=end+1,Sc=end,finished=True,selected=list(range(n+rounds))))
            fixture = dict(id='batch-geometry',pid=7,lifetime=0,records=records,states=states)
            key, models = random_append.regression_models(refs, fixture)
            for before, after in zip(models[:rounds],models[1:rounds+1]):
                equal({'kind61' if loss else 'O1_only_old_h'},cases.append_departures(before,after,key),
                      'batch scale has the exact independent B dependency')
            for trailing, window in ((False,[0,end]),(True,[end-60000000000,end])):
                projected, _ = refs.F.project(models[-2],window,'batch-geometry',0)
                target = dict(next(t for t in projected if (t['pid'],t['lifetime_index']) == key))
                target.pop('segments')
                expected = cases.loss_scale_answer(n,trailing) if loss else cases.horizon_scale_answer(n,trailing)
                equal(target,expected,'independent F batch scale formula')
        frozen.verify_unchanged()
    print(('LOSS_GEOMETRY PASS counts=100,104 exact_B_dependency=kind61 rounds=3' if loss else
           'HORIZON_GEOMETRY PASS counts=100,102 exact_B_dependency=O1_only_old_h')+
          ' complete_cumulative_and_trailing=independent_F',flush=True)


def raw_index_audit(binary, refs, p3):
    """Ignored raw evidence isolates ordinal-index and page-fragment work."""
    n = 6000
    stamps = list(range(10, 10+n));random.Random(202612026).shuffle(stamps)
    seed = dict(kind=1, pid=7, seq=1, flags=24, ts=1, end=4096)
    records = [seed]+[dict(kind=2, pid=7, seq=0, flags=0, ts=t, end=8192) for t in stamps]
    W = 10+n
    def fixture(name, selected_records):
        return dict(id=name, pid=7, lifetime=0, records=selected_records, states=[
            dict(W=2, Sc=2, finished=False, selected=[0]),
            dict(W=W, Sc=W, finished=False, selected=list(range(len(selected_records)))),
            dict(W=W+1, Sc=W, finished=True, selected=list(range(len(selected_records))))])
    objects = []
    for f in (fixture('raw-index-without-drivers', [seed]), fixture('raw-only-shuffled-ordinals', records)):
        refs.clear()
        key, models = random_append.regression_models(refs, f)
        windows, packet = random_append.packet_for(key, models, 1 << 40,
            [[0, 2**64-1], [0, 2], [0, W], [W-1, W], [1, 3]])
        answer = random_append.execute(binary, packet)
        measured, full = random_append.check_history(p3, refs, key, models, windows,
            answer, 1 << 40, f['id'])
        cases.append_route_assertion(measured);cases.append_work_assertion(measured)
        cases.full_replay_assertion(full);cases.full_audit_assertion(full)
        objects.append([{k:s[k] for k in random_append.RESULT_FIELDS if k in s} for s in answer['steps']])
        if len(f['records']) == 1:
            print('RAW_INDEX_INPUT_REMOVAL drivers=gone index_entries=0 complete_independent_W_A_F_B=equal', flush=True)
        else:
            for sample in full:
                print('RAW_INDEX_AUDIT_SAMPLE '+json.dumps(dict(sample, work=sum(sample['audit']),
                    bound=cases.full_audit_bound(sample)), sort_keys=True), flush=True)
    equal(objects[0], objects[1], 'ignored raw input removal preserves every numerical object')
    print('RAW_INDEX_AUDIT PASS raw_records=6001 shuffled_ordinals=6000 page_fragment_and_descriptor_work=counted '
          'complete_independent_W_A_F_B=equal append_work=bounded', flush=True)


def dense_pair_fixture(n, cow=False, remove=False):
    records = ([coverage.store(1,1)] if cow else [])
    for i in range(n if remove else 2*n):
        records.append(coverage.point(68,10,len(records)+1,1,11,pre0=i,pre1=i))
    records[0]['flags']=24
    old = n+int(cow)
    if cow:
        states=[dict(W=2,Sc=2,finished=False,selected=[0]),
                dict(W=12,Sc=12,finished=False,selected=list(range(old)))]
        W=13
    else:
        states=[dict(W=20,Sc=20,finished=False,selected=list(range(old)))];W=21
    states += [dict(W=W,Sc=W,finished=False,selected=list(range(len(records)))),
               dict(W=W+1,Sc=W,finished=True,selected=list(range(len(records))))]
    return dict(id='dense-'+('COW' if cow else 'B')+('-removed' if remove else ''),
                pid=7,lifetime=0,records=records,states=states)


def dense_pair_audit(work,binary,refs,p3,build,controls):
    for cow,n in ((False,128),(True,256)):
        for remove in (True,False):
            refs.clear()
            fixture=dense_pair_fixture(n,cow,remove)
            key,models=random_append.regression_models(refs,fixture)
            windows,packet=random_append.packet_for(key,models,1<<40,
                [[0,2**64-1],[0,models[-2]['stop']],[9,12],[11,12]])
            answer=random_append.execute(binary,packet)
            measured,full=random_append.check_history(p3,refs,key,models,windows,answer,1<<40,fixture['id'])
            cases.append_work_assertion(measured);cases.full_replay_assertion(full);cases.full_audit_assertion(full)
            if not remove:
                step=int(cow)
                equal('NEEDS_BATCH',answer['steps'][step]['route'],'late raw pair comparison uses B')
                equal('outside_append_cut',answer['steps'][step]['route_reason'],'late raw outside strict append premise')
            for sample in full:
                print('DENSE_PAIR_AUDIT_SAMPLE '+json.dumps(dict(sample,work=sum(sample['audit']),
                    bound=cases.full_audit_bound(sample),lookup_bound=cases.direct_lookup_bound(sample)),sort_keys=True),flush=True)
            if remove:
                equal(0,sum(s['direct']['D'] for s in full),'removed direct horizon lookup drivers')
                print('DENSE_PAIR_INPUT_REMOVAL '+fixture['id']+' direct_lookup_drivers=gone independent_W_A_F_B=equal',flush=True)
            elif cow and controls:
                omitted=[dict(s,direct={}) for s in full]
                print(mutants.counter_decision('CONTROL-omitted-direct-lookup-term',omitted,
                    cases.full_audit_assertion,'FULL_AUDIT',executed=True,
                    reached=any(s['direct']['C'] and s['direct']['D'] for s in full),numerical_equal=True,
                    expected_witness=fixture['id'],actual_witness=fixture['id']),flush=True)
            elif controls:
                definition=mutants.LINEAR_HORIZON_LOOKUP
                source=(Path(__file__).resolve().parents[2]/'src/core/pure_life.c').read_text()
                equal(1,source.count(definition['before']),'linear horizon lookup control unique anchor')
                directory=work/definition['name'];directory.mkdir()
                path=directory/'pure_life.c';path.write_text(source.replace(definition['before'],definition['after']))
                changed_binary=build(directory,os.environ.get('CC') or 'clang',life_source=path)
                wrong=random_append.execute(changed_binary,packet)
                _,changed=random_append.check_history(p3,refs,key,models,windows,wrong,1<<40,fixture['id'])
                for left,right in zip(answer['steps'],wrong['steps']):
                    for field in random_append.RESULT_FIELDS:
                        if field in left:
                            equal(left[field],right[field],'linear lookup complete objects '+field)
                print(mutants.counter_decision(definition['name'],changed,cases.full_audit_assertion,
                    'FULL_AUDIT',executed=True,reached=wrong['steps'][0]['audit_mutant_reached'],numerical_equal=True,
                    expected_witness=fixture['id'],actual_witness=fixture['id'])+
                    ' complete_independent_W_A_F_B=equal',flush=True)
    print('DENSE_PAIR_AUDIT PASS B=128 COW=256 direct_lookup_term=input_derived '
          'replay_bound=unchanged no_ordinary_append_exemption=PASS',flush=True)


@rig.isolated_references
def horizon_audit(work, binary, args, p3, build):
    root = Path(__file__).resolve().parents[2]
    frozen = Frozen(root, args)
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-horizon-oracle-') as name:
        refs = References(frozen.copy_tree(Path(name)/'expected', readonly=True))
        records = [coverage.store(1, 1)] + [coverage.failure(3, 10+i*2, i+2) for i in range(101)]
        actual = coverage.fixture('horizon-only-long-prefix', records, [209, 211], 212)
        removal = coverage.removed(actual, lambda r: r['kind'] == 60, 'horizon-without-drivers')
        for fixture in (removal, actual):
            refs.clear()
            key, models = random_append.regression_models(refs, fixture)
            windows, packet = random_append.packet_for(key, models, 1 << 40)
            answer = random_append.execute(binary, packet)
            measured, full = random_append.check_history(p3, refs, key, models, windows,
                                                        answer, 1 << 40, fixture['id'])
            cases.append_work_assertion(measured)
            cases.full_replay_assertion(full)
            if fixture is removal:
                cases.full_audit_assertion(full)
                equal('READY', answer['steps'][0]['route'], 'removed O1 horizon driver is an empty move')
                print('HORIZON_INPUT_REMOVAL PASS horizon_driver=gone complete_independent_and_B=equal replay_and_audit_work=bounded', flush=True)
            else:
                equal('O1_only_old_h', answer['steps'][0]['route_reason'], 'real O1-only horizon dependency uses B')
                print('HORIZON_NUMERICS PASS records=' + str(len(records)) + ' complete_independent_W_A_F_B=equal', flush=True)
                print('HORIZON_REPLAY_WORK PASS bound=3Z+8P+64', flush=True)
                for sample in full:
                    print('HORIZON_AUDIT_SAMPLE ' + json.dumps(dict(sample, work=sum(sample['audit']),
                        bound=cases.full_audit_bound(sample)), sort_keys=True), flush=True)
                frozen.verify_unchanged()
                cases.full_audit_assertion(full)
                print('HORIZON_AUDIT_WORK PASS bound=3Z+8P+3R+15I+4Q+64+J raw_walk=retained', flush=True)
        frozen.verify_unchanged()

        if args.controls:
            definition = mutants.RAW_AUDIT_RESCAN
            source = (root/'src/core/pure_life.c').read_text()
            equal(1, source.count(definition['before']), 'raw audit control unique anchor')
            directory = work/definition['name'];directory.mkdir()
            path = directory/'pure_life.c'
            path.write_text(source.replace(definition['before'], definition['after']))
            mutant = build(directory, os.environ.get('CC') or 'clang', life_source=path)
            altered = random_append.execute(mutant, packet)
            _, changed = random_append.check_history(p3, refs, key, models, windows,
                                                     altered, 1 << 40, fixture['id'])
            for left, right in zip(answer['steps'], altered['steps']):
                for field in ('before', 'trusted_again', 'actual', 'batch', 'accounting',
                              'comparison', 'cumulative', 'cumulative_segments',
                              'trailing', 'trailing_segments', 'range_keys'):
                    if field in left:
                        equal(left[field], right[field], 'quadratic raw audit complete objects '+field)
            for sample in changed:
                print('HORIZON_QUADRATIC_SAMPLE work='+str(sum(sample['audit']))+
                      ' bound='+str(cases.full_audit_bound(sample)), flush=True)
            print(mutants.counter_decision(definition['name'], changed,
                cases.full_audit_assertion, 'FULL_AUDIT', executed=True,
                reached=all(s['audit'][6] > sum(s['R']) for s in changed),
                numerical_equal=True, expected_witness=fixture['id'], actual_witness=fixture['id'])+
                ' complete_independent_and_B=equal', flush=True)
            frozen.verify_unchanged()
        raw_index_audit(binary, refs, p3)
        dense_pair_audit(work,binary,refs,p3,build,args.controls)
        frozen.verify_unchanged()
