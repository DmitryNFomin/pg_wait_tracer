"""Result-derived audited dependency witnesses and input-removal controls.

This is a scoped dependency set, not the complete 35-row coverage gate.
Every retained output, window, live figure and range is independently checked.
"""
import copy
import tempfile
from pathlib import Path
from pipeline_p0 import derived
from pipeline_p0.oracle import Frozen,References
from pipeline_p0.protocol import equal,InfrastructureError
from pipeline_p6 import rig,random_append,cases

WORD=0x05000001


def point(kind,ts,seq,val=0,end=None,**extra):
    value=dict(kind=kind,pid=7,seq=seq,flags=16,ts=ts,end=ts if end is None else end,val=val)
    value.update(extra)
    return value


def store(ts,seq,word=0,**extra):
    return point(1,ts,seq,word,4096,**extra)


def failure(hook,ts,seq):
    return dict(random_append.failure(hook,ts),pid=7,seq=seq)


def fixture(name,records,cuts,finished=None):
    records=copy.deepcopy(records)
    sequence=0
    for record in records:
        if record.get('seq'):
            sequence+=1;record['seq']=sequence
            record['flags']=(record.get('flags',16)&~8)|(8 if sequence==1 else 0)
        if record['kind'] in (1,30,31,32,50,67):
            record['pre1']=record.get('pre0',0);record['slp1']=record.get('slp0',0)
    last=finished if finished is not None else max(derived.stamp(r) for r in records)+2
    states=[dict(W=W,Sc=W,finished=False,selected=[i for i,r in enumerate(records) if derived.stamp(r)<W]) for W in cuts]
    states.append(dict(W=last,Sc=last,finished=True,selected=list(range(len(records)))))
    return dict(id=name,pid=7,lifetime=0,records=records,states=states)


def removed(original,predicate,name):
    # Rebuild dense positive sequences and physical origins from input. Keep
    # the checkpoint schedule, including its legitimate empty-delta cuts.
    return fixture(name,[r for r in original['records'] if not predicate(r)],
                   [s['W'] for s in original['states'] if not s['finished']],original['states'][-1]['W'])


def representations(result,W):
    return result['prepared'][W]


def of_tag(result,W,tag):
    return [i['value'] for i in representations(result,W) if i['tag']==tag]


def observation(result,W,sequence):
    return next(v for v in of_tag(result,W,1) if v['id']==sequence)


def category(result,W,stamp):
    return next(v['category'] for v in of_tag(result,W,7) if v['stamp']==stamp)


def segment(result,W,start,end):
    return next(v for v in of_tag(result,W,6) if v['interval']==[start,end])


def loss_change(result):
    return category(result,301,150)=='ends_not_observed'


def old_h_dependency(result):
    model=result['models'][101]
    h=model['prepared'][(7,0)]['h']
    boundaries={value[0] for value in of_tag(result,101,4)}
    return h not in boundaries and result['steps'][201]['route_reason']=='O1_only_old_h'


def ancient_anchor(result):
    raw=next((r for r in result['fixture']['records'] if r['kind'] in (62,63)),None)
    if raw is None:
        return False
    probe=next(v for v in of_tag(result,220,1) if v['timing_source']=='store_probe')
    return raw['seq'] in probe['source_seqs'] and segment(result,220,95,100)['class']=='outside_wait' and \
        segment(result,261,95,100)['class']=='ownership_not_established' and not result['steps'][261]['comparison']['preserved']


def overlap(result):
    return sum('call_overlap' in o['notes'] for o in of_tag(result,17,1))==2


def second_user(result):
    return 1 in observation(result,11,2)['source_seqs'] and 1 not in observation(result,21,2)['source_seqs']


def zero_in_mask(result):
    supports=[i for i in representations(result,21) if i['tag']==2 and i['observation_id'] is not None]
    masks=of_tag(result,21,3)
    return any(s['value']['interval']==[20,20] and any(a<20<b for a,b in masks) and
               any(c['category']=='completed_waits' and c['stamp']==20 for c in of_tag(result,21,7)) for s in supports)


def extension_chain(result):
    if 30 not in result['steps']:
        return False
    a,b=result['models'][21],result['models'][30]
    pieces=of_tag(result,31,6)
    covered=sum(max(0,min(s['interval'][1],30)-max(s['interval'][0],21)) for s in pieces)
    return result['steps'][21]['route_reason']=='kind61' and a['process']==b['process'] and \
        result['steps'][30]['route']=='READY' and covered==9 and any(s['interval']==[20,30] for s in pieces)


@rig.isolated_references
def suite(work,binary,args,p3):
    root=Path(__file__).resolve().parents[2]
    frozen=Frozen(root,args);measurements=[];full=[];controls=0;covered=set()
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-audit-coverage-') as name:
        refs=References(frozen.copy_tree(Path(name)/'expected',readonly=True))
        def run(f):
            refs.clear()
            key,models=random_append.regression_models(refs,f)
            # Removing the first anchor can remove a lifetime's earliest
            # selected state. Start its local machine when that lifetime exists.
            models=[m for m in models if key in m['prepared']]
            if len(models)<2:
                raise InfrastructureError('coverage input lacks a retained transition '+f['id'])
            windows,packet=random_append.packet_for(key,models,1<<40)
            answer=random_append.execute(binary,packet)
            m,z=random_append.check_history(p3,refs,key,models,windows,answer,1<<40,f['id'])
            measurements.extend(m);full.extend(z)
            prepared={models[0]['boundary']:answer['steps'][0]['before']}
            prepared.update({model['boundary']:step['actual'] for model,step in zip(models[1:],answer['steps'])})
            return dict(fixture=f,prepared=prepared,models={m['boundary']:m for m in models},
                        steps={m['boundary']:s for m,s in zip(models[1:],answer['steps'])})
        def removal(name,normal,control,predicate):
            nonlocal controls
            equal(True,predicate(normal),'audit coverage feature '+name)
            equal(False,predicate(control),'audit input removal feature '+name)
            controls+=1
            print('AUDIT_INPUT_REMOVAL class='+name+' feature=gone complete_B_and_independent=equal',flush=True)

        known=fixture('audit-loss-known',[store(90,1),store(100,2,WORD),store(150,3),point(61,150,4,1,300),store(320,5)],
                      [91,101,151,301,321])
        unknown=fixture('audit-loss-unknown',[store(100,1,WORD),store(150,2),point(61,150,3,1,300),store(320,4)],
                        [101,151,301,321])
        a,b=run(known),run(unknown)
        equal(False,a['steps'][301]['comparison']['preserved'],'observed-start kind61 at h changes protected class')
        equal(True,b['steps'][301]['comparison']['preserved'],'unknown-start kind61 at h changes only unpreserved fields')
        for f,result in ((known,a),(unknown,b)):
            equal(None,result['steps'][301]['comparison']['first_direct_ordinal'],'at-h preservation is not an unrelated direct refusal')
            equal('store_wait',observation(result,151,2 if f is known else 1)['kind'],'old fragment really closed at old h')
            removal('kind61-at-h-'+('known' if f is known else 'unknown'),result,run(removed(f,lambda r:r['kind']==61,f['id']+'-no-loss')),loss_change)

        covered.add('kind61-at-h')

        h=fixture('audit-transient-h',[store(50,1),failure(3,100,2),store(200,3,pre0=10,slp0=20),store(300,4,pre0=10,slp0=20)],
                  [51,101,201,301])
        a=run(h);piece=segment(a,201,50,200)
        equal([120,10,20],[piece[k] for k in ('cpu','rq','asleep')],'O1-only old h does not split a genuine scheduler segment')
        removal('transient-h',a,run(removed(h,lambda r:r['kind']==60,'audit-no-transient-h')),old_h_dependency)
        covered.add('transient-h')

        anchor_records=[point(62,95,1,0,100),store(140,2,WORD),point(20,240,3,WORD,260),store(270,4)]
        anchor=fixture('audit-ancient-anchor',anchor_records,[101,141,200,220,261,271])
        a=run(anchor)
        equal(True,ancient_anchor(a),'raw 62 source membership reaches an ancient nonintersecting support')
        same_word=copy.deepcopy(anchor_records);same_word[0].update(kind=63,val=WORD)
        exception=run(fixture('audit-anchor-same-word',same_word,[101,141,200,220,261,271]))
        equal(False,ancient_anchor(exception),'same-word read is not a first-store anchor')
        equal(True,exception['steps'][261]['comparison']['preserved'],'nonparticipating raw support keeps its published class')
        c=run(removed(anchor,lambda r:r['kind']==62,'audit-no-anchor'))
        equal(True,c['steps'][261]['comparison']['preserved'],'removing the old anchor removes the retrospective class change')
        removal('ancient-anchor',a,c,ancient_anchor)
        covered.add('ancient-anchor')

        overlapping=[point(20,1,1,WORD,2),point(20,10,2,WORD,14),point(20,11,3,WORD,16)]
        batch=fixture('audit-overlap-one-batch',overlapping,[3,17])
        a=run(batch)
        equal('NEEDS_BATCH',a['steps'][17]['route'],'admitted same-batch overlap uses B')
        equal(True,a['steps'][17]['comparison']['preserved'],'above-h overlap can be served with uncertainty')
        cross=run(fixture('audit-overlap-two-cuts',overlapping,[3,15,17]))
        equal(False,cross['steps'][17]['comparison']['preserved'],'cross-cut overlap changes a formerly final class')
        equal(True,cross['steps'][17]['comparison']['first_direct_ordinal'] is not None,'cross-cut raw start has the intended direct diagnostic')
        removal('overlap',a,run(removed(batch,lambda r:r['seq']==3,'audit-no-second-call')),overlap)
        covered.add('same-and-cross-cut-overlap')

        multiplicity=fixture('audit-second-outcome',[failure(2,10,1),point(22,10,2,0x0A000001,10,flags=144),
                            point(63,10,3,0,20),point(20,25,4,WORD,30)],[11,21,31])
        a=run(multiplicity)
        equal(True,a['steps'][21]['comparison']['preserved'],'second at-h outcome changes association without an unrelated refusal')
        equal(None,a['steps'][21]['comparison']['first_direct_ordinal'],'second at-h outcome passes the direct guards')
        removal('failure-multiplicity',a,run(removed(multiplicity,lambda r:r['kind']==63,'audit-no-second-outcome')),second_user)
        covered.add('failure-multiplicity')

        masked=fixture('audit-empty-support-mask',[store(1,1),failure(4,10,2),point(20,20,3,WORD,20),store(30,4)],
                       [2,11,21,31])
        a=run(masked)
        equal('completed_waits',category(a,21,20),'legitimate zero-duration completion inside open hook4 mask')
        positive=copy.deepcopy(masked['records']);positive[2]['end']=25
        b=run(fixture('audit-positive-support-mask',positive,[2,11,26,31]))
        equal('unattributed_completions',category(b,26,25),'positive support intersects that same original mask')
        removal('zero-support',a,run(removed(masked,lambda r:r['kind']==20,'audit-no-completion')),zero_in_mask)
        c=run(removed(masked,lambda r:r['kind']==60,'audit-no-mask'))
        equal('completed_waits',category(c,21,20),'removing a mask does not invent an unattributed zero completion')
        removal('open-mask',a,c,zero_in_mask)
        covered.add('zero-length-mask')

        view=fixture('audit-view-after-B',[store(1,1),point(61,10,2,1,20),store(30,3)],[2,21,30,31])
        a=run(view)
        no_move=copy.deepcopy(view);no_move['id']='audit-no-view-extension';no_move['states']=[s for s in no_move['states'] if s['W']!=30]
        b=run(no_move)
        equal(segment(a,31,20,30),segment(b,31,20,30),'B plus empty extension and direct append produce the same whole segment')
        removal('post-B-view-extension',a,b,extension_chain)
        covered.add('post-B-view-extension')

        snapshots=fixture('audit-distinct-same-stamp-snapshots',[
            point(20,10,1,WORD,20),point(20,20,2,WORD,25,pre0=1,pre1=1),store(30,3)],
            [21,26,31])
        def conflict(result):
            return sum(v[0]==20 for v in of_tag(result,26,5))==2 and \
                'SNAPSHOT_CONFLICT' in of_tag(result,26,9)
        a=run(snapshots)
        equal(True,conflict(a),'distinct unequal pairs at one stamp remain conflicting')
        equal('READY',a['steps'][26]['route'],'new conflicting endpoint at old h is served incrementally')
        # A split ending exactly at h was not publishable. The class remains
        # preserved, while R06's distinct endpoint-pair guard identifies the
        # actual new physical record independently of preservation.
        equal(20,a['models'][21]['prepared'][(7,0)]['h'],'conflict is exactly at the old horizon')
        equal(True,a['steps'][26]['comparison']['preserved'],'unpublished at-h split does not retract a published scheduler result')
        equal((1<<40)+1,a['steps'][26]['comparison']['first_direct_ordinal'],'endpoint conflict identifies its original physical record')
        duplicate=copy.deepcopy(snapshots['records']);duplicate[1]['pre0']=duplicate[1]['pre1']=0
        b=run(fixture('audit-duplicate-same-stamp-snapshot',duplicate,[21,26,31]))
        equal(False,conflict(b),'identical snapshot pairs collapse without conflict')
        equal(True,b['steps'][26]['comparison']['preserved'],'duplicate endpoint pair preserves the complete protected result')
        equal(None,b['steps'][26]['comparison']['first_direct_ordinal'],'duplicate pair does not trigger the direct endpoint guard')
        removal('distinct-snapshot-pair',a,run(removed(snapshots,lambda r:r['kind']==20 and r['ts']==20,
                'audit-no-conflicting-pair')),conflict)
        covered.add('snapshot-pairs-and-conflict')

        points=fixture('audit-point-finality',[store(1,1),point(32,10,2,WORD),store(20,3)],
                       [2,11,21])
        def point_event(result):
            return any(v['category']=='point_events' and v['stamp']==10 for v in of_tag(result,11,7))
        a=run(points)
        equal(True,point_event(a),'real point produces a stamped point event')
        equal(1,a['steps'][11]['cumulative']['counts']['observed']['point_events'],'point at h is observed')
        equal(0,a['steps'][11]['cumulative']['counts']['final']['point_events'],'point at h is not final')
        equal(1,a['steps'][21]['cumulative']['counts']['final']['point_events'],'point becomes final only after h advances')
        call=copy.deepcopy(points['records']);call[1]['kind']=20
        b=run(fixture('audit-empty-call-is-not-point',call,[2,11,21]))
        equal(False,point_event(b),'zero-duration call retains completion disposition')
        equal('completed_waits',category(b,11,10),'empty call completion counts legitimately')
        removal('point-count',a,run(removed(points,lambda r:r['kind']==32,'audit-no-point')),point_event)
        covered.add('point-completion-and-finality')

        exiting=fixture('audit-incremental-store-exit',[store(1,1),store(2,2,WORD),point(50,20,3,1)],
                        [2,3,11,21,31])
        def exit_disposition(result):
            return any(v['category']=='ends_not_observed' and v['stamp']==20 for v in of_tag(result,31,7))
        a=run(exiting)
        equal('READY',a['steps'][21]['route'],'ordinary store exit serves retained interruption state')
        equal(True,exit_disposition(a),'exit disposition keeps its original interruption stamp after silent W movement')
        equal(0,a['steps'][11]['cumulative']['counts']['observed']['open_at_stop'],'live figures exclude the synthetic open count')
        closed=copy.deepcopy(exiting['records']);closed[2]=store(20,3)
        b=run(fixture('audit-observed-store-return',closed,[2,3,11,21,31]))
        equal(False,exit_disposition(b),'observed store closure has no exit disposition')
        equal('completed_waits',category(b,21,20),'observed store closure counts as completed')
        removal('exit-interruption',a,run(removed(exiting,lambda r:r['kind']==50,'audit-no-exit')),exit_disposition)
        covered.add('exit-retained-disposition')

        retries=fixture('audit-retained-retry-episode',[
            point(20,10,1,WORD,20),point(30,20,2),point(20,30,3,WORD,40),
            point(30,40,4),point(20,50,5,WORD,60)],[21,41,61,71])
        def one_episode(result):
            calls=[o for o in of_tag(result,61,1) if o['timing_source']=='kernel_call']
            return len(calls)==3 and {o['episode'] for o in calls}=={1} and \
                [o['source_seqs'] for o in calls]==[[1,2],[3,4],[5]]
        a=run(retries)
        equal(True,one_episode(a),'retry continuations keep the first observed episode across multiple appends')
        b=run(removed(retries,lambda r:r['kind']==30,'audit-no-retry-signals'))
        equal(3,len({o['episode'] for o in of_tag(b,61,1)}),'unarmed independent calls retain distinct episodes')
        removal('retry-episode-and-sources',a,b,one_episode)
        covered.add('retained-retry-episode')

        triple=fixture('audit-exact-bounded-continuation',[
            point(66,10,1,WORD,20,flags=56),point(30,20,2),point(32,30,3,WORD),store(40,4)],
            [21,31,41])
        def exact_continuation(result):
            calls=[o for o in of_tag(result,31,1) if o['timing_source']=='kernel_call']
            return len(of_tag(result,31,1))==1 and len(calls)==1 and \
                calls[0]['source_seqs']==[1,2,3] and calls[0]['end'] is None and \
                calls[0]['end_upper']==20 and calls[0]['end_status']=='unobserved_bounded' and \
                'latch_completion' in calls[0]['notes']
        a=run(triple)
        equal(True,exact_continuation(a),'exact continuation annotates the original bounded call without inventing a return')
        mismatch=copy.deepcopy(triple['records']);mismatch[2]['val']=WORD+1
        b=run(fixture('audit-different-word-continuation',mismatch,[21,31,41]))
        equal(False,exact_continuation(b),'different continuation word does not annotate that bounded call')
        equal(2,len(of_tag(b,31,1)),'mismatched continuation retains its separate point')
        removal('exact-continuation-triple',a,run(removed(triple,lambda r:r['kind']==30,
                'audit-no-continuation-retry')),exact_continuation)
        covered.add('exact-bounded-continuation')
        frozen.verify_unchanged()
    cases.append_route_assertion(measurements);cases.append_work_assertion(measurements)
    cases.full_replay_assertion(full);cases.full_audit_assertion(full)
    equal(12,len(covered),'audited result-derived class inventory')
    print('AUDIT_COVERAGE classes='+str(len(covered))+' input_removal_controls='+str(controls)+' complete_objects=equal append_and_replay_work=PASS',flush=True)
    print('FRONTIER_COVERAGE PARTIAL all_35_normal_exception_and_removal_rows=not_complete',flush=True)
