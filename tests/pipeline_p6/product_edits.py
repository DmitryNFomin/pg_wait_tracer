"""The additional product faults, separate from the 35 retained-rule edits."""
import copy
import json
from pathlib import Path
import subprocess
import time
import os
import zlib
from pipeline_p0.protocol import equal,first_difference,InfrastructureError
from pipeline_p6 import frontier,random_append,mutants

ROOT=Path(__file__).resolve().parents[2]


def definition(name,edits,kind='life',preferred='',rule=None,match=None):
    return dict(name=name,edits=edits,kind=kind,preferred=preferred,rule=rule,match=match)


def inherited(name,row):
    rule=copy.deepcopy(next(d for d in frontier.EDITS if d['row']==row))
    before=rule['before'] if isinstance(rule['before'],list) else [rule['before']]
    after=rule['after'] if isinstance(rule['after'],list) else [rule['after']]
    return definition(name,list(zip(before,after)),rule=rule)


REBUILD_ANCHOR='''    LTRY(pgwt_waits_machine_rebuild(&trusted->waits->config, &trusted->waits->input,
                                   complete, cut, &m));
    return life_wrap(m, out);'''

# Keep the old returned fragment after a loss at its closing store. The copied
# fields are native W reducer fields; source locators and fresh storage stay new.
CLOSED_HELPER='''static int control_stale_closed(const pgwt_life *trusted,pgwt_waits_machine *m)
{
    life_tape *old=life_accounting(trusted),*fresh=&m->observations;
    for (uint64_t i=0;i<old->manifest.counts[PGWT_A_OBSERVATION];++i) {
        PGWT_LIFE_WORK(L_CONTROL,1);pgwt_a_item previous;
        LTRY(tape_item(old,PGWT_A_OBSERVATION,i,&previous));
        pgwt_waits_observation *p=&previous.value.observation;
        if (strcmp(p->kind,"store_wait") || !p->end.present || !trusted->waits->cut.h.present || p->end.value>trusted->waits->cut.h.value) continue;
        for (uint64_t j=0;j<fresh->manifest.counts[PGWT_A_OBSERVATION];++j) {
            PGWT_LIFE_WORK(L_CONTROL,1);pgwt_a_item next;
            LTRY(tape_item(fresh,PGWT_A_OBSERVATION,j,&next));
            if (next.value.observation.id!=p->id || strcmp(next.value.observation.kind,"diagnostic")) continue;
            uint64_t offset;life_disk_item d;
            LTRY(offset_at(fresh->manifest.begin[PGWT_A_OBSERVATION],j,sizeof(d),&offset));
            LTRY(file_read_at(&fresh->data,offset,&d,sizeof(d)));
            LTRY(disk_word_code(p->kind,&d.strings[0]));LTRY(disk_word_code(p->end_status,&d.strings[5]));
            LTRY(disk_word_code(p->ownership,&d.strings[6]));
            d.item.value.observation.end=p->end;d.item.value.observation.end_upper=p->end_upper;
            d.item.value.observation.duration_ns=p->duration_ns;
            LTRY(file_seek(&fresh->data,offset));LTRY(file_write(&fresh->data,&d,sizeof(d)));
            pgwt_a_mutant_reached();
        }
    }
    return file_flush(&fresh->data);
}
'''

# A successful B must replace unpreserved categories and causes as well as
# preserved classes. This fault carries those old native fields across B.
STALE_B_HELPER='''static int control_stale_B(const pgwt_life *trusted,pgwt_life *fresh)
{
    life_tape *old=life_accounting(trusted),*next=&fresh->accounting;
    const unsigned tags[]={PGWT_A_COUNT,PGWT_A_SEGMENT};
    for (unsigned k=0;k<2;++k) {
        unsigned tag=tags[k];
        for (uint64_t i=0;i<old->manifest.counts[tag];++i) {
            PGWT_LIFE_WORK(L_CONTROL,1);pgwt_a_item previous;LTRY(tape_item(old,tag,i,&previous));
            for (uint64_t j=0;j<next->manifest.counts[tag];++j) {
                PGWT_LIFE_WORK(L_CONTROL,1);pgwt_a_item item;LTRY(tape_item(next,tag,j,&item));
                const char *keep=NULL;unsigned lane=0;bool replace=false;
                if (tag==PGWT_A_COUNT && previous.observation_id.present && item.observation_id.present &&
                    previous.observation_id.value==item.observation_id.value && previous.value.count.stamp==item.value.count.stamp &&
                    strcmp(previous.value.count.category,item.value.count.category)) {
                    keep=previous.value.count.category;replace=true;
                } else if (tag==PGWT_A_SEGMENT && previous.value.segment.s==item.value.segment.s && previous.value.segment.e==item.value.segment.e &&
                    !strcmp(previous.value.segment.row.class_name,item.value.segment.row.class_name)) {
                    const char *a=previous.value.segment.row.cause,*b=item.value.segment.row.cause;
                    if (!((!a && !b) || (a && b && !strcmp(a,b)))) { keep=a;replace=true;lane=1; }
                }
                if (!replace) continue;
                uint64_t offset;life_disk_item d;
                LTRY(offset_at(next->manifest.begin[tag],j,sizeof(d),&offset));LTRY(file_read_at(&next->data,offset,&d,sizeof(d)));
                LTRY(disk_word_code(keep,&d.strings[lane]));
                LTRY(file_seek(&next->data,offset));LTRY(file_write(&next->data,&d,sizeof(d)));pgwt_a_mutant_reached();
                if (tag==PGWT_A_SEGMENT) for (uint64_t row=0;row<next->manifest.counts[PGWT_A_ROW];++row) {
                    PGWT_LIFE_WORK(L_CONTROL,1);pgwt_a_item catalog;LTRY(tape_item(next,PGWT_A_ROW,row,&catalog));
                    const char *a=catalog.value.row.cause,*b=item.value.segment.row.cause;
                    if (strcmp(catalog.value.row.class_name,item.value.segment.row.class_name) ||
                        !((!a && !b) || (a && b && !strcmp(a,b)))) continue;
                    uint64_t row_offset;life_disk_item rd;
                    LTRY(offset_at(next->manifest.begin[PGWT_A_ROW],row,sizeof(rd),&row_offset));
                    LTRY(file_read_at(&next->data,row_offset,&rd,sizeof(rd)));LTRY(disk_word_code(keep,&rd.strings[1]));
                    LTRY(file_seek(&next->data,row_offset));LTRY(file_write(&next->data,&rd,sizeof(rd)));
                }
            }
        }
    }
    return file_flush(&next->data);
}
'''


def values(step,tag):
    return [i['value'] for i in step['actual'] if i['tag']==tag]


def closed_difference(clean,wrong):
    expected={o['id']:o for o in values(clean,1)}
    actual={o['id']:o for o in values(wrong,1)}
    return any(o['kind']=='diagnostic' and key in actual and actual[key]['kind']=='store_wait'
               for key,o in expected.items())


def stale_B_difference(clean,wrong):
    counts=first_difference(values(clean,7),values(wrong,7)) is not None
    causes=first_difference([v['cause'] for v in values(clean,6)],[v['cause'] for v in values(wrong,6)]) is not None
    return clean['comparison']['preserved'] and counts and causes


def comparison_difference(clean,wrong):
    equal(clean['actual'],wrong['actual'],'query-limited comparison representation unchanged')
    equal(clean['batch'],wrong['batch'],'query-limited comparison B unchanged')
    a,b=clean['comparison'],wrong['comparison']
    return a['identity_equal']==b['identity_equal'] and a['first_direct_ordinal']==b['first_direct_ordinal'] and not a['preserved'] and b['preserved']


def cut_difference(clean,wrong):
    for key in ('cumulative_segments','trailing_segments'):
        a={(s['start_ns'],s['end_ns']):s for s in clean.get(key,())}
        b={(s['start_ns'],s['end_ns']):s for s in wrong.get(key,())}
        if any('WINDOW_CUT' in s['split_reasons'] and k in b and 'WINDOW_CUT' not in b[k]['split_reasons'] for k,s in a.items()):
            return True
    return False


def subtraction_difference(clean,wrong):
    a,b=clean.get('trailing'),wrong.get('trailing')
    if a is None or b is None:
        return False
    return first_difference([r['scheduler'] for r in a['rows']],[r['scheduler'] for r in b['rows']]) is not None


SEMANTIC=[
 definition('stale-closed-fragment',[
    ('int pgwt_life_rebuild(const pgwt_life *trusted,',CLOSED_HELPER+'\nint pgwt_life_rebuild(const pgwt_life *trusted,'),
    (REBUILD_ANCHOR,REBUILD_ANCHOR.replace('    return life_wrap(m, out);',
        '''    int rc=0;
    if (trusted->waits->raw_count && !cut->finished) rc=control_stale_closed(trusted,m);
    if (rc) { (void)pgwt_waits_machine_close(m);return rc; }
    return life_wrap(m,out);'''))],preferred='unknown-start-loss',match=closed_difference),
 inherited('retained-old-h','A R10'),
 definition('stale-count-cause-after-B',[
    ('int pgwt_life_rebuild(const pgwt_life *trusted,',STALE_B_HELPER+'\nint pgwt_life_rebuild(const pgwt_life *trusted,'),
    (REBUILD_ANCHOR,REBUILD_ANCHOR.replace('    return life_wrap(m, out);',
        '''    int rc=life_wrap(m,out);
    if (!rc && trusted->waits->raw_count && !cut->finished) rc=control_stale_B(trusted,*out);
    if (rc && *out) { (void)pgwt_life_close(*out);*out=NULL; }
    return rc;'''))],preferred='unknown-start-loss',match=stale_B_difference),
 definition('query-limited-comparison',[
    ('        if (!left.final) continue;',
     '''        if (!left.final) continue;
        if (old->waits->cut.h.present && left.e<=old->waits->cut.h.value) { pgwt_a_mutant_reached();continue; }'''),
    ('    pgwt_a_item item;LTRY(cow_decode(a,PGWT_A_SEGMENT,node,&item));',
     '''    pgwt_a_item item;LTRY(cow_decode(a,PGWT_A_SEGMENT,node,&item));
    if (old->waits->cut.h.present && item.value.segment.e<=old->waits->cut.h.value) { pgwt_a_mutant_reached();return 0; }''')],
    preferred='observed-start-loss',match=comparison_difference),
 inherited('stale-generation-accumulator','A R15'),
 definition('omitted-WINDOW_CUT',[
    ('        if (r-l<item->value.segment.e-item->value.segment.s) bits|=1u<<9;',
     '        if (r-l<item->value.segment.e-item->value.segment.s) pgwt_a_mutant_reached();',2)],kind='accounting',match=cut_difference),
]

# Component-wise subtraction of published figures treats a withheld clipped
# triple as zero and cannot reconstruct the remaining whole-segment reasons.
SUBTRACTION='''        if (item.tag==PGWT_A_SEGMENT) {
            uint64_t l=hi(item.value.segment.s,before.l),r=lo(item.value.segment.e,after.l);
            if (l<r) {
                live_row *row=NULL;TRY(live_writable(s,item.value.segment.row,&row));
                uint32_t bits=item.value.segment.reasons&8191u;
                if (r-l<item.value.segment.e-item.value.segment.s) bits|=1u<<9;
                figures published;memset(&published,0,sizeof(published));TRY(contribution(&published,r-l,bits,&item));
                TRY(live_change(&row->f.f.length,published.length,false));
                TRY(live_change(&row->f.f.split,published.split,false));
                TRY(live_change(&row->f.f.cpu,published.cpu,false));TRY(live_change(&row->f.f.rq,published.rq,false));
                TRY(live_change(&row->f.f.asleep,published.asleep,false));
                if (item.value.segment.reasons&(1u<<13)) TRY(live_change(&row->f.final,num(r-l),false));
                pgwt_a_mutant_reached();
            }
        } else {
            pgwt_a_window removed={true,before.l,after.l};TRY(live_apply_item(s,&item,removed,false));
        }'''
SEMANTIC[1]['preferred']='old-h-scheduler'
SEMANTIC[4]['preferred']='mismatched-triple'
SEMANTIC.append(definition('subtraction-of-published-answers',[
    ('        TRY(live_apply_item(s,&item,before,false));TRY(live_apply_item(s,&item,after,true));',SUBTRACTION)],
    kind='accounting',match=subtraction_difference))

PUBLICATION=definition('partial-generation-publication',[
    ('    candidate->accounting.waits = candidate->waits;',
     '    candidate->accounting.waits = candidate->waits;*out=candidate;'),
    ('''    if (rc) {
        (void)pgwt_life_close(candidate);
        *step = PGWT_LIFE_NEEDS_BATCH;
        return rc;
    }''',
     '''    if (rc) {
        pgwt_a_mutant_reached();*step=PGWT_LIFE_NEEDS_BATCH;return rc;
    }''')])
UNCHARGED=definition('uncharged-buffer',[
    ('    if (!f->arena) {\n        LTRY(lalloc(f->memory, f->buffer_bytes * LIFE_PAGES, (void **)&f->arena));',
     '    if (!f->arena) {\n        f->arena=malloc(f->buffer_bytes*LIFE_PAGES);if (!f->arena) return -2;pgwt_a_mutant_reached();'),
    ('        f->memory.release(f->memory.ctx, f->arena, f->buffer_bytes * LIFE_PAGES);',
     '        free(f->arena);')])
NO_TRUNCATE=definition('no-truncate-after-failed-release',[
    ('''    if (rc) {
        f->length = f->stored;
        if (f->position > f->length) f->position = f->length;
    }''', '    if (rc) pgwt_a_mutant_reached();')])


def build_edit(work,compiler,build,d):
    source=(ROOT/'src/core'/('pure_accounting.c' if d['kind']=='accounting' else 'pure_life.c')).read_text()
    for item in d['edits']:
        before,after=item[:2];count=item[2] if len(item)>2 else 1
        if source.count(before)!=count:
            raise InfrastructureError(d['name']+' missing/ambiguous anchor')
        source=source.replace(before,after)
    directory=work/('product-'+d['name']);directory.mkdir()
    path=directory/('pure_accounting.c' if d['kind']=='accounting' else 'pure_life.c');path.write_text(source)
    return build(directory,compiler,**({'accounting_source':path} if d['kind']=='accounting' else {'life_source':path}))


def semantic_suite(work,jobs,compiler,build,selected=None):
    outcomes=[]
    for d in SEMANTIC:
        if selected and d['name'] not in selected:
            continue
        start=time.monotonic();load=os.getloadavg();binary=build_edit(work,compiler,build,d)
        ranked=sorted(jobs,key=lambda j:(not (d['preferred'] and ('frontier:'+d['preferred']+':') in j[0]),
                                        not j[0].startswith('frontier:'),len(j[2]['steps'])))
        killed=None;failed=0
        for label,packet,baseline,_ in ranked:
            numerical=json.loads(zlib.decompress(baseline['numerical']))
            for prefix in frontier.history_prefixes(packet):
                try: answer=random_append.execute(binary,prefix)
                except InfrastructureError:
                    failed+=1;continue
                equal(0,answer['used'],'product cleanup '+d['name'])
                for i,(before,rendered,wrong) in enumerate(zip(baseline['steps'],numerical,answer['steps'])):
                    clean=dict(before,**rendered)
                    reached=any(wrong.get(k,False) for k in ('mutant_reached','fallback_mutant_reached','query_mutant_reached','comparison_mutant_reached'))
                    if not reached or first_difference(clean['before'],wrong['before']) is not None:
                        continue
                    equal(wrong['before'],wrong['trusted_again'],'product trusted survival '+d['name'])
                    intended=d['match'](clean,wrong) if d['match'] else frontier.changed_field(clean,wrong,d['rule'])
                    if not intended:
                        continue
                    witness=label+':'+str(i)
                    killed=mutants.semantic_decision('PRODUCT-'+d['name'],d['name'],executed=True,reached=True,
                        expected_witness=witness,actual_witness=witness,baseline_equal=True,different=True,intended_difference=True)
                    print(killed+' witness='+witness+' discarded_execution_probes='+str(failed)+
                          ' elapsed_seconds='+str(round(time.monotonic()-start,3))+' load_start='+str(load)+' load_end='+str(os.getloadavg()),flush=True)
                    break
                if killed: break
            if killed: break
        if not killed:
            raise AssertionError('PRODUCT-'+d['name']+' SURVIVED')
        outcomes.append(d['name'])
    return outcomes


def resource_suite(work,binary,compiler,build):
    outcomes=[]
    changed=build_edit(work,compiler,build,NO_TRUNCATE)
    outputs=[]
    for candidate in (binary,changed):
        result=subprocess.run([str(candidate),'--p6-io-retry'],capture_output=True,text=True,
                              cwd=candidate.parent,timeout=1800)
        if result.stderr:
            raise InfrastructureError('persistent retry execution: '+result.stderr)
        outputs.append(result)
    normal,wrong=outputs
    equal(0,normal.returncode,'persistent retry normal execution')
    if 'PERSISTENT_RETRY PASS ' not in normal.stdout:
        raise InfrastructureError('persistent retry baseline missing')
    red=next((line for line in wrong.stdout.splitlines() if line.startswith('PERSISTENT_RETRY RED ')), '')
    fields=dict(part.split('=',1) for part in red.split() if '=' in part)
    intended=(wrong.returncode==1 and fields.get('assertion')=='RETRY_SUCCESS' and
              fields.get('first')=='-3' and fields.get('retry')=='-3' and
              all(fields.get(k)=='true' for k in ('trusted_equal','balanced','reached')) and
              wrong.stdout.splitlines()[-1:] == ['PERSISTENT_RETRY_CLEANUP used=0'])
    print(normal.stdout.strip(),flush=True)
    print(mutants.semantic_decision('PRODUCT-'+NO_TRUNCATE['name'],NO_TRUNCATE['name'],
        executed=True,reached=fields.get('reached')=='true',expected_witness='persistent-failure-retry',
        actual_witness='persistent-failure-retry',baseline_equal=fields.get('trusted_equal')=='true',
        different=normal.stdout!=wrong.stdout,intended_difference=intended)+' '+red,flush=True)
    outcomes.append(NO_TRUNCATE['name'])
    for d,option in ((PUBLICATION,'--p6-publication-probe'),(UNCHARGED,'--p6-workspace-probe')):
        changed=build_edit(work,compiler,build,d)
        outputs=[]
        for candidate in (binary,changed):
            result=subprocess.run([str(candidate),option],capture_output=True,text=True,cwd=candidate.parent,timeout=600)
            if result.returncode or result.stderr:
                raise InfrastructureError(d['name']+' execution is not a kill: '+result.stderr)
            outputs.append([json.loads(line) for line in result.stdout.splitlines()])
        normal,wrong=outputs
        if option=='--p6-publication-probe':
            equal(1,len(normal),'publication request count');equal(1,len(wrong),'publication mutant count')
            a,b=normal[0],wrong[0]
            equal(0,a['exposed'],'normal publication');equal(0,a['used'],'normal cleanup');equal(0,b['used'],'mutant cleanup')
            equal(True,b['trusted_preserved'],'publication trusted generation')
            intended=b['exposed']>0 and b['reached']>0 and a['attempts']==b['attempts']
        else:
            equal([256,65536],[s['buffer'] for s in normal],'workspace request identity')
            equal([256,65536],[s['buffer'] for s in wrong],'workspace mutant request identity')
            for a,b in zip(normal,wrong):
                equal(a['required'],a['charged'],'normal exact payload charge');equal(0,a['used'],'normal workspace cleanup');equal(0,b['used'],'mutant workspace cleanup')
            intended=all(b['reached'] and b['required']==a['required'] and b['charged']<b['required'] for a,b in zip(normal,wrong))
        print(mutants.semantic_decision('PRODUCT-'+d['name'],d['name'],executed=True,reached=intended,
            expected_witness=option,actual_witness=option,baseline_equal=True,different=normal!=wrong,intended_difference=intended)+
            ' measurements='+json.dumps(wrong,sort_keys=True),flush=True)
        outcomes.append(d['name'])
    return outcomes
