"""Text edits of the corrected retained rules, with independent typed witnesses.

This inventory is deliberately separate from result-derived normal/exception
and input-removal coverage. Only completed, reached semantic witnesses count.
"""
import copy
import json
from pathlib import Path
import subprocess
import time
import os
import zlib
import struct
from pipeline_p0.protocol import equal, first_difference, InfrastructureError
from pipeline_p6 import cases, mutants, random_append

EDITS = []
def edit(row, name, before, after, tag=None, fields=(), mode='representation'):
    EDITS.append(dict(row=row, name=name, before=before, after=after,
                      tag=tag, fields=fields, mode=mode))

edit('W R06', 'zero-call-is-point',
     '        bool point = r->kind == 32, bounded = r->kind == 66;',
     '''        bool point = r->kind == 32 || (r->kind == 20 && r->ts == r->end), bounded = r->kind == 66;
        if (r->kind == 20 && r->ts == r->end) pgwt_a_mutant_reached();''', 1, ('kind',))
edit('W R07', 'retain-unique-failure-after-second-user',
     mutants.NEAREST_FAILURE['before'], mutants.NEAREST_FAILURE['after'], 1, ('source_seqs',))
edit('W R08', 'discard-raw-read-anchor',
     '    else if (r->kind == 62 || r->kind == 63) *stamp = r->end;',
     '    else if (r->kind == 62 || r->kind == 63) { pgwt_a_mutant_reached();return false; }',
     1, ('start', 'source_seqs'))
edit('W R09', 'tighten-bounded-end-to-entry',
     '        uint64_t root = 0;\n        LTRY(observation_source(m, &o, &root, r->seq));',
     '''        if (bounded && o.end_upper.present) { pgwt_a_mutant_reached();o.end_upper.value=r->ts; }
        uint64_t root = 0;
        LTRY(observation_source(m, &o, &root, r->seq));''', 1, ('end_upper',))
edit('W R10', 'stop-is-observed-return',
     '    item.value.observation = *o;\n    source_builder reader;',
     '''    item.value.observation = *o;
    if (!strcmp(o->timing_source,"kernel_call") && !strcmp(o->end_status,"unknown_at_stop")) {
        pgwt_a_mutant_reached();item.value.observation.end=(pgwt_waits_optional){true,m->input.stop};
        item.value.observation.end_status="observed";
    }
    source_builder reader;''', 1, ('end', 'end_status'), 'batch')
edit('W R11', 'forget-retained-episode-identity',
     '            m->pending_episode = o.episode;\n            m->pending_word = (pgwt_a_word){!o.word_unknown, o.word};',
     '''            pgwt_a_mutant_reached();m->pending_episode = r->seq;
            m->pending_word = (pgwt_a_word){!o.word_unknown, o.word};''', 1, ('episode',))
edit('W R12', 'discard-retry-source',
     '    LTRY(observation_source(m, &o, &root, sequence));\n    LTRY(observation_note(&o, notes, note));',
     '''    if (!strcmp(note,"retry")) pgwt_a_mutant_reached();
    else LTRY(observation_source(m, &o, &root, sequence));
    LTRY(observation_note(&o, notes, note));''', 1, ('source_seqs',))
edit('W R13', 'ignore-transparent-predecessor',
     '    if (!record_transparent(r)) {\n        m->predecessor = *r;',
     '''    if (record_transparent(r)) pgwt_a_mutant_reached();
    { m->predecessor = *r;''', 1, ('source_seqs', 'notes', 'kind'))
edit('W R14', 'approximate-continuation-word',
     'c->kind == 32 && c->flags == 16 && c->val == a->val && c->ts == c->end && c->ts >= b->ts;',
     '''c->kind == 32 && c->flags == 16 &&
        (c->val == a->val || (pgwt_a_mutant_reached(),true)) && c->ts == c->end && c->ts >= b->ts;''',
     1, ('source_seqs', 'kind'))
edit('W R15', 'discard-first-store-anchor',
     '        if (anchor && anchor->agrees && anchor->word != r->val &&',
     '        if (anchor) pgwt_a_mutant_reached();\n        if (false && anchor && anchor->agrees && anchor->word != r->val &&',
     1, ('start', 'source_seqs'))
edit('W R16', 'discard-closing-store-source',
     '    LTRY(get_observation(m, m->open_store_id, &o, notes, &root));\n    LTRY(observation_source(m, &o, &root, r->seq));',
     '    LTRY(get_observation(m, m->open_store_id, &o, notes, &root));\n    pgwt_a_mutant_reached();',
     1, ('source_seqs',))
edit('W R17', 'ignore-exit-interruption',
     '    PGWT_LIFE_ROW(11);\n    m->store_zero = false;',
     '    PGWT_LIFE_ROW(11);\n    if (exit) { pgwt_a_mutant_reached();return 0; }\n    m->store_zero = false;',
     1, ('kind', 'end_status', 'notes'))
edit('W R18', 'skip-kind61-batch-dependency',
     '        if (r->kind == 61) { PGWT_LIFE_ROW(12);needs_batch = life_departure("kind61"); }',
     '        if (r->kind == 61) { PGWT_LIFE_ROW(12);pgwt_a_mutant_reached(); }', mode='route')
edit('W R19', 'ignore-open-store-overlap',
     '            if (raw_call_kind(r->kind) && r->ts<r->end) {\n                if (r->ts<support_end || r->ts<loss_end || active) {',
     '''            if (raw_call_kind(r->kind) && r->ts<r->end) {
                if (active) pgwt_a_mutant_reached();
                if (r->ts<support_end || r->ts<loss_end) {''', mode='route')
edit('W R20', 'omit-symmetric-overlap-qualification',
     '    item.value.observation = *o;\n    source_builder reader;',
     '''    item.value.observation = *o;
    const char *qualified[LIFE_NOTES];size_t used=0;
    for (size_t i=0;i<o->note_count;++i) {
        if (!strcmp(o->notes[i],"call_overlap")) pgwt_a_mutant_reached();
        else qualified[used++]=o->notes[i];
    }
    item.value.observation.notes=qualified;item.value.observation.note_count=used;
    source_builder reader;''', 1, ('notes',))
edit('W R21', 'ignore-accounting-only-67',
     '        if (!rc && r.kind == 67) {\n            pgwt_a_item support;',
     '        if (!rc && r.kind == 67) pgwt_a_mutant_reached();\n        if (false && !rc && r.kind == 67) {\n            pgwt_a_item support;',
     2, ('interval',))
edit('W R22', 'freeze-silent-stop-view',
     '    candidate->accounting.view_cut = *cut;',
     '    pgwt_a_mutant_reached();candidate->accounting.view_cut = origin->waits->cut;', 6, ('interval',))

edit('A R05', 'freeze-envelope-end',
     '        item->value.life.b = t->waits->cut.b;item->value.life.ends_at_exit = life_closed(t->waits);',
     '        pgwt_a_mutant_reached();item->value.life.b = t->base_b;item->value.life.ends_at_exit = life_closed(t->waits);',
     0, ('boundary', 'b'))
edit('A R06', 'discard-exterior-query-duration',
     '    return pgwt_accounting_query(result.verdict, &q->wake, &cursor, q->window,',
     '''    pgwt_a_mutant_reached();
    pgwt_a_window clipped=q->window;
    if (clipped.r>life->waits->cut.b) clipped.r=life->waits->cut.b;
    return pgwt_accounting_query(result.verdict, &q->wake, &cursor, clipped,''', mode='accounting')
edit('A R07', 'forget-67-predecessor-support',
     '                if (!rc) support.value.support.s = observation_stamp(&previous.record);',
     '                if (!rc) { pgwt_a_mutant_reached();support.value.support.s = r.ts; }',
     2, ('interval',))
edit('A R08', 'keep-hook4-mask-open-after-store',
     '                    if (record.ts < item.value.mask.e) item.value.mask.e = record.ts;',
     '                    if (record.ts < item.value.mask.e) pgwt_a_mutant_reached();',
     3, ())
# The refresh rule now also lowers start when an open fragment closes or is
# replaced. A suffix-only fault must suppress that equivalent route as well;
# the original segment-field assertion and inventory remain unchanged.
edit('A R09', 'repartition-only-suffix-of-changed-support',
     ['            if (support.value.support.s < start) start = support.value.support.s;',
      '''            if (!rc && !cow_support_equal(&support, &previous, false) && previous.value.support.s < start)
                start = previous.value.support.s;''',
      '        start = trusted->waits->open_store_start.value;'],
     ['            if (support.value.support.s < start) pgwt_a_mutant_reached();',
      '''            if (!rc && !cow_support_equal(&support, &previous, false) && previous.value.support.s < start)
                pgwt_a_mutant_reached();''',
      '        pgwt_a_mutant_reached();'],
     6, ('class', 'cause', 'interval'))
edit('A R10', 'retain-old-h-evidence-boundary',
     ['''        if (at == t->manifest.counts[PGWT_A_BOUNDARY]) return life_batch("O1_only_old_h");
        pgwt_a_item boundary;
        LTRY(tape_item(t, PGWT_A_BOUNDARY, at, &boundary));
        if (boundary.value.boundary.stamp != old->h.value) return life_batch("O1_only_old_h");''',
      '    pgwt_a_window edge = {true, oldb, oldb};'],
     ['''        if (at == t->manifest.counts[PGWT_A_BOUNDARY]) pgwt_a_mutant_reached();
        else {
            pgwt_a_item boundary;
            LTRY(tape_item(t, PGWT_A_BOUNDARY, at, &boundary));
            if (boundary.value.boundary.stamp != old->h.value) pgwt_a_mutant_reached();
        }''',
      '''    if (before->h.present && !option_equal(before->h,after->h)) {
        pgwt_a_item stale={0};stale.tag=PGWT_A_BOUNDARY;stale.value.boundary.stamp=before->h.value;
        LTRY(cow_items_add(&new_boundaries,&stale));pgwt_a_mutant_reached();
    }
    pgwt_a_window edge = {true, oldb, oldb};'''], 6, ('interval',))
edit('A R11', 'deduplicate-snapshot-by-stamp',
     '        if (last->count == 1 && last->p == p && last->s == s) return 0;',
     '''        if (last->count == 1 && last->p == p && last->s == s) return 0;
        pgwt_a_mutant_reached();return 0;''', 5, ())
edit('A R12', 'lose-wake-context',
     '    if (!rc) rc = pgwt_accounting_live_render(state, &q->wake, summary);',
     '''    pgwt_a_wake missing={"absent",{false,0},false};pgwt_a_mutant_reached();
    if (!rc) rc = pgwt_accounting_live_render(state, &missing, summary);''', mode='live')
edit('A R13', 'forget-conflicted-adjacency',
     '    if (!a.present || !b.present) return 0;\n    return pgwt_accounting_live_arithmetic',
     '''    if (!a.present || !b.present) return 0;
    if (a.count>1) { pgwt_a_mutant_reached();a.count=1; }
    return pgwt_accounting_live_arithmetic''', 9, ())
edit('A R14', 'lose-Sc-band-update', mutants.LOST_SC['before'], mutants.LOST_SC['after'], mode='live')
edit('A R15', 'omit-new-aggregate-contributions',
     '        LTRY(pgwt_accounting_live_adjust_pair(life->cumulative, life->trailing, &cursor, cumulative, trailing, insert != 0));',
     '''        if (insert) pgwt_a_mutant_reached();
        else LTRY(pgwt_accounting_live_adjust_pair(life->cumulative, life->trailing, &cursor, cumulative, trailing, false));''',
     mode='live')
edit('A R16', 'omit-crossing-query-segment',
     '    LTRY(index_lower(c->tape, PGWT_A_SEGMENT, c->window.l, true, true, &c->begin[0]));',
     '    pgwt_a_mutant_reached();LTRY(index_lower(c->tape, PGWT_A_SEGMENT, c->window.l, false, false, &c->begin[0]));',
     mode='accounting')
edit('A R17', 'ignore-original-mask-for-completion',
     '    if (!rc && masks.count) count->value.count.category = "unattributed_completions";',
     '    if (!rc && masks.count) pgwt_a_mutant_reached();', 7, ('category',))
# These controls discard an actual retained reducer result before installation.
REDUCED = '        if (!rc) rc = pgwt_accounting_retained_observation(&m->input, &o, interruption, &m->config.memory, &support, &count, &has_count);'
for row, category in (('A R18', 'point_events'), ('A R19', 'unclassified_calls')):
    edit(row, 'discard-' + category, REDUCED,
         REDUCED + '\n        if (!rc && has_count && !strcmp(count.value.count.category,"' + category + '")) { pgwt_a_mutant_reached();has_count=false; }',
         7, ('category',))
edit('A R20', 'move-interruption-disposition-to-current-stop',
     '    if (found) { if (retained<o->observed_at) return -3;*stamp=(pgwt_waits_optional){true,retained};return 0; }',
     '    if (found) { if (retained<o->observed_at) return -3;pgwt_a_mutant_reached();*stamp=(pgwt_waits_optional){true,m->cut.b};return 0; }',
     7, ('stamp',))
edit('A R21', 'include-count-at-h-in-final',
     mutants.WRONG_F_COUNT['before'], mutants.WRONG_F_COUNT['after'], mode='live')
edit('A R22', 'retain-stale-qualification-catalog',
     '    if (!rc && qualifications_changed) rc = cow_publish_quals(t);',
     '    if (!rc && qualifications_changed) { pgwt_a_mutant_reached();if (false) rc = cow_publish_quals(t); }', 9, ())


def projection(items, definition):
    result=[]
    for item in items:
        if item['tag'] != definition['tag']:
            continue
        value=item['value']
        if definition['fields']:
            value={k:value[k] for k in definition['fields'] if isinstance(value,dict) and k in value}
        result.append(value)
    return result


def changed_field(clean, wrong, definition):
    mode=definition['mode']
    if mode=='representation':
        return first_difference(projection(clean['actual'],definition),projection(wrong['actual'],definition)) is not None
    if mode=='accounting':
        for expected,actual in zip(clean.get('accounting',()),wrong.get('accounting',())):
            if expected.get('status')!='OK' or actual.get('status')!='OK':
                continue
            for left,right in zip(expected.get('lifetimes',()),actual.get('lifetimes',())):
                if definition['row']=='A R06':
                    if first_difference(left['coverage']['outside_envelope_ns'],right['coverage']['outside_envelope_ns']) is not None:
                        return True
                elif first_difference(left.get('classes'),right.get('classes')) is not None:
                    return True
        return False
    if mode=='live':
        for key in ('cumulative','trailing'):
            left,right=clean.get(key),wrong.get(key)
            if left is None or right is None:
                continue
            row=definition['row']
            if row=='A R21':
                if first_difference(left['counts']['final'],right['counts']['final']) is not None:
                    return True
            elif row=='A R15':
                if first_difference(left['rows'],right['rows']) is not None:
                    return True
            elif row in ('A R12','A R14'):
                if first_difference([r['scheduler'] for r in left['rows']], [r['scheduler'] for r in right['rows']]) is not None:
                    return True
        if definition['row']=='A R10':
            return any(first_difference([[s['start_ns'],s['end_ns']] for s in clean.get(key,())],
                                        [[s['start_ns'],s['end_ns']] for s in wrong.get(key,())]) is not None
                       for key in ('cumulative_segments','trailing_segments'))
        return False
    return clean['route']=='NEEDS_BATCH' and wrong['route']=='READY'


def self_test():
    rule=EDITS[0]
    clean=dict(actual=[dict(tag=1,observation_id=7,raw_ordinal=None,
                            value=dict(kind='completed_kernel_call',word=1))])
    for label,field,value in (('unrelated-word','word',2),('unrelated-identity','observation_id',8)):
        wrong=copy.deepcopy(clean)
        target=wrong['actual'][0] if field=='observation_id' else wrong['actual'][0]['value']
        target[field]=value
        equal(False,changed_field(clean,wrong,rule),'frontier intended field '+label)
    wrong=copy.deepcopy(clean);wrong['actual'][0]['value']['kind']='point'
    equal(True,changed_field(clean,wrong,rule),'frontier intended kind positive')
    exterior=next(d for d in EDITS if d['row']=='A R06')
    equal(False,changed_field(dict(accounting=[dict(status='OK',lifetimes=[])]),
        dict(accounting=[dict(status='BAD_WINDOW',lifetimes=[])]),exterior),
        'frontier unrelated refusal cannot kill exterior rule')
    print('SELF_FRONTIER unrelated_fields_identity_and_refusal=rejected intended_kind=detected PASS',flush=True)


def batch_witness(binary, clean_binary, p3, p2, definition):
    refs=p3.references()
    fixtures,_=p2.load(refs[0],refs[1])
    for label,fixture in fixtures.items():
        if not any(r['kind'] in (53,54) for r in fixture['records']):
            continue
        fixture=dict(fixture,windows=[[0,2**64-1]])
        clean=p3.run(clean_binary,[fixture],inspect=True)[0]
        equal('OK',clean['exec'],'frontier actual-finish baseline '+label)
        p3.check_prepared(fixture,clean['prepared'],refs)
        wrong=p3.run(binary,[fixture],inspect=True)[0]
        if wrong['exec']!='OK' or not wrong['stats']['mutant_reached']:
            continue
        a=projection(clean['prepared'],definition)
        b=projection(wrong['prepared'],definition)
        if first_difference(a,b) is None:
            continue
        return mutants.semantic_decision('FRONTIER-'+definition['row'],definition['name'],
            executed=True,reached=True,expected_witness=label,actual_witness=label,
            baseline_equal=True,different=True,intended_difference=True)+' witness='+label+' source=actual-finish-anchor'
    return None


def history_prefixes(packet):
    pid,index,states,windows=struct.unpack_from('<4Q',packet)
    at=32+16*windows
    for number in range(states):
        length=struct.unpack_from('<7Q',packet,at)[6]
        at+=56+length+8*(length//64)
        if number:
            yield struct.pack('<4Q',pid,index,number+1,windows)+packet[32:at]
    if at!=len(packet):
        raise InfrastructureError('frontier prefix packet framing')


def suite(work, jobs, compiler, build, rows=None, clean_binary=None, p3=None, p2=None):
    equal(list(cases.FRONTIER_ROWS),[d['row'] for d in EDITS],'frontier edit inventory')
    source=(Path(__file__).resolve().parents[2]/'src/core/pure_life.c').read_text()
    selected=[d for d in EDITS if rows is None or d['row'] in rows]
    outcomes=[]
    for definition in selected:
        start=time.monotonic();load=os.getloadavg()
        changed_source=source
        befores=definition['before'] if isinstance(definition['before'],list) else [definition['before']]
        afters=definition['after'] if isinstance(definition['after'],list) else [definition['after']]
        for before,after in zip(befores,afters):
            if changed_source.count(before)!=1:
                raise InfrastructureError(definition['row']+' missing/ambiguous anchor')
            changed_source=changed_source.replace(before,after)
        directory=work/('frontier-'+definition['row'].replace(' ','-'))
        directory.mkdir()
        path=directory/'pure_life.c';path.write_text(changed_source)
        binary=build(directory,compiler,life_source=path)
        if definition['mode']=='batch':
            killed=batch_witness(binary,clean_binary,p3,p2,definition)
            outcomes.append((definition['row'],'KILLED' if killed else 'SURVIVED'))
            print(killed or 'FRONTIER-'+definition['row']+' SURVIVED actual-finish',flush=True)
            continue
        bit=cases.FRONTIER_ROWS.index(definition['row'])
        preferred={'W R20':'same-batch-overlap','A R10':'old-h-scheduler','W R11':'known-retry',
                   'W R13':'transparent-predecessor','W R14':'mismatched-triple','W R22':'silent-stop',
                   'A R22':'new-qualification','A R20':'barrier-disposition','A R14':'Sc-only-advance'}.get(definition['row'],'')
        ranked=sorted(jobs,key=lambda job:(not (preferred and ('frontier:'+preferred+':') in job[0]),not job[0].startswith('frontier:'),not any(m['rows']&(1<<bit) for m in job[2]['measurements']),len(job[2]['steps'])))
        killed=None;failed=0
        def attempts():
            for label,packet,baseline,_ in ranked:
                for prefix in history_prefixes(packet):
                    yield label,prefix,baseline
        for label,packet,baseline in attempts():
            try:
                answer=random_append.execute(binary,packet)
            except InfrastructureError:
                failed+=1
                continue
            equal(0,answer['used'],'frontier cleanup '+label)
            numerical=json.loads(zlib.decompress(baseline['numerical']))
            for i,(old,wrong,rendered) in enumerate(zip(baseline['steps'],answer['steps'],numerical)):
                clean=dict(old,**rendered,route=baseline['measurements'][i]['route'])
                equal(wrong['before'],wrong['trusted_again'],'frontier trusted survival '+label+':'+str(i))
                reached=any(wrong.get(k,False) for k in ('mutant_reached','fallback_mutant_reached','query_mutant_reached'))
                if not reached or first_difference(clean['before'],wrong['before']) is not None:
                    continue
                if not changed_field(clean,wrong,definition):
                    continue
                witness=label+':'+str(i)
                different=first_difference(clean['actual'],wrong['actual']) is not None
                if definition['mode']!='representation':
                    different=changed_field(clean,wrong,definition)
                killed=mutants.semantic_decision('FRONTIER-'+definition['row'],definition['name'],
                    executed=True,reached=reached,expected_witness=witness,actual_witness=witness,
                    baseline_equal=True,different=different,intended_difference=True)
                print(killed+' witness='+witness+' discarded_execution_probes='+str(failed)+
                      ' elapsed_seconds='+str(round(time.monotonic()-start,3))+
                      ' load_start='+str(load)+' load_end='+str(os.getloadavg()),flush=True)
                break
            if killed:
                break
        outcomes.append((definition['row'],'KILLED' if killed else 'SURVIVED'))
        if not killed:
            print('FRONTIER-'+definition['row']+' SURVIVED execution_probes='+str(failed)+
                  ' elapsed_seconds='+str(round(time.monotonic()-start,3))+' load='+str(os.getloadavg()),flush=True)
    print('FRONTIER_EDIT_RESULTS '+json.dumps(outcomes),flush=True)
    if len(selected)==35 and all(status=='KILLED' for _,status in outcomes):
        print('FRONTIER_MUTANTS killed=35 survived=0 invalid=0',flush=True)
    else:
        raise AssertionError('FRONTIER edits incomplete '+json.dumps(outcomes))


@random_append.rig.isolated_references
def extra_jobs(binary,args,p3):
    """Independent inputs needed by rare retained multiplicity/episode rules."""
    from collections import Counter
    import tempfile
    from pipeline_p0.oracle import Frozen,References
    rig=random_append.rig
    frozen=Frozen(Path(__file__).resolve().parents[2],args)
    result=[];all_measured=[]
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-frontier-oracle-') as name:
        refs=References(frozen.copy_tree(Path(name)/'expected',readonly=True))
        inputs=list(cases.append_inputs(frozen.fixtures['W'],frozen.fixtures['A'],args.seed,32))
        word=0x05000001
        def point(kind,ts,seq,val=0,end=None,**extra):
            value=dict(kind=kind,pid=7,seq=seq,flags=24 if seq==1 else 16,
                       ts=ts,end=ts if end is None else end,val=val)
            value.update(extra)
            return value
        inputs += [('Sc-only-advance',0,[point(20,1,1,word,2),point(20,10,2,word,11)],None),
                   ('unknown-start-loss',0,[point(1,100,1,word,4096),point(1,150,2,0,4096),point(61,150,3,1,300),point(1,320,4,0,4096)],None),
                   ('observed-start-loss',0,[point(1,90,1,0,4096),point(1,100,2,word,4096),point(1,150,3,0,4096),point(61,150,4,1,300),point(1,320,5,0,4096)],None),
                   ('silent-stop',0,[point(20,1,1,word,2),point(20,50,2,word,60)],None),
                   ('new-qualification',0,[point(20,10,1,word,20),point(20,30,2,word,40,pre0=3,pre1=1,slp0=2,slp1=0)],None),
                   ('barrier-disposition',0,[point(1,1,1,0,4096),point(1,10,2,word,4096),dict(random_append.failure(4,20),pid=7,seq=3)],None),
                   ('old-h-scheduler',0,[point(1,50,1,0,4096),dict(random_append.failure(3,100),pid=7,seq=2),point(1,200,3,0,4096,pre0=10,pre1=10,slp0=20,slp1=20),point(1,300,4,0,4096,pre0=10,pre1=10,slp0=20,slp1=20)],None),
                   ('same-batch-overlap',0,[point(20,1,1,word,2),point(20,10,2,word,14),point(20,11,3,word,16)],None),
                   ('known-retry',0,[point(20,10,1,word,20),point(30,20,2),
                    point(20,30,3,word,40),point(30,40,4),point(20,50,5,word,60)],None),
                   ('mismatched-triple',0,[point(66,10,1,word,20,flags=56),point(30,20,2),
                    point(32,30,3,word+1)],None),
                   ('transparent-predecessor',0,[point(20,10,1,word,20),point(30,20,2),
                    dict(random_append.failure(1,25),pid=7,seq=3),point(32,30,4,word)],None),
                   ('raw-anchor-joint',0,[point(20,1,1,word,2),point(62,5,2,0,10),
                    point(1,20,3,word+1,4096),point(1,30,4,0,4096)],None)]
        totals=Counter()
        for family,variant,records,preferred in inputs:
            refs.clear();label='frontier:'+family+':'+str(variant)
            key,models=rig.append_models(refs,records,preferred,label)
            if family=='Sc-only-advance':
                selected=models[1]
                held=refs.F.make_model(selected['raw'],selected['writer'],selected['records'],selected['process'],checkpoint=424242,cursor=2)
                held['boundary']=selected['boundary']
                if held['admission_reason'] is not None:
                    raise InfrastructureError('held Sc fixture refused')
                models=[held,rig.advance_boundary(refs,held,held['boundary'],True),models[-1]]
            if family=='silent-stop':
                models=models[:1]+[rig.advance_boundary(refs,models[0],20,True)]+models[1:]
            if family in ('transparent-predecessor','raw-anchor-joint','same-batch-overlap'):
                models=models[:1]+models[2:]
            windows,packet=random_append.packet_for(key,models,1<<40)
            answer=random_append.execute(binary,packet)
            measured,full=random_append.check_history(p3,refs,key,models,windows,answer,1<<40,label)
            all_measured.extend(measured)
            cases.append_work_assertion(measured)
            cases.full_replay_assertion(full);cases.full_audit_assertion(full)
            numerical=json.dumps([{k:step[k] for k in random_append.RESULT_FIELDS if k in step}
                                  for step in answer['steps']],sort_keys=True,separators=(',',':')).encode()
            result.append((label,packet,dict(steps=[{k:step[k] for k in ('before','actual','batch')}
                for step in answer['steps']],numerical=zlib.compress(numerical,1),measurements=measured),set()))
            totals[family]+=len(measured)
        frozen.verify_unchanged()
    cases.append_route_assertion(all_measured)
    print('FRONTIER_SUPPLEMENT histories='+str(len(result))+' transitions='+str(sum(totals.values()))+
          ' complete_B_and_independent=equal route_and_work=PASS',flush=True)
    return result
