"""Reader/adapter byte alternatives; anchors are unique production decisions.

M13/M41-M47/M54 and mixed operation-trace components are writer obligations.
No writer operation is claimed killed by a byte test.
"""
MUTANTS=[]
PRODUCT=[]

def add(name,witness,before,after,assertion,filename='pure_checkpoint.c',**options):
    row=dict(name=name,witness=witness,before=before,after=after,assertion=assertion,filename=filename,**options)
    (PRODUCT if name.startswith('P') else MUTANTS).append(row)

REACHED='pgwt_p5_mutant_reached();'
# M01: forward-search is a deliberately wrong recovery algorithm. It skips a
# rejected envelope and resumes at a checksum-valid subsequent frame, rebasing
# its framing chain. The reached marker is emitted only after finding a frame.
SEARCH='''static int wrong_search(pgwt_checkpoint *s,size_t consumed)
{
    uint64_t old=s->info.accepted_end;
    for (uint64_t at=old+consumed;at+44<=s->total;++at) {
        unsigned char header[40];TRY(read_at(s,at,header,40));uint64_t len=little(header,4);
        if (len<44 || len>16777216 || len>s->total-at || little(header+8,8)<=s->info.blocks) continue;
        TRY(grow(s,(void **)&s->pending,&s->capacity,(size_t)len,1));
        TRY(read_at(s,at,s->pending,(size_t)len));
        if ((crc_bytes(s,UINT32_MAX,s->pending,(size_t)len-4)^UINT32_MAX)!=little(s->pending+len-4,4)) continue;
        s->skip=at-old-consumed;s->info.accepted_end=at;s->info.blocks=little(header+8,8)-1;
        s->previous=little(header+24,8);s->previous_crc=(uint32_t)little(header+32,4);
        s->have=0;s->target=40;s->crc_through=0;pgwt_p5_mutant_reached();return 0;
    }
    stop(s,"BLOCK_LENGTH",true);
    return 0;
}
'''
for suffix,witness,anchor,call in (
    ('length','70','stop(s,"BLOCK_LENGTH",true);return 0;','return wrong_search(s,40);'),
    ('crc','71','stop(s,"BLOCK_CRC",true);return 0;','return wrong_search(s,s->target);')):
    add('M01.'+suffix,witness,
        ['uint64_t total,leases;','static int inspect(pgwt_checkpoint *s)',anchor,'if (rc) return s->failed=rc; }'],
        ['uint64_t total,leases,skip;',SEARCH+'static int inspect(pgwt_checkpoint *s)',call,
         'if (rc) { return s->failed=rc; }if (s->skip>n) { return -4; }p+=s->skip;n-=(size_t)s->skip;s->skip=0; }'],
        'prefix.end')

partial='''if (s->header && s->have>=104 && s->have<s->target && little(s->pending+4,2)==1) {
            pgwt_p5_mutant_reached();int wrong=accept_data(s,s->pending+40,(s->have-40)/64*64,s->info.accepted_end);if (wrong) return wrong;
        }
        '''
add('M02','torn-terminal','stop(s,s->header ? "BLOCK_TRUNCATED":"HEADER_TRUNCATED",false);',partial+'stop(s,s->header ? "BLOCK_TRUNCATED":"HEADER_TRUNCATED",false);','stream')
add('M03','48',
    ['if (s->have==s->target) { rc=inspect(s);','if ((s->crc^UINT32_MAX)!=crc) {'],
    ['if (s->have==s->target || (s->header && s->target>44 && s->have>=s->target-4 && little(s->pending+4,2)==2 && (pgwt_p5_mutant_reached(),true))) { rc=inspect(s);',
     'if (s->have==s->target && (s->crc^UINT32_MAX)!=crc) {'],'last_clean')
add('M04','54','pgwt_stream_writer writer=s->info.writer;', 'pgwt_stream_writer writer=s->info.writer;if (!prefix && !s->final && s->writer_max.present) { '+REACHED+'writer=(pgwt_stream_writer){PGWT_STREAM_CLOSE_OK,true,s->writer_max.value}; }','stream')
add('M05','52','errors.present,errors.value};','errors.present,(pgwt_p5_mutant_reached(),UINT64_C(0))};','stream')
add('M06','51','close==2 ? PGWT_STREAM_CLOSE_ERROR:PGWT_STREAM_CLOSE_UNKNOWN','close==2 ? (pgwt_p5_mutant_reached(),PGWT_STREAM_CLOSE_OK):PGWT_STREAM_CLOSE_UNKNOWN','stream')
add('M07','79','\\"UNOBSERVABLE\\"','\\"SYNCED\\"','durability')
# Formatting-only inference mutants mark their reached production render path.
MUTANTS[-1]['before']=['\\"durability\\":\\"UNOBSERVABLE\\"','TRY(fmt(out,",\\"disposition\\"']
MUTANTS[-1]['after']=['\\"durability\\":\\"SYNCED\\"',REACHED+'TRY(fmt(out,",\\"disposition\\"']
add('M08.RUNNING','01',['\\"activity\\":\\"UNKNOWN\\"','TRY(fmt(out,",\\"disposition\\"'],['\\"activity\\":\\"RUNNING\\"',REACHED+'TRY(fmt(out,",\\"disposition\\"'],'activity')
add('M09','05',['return r->run || (r->process && r->stamp<W);','raw->stamp<last->a.W.value'],['return r->run || (r->process && (pgwt_p5_mutant_reached(),r->stamp<=W));','(pgwt_p5_mutant_reached(),raw->stamp<=last->a.W.value)'],'cut')
add('M10','09','r.position=b+40+i;r.ts=raw.ts;',REACHED+'if (raw.kind==20 || raw.kind==22 || raw.kind==53 || raw.kind==54 || raw.kind==61 || raw.kind==62 || raw.kind==63 || raw.kind==66 || raw.kind==68) r.stamp=raw.ts;\n        r.position=b+40+i;r.ts=raw.ts;','certificate')
add('M11','10','r.position=b+40+i;r.ts=raw.ts;',REACHED+'if (r.process) r.stamp=raw.end;\n        r.position=b+40+i;r.ts=raw.ts;','cut')
add('M12','11','if (!c && s->phase>=3) c=cmp64(stamp(&x.raw),stamp(&y.raw));',
    'if (!c && s->phase>=3) { '+REACHED+'c=cmp64(x.ordinal,y.ordinal); }','certificate',filename='pure_normalize.c')
add('M14','prefix-gap','if (verdict!=PGWT_STREAM_VALID) set_fault(s,s->nattempts,3,0,0,"STREAM_PREFIX_INVALID");',
    'if (verdict==PGWT_STREAM_SEQUENCE_GAP) { '+REACHED+'verdict=PGWT_STREAM_VALID; }if (verdict!=PGWT_STREAM_VALID) set_fault(s,s->nattempts,3,0,0,"STREAM_PREFIX_INVALID");','certificate')
add('M15','clean-29',
    ['for (unsigned i=0;i<s->np;++i) {\n        opt v=narrow(&c),baseline=',
     'if (v.present && baseline.present && v.value>baseline.value) derived |= BIT(14);',
     'for (unsigned i=0;i<s->nr;++i) {\n        opt target='],
    ['uint32_t old_skips=derived;uint64_t sum_skips=0,sum_base=0;\n    for (unsigned i=0;i<s->np;++i) {\n        opt v=narrow(&c),baseline=',
     'if (v.present && baseline.present && v.value>baseline.value) { derived |= BIT(14); }sum_skips+=v.value;sum_base+=baseline.value;',
     REACHED+'if (sum_skips==sum_base) derived=(derived&~(BIT(7)|BIT(14)))|(old_skips&(BIT(7)|BIT(14)));\n    for (unsigned i=0;i<s->nr;++i) {\n        opt target='],'last_clean')
add('M16.local','19','{0,1,3,4,7,8}','{0,1,3,5,7,8}','last_clean')
MUTANTS[-1]['before']=['{0,1,3,4,7,8}','wide losses[6];for (unsigned i=0;i<6;++i) losses[i]=zero();']
MUTANTS[-1]['after']=['{0,1,3,5,7,8}',REACHED+'wide losses[6];for (unsigned i=0;i<6;++i) losses[i]=zero();']
for ident,index,witness in ((17,3,'82'),(18,5,'83'),(19,4,'clean-22')):
    add(f'M{ident:02}',witness,'if (v.known && baseline.known && wide_cmp(v,baseline)>0) derived |= BIT(8+i);',
        f'if (i=={index}) {{ {REACHED} }} else if (v.known && baseline.known && wide_cmp(v,baseline)>0) derived |= BIT(8+i);','last_clean')
add('M20.loss','clean-27','losses[i]=sample(&c,true);schema &=','losses[i]=sample(&c,true);if (!losses[i].known) { '+REACHED+'losses[i]=zero(); }schema &=','last_clean')
add('M20.skip','null-skip','opt v=narrow(&c),baseline=s->skips[i].initial,last=s->skips[i].last;COUNT(3,1);',
    'opt v=narrow(&c),baseline=s->skips[i].initial,last=s->skips[i].last;COUNT(3,1);if (!v.present) { '+REACHED+'v=some(0); }','last_clean')
add('M21.loss','clean-15','wide v=losses[i],baseline=s->base_loss[i],last=s->last_loss[i];COUNT(3,1);',
    'wide v=losses[i],baseline=losses[i],last=losses[i];COUNT(3,1);'+REACHED,'last_clean')
add('M21.skip','clean-25','opt v=narrow(&c),baseline=s->skips[i].initial,last=s->skips[i].last;COUNT(3,1);',
    'opt v=narrow(&c);opt baseline=v,last=v;COUNT(3,1);'+REACHED,'last_clean')
add('M22','17','s->writer_failed=true;if (!s->failure) s->failure=s->nattempts;',
    REACHED+'s->writer_failed=false;for (unsigned i=0;i<6;++i) s->last_loss[i]=s->base_loss[i];if (!s->failure) s->failure=s->nattempts;','last_clean')
add('M23','110','else if (kind==2) {\n        a->eligible=', 'else if (kind==2 || (class_==1 && (pgwt_p5_mutant_reached(),true))) {\n        a->eligible=','last_clean')
add('M24','30','if (s->writer_failed) derived |= BIT(25);','if (!split_ok) { '+REACHED+'derived |= BIT(24); }if (s->writer_failed) derived |= BIT(25);','last_clean')
add('M25','split-reopen','if (!split_ok) s->split_open=false;',REACHED+'s->split_open=split_ok;','split_checked_through')
add('M26','55','if (!local && r.kind==73 && raw.end>0) s->split_open=false;',
    'if (!local && r.kind==73 && raw.end>0) { '+REACHED+'s->split_open=false;for (uint64_t j=0;j<s->nattempts;++j) s->attempts[j].split=false; }','split_checked_through')
add('M27','clean-37','if (inventory==2) derived |= BIT(5);','if (inventory==2) { '+REACHED+' }','last_clean')
add('M28.availability','clean-35','if (!v.present) derived |= BIT(15);','if (!v.present) { '+REACHED+' }','last_clean')
add('M28.safety','unsafe-omitted','if (!safe(i,v)) derived |= BIT(17);','if (!safe(i,v)) { '+REACHED+' }','certificate')
add('M29','07','contradiction(s,r.stamp,ordinal,0,"LATE_RECORD");',REACHED+'/* strict late record ignored */','certificate')
add('M30','57',['contradiction(s,r.ts,ordinal,1,"ADDRESS_GAP");','if (!s->ngaps || r.ts<s->gaps[s->ngaps-1].stamp)','(gap){r.ts,ordinal}'],
    [REACHED+'contradiction(s,r.stamp,ordinal,1,"ADDRESS_GAP");','if (!s->ngaps || r.stamp<s->gaps[s->ngaps-1].stamp)','(gap){r.stamp,ordinal}'],'certificate')
add('M31','51','v->info.last_clean=last ? some(last):none();',
    'if (verdict!=PGWT_STREAM_VALID) { '+REACHED+'last=split=0; }v->info.last_clean=last ? some(last):none();','last_clean')
add('M32','run-physical',['return r->run || (r->process && r->stamp<W);','run ? raw->run : raw->process'],
    ['return (r->run && (pgwt_p5_mutant_reached(),r->ts<W)) || (r->process && r->stamp<W);','run ? (raw->run && (pgwt_p5_mutant_reached(),raw->ts<last->a.W.value)) : raw->process'],'cut.run_records')

# Product faults operate on the actual C decision, not on expected JSON.
add('P01','torn-terminal',MUTANTS[2]['before'],MUTANTS[2]['after'],'stream')
add('P02','append-fault','if (!s || s->failed || (!p && n)) return -4;',
    'if (!s || s->failed || (!p && n)) return -4;\n    if (s->permanent && s->header && n) { '+REACHED+'s->permanent=false;s->have=0;s->target=40;s->info.stop="EOF";s->info.error_offset=none(); }','prefix',options=dict(chunk=1,mode=1))
add('P03','append-truncation','stop(s,s->header ? "BLOCK_TRUNCATED":"HEADER_TRUNCATED",false);',
    'stop(s,s->header ? "BLOCK_TRUNCATED":"HEADER_TRUNCATED",false);if (s->header && s->have>40 && s->have<s->target) { '+REACHED+'s->permanent=true; }','prefix',options=dict(chunk=1,mode=1))
add('P04','113','s->reader_failed=true;',REACHED+'s->reader_failed=true;s->permanent=true;','prefix.end')
add('P05','bad-history','if (!schema || !evidence) {',
    'if (!schema || !evidence) { '+REACHED+'for (unsigned i=0;i<6;++i) if (losses[i].known) s->last_loss[i]=losses[i];','not_completed')
add('P06','clean-29',next(m for m in MUTANTS if m['name']=='M15')['before'],next(m for m in MUTANTS if m['name']=='M15')['after'],'last_clean')
add('P07','split-reopen','if (!split_ok) s->split_open=false;',REACHED+'s->split_open=split_ok;','split_checked_through')
add('P08','gap-forgotten','uint64_t i=first_candidate(s,stamp);','uint64_t i=first_candidate(s,stamp);if (i+1<s->ncandidates) { '+REACHED+'i=s->ncandidates-1; }','certificate')
add('P09','cut-ordinal','TRY(fmt(out,"%s%" PRIu64,comma ? ",":"",r));',REACHED+'TRY(fmt(out,"%s%" PRIu64,comma ? ",":"",UINT64_C(0)));','cut')
add('P10','minimum-witness','ordinal<old.ordinal || (ordinal==old.ordinal && sub<old.sub)',
    '(pgwt_p5_mutant_reached(),ordinal>old.ordinal) || (ordinal==old.ordinal && sub<old.sub)','certificate.witness_record')

activity=next(m for m in MUTANTS if m['name']=='M08.RUNNING')
add('M08.CLOSED','54',activity['before'],[value.replace('RUNNING','CLOSED') for value in activity['after']],'activity')
ordinary=next(m for m in MUTANTS if m['name']=='M16.local')
add('M16.shared','19',ordinary['before'],[value.replace('{0,1,3,5,7,8}','{0,1,3,6,7,8}') for value in ordinary['after']],'last_clean')
MUTANTS.sort(key=lambda m:(int(m['name'][1:3]),m['name']))

# The review's three surviving edits, with independent separating inputs.
add('P11','maxw-streak',
    ['if (schema) { s->max_w=W;a->a.W=some(W); }','a->a.evidence_valid=evidence;'],
    ['if (schema) { a->a.W=some(W); }',
     'a->a.evidence_valid=evidence;if (evidence) s->max_w=W;else if (schema) { '+REACHED+' }'],
    'not_completed')
add('P12','gap-witness-min',
    'if (lo<s->ngaps) set_fault(s,s->nattempts,2,s->gaps[lo].ordinal,1,"ADDRESS_GAP");',
    'if (lo<s->ngaps) { '+REACHED+'set_fault(s,s->nattempts,2,s->gaps[s->ngaps-1].ordinal,1,"ADDRESS_GAP"); }',
    'certificate.witness_record')
add('P13','u128-baseline-carry','a->lo+=b.value;a->hi+=a->lo<old;',
    'a->lo+=b.value;if (a->lo<old) { '+REACHED+' }','last_clean')

# Removed, not counted as independent product edits. The corresponding
# contract alternatives remain required and are executed on every full gate.
REMOVED_PRODUCT={'P01':'Textually identical to M02 (partial DATA commitment).',
                 'P06':'Textually identical to M15 (aggregate skips).',
                 'P07':'Textually identical to M25 (split latch reopening).'}
PRODUCT[:]=[m for m in PRODUCT if m['name'] not in REMOVED_PRODUCT]

# Round 2 reader/adapter alternatives. Writer-only M41-M47 and M54 and the
# operation-trace components of mixed rows remain obligations of P8.
add('M33.bytes','49','TRY(cached_read(v->owner,pos,out+*count,n));off+=n;*count+=n;',
    'TRY(cached_read(v->owner,pos,out+*count,n));if (n) { '+REACHED+'out[*count]^=1; }off+=n;*count+=n;',
    'checks.source_identity_preserved',kind='interface',options=dict(inspect=True))
add('M33.order','49','uint64_t index=off/64,ordinal=v->indices ? v->indices[index]:index;',
    'uint64_t index=off/64,wrong=v->count-1-index,ordinal=v->indices ? v->indices[wrong]:wrong;'+REACHED,
    'checks.source_identity_preserved',kind='interface',options=dict(inspect=True))
add('M33.omission','49','source *src=mem;*src=(source){v->sources,s,count,indices ? (uint64_t *)(src+1):NULL,sizeof(source)+indices};',
    'source *src=mem;*src=(source){v->sources,s,count,indices ? (uint64_t *)(src+1):NULL,sizeof(source)+indices};if (selection==PGWT_CHECKPOINT_ACTUAL && src->count) { '+REACHED+'--src->count; }',
    'checks.source_identity_preserved',kind='interface',options=dict(inspect=True))
for suffix,witness,anchor in (('self','115','little(p+16,8)!=b'),
                              ('previous','72','little(p+24,8)!=s->previous'),
                              ('crc','116','little(p+32,4)!=s->previous_crc')):
    add('M34.'+suffix,witness,anchor,'(pgwt_p5_mutant_reached(),false)','prefix.end')
add('M35','73','if (little(p+8,8)!=s->info.blocks+1) {',
    'if ((pgwt_p5_mutant_reached(),false)) {','prefix.end')
add('M36','74','if (kind<1 || kind>4 || version!=',
    'if (kind<1 || kind>4) { '+REACHED+'version=1; }\n        if (version!=','prefix.end')
version='if (little(p+8,2)!=1 || little(p+10,2)!=1) { stop(s,"HEADER_VERSION",true);return 0; }'
add('M37','75',[version,'bool valid=false;TRY(descriptor(s,p+24,s->target-28,&valid));'],
    ['if (little(p+8,2)!=1 || little(p+10,2)!=1) { '+REACHED+' }',
     version+'\n        bool valid=false;TRY(descriptor(s,p+24,s->target-28,&valid));'],'prefix.stop')
encoder='return oracle.fixture_bytes(fixture)'
add('M38','76',encoder,'''def coerce(value):
        if type(value) is bool: return int(value)
        if type(value) is dict: return {k:coerce(v) for k,v in value.items()}
        if type(value) is list: return [coerce(v) for v in value]
        return value
    globals()['MUTANT_REACHED']=True
    return oracle.fixture_bytes(coerce(fixture))''','prefix.stop',filename='cases.py',kind='adapter')
add('M39','77',
    ['(kind==1 && (!n || n%64 || n/64>65536))','unsigned kind=(unsigned)little(p+4,2),version=(unsigned)little(p+6,2);size_t n=s->target-44;'],
    ['(kind==1 && (n%64 || n/64>65536))',
     'unsigned kind=(unsigned)little(p+4,2),version=(unsigned)little(p+6,2);size_t n=s->target-44;if (kind==1 && !n) { '+REACHED+' }'],'prefix.end')
trailing='if (s->final) { stop(s,"TRAILING_BYTES",true);break; }'
add('M40.single-byte','trailing-one-byte',trailing,
    'if (s->final && n==1) { '+REACHED+' }\n        if (s->final && n>1) { stop(s,"TRAILING_BYTES",true);break; }','prefix.stop')
add('M40.interpret','80',trailing,
    'if (s->final) { '+REACHED+' }\n        if (false) { stop(s,"TRAILING_BYTES",true);break; }','prefix.end')
add('M48','rebatch-multi',
    ['comma=false;\n        if (last) for (uint64_t r=0;r<last->records;++r)',
     'COUNT(6,1);record *raw=&s->records[r];','TRY(fmt(out,"%s%" PRIu64,comma ? ",":"",r));'],
    ['comma=false;uint64_t relative=0;\n        if (last) for (uint64_t r=0;r<last->records;++r)',
     'COUNT(6,1);record *raw=&s->records[r];if (r && raw->position!=s->records[r-1].position+64) { '+REACHED+'relative=0; }uint64_t wrong=relative++;',
     'TRY(fmt(out,"%s%" PRIu64,comma ? ",":"",wrong));'],'cut.process_records')
for suffix,filter_ in (('first','if (comma) continue;'),
                       ('last','if (f->a.writer_reasons>BIT(code)*2-1) continue;')):
    add('M49.'+suffix,'46','if (f->a.writer_reasons&BIT(code)) {',
        'if (f->a.writer_reasons&BIT(code)) { '+REACHED+filter_,'failure.reasons')
add('M50.attempt','91','at<old.attempt','(pgwt_p5_mutant_reached(),at>old.attempt)','certificate.invalidated_checkpoints')
add('M50.category','fault-priority','rank<old.rank','(pgwt_p5_mutant_reached(),rank>old.rank)','certificate.reason')
add('M50.witness','91','set_fault(s,s->attempts[s->candidates[i]].a.checkpoint,2,ordinal,sub,reason);',
    '{ '+REACHED+'set_fault(s,s->attempts[s->candidates[i]].a.checkpoint,2,ordinal+1,sub,reason); }','certificate.witness_record')
add('M50.late-address','133','sub<old.sub','(pgwt_p5_mutant_reached(),sub>old.sub)','certificate.reason')
add('M50.framing','combined-frame','if (kind<1 || kind>4 || version!=',
    'if (little(p+8,8)!=s->info.blocks+1) { '+REACHED+'stop(s,"BLOCK_SEQUENCE",true);return 0; }\n        if (kind<1 || kind>4 || version!=','prefix.stop')
add('M51.rise','126','after.value>before.value','(pgwt_p5_mutant_reached(),after.value>=before.value)','last_clean')
for suffix,witness,condition in (('before','audit-before-null','after.present'),('after','audit-after-null','before.present')):
    add('M51.'+suffix,witness,'before.present && after.present && after.value>before.value',
        '(pgwt_p5_mutant_reached(),'+condition+')','last_clean')
add('M52','107','s->writer_failed=true;if (!s->failure)',
    's->writer_failed=true;if (derived&BIT(26)) { '+REACHED+'s->writer_failed=false; }if (!s->failure)','last_clean')
add('M53','96','if (class_==1) {\n        if (!s->streak)',
    'if (class_==1) { '+REACHED+'s->writer_failed=true;\n        if (!s->streak)','last_clean')
add('M55','113','s->have=0;s->target=40;s->crc_through=0;',
    'if (s->reader_failed) { '+REACHED+'s->permanent=true; }s->have=0;s->target=40;s->crc_through=0;','prefix.end')
add('M56.count','110','++s->streak;',
    'if (!s->streak) { ++s->streak; }else { '+REACHED+' }','not_completed.count')
add('M56.since','110','if (!s->streak) s->since=some(W);',
    'if ((pgwt_p5_mutant_reached(),true)) s->since=some(W);','not_completed.since')
add('M56.latest','110','if (derived&BIT(code)) { s->streak_reason=code;break; }',
    'if (derived&BIT(code)) { if (s->streak==1) { s->streak_reason=code; }else { '+REACHED+' }break; }','not_completed.reason')
add('M56.priority','streak-reasons','++s->streak;for (unsigned code=1;code<=28;++code)',
    '++s->streak;'+REACHED+'for (unsigned code=28;code>0;--code)','not_completed.reason')
reset='} else { s->streak=0;s->since=none();s->streak_reason=0; }'
for suffix,witness,class_ in (('clean','96',0),('persistent','112',2)):
    add('M56.reset-'+suffix,witness,reset,
        '} else if (class_=='+str(class_)+') { '+REACHED+' }else { s->streak=0;s->since=none();s->streak_reason=0; }','not_completed.count')
add('M56.reset-semantic','streak-semantic','s->streak=0;s->since=none();s->streak_reason=0;return 0;',
    REACHED+'return 0;','not_completed.count')
add('M57.baseline','u128-baseline-carry','if (j==families[k]) wide_add(&losses[k],v);',
    'if (j==families[k]) { wide_add(&losses[k],v);if (losses[k].hi) { '+REACHED+' }losses[k].hi=0; }','last_clean')
add('M57.current','clean-120','if (wide_value) v.hi=take(c,8);',
    'if (wide_value) { uint64_t high=take(c,8);if (high) { '+REACHED+' }v.hi=0; }','last_clean')
add('M58','36',
    ['const unsigned families[]={0,1,3,4,7,8};bool split=true;',
     'uint64_t id=take(&c,4),online=take(&c,1);','s->baseline_bad=!init || reader_base'],
    ['const unsigned families[]={0,1,3,4,7,8};bool split=true,offline=false;',
     'uint64_t id=take(&c,4),online=take(&c,1);if (!online) { '+REACHED+'offline=true; }',
     's->baseline_bad=offline || !init || reader_base'],'last_clean')
add('M59','137','(qualified ? mechanism!=1 || !hashes[4] || !hashes[5] : mechanism || hashes[4] || hashes[5])',
    '(qualified ? mechanism!=1 || !hashes[4] || !hashes[5] : (pgwt_p5_mutant_reached(),mechanism || !hashes[4] || !hashes[5]))','prefix.end')
add('M60','127','if (!s->qualified) derived |= BIT(2);','if (!s->qualified) { '+REACHED+' }','last_clean')
add('M61','121','for (unsigned i=0;i<s->nc;++i) { opt v=narrow(&c);COUNT(3,1);split_ok &= equal(v,s->missing[i]); }',
    '''uint64_t wake_sum=0,wake_base=0;bool all_wake=true;
    for (unsigned i=0;i<s->nc;++i) { opt v=narrow(&c);COUNT(3,1);
        all_wake &= v.present && s->missing[i].present;wake_sum+=v.value;wake_base+=s->missing[i].value;
        split_ok &= equal(v,s->missing[i]);
    }
    '''+REACHED+'split_ok=all_wake && wake_sum==wake_base;','split_checked_through')
for suffix,witness,statement in (
    ('order','95',"block['reasons']=sorted(block['reasons'],key=lambda x:oracle.REASONS.index(x) if type(x) is str else x)"),
    ('duplicates','128',"block['reasons']=list(dict.fromkeys(block['reasons']))")):
    add('M62.'+suffix,witness,encoder,
        "fixture=copy.deepcopy(fixture)\n    for block in fixture['blocks']:\n        if 'reasons' in block:\n            "+statement+
        "\n            globals()['MUTANT_REACHED']=True\n    return oracle.fixture_bytes(fixture)",
        'failure.reasons',filename='cases.py',kind='adapter')
add('M62.enum','98',encoder,'''fixture=copy.deepcopy(fixture)
    for block in fixture['blocks']:
        changes=block.get('set',{})
        for path in ('/barrier','/update','/audit'):
            if type(changes.get(path)) is int:
                changes[path]=('ERROR','OK','NOT_RUN')[changes[path]]
                globals()['MUTANT_REACHED']=True
    return oracle.fixture_bytes(fixture)''','not_completed',filename='cases.py',kind='adapter')
add('M63','append-truncation','stop(s,s->header ? "BLOCK_TRUNCATED":"HEADER_TRUNCATED",false);',
    'stop(s,s->header ? "BLOCK_TRUNCATED":"HEADER_TRUNCATED",false);if (s->header && s->have) { '+REACHED+'s->permanent=true; }',
    'prefix.end',options=dict(chunk=1,mode=1))
add('M64','semantic-writer-final','if (!schema || !evidence) {',
    'if (writer.present && !evidence) { '+REACHED+'s->writer_max=writer; }\n    if (!schema || !evidence) {','prefix.stop')
MUTANTS.sort(key=lambda m:(int(m['name'][1:3]),m['name']))
