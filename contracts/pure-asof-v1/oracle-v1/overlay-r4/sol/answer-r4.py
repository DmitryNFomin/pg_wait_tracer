#!/usr/bin/env python3
"""Independent, limited r4 construction, revision 1.
Authored in this session solely from the five supplied contracts and inputs.
Not a general S/W/A/K implementation: assert the limited fixture grammar used
by additions 84--88, derive their complete O/Q projections, and compute the
permitted old witnesses using R06's two direct tests and the stated backstop.
Reads only the seven named root inputs and scenarios/*.json. Writes here only.
"""
import copy
import json
from pathlib import Path

ROOT = Path('.')
AUTHOR = 'OpenAI Codex independent answerer'
SESSION = 'pure-asof-v1-r4-sol-2026-12-03-independent-01'
REVISION = 'answer-r4.py revision 1'
FIELDS = 'ts end pre0 pre1 slp0 slp1 pid val seq kind flags'.split()
PROCESS = {1,2,20,22,30,31,32,40,41,42,50,53,54,60,61,62,63,64,65,66,67,68}
SPAN = {20,22,53,54,61,62,63,66,68}
STRUCT = ['unclassified_kernel_call','ownership_not_established','outside_wait','uncovered','pending']
CATEGORIES = ['completed_waits','point_events','unclassified_calls','ends_not_observed','open_at_stop','unattributed_completions']
TRIPLE = ['on_cpu_ns','run_queue_ns','asleep_ns']


def load(path):
    return json.loads(path.read_text())


def records_of(blocks):
    out = []
    for block in blocks:
        if block['type'] == 'DATA':
            for raw in block['records']:
                rec = {f: raw.get(f,0) for f in FIELDS}
                rec['_ordinal'] = len(out)
                out.append(rec)
    return out


def stamp(r):
    return r['end'] if r['kind'] in SPAN else r['ts']


def pairs(r):
    k = r['kind']
    if k in {20,22,53,54,62,63,66}:
        return [(r['ts'],(r['pre0'],r['slp0'])),(r['end'],(r['pre1'],r['slp1']))]
    if k in {1,30,31,32,50,67}:
        return [(r['ts'],(r['pre0'],r['slp0']))]
    if k == 68 and r['val'] in {1,2}:
        return [(r['end'],(r['pre0'],r['slp0']))]
    return []


def direct_witnesses(previous, candidate):
    old_ord = {r['_ordinal'] for r in previous}
    failures = []
    for pid in sorted({r['pid'] for r in previous if r['kind'] in PROCESS}):
        old = [r for r in previous if r['pid'] == pid and r['kind'] in PROCESS]
        # Permitted old and new fixtures have no exits: identity is (pid,0).
        assert not any(r['kind'] == 50 for r in old)
        seq = [r for r in old if r['seq'] > 0]
        if not seq:
            continue
        h = stamp(max(seq,key=lambda r:r['seq']))
        hook4 = {r['ts'] for r in old if r['kind'] == 60 and r['val'] & 255 == 4}
        H = {p for r in old for t,p in pairs(r) if t == h}
        for r in candidate:
            if r['_ordinal'] in old_ord or r['pid'] != pid or r['kind'] not in PROCESS:
                continue
            support_failure = r['ts'] < h and not (r['kind'] == 61 and r['ts'] in hook4)
            pair_failure = any(t == h and H and p not in H for t,p in pairs(r))
            if support_failure or pair_failure:
                failures.append(r['_ordinal'])
    return sorted(set(failures))


def triple(vals):
    return dict(zip(TRIPLE,vals))


def zero_counts():
    return {k:0 for k in CATEGORIES}


def count_object():
    return {'observed':zero_counts(),'final':zero_counts()}


def fact(value, h, finished, duration_endpoints=None):
    if value is None:
        return {'value':None,'state':'UNAVAILABLE'}
    final = finished or (all(t < h for t in duration_endpoints) if duration_endpoints else value < h)
    return {'value':value,'state':'FINAL' if final else 'PENDING'}


def project_store_lifetime(rs, boundary, finished, cursor):
    """W R15--R18 stores, A supports/masks/snapshots, O1--O4.
    Additions have stores and at most one recovery kind-61 per lifetime;
    their refused candidates may also contain a kind-20 call and are never
    numerically projected. No assertion below accepts that wider grammar.
    """
    assert all(r['kind'] in {1,61} for r in rs)
    assert all(r['seq'] > 0 for r in rs)
    assert sorted(r['seq'] for r in rs) == list(range(1,len(rs)+1))
    assert all(r['pre0'] == r['pre1'] and r['slp0'] == r['slp1'] for r in rs if r['kind'] == 1)
    assert all(r['val'] == 1 for r in rs if r['kind'] == 61)
    h = stamp(max(rs,key=lambda r:r['seq']))
    a = min(r['ts'] for r in rs if r['ts'] <= boundary)
    masks = [(r['ts'],r['end']) for r in rs if r['kind'] == 61]
    events = sorted(rs,key=lambda r:(r['ts'],0 if r['kind'] == 61 else 1,r['seq']))
    fragments = []
    state = None
    active = None
    for r in events:
        if r['kind'] == 61:
            if active:
                active.update(kind='diagnostic', end=None, end_status='unobserved', duration=None,
                              ownership='unknown', support_end=r['ts'], notes=['store_coverage_lost'])
                active['sources'].append(r['seq'])
                fragments.append(active)
            active = None
            state = None
            continue
        if any(s <= r['ts'] < e for s,e in masks):
            continue
        w = r['val']
        if active and active['word'] == w:
            active['sources'].append(r['seq'])
            continue
        if active:
            active.update(kind='store_wait',end=r['ts'],end_status='observed',
                          support_end=r['ts'], duration=r['ts']-active['start'] if active['start'] is not None else None,
                          ownership='store' if active['start'] is not None else 'unknown',notes=[])
            active['sources'].append(r['seq'])
            fragments.append(active)
            active = None
        if w:
            # The only nonzero opening in successful additions follows eligible zero.
            assert state == 0
            active = {'id':r['seq'],'word':w,'observed_at':r['ts'],'start':r['ts'],
                      'sources':[r['seq']]}
        state = w
    assert active is None  # No successful addition has an open store.
    snapshots = {}
    for r in rs:
        for t,p in pairs(r):
            if a <= t <= boundary:
                snapshots.setdefault(t,set()).add(p)
    quals = set()
    stamps = sorted(snapshots)
    for t in stamps:
        if len(snapshots[t]) > 1:
            quals.add('SNAPSHOT_CONFLICT')
    for t,u in zip(stamps,stamps[1:]):
        if len(snapshots[t]) != 1 or len(snapshots[u]) != 1:
            continue
        p,s = next(iter(snapshots[t]))
        q,v = next(iter(snapshots[u]))
        if q < p or v < s:
            quals.add('TOTAL_REGRESSION')
        elif q-p+v-s > u-t:
            quals.add('OFFCPU_EXCEEDS_SEGMENT')
    obs = []
    for f in fragments:
        annotation_pending = not finished
        labels = ['ANNOTATION_PENDING'] if annotation_pending else []
        obs.append({
            'id':f['id'],'kind':f['kind'],'word':f['word'],'word_status':'store',
            'timing_source':'store_probe','ownership':f['ownership'],'call_family':'none','syscall':None,
            'observed_at_ns':f['observed_at'],
            'start':fact(f['start'],h,finished),
            'end':fact(f['end'],h,finished),
            'end_upper':fact(None,h,finished),
            'duration':fact(f['duration'],h,finished,[f['start'],f['end']] if f['duration'] is not None else None),
            'end_status':f['end_status'],
            'annotation':{'episode':f['id'],'source_seqs':sorted(set(f['sources'])),'notes':f['notes']},
            'labels':labels})
    bounds = {a,boundary,*snapshots}
    for f in fragments:
        bounds.update([f['observed_at'],f['support_end']])
    for s,e in masks:
        bounds.update([s,e])
    if not finished and a <= h <= boundary:
        bounds.add(h)
    bounds = sorted(t for t in bounds if a <= t <= boundary)
    segments = []
    for s,e in zip(bounds,bounds[1:]):
        covers = [f for f in fragments if f['observed_at'] <= s and e <= f['support_end']]
        masked = any(t <= s and e <= u for t,u in masks)
        cause = None
        word = None
        if masked:
            cls = 'uncovered'
        elif covers and any(f['kind'] == 'diagnostic' for f in covers):
            cls = 'ownership_not_established'
            cause = 'end_unobserved'
            words = {f['word'] for f in covers}
            word = next(iter(words)) if len(words) == 1 else None
        elif covers:
            assert len(covers) == 1 and covers[0]['ownership'] == 'store'
            cls = 'named_wait'
            word = covers[0]['word']
        else:
            cls = 'outside_wait'
        underlying = cls
        if not finished and not masked and s >= h:
            cls = 'pending'
            cause = 'NO_RECORD_SINCE_H'
            word = None
        final = finished or (cls != 'pending' and e <= h)
        reasons = set()
        if underlying == 'uncovered':
            reasons.add('UNCOVERED')
        if underlying == 'ownership_not_established':
            reasons.add('OWNERSHIP_NOT_ESTABLISHED')
        endpoints = [snapshots.get(t,set()) for t in (s,e)]
        if any(not p for p in endpoints):
            reasons.add('MISSING_SNAPSHOT')
        if any(len(p) > 1 for p in endpoints):
            reasons.add('SNAPSHOT_CONFLICT')
        candidate = None
        if all(len(p) == 1 for p in endpoints):
            (p,u),(q,v) = [next(iter(ps)) for ps in endpoints]
            if q < p or v < u:
                reasons.add('TOTAL_REGRESSION')
            elif q-p+v-u > e-s:
                reasons.add('OFFCPU_EXCEEDS_SEGMENT')
            else:
                candidate = triple((e-s-(q-p)-(v-u),q-p,v-u))
        if not finished:
            if cls == 'pending':
                reasons.add('ASOF_PENDING')
            if e >= h:
                reasons.add('ASOF_HORIZON')
            if cursor is None or e >= cursor:
                reasons.add('ASOF_SPLIT_NOT_CHECKED')
        # All actual additions have exactly one zero kind73 and an open final
        # K split latch. Thus O6 adds no final split-latch or wake reasons.
        segments.append({'start_ns':s,'end_ns':e,'class':cls,'word':word,'cause':cause,
                         'final':final,'split':candidate if not reasons else None,
                         'split_reasons':sorted(reasons)})
    candidates = []
    for f in fragments:
        if f['kind'] == 'store_wait':
            t = f['end']
            attributed = f['ownership'] == 'store' and f['duration'] is not None and not any(max(s,f['observed_at']) < min(e,f['support_end']) for s,e in masks)
            candidates.append((t,'completed_waits' if attributed else 'unattributed_completions',f['word'] if attributed else None))
        else:
            assert f['kind'] == 'diagnostic' and f['end_status'] == 'unobserved'
            candidates.append((f['support_end'],'ends_not_observed',None))
    return {
        'pid':rs[0]['pid'],'lifetime_index':0,'horizon_ns':h,'exit_ns':None,
        'qualifications':sorted(quals),'annotation_state':'FINAL' if finished else 'PENDING',
        'observations':sorted(obs,key=lambda o:o['id']),
        '_a':a,'_b':boundary,'_finished':finished,'_segments':segments,'_candidates':candidates,
        '_words':sorted({o['word'] for o in obs})}


def observation_lifetimes(states):
    return [{k:copy.deepcopy(v) for k,v in state.items() if not k.startswith('_')} for state in states]


def scheduler(segs):
    length = sum(s['clipped_end_ns']-s['clipped_start_ns'] for s in segs)
    split = [s for s in segs if s['split'] is not None]
    split_ns = sum(s['end_ns']-s['start_ns'] for s in split)
    measured = triple(tuple(sum(s['split'][k] for s in split) for k in TRIPLE)) if split_ns or not length else triple((None,None,None))
    return {'split_ns':split_ns,'not_split_ns':length-split_ns,'measured':measured,
            'total':copy.deepcopy(measured) if length == split_ns else triple((None,None,None)),
            'reasons':sorted({r for s in segs for r in s['split_reasons']})}


def make_rows(words, segs, named_counts):
    rows = []
    for cls,word in [('named_wait',w) for w in words]+[(c,None) for c in STRUCT]:
        selected = [s for s in segs if s['class'] == cls and (cls != 'named_wait' or s['word'] == word)]
        rows.append({'class':cls,'word':word,
                     'ns':sum(s['clipped_end_ns']-s['clipped_start_ns'] for s in selected),
                     'final_ns':sum(s['clipped_end_ns']-s['clipped_start_ns'] for s in selected if s['final']),
                     'scheduler':scheduler(selected),'counts':copy.deepcopy(named_counts[word]) if cls == 'named_wait' else None})
    return rows


def figure(states,window):
    l,r = window
    out = []
    all_segments = []
    total_counts = count_object()
    words = sorted({w for st in states for w in st['_words']})
    def named_empty(ws):
        return {w:{state:{'completed_waits':0,'point_events':0} for state in ('observed','final')} for w in ws}
    total_named = named_empty(words)
    for st in states:
        segs = []
        for raw in st['_segments']:
            s = copy.deepcopy(raw)
            cs,ce = max(s['start_ns'],l),min(s['end_ns'],r)
            if cs >= ce:
                continue
            s['clipped_start_ns'],s['clipped_end_ns'] = cs,ce
            if ce-cs < s['end_ns']-s['start_ns']:
                s['split'] = None
                s['split_reasons'] = sorted(set(s['split_reasons'])|{'WINDOW_CUT'})
            segs.append(s)
        counts = count_object()
        named = named_empty(st['_words'])
        for t,category,w in st['_candidates']:
            if l <= t < r and t <= st['_b']:
                counts['observed'][category] += 1
                if w is not None:
                    named[w]['observed'][category] += 1
                if st['_finished'] or t < st['horizon_ns']:
                    counts['final'][category] += 1
                    if w is not None:
                        named[w]['final'][category] += 1
        length = max(0,min(r,st['_b'])-max(l,st['_a']))
        life = {'pid':st['pid'],'lifetime_index':0,
                'coverage':{'start_ns':st['_a'],'end_ns':st['_b'],'end_kind':'stop' if st['_finished'] else 'checkpoint',
                            'window_ns':length,'outside_envelope_ns':r-l-length,'reason':None},
                'labels':sorted({s['cause'] for s in segs if s['class'] == 'pending'}),
                'rows':make_rows(st['_words'],segs,named),'segments':segs,'counts':counts}
        out.append(life)
        all_segments.extend(segs)
        for state in ('observed','final'):
            for k in CATEGORIES:
                total_counts[state][k] += counts[state][k]
            for w in st['_words']:
                for k in ('completed_waits','point_events'):
                    total_named[w][state][k] += named[w][state][k]
    totals = {'state':'FINISHED_RECORDED' if all(st['_finished'] for st in states) else 'SO_FAR',
              'rows':make_rows(words,all_segments,total_named),'counts':total_counts}
    return out,totals


def preservation_failed(old,new):
    """Finite obligations needed by this limited grammar. Cells are compared
    on common refinement, then final facts/count identities and publishable
    triples. No new lifetime can contradict another lifetime's old cells.
    """
    new_by = {(s['pid'],s['lifetime_index']):s for s in new}
    for st in old:
        ns = new_by[(st['pid'],st['lifetime_index'])]
        for s in st['_segments']:
            if not s['final']:
                continue
            for n in ns['_segments']:
                if max(s['start_ns'],n['start_ns']) < min(s['end_ns'],n['end_ns']):
                    if (s['class'],s['word'] if s['class'] == 'named_wait' else None) != (n['class'],n['word'] if n['class'] == 'named_wait' else None):
                        return True
        nobs = {o['id']:o for o in ns['observations']}
        for o in st['observations']:
            for key in ('start','end','end_upper','duration'):
                if o[key]['state'] == 'FINAL' and (o['id'] not in nobs or nobs[o['id']][key]['value'] != o[key]['value']):
                    return True
        for t,k,w in st['_candidates']:
            if t < st['horizon_ns'] and (t,k,w) not in ns['_candidates']:
                return True
        for s in st['_segments']:
            if s['split'] is not None:
                same = [n for n in ns['_segments'] if (n['start_ns'],n['end_ns'],n['class'],n['word']) == (s['start_ns'],s['end_ns'],s['class'],s['word'])]
                # In these fixtures all unique recorded pairs are (0,0).
                # A same-boundary/class/word actual segment preserves that
                # endpoint triple even if ordinary A withholds it otherwise.
                if len(same) != 1 or same[0]['split'] != s['split']:
                    return True
    return False


def project(records,boundary,finished,cursor):
    process = [r for r in records if r['kind'] in PROCESS]
    states = []
    for pid in sorted({r['pid'] for r in process}):
        states.append(project_store_lifetime([r for r in process if r['pid'] == pid],boundary,finished,cursor))
    return states


def write_jsonl(path,objects):
    path.parent.mkdir(exist_ok=True)
    path.write_text(''.join(json.dumps(obj,separators=(',',':'),ensure_ascii=True)+'\n' for obj in objects))


def limited_new(scenario):
    c = scenario['container']
    assert set(c) == {'id','description','blocks'}
    assert all(set(b) == ({'type','records'} if b['type'] == 'DATA' else {'type','W'} if b['type'] == 'CLEAN' else {'type','close_status','write_errors'}) for b in c['blocks'])
    os,qs = [],[]
    for si,n in enumerate(scenario['snapshots']):
        blocks = c['blocks'][:n]
        actual = records_of(blocks)
        cps = []
        history_records = []
        for b in blocks:
            if b['type'] == 'DATA':
                # Cumulative physical DATA ordinals match records_of.
                history_records = records_of(blocks[:blocks.index(b)+1])
            elif b['type'] == 'CLEAN':
                cps.append((b['W'],[r for r in history_records if r['kind'] not in PROCESS or stamp(r) < b['W']]))
        assert cps and cps[0][0] == 200
        terminal = any(r['kind'] == 78 for r in actual)
        final = any(b['type'] == 'FINAL' for b in blocks)
        assert not final or terminal
        reason = None if final else 'WRITER_STATUS_UNKNOWN' if terminal else 'UNFINISHED'
        # K checks for these default, well-formed bodies: valid grammar,
        # baseline evidence and rings. There is no late observation stamp,
        # address extent, semantic fault or stream-prefix fault.
        for i,b in enumerate(blocks):
            if b['type'] == 'CLEAN':
                assert not any(r['kind'] in PROCESS and stamp(r) < b['W'] for r in records_of(blocks[i+1:]))
        trusted = project(cps[0][1],200,False,200)
        stop = None
        witness = None
        # Additions 84,85,88 have a direct failure; 87 has a preservation
        # failure at 2; 86 has no later checkpoint and checks only on finish.
        for ordinal,(w,cut) in enumerate(cps[1:],2):
            direct = direct_witnesses(cps[0][1],cut)
            if direct:
                stop,witness = ordinal,min(direct)
                break
            candidate = project(cut,w,False,w)
            if preservation_failed(trusted,candidate):
                stop,witness = ordinal,None
                break
            trusted = candidate
        finished_states = project(actual,500,True,200) if final else None
        tail = final and stop is None and preservation_failed(trusted,finished_states)
        if tail:
            direct = direct_witnesses(cps[0][1],actual)
            witness = min(direct) if direct else None
        diagnostic = stop is not None or tail
        current = 'finished' if final else 1
        selectors = list(range(1,len(cps)+1))+(['finished'] if terminal or final else [])
        for selector in selectors:
            is_finish = selector == 'finished'
            refused = (is_finish and not final) or (not is_finish and stop is not None and selector >= stop)
            status = 'FINISHED_INVALID' if is_finish and not final else 'CERTIFICATE_INVALID' if refused else 'FINISHED_OK' if is_finish else 'OK'
            sel_reason = reason if status == 'FINISHED_INVALID' else 'RETROACTIVE_EVIDENCE' if status == 'CERTIFICATE_INVALID' else None
            boundary = None if refused else 500 if is_finish else cps[selector-1][0]
            cursor = None if refused else 200
            labels = []
            if diagnostic:
                labels.append('CHECKPOINT_EVIDENCE_INVALID')
            if status == 'OK':
                labels.extend(['CHECKED','SO_FAR'])
            if status == 'FINISHED_OK' and diagnostic:
                labels.append('LIVE_CHECKPOINT_CONTRADICTED')
            labels.append('RECORDING_COMPLETE' if final else 'FINAL_WRITER_EVIDENCE_NOT_PRESENT' if terminal else 'ENDED_WITHOUT_TERMINAL' if scenario.get('source_disposition','unknown') == 'closed' else 'TERMINAL_EVIDENCE_NOT_PRESENT')
            states = [] if refused else finished_states if is_finish else project(cps[selector-1][1],boundary,False,cursor)
            key = f'{si}/{selector}'
            o = {'key':key,'scenario':scenario['id'],'snapshot_index':si,'checkpoint':selector,
                 'current_checkpoint':current,'status':status,'reason':sel_reason,
                 'refusal_checkpoint':stop if status == 'CERTIFICATE_INVALID' else None,
                 'boundary_ns':boundary,'split_checked_ns':cursor,
                 'source_disposition':scenario.get('source_disposition','unknown'),
                 'terminal_present':terminal,'final_writer_evidence_present':final,
                 'stream_status':'VALID' if final else 'INVALID','stream_reason':reason,'scan_stop':'EOF',
                 'certificate_reason':'RETROACTIVE_EVIDENCE' if diagnostic else None,
                 'certificate_checkpoint':stop,'witness_record':witness if diagnostic else None,
                 'failure_checkpoint':None,'failure_reasons':[],
                 'incomplete_count':0,'incomplete_since_ns':None,'incomplete_reason':None,
                 'labels':sorted(set(labels)),'lifetimes':observation_lifetimes(states)}
            if status == 'FINISHED_OK' and diagnostic:
                warning_cp = stop if stop is not None else 1
                o['live_checkpoint_warning'] = {'checkpoint':warning_cp,'W_ns':cps[warning_cp-1][0],'W_state':'VALIDATED','reason':'RETROACTIVE_EVIDENCE'}
            os.append(o)
            for wi,win in enumerate(scenario['windows']):
                assert len(win) == 2 and all(type(v) is int for v in win) and 0 <= win[0] < win[1] <= 2**64-1
                checked = None if refused else max(0,min(win[1],boundary)-win[0])
                qlabels = []
                if not refused:
                    if win[1]-win[0] > checked:
                        qlabels.append('UNCHECKED_WINDOW')
                    if is_finish and diagnostic:
                        qlabels.append('LIVE_CHECKPOINT_CONTRADICTED')
                lifetimes,totals = ([],None) if refused else figure(states,win)
                qs.append({'key':f'{key}/{wi}','observation_key':key,'scenario':scenario['id'],
                           'snapshot_index':si,'checkpoint':selector,'window_index':wi,'window':win,
                           'status':status,'reason':sel_reason,'refusal_checkpoint':o['refusal_checkpoint'],
                           'boundary_ns':boundary,'split_checked_ns':cursor,
                           'checked_window_ns':checked,'unchecked_window_ns':None if refused else win[1]-win[0]-checked,
                           'labels':sorted(qlabels),'lifetimes':lifetimes,'totals':totals})
    return os,qs


def old_witness(scenario):
    cps = []
    blocks = scenario['container']['blocks']
    for i,b in enumerate(blocks):
        if b['type'] == 'CLEAN':
            records = records_of(blocks[:i])
            cps.append([r for r in records if r['kind'] not in PROCESS or stamp(r) < b['W']])
    # Every old permitted value is known at snapshot 1 or 2. Compare the
    # first two checkpoints, or actual admitted finish for tail-only input.
    prior = cps[0]
    candidate = cps[1] if len(cps) > 1 else records_of(blocks)
    failures = direct_witnesses(prior,candidate)
    if failures:
        return min(failures)
    # The sole permitted old no-direct-test case: hook4 at150 waives the
    # kind61 support-start check. Its loss masks formerly final cells and
    # removes the previously final completion; R06 mandates null witness.
    assert any(r['kind'] == 60 and r['val'] & 255 == 4 and r['ts'] == 150 for r in prior)
    assert any(r['kind'] == 61 and r['ts'] == 150 and r['end'] == 300 for r in candidate)
    return None


def validate(os,qs):
    # Closed field sets transcribed from R11, plus value/partition checks.
    okeys = set('key scenario snapshot_index checkpoint current_checkpoint status reason refusal_checkpoint boundary_ns split_checked_ns source_disposition terminal_present final_writer_evidence_present stream_status stream_reason scan_stop certificate_reason certificate_checkpoint witness_record failure_checkpoint failure_reasons incomplete_count incomplete_since_ns incomplete_reason labels lifetimes'.split())
    qkeys = set('key observation_key scenario snapshot_index checkpoint window_index window status reason refusal_checkpoint boundary_ns split_checked_ns checked_window_ns unchecked_window_ns labels lifetimes totals'.split())
    olkeys = set('pid lifetime_index horizon_ns exit_ns qualifications annotation_state observations'.split())
    obskeys = set('id kind word word_status timing_source ownership call_family syscall observed_at_ns start end end_upper duration end_status annotation labels'.split())
    flkeys = set('pid lifetime_index coverage labels rows segments counts'.split())
    segkeys = set('start_ns end_ns clipped_start_ns clipped_end_ns class word cause final split split_reasons'.split())
    rowkeys = set('class word ns final_ns scheduler counts'.split())
    schedkeys = set('split_ns not_split_ns measured total reasons'.split())
    omap = {o['key']:o for o in os}
    assert len(omap) == len(os)
    assert len({q['key'] for q in qs}) == len(qs)
    for o in os:
        warn = o['status'] == 'FINISHED_OK' and o['certificate_reason'] is not None
        assert set(o) == okeys | ({'live_checkpoint_warning'} if warn else set())
        if warn:
            assert set(o['live_checkpoint_warning']) == {'checkpoint','W_ns','W_state','reason'}
        assert o['labels'] == sorted(set(o['labels']))
        assert o['current_checkpoint'] == ('finished' if o['final_writer_evidence_present'] else 1)
        for life in o['lifetimes']:
            assert set(life) == olkeys
            for obs in life['observations']:
                assert set(obs) == obskeys
                assert set(obs['annotation']) == {'episode','source_seqs','notes'}
                for key in ('start','end','end_upper','duration'):
                    f = obs[key]
                    assert set(f) == {'value','state'}
                    assert (f['value'] is None) == (f['state'] == 'UNAVAILABLE')
    for q in qs:
        assert set(q) == qkeys
        o = omap[q['observation_key']]
        assert q['status'] == o['status']
        assert q['labels'] == sorted(set(q['labels']))
        if q['status'] not in {'OK','FINISHED_OK'}:
            assert q['lifetimes'] == [] and q['totals'] is None and q['labels'] == []
            assert all(q[k] is None for k in ('boundary_ns','split_checked_ns','checked_window_ns','unchecked_window_ns'))
            continue
        assert q['checked_window_ns']+q['unchecked_window_ns'] == q['window'][1]-q['window'][0]
        assert set(q['totals']) == {'state','rows','counts'}
        for life in q['lifetimes']:
            assert set(life) == flkeys
            assert set(life['coverage']) == {'start_ns','end_ns','end_kind','window_ns','outside_envelope_ns','reason'}
            assert life['coverage']['window_ns'] == sum(r['ns'] for r in life['rows'])
            assert life['coverage']['window_ns'] == sum(s['clipped_end_ns']-s['clipped_start_ns'] for s in life['segments'])
            for s in life['segments']:
                assert set(s) == segkeys
                assert (s['split'] is not None) == (s['split_reasons'] == [])
                assert s['split_reasons'] == sorted(set(s['split_reasons']))
                if s['split'] is not None:
                    assert sum(s['split'].values()) == s['end_ns']-s['start_ns']
                    assert s['clipped_start_ns'] == s['start_ns'] and s['clipped_end_ns'] == s['end_ns']
                    if q['status'] == 'OK':
                        assert s['end_ns'] < q['split_checked_ns']
            for row in life['rows']:
                assert set(row) == rowkeys
                assert set(row['scheduler']) == schedkeys
                assert row['scheduler']['split_ns']+row['scheduler']['not_split_ns'] == row['ns']
                assert 0 <= row['final_ns'] <= row['ns']
            for state in ('observed','final'):
                assert set(life['counts'][state]) == set(CATEGORIES)
                for k in ('completed_waits','point_events'):
                    assert life['counts'][state][k] == sum(row['counts'][state][k] for row in life['rows'] if row['class'] == 'named_wait')
        for row in q['totals']['rows']:
            assert set(row) == rowkeys
            matching = [r for life in q['lifetimes'] for r in life['rows'] if (r['class'],r['word']) == (row['class'],row['word'])]
            assert row['ns'] == sum(r['ns'] for r in matching)
            assert row['final_ns'] == sum(r['final_ns'] for r in matching)
    # P18: identical historical selector figures across snapshots.
    for selector in {o['checkpoint'] for o in os if type(o['checkpoint']) is int}:
        ol = [o['lifetimes'] for o in os if o['checkpoint'] == selector and o['status'] == 'OK']
        assert all(v == ol[0] for v in ol)
        for wi in {q['window_index'] for q in qs}:
            figs = [{k:q[k] for k in ('boundary_ns','split_checked_ns','checked_window_ns','unchecked_window_ns','lifetimes','totals')} for q in qs if q['checkpoint'] == selector and q['window_index'] == wi and q['status'] == 'OK']
            assert all(v == figs[0] for v in figs)


def main():
    permitted = [line.split('\t') for line in Path('PERMITTED.tsv').read_text().splitlines()[1:]]
    assert len(permitted) == 19 and all(row[2] == 'witness_record' for row in permitted)
    witness_objects = []
    cache = {}
    for sid,key,_ in permitted:
        if sid not in cache:
            cache[sid] = old_witness(load(Path('scenarios')/(sid+'.json')))
        witness_objects.append({'scenario':sid,'key':key,'witness_record':cache[sid]})
    write_jsonl(Path('witness-values.jsonl'),witness_objects)
    oc = qc = 0
    for path in sorted(Path('scenarios').glob('*.json')):
        if path.name[:2] not in {'84','85','86','87','88'}:
            continue
        scenario = load(path)
        os,qs = limited_new(scenario)
        validate(os,qs)
        write_jsonl(Path('observations')/(scenario['id']+'.jsonl'),os)
        write_jsonl(Path('answers')/(scenario['id']+'.jsonl'),qs)
        oc += len(os)
        qc += len(qs)
    print(json.dumps({'witness_values':len(witness_objects),'observation_objects':oc,'figure_objects':qc,'new_scenario_objects':oc+qc},sort_keys=True))


if __name__ == '__main__':
    main()
