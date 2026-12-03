#!/usr/bin/env python3
"""Independent R06 reconstruction using only fixed S/W/A/K definitions.

No import of asof: applicability comes from accepted bytes and reconstructed
history, never from the returned certificate fields. Outputs are assertions only.
"""
from collections import defaultdict, deque
import copy
import json
from pathlib import Path
import stream_validate as S
import waits as W
import accounting as A
import checkpoint_reader as K

MAX = (1 << 64)-1
SPANS = {20,22,53,54,61,62,63,66,68}


def require(ok, where):
    if not ok:
        raise ValueError('N_WITNESS: '+where)


def ident(lt):
    return lt['pid'], lt['lifetime_index']


def stamp(r):
    return r['end'] if r['kind'] in SPANS else r['ts']


def closing_record(kind, stop=0):
    r = dict.fromkeys(S.FIELDS,0)
    r.update(kind=kind,flags=16)
    if kind == 78:
        r.update(ts=stop,end=stop,pre1=stop)
    return S.WIRE.pack(*(r[f] for f in S.FIELDS))


def prefixes(fixture):
    container = fixture['container']
    try:
        original = K.fixture_bytes({k:v for k,v in container.items() if k not in ('duplicate','corrupt','truncate')})
        data = K.fixture_bytes(container)
    except (K.Malformed,AttributeError,TypeError,ValueError,OverflowError):
        return [None for _ in fixture['snapshots']]
    end = int.from_bytes(original[12:16],'little')
    ends = [end]
    while end < len(original):
        end += int.from_bytes(original[end:end+4],'little')
        ends.append(end)
    return [data[:min(ends[n],len(data))] for n in fixture['snapshots']]


def evidence(data):
    if data is None:
        return K.initial_result('MALFORMED_FIXTURE'), [], [], None, None
    k = K.read_bytes(data)
    if k['stream'] is None:
        return k, [], [], None, None
    _, descriptor, frames = K.accepted_frames(data,k)
    records = []
    final = None
    history = {'counters': K.loss_baselines(descriptor)+[p['skip'] for p in descriptor['programs']],
               'rings':[dict(target=r['producer'],reached=r['consumer']) for r in descriptor['rings']]}
    failed = False
    semantic = None
    for frame in frames:
        if frame['kind'] == 1:
            for i in range(0,len(frame['payload']),64):
                records.append(K.record(frame['payload'][i:i+64],len(records),frame['b']+40+i))
        elif frame['kind'] in (2,3):
            c = frame['cp']
            reason = None
            if c is None:
                reason = 'CHECKPOINT_SCHEMA'
            else:
                reasons, classification = K.writer_reasons(descriptor,c,history,failed)
                if (not K.barrier_consistent(c) or c['class'] != classification
                        or frame['kind']==2 and reasons
                        or frame['kind']==3 and c['reasons'] != reasons):
                    reason = 'CHECKPOINT_EVIDENCE'
                else:
                    for i,value in enumerate(c['loss']+c['skips']):
                        if value is not None:
                            history['counters'][i] = value
                    for old,new in zip(history['rings'],c['rings']):
                        for field in ('target','reached'):
                            if new[field] is not None:
                                old[field] = new[field]
                    failed |= c['class']==2
            if reason == k['certificate']['reason'] and semantic is None:
                semantic = frame['ordinal']
        elif frame['kind']==4:
            payload = frame['payload']
            final = ({0:'UNKNOWN',1:'OK',2:'ERROR'}[payload[0]],
                     int.from_bytes(payload[2:10],'little') if payload[1] else None)
    return k,frames,records,final,semantic


def model(records, selected, raw, writer, stop=None, cursor=None):
    stream = S.validate_bytes(raw,*writer)
    if stream['status'] != 'VALID':
        return None
    lifetimes = stream['lifetimes']
    if any((r['kind'] in {1,30,31,32,50,67} or r['kind']==68 and r['val'] in (1,2))
           and (r['pre0']!=r['pre1'] or r['slp0']!=r['slp1'])
           for lt in lifetimes for r in lt['observations']):
        return None
    if stop is None:
        stop = next(r['ts'] for r in stream['run']['records'] if r['kind']==78)
    waiting = {ident(lt):lt for lt in W.reconstruct(stream)['lifetimes']}
    entries = {}
    queues = defaultdict(deque)
    for lt in lifetimes:
        key = ident(lt)
        positive = [r for r in lt['observations'] if r['seq']>0]
        h = stamp(max(positive,key=lambda r:r['seq'])) if positive else None
        entries[key] = dict(raw=lt,waits=waiting[key],h=h,
                            base=A.prepare_lifetime(lt,waiting[key],stop))
        for r in lt['observations']:
            queues[tuple(r[f] for f in S.FIELDS)].append(key)
    assignments = {}
    for i in sorted(selected):
        assignments[i] = queues[tuple(records[i]['fields'][f] for f in S.FIELDS)].popleft()
    return dict(entries=entries,assignments=assignments,selected=set(selected),records=records,
                stop=stop,cursor=cursor,wake=A.wake_evidence(stream))


def pairs_at(records,h):
    # A R11 roles, stated here rather than calling asof or its snapshot helper.
    pairs = set()
    for r in records:
        if r['kind'] in {20,22,53,54,62,63,66}:
            if r['ts']==h:
                pairs.add((r['pre0'],r['slp0']))
            if r['end']==h:
                pairs.add((r['pre1'],r['slp1']))
        elif r['kind'] in {1,30,31,32,50,67} and r['ts']==h:
            pairs.add((r['pre0'],r['slp0']))
        elif r['kind']==68 and r['val'] in (1,2) and r['end']==h:
            pairs.add((r['pre0'],r['slp0']))
    return pairs


def direct_failures(old,new):
    failures = set()
    for ordinal in sorted(new['selected']-old['selected']):
        key = new['assignments'][ordinal]
        if key not in old['entries']:
            continue
        entry = old['entries'][key]
        h, records = entry['h'],entry['raw']['observations']
        if h is None:
            continue
        r = new['records'][ordinal]['fields']
        anchor = r['kind']==61 and any(o['kind']==60 and o['val']&255==4 and o['ts']==r['ts'] for o in records)
        if r['ts']<h and not anchor:
            failures.add(ordinal)
        existing = pairs_at(records,h)
        if existing and pairs_at([r],h)-existing:
            failures.add(ordinal)
    return failures


def occupation(entry,finished=False):
    """Window-independent partition with R08 finality and pending store masks."""
    base,h = entry['base'],entry['h']
    closed = entry['raw']['exit_stamp'] is not None
    opens = [s['observation']['observed_at'] for s in base['supports'] if 'observation' in s
             and s['observation']['timing_source']=='store_probe'
             and s['observation']['end_status']=='unknown_at_stop']
    cells = []
    for seg in base['segments']:
        left,right = seg['interval']
        edges = {left,right}
        if not finished:
            edges.update(t for t in [h,*opens,base['boundary']] if t is not None and left<t<right)
        edges = sorted(edges)
        for start,end in zip(edges,edges[1:]):
            category,word = seg['class'],seg['word']
            if not finished and category!='uncovered':
                if any(t<=start and end<=base['boundary'] for t in opens):
                    category='pending'
                elif not closed and (h is None or start>=h):
                    category='pending'
            final = finished or closed or category!='pending' and h is not None and end<=h
            cells.append((start,end,category,word,final,seg))
    return cells


def counted(entry,finished):
    base = entry['base']
    result = set()
    for s in base['supports']:
        if 'observation' not in s:
            continue
        o = s['observation']
        category=word=when=None
        if o['kind'] in ('completed_kernel_call','store_wait') and o['end_status']=='observed':
            owned = s['named'] and not any(A.overlap(s['interval'],mask) for mask in base['masks'])
            category = 'completed_waits' if owned else 'unattributed_completions'
            word = o['word'] if owned else None
            when = o['end']
        elif o['kind']=='point':
            category,word,when = 'point_events',o['word'],o['observed_at']
        elif o['kind']=='unclassified_call':
            category,when = 'unclassified_calls',o['end']
        elif o['kind']=='open_at_stop' and finished:
            category,when = 'open_at_stop',base['stop']
        elif o['kind']=='end_not_observed' or o['end_status']=='unobserved_bounded':
            category,when = 'ends_not_observed',o['end_upper']
        elif s['interrupted_at'] is not None:
            category,when = 'ends_not_observed',s['interrupted_at']
        if category is not None and when<=base['boundary']:
            result.add((o['id'],category,word,when))
    return result


def preserved(old,new,finished=False):
    for i in old['assignments'].keys() & new['assignments'].keys():
        if old['assignments'][i]!=new['assignments'][i]:
            return False
    for key,before in old['entries'].items():
        if key not in new['entries']:
            return False
        after = new['entries'][key]
        closed = before['raw']['exit_stamp'] is not None
        h = before['h']
        new_cells = occupation(after,finished)
        for start,end,category,word,final,seg in occupation(before):
            if final:
                overlap = [(max(start,a),min(end,b),c,w) for a,b,c,w,_,_ in new_cells if a<end and start<b]
                if sum(b-a for a,b,_,_ in overlap)!=end-start:
                    return False
                if any(c!=category or category=='named_wait' and w!=word for _,_,c,w in overlap):
                    return False
            # Only independently publishable old segments impose split preservation.
            _,fig = A.scheduler([dict(seg,interval=(start,end))],before['base']['pairs'],old['wake'],[0,MAX])
            published = (not fig['reasons'] and category!='pending' and
                         (closed or h is not None and end<h) and
                         old['cursor'] is not None and end<old['cursor'])
            if published:
                matches = [s for s in after['base']['segments'] if s['interval']==(start,end)
                           and s['class']==category and s['word']==word]
                if not matches:
                    return False
                _,actual = A.scheduler(matches,after['base']['pairs'],dict(reason=None,rq_direction='not_asserted'),[0,MAX])
                if actual['total']!=fig['total']:
                    return False
        new_obs = {o['id']:o for o in after['waits']['observations']}
        for obs in before['waits']['observations']:
            other = new_obs.get(obs['id'])
            for field in ('start','end','end_upper','duration_ns'):
                v = obs[field]
                final = v is not None and (closed or h is not None and
                         (obs['start'] is not None and obs['end'] is not None and obs['start']<h and obs['end']<h
                          if field=='duration_ns' else v<h))
                if final and (other is None or other[field]!=v):
                    return False
            if closed and (other is None or any(other[f]!=obs[f] for f in ('episode','source_seqs','notes'))):
                return False
        old_counts = {c for c in counted(before,False) if closed or h is not None and c[3]<h}
        if not old_counts<=counted(after,finished):
            return False
    return True


def reconstruct(data):
    k,frames,records,final,semantic = evidence(data)
    clean = [f for f in frames if f['kind']==2]
    terminal = any(r['fields']['kind']==78 and K.locally_valid(r['raw']) for r in records)
    selectors = [f['ordinal'] for f in clean]
    if terminal or final is not None:
        selectors.append('finished')
    selectors = selectors or [None]
    last = None
    retro = None
    history_stopped = False
    last_usable = k['last_clean']['checkpoint'] if k['last_clean'] else 0
    for frame in clean:
        if frame['ordinal']>last_usable or history_stopped or retro is not None:
            continue
        cp = frame['cp']
        # Fixed K cut membership, retaining physical global DATA ordinals.
        process,run = K.selected_records(records,frame['b'],cp['W'])
        chosen = sorted(set(process+run))
        raw = b''.join(records[i]['raw'] for i in chosen if records[i]['fields']['kind']!=73)
        raw += closing_record(73)+closing_record(78,cp['W'])
        cursor = K.read_bytes(data[:frame['end']])['split_checked_through']
        current = model(records,process,raw,('OK',0),cp['W'],cursor)
        if current is None:
            history_stopped = True
            continue
        if last is not None:
            failures = direct_failures(last,current)
            preservation_failed = not preserved(last,current)
            if failures or preservation_failed:
                retro = dict(checkpoint=frame['ordinal'],failures=failures,preservation=preservation_failed,
                             previous_checkpoint=last['checkpoint'],previous_W=last['stop'])
                continue
        current['checkpoint'] = frame['ordinal']
        last = current
    raw = b''.join(r['raw'] for r in records)
    selected = [r['ordinal'] for r in records if r['fields']['kind'] in S.PROCESS]
    finished = model(records,selected,raw,final or ('UNKNOWN',None))
    if finished is not None and last is not None and retro is None:
        failures = direct_failures(last,finished)
        preservation_failed = not preserved(last,finished,True)
        if failures or preservation_failed:
            retro = dict(checkpoint=None,failures=failures,preservation=preservation_failed,
                         previous_checkpoint=last['checkpoint'],previous_W=last['stop'])
    certificate = k['certificate']
    kcp = None
    if certificate['reason'] is not None:
        invalidated = certificate['invalidated_checkpoints']
        kcp = semantic if certificate['reason'] in ('CHECKPOINT_SCHEMA','CHECKPOINT_EVIDENCE') else min(invalidated,default=None)
    rank = lambda cp: MAX+1 if cp is None else cp
    selected_r06 = retro is not None and (certificate['reason'] is None or rank(retro['checkpoint'])<rank(kcp))
    return selectors,retro if selected_r06 else None,finished is not None,frames


def check_runs(runs,emit=True):
    checks=direct=preservation_only=tail=0
    for fixture,answers in runs:
        for si,data in enumerate(prefixes(fixture)):
            selectors,diagnostic,finish_ok,frames = reconstruct(data)
            for selector in selectors:
                key = f'{si}/{"null" if selector is None else selector}'
                where = fixture['id']+'/'+key
                require(key in answers,where+': missing O identity')
                out = answers[key]
                if diagnostic is None:
                    require(out['certificate_reason']!='RETROACTIVE_EVIDENCE',where+': unexpected R06 diagnostic')
                    continue
                checks += 1
                failures = diagnostic['failures']
                direct += bool(failures)
                preservation_only += not failures and diagnostic['preservation']
                cp = diagnostic['checkpoint']
                tail += cp is None and not failures
                require(out['certificate_reason']=='RETROACTIVE_EVIDENCE',where+': missing RETROACTIVE_EVIDENCE diagnostic')
                require(out['certificate_checkpoint']==cp,where+': wrong first comparison/precedence')
                expected = min(failures,default=None)
                require(type(out['witness_record']) is type(expected) and out['witness_record']==expected,
                        where+f': witness {out["witness_record"]!r} must be minimum direct ordinal {expected!r}')
                if type(selector) is int and cp is not None and selector>=cp:
                    require(out['status']=='CERTIFICATE_INVALID',where+': history stop lost')
                if selector=='finished' and finish_ok:
                    require(out['status']=='FINISHED_OK',where+': admitted finish lost')
                    warning = out.get('live_checkpoint_warning')
                    require(warning is not None,where+': missing finished warning')
                    warning_cp = cp if cp is not None else diagnostic['previous_checkpoint']
                    frame = next(f for f in frames if f.get('ordinal')==warning_cp)
                    require(warning==dict(checkpoint=warning_cp,W_ns=frame['cp']['W'],W_state='VALIDATED',reason='RETROACTIVE_EVIDENCE'),where+': wrong finished warning')
                    require(out['current_checkpoint']=='finished',where+': finished current lost')
    require(checks>0 and direct>0 and preservation_only>0 and tail>0,'empty direct, preservation-only or final-tail applicability')
    if emit:
        print(f'N_WITNESS_DIRECT checks={direct} violations=0')
        print(f'N_WITNESS_PRESERVATION_ONLY checks={preservation_only} final_tail_null_null={tail} violations=0')
        print(f'N_WITNESS checks={checks} violations=0')
    return checks,direct,preservation_only,tail


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('answers',type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    runs = []
    for path in sorted((root/'scenarios').glob('*.json')):
        fixture = json.loads(path.read_text())
        answers = json.loads((args.answers/(path.stem+'.json')).read_text())
        runs.append((fixture,answers))
    check_runs(runs)


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,KeyError,TypeError) as error:
        import sys
        print('FAIL: '+str(error),file=sys.stderr)
        sys.exit(1)
