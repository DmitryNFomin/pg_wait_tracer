/* Test-only binary requests: 18-byte A1 header, then seven uint64 controls:
 * allowance, allocation-fail-index, sink-fail-index, cursor-fail-index, batch,
 * allocation-error-magnitude, callback-error-magnitude; then raw stream bytes.
 * Every response stages JSON privately and publishes it only after success.
 * The immutable source bytes/A1 projection are caller-owned, outside allowance.
 * Accountant stack and protocol scalars are caller control, not engine buffers.
 */
#include "adapter.c"
static uint64_t evaluation_work,work_limit=UINT64_MAX;
void pgwt_p2_work(uint64_t n)
{
    evaluation_work+=n;
    if (evaluation_work>work_limit) {
        fprintf(stderr,"WORK_LIMIT work=%llu bound=%llu\n",
                (unsigned long long)evaluation_work,(unsigned long long)work_limit);
        exit(1);
    }
}
static bool mutant_reached;
void pgwt_p2_mutant_reached(void) { mutant_reached=true; }
static uint64_t get64(const unsigned char *p)
{ uint64_t n=0;for (unsigned i=0;i<8;++i) n|=(uint64_t)p[i]<<(8*i);return n; }
static uint64_t hash_bytes(uint64_t h, const void *ptr, size_t n)
{ const unsigned char *p=ptr;for (size_t i=0;i<n;++i) h=(h^p[i])*UINT64_C(1099511628211);return h; }
static uint64_t stream_hash(const pgwt_stream_result *s)
{
    uint64_t h=hash_bytes(1,s,sizeof(*s));
    for (size_t i=0;i<s->lifetime_count;++i) {
        const pgwt_stream_lifetime *l=&s->lifetimes[i];
        h=hash_bytes(h,l,sizeof(*l));h=hash_bytes(h,l->observations,l->observation_count*sizeof(*l->observations));
    }
    return hash_bytes(h,s->run_records,s->run_record_count*sizeof(*s->run_records));
}
static const char *exec_name(int rc)
{
    switch (rc) { case 0:return "OK";case -1:return "LIMIT";case -2:return "OOM";
    case -3:return "IO";case -4:return "ARGUMENT";case -5:return "CANCELLED";default:return NULL; }
}
static int api_test(void)
{
    pgwt_waits_input in={0};in.source_token=&in;
    pgwt_waits_result out={PGWT_STREAM_VALID,&out};
    if (pgwt_waits_evaluate(NULL,NULL,NULL,NULL,&out)!=-4 ||
        out.verdict!=PGWT_STREAM_INTERNAL_ERROR || out.source_token) return 1;
    if (pgwt_waits_evaluate(&in,NULL,NULL,NULL,NULL)!=-4) return 1;
    for (int reason=PGWT_STREAM_VALID;reason<PGWT_STREAM_INTERNAL_ERROR;++reason) {
        in.upstream=(pgwt_stream_reason)reason;in.has_lifetime=reason!=PGWT_STREAM_VALID;
        /* INVALID and no-lifetime success must not touch these null callbacks. */
        if (pgwt_waits_evaluate(&in,NULL,NULL,NULL,&out) ||
            out.verdict!=(pgwt_stream_reason)reason || out.source_token!=&in) return 1;
    }
    in.upstream=PGWT_STREAM_INTERNAL_ERROR;
    if (pgwt_waits_evaluate(&in,NULL,NULL,NULL,&out)!=-4 ||
        out.verdict!=PGWT_STREAM_INTERNAL_ERROR || out.source_token) return 1;
    in.upstream=PGWT_STREAM_VALID;in.has_lifetime=true;
    if (pgwt_waits_evaluate(&in,NULL,NULL,NULL,&out)!=-4 ||
        out.verdict!=PGWT_STREAM_INTERNAL_ERROR || out.source_token) return 1;
    puts("API PASS");return 0;
}
/* Direct evaluator scale path: immutable generated input is caller-owned.
 * No A1 sort/validation or staged JSON is included in evaluator timings. The
 * --objects path separately exposes complete objects for oracle comparison. */
typedef struct { size_t totals[3];uint32_t chunk[64]; } scale_output;
static int scale_sink(void *ctx, pgwt_waits_action action, const pgwt_waits_observation *o)
{
    scale_output *output=ctx;size_t *totals=output->totals;
    if (action!=PGWT_WAITS_UPSERT || o->id<=totals[0]) return -4;
    totals[0]=(size_t)o->id;++totals[1];
    uint32_t *chunk=output->chunk,last=0;
    for (uint64_t at=0;at<o->source_seqs.count;) {
        size_t got=0;
        if (o->source_seqs.read(o->source_seqs.ctx,at,chunk,64,&got) || !got) return -4;
        for (size_t j=0;j<got;++j) { if (chunk[j]<=last) return -4;last=chunk[j]; }
        at+=got;totals[2]+=got;
    }
    return 0;
}
static int scale_test(const char *shape, const char *number, bool objects)
{
    char *tail=NULL;unsigned long long parsed=strtoull(number,&tail,10);
    if (!tail || *tail || parsed<4 || parsed>UINT32_MAX) return 2;
    size_t n=(size_t)parsed;
    bool calls=!strcmp(shape,"calls");
    bool indexed=!strcmp(shape,"indexed_conflicts");
    if (!calls && !indexed && strcmp(shape,"store_reads")) return 2;
    if (indexed && n%8) return 2;
    if (n>SIZE_MAX/sizeof(pgwt_stream_record)) return 2;
    pgwt_stream_record *records=calloc(n,sizeof(*records));if (!records) return 2;
    uint32_t seq=0;
    for (size_t i=0;i<n;++i) {
        pgwt_stream_record *r=&records[i];r->pid=7;r->ts=i*3+2;
        r->kind=calls ? 20 : (i%2 || i==n-1 ? 1 : 2);
        r->end=calls ? r->ts+1 : 4096;r->val=UINT32_C(0x05000001);
        if (!calls && (i==0 || i==n-1)) r->val=0;
        if (r->kind!=2) { r->seq=++seq;r->flags=16|(seq==1 ? 8 : 0); }
        if (indexed) {
            uint64_t t=(i/8)*16;
            static const unsigned kinds[8]={1,60,1,20,1,61,60,32};
            static const unsigned stamps[8]={1,2,3,2,7,8,10,11};
            r->kind=(uint16_t)kinds[i%8];r->ts=t+stamps[i%8];
            r->seq=(uint32_t)i+1;r->flags=16|(i==0 ? 8:0);
            r->end=r->ts;r->val=0;
            if (r->kind==1) { r->end=4096;r->val=i%8==2 ? UINT32_C(0x05000001):0; }
            if (r->kind==60) {
                r->end=4096;r->val=1|(2u<<8);r->pre0=UINT64_MAX-13;
                r->pre1=1;r->slp0=232u<<8;r->slp1=4096;
            }
            if (r->kind==20) { r->end=t+6;r->flags|=256; }
            if (r->kind==61) { r->end=t+9;r->val=1; }
            if (r->kind==32) r->val=UINT32_C(0x05000001);
        }
    }
    pgwt_stream_lifetime life={7,0,false,0,records,n};
    pgwt_stream_record terminal={0};terminal.kind=78;terminal.flags=16;
    terminal.ts=terminal.end=terminal.pre1=n*3+10;
    pgwt_stream_result stream={0};stream.lifetimes=&life;stream.lifetime_count=1;
    stream.run_records=&terminal;stream.run_record_count=1;
    accountant account={0};account.limit=1073741824;account.fail_at=SIZE_MAX;
    pgwt_waits_memory memory={&account,accounted_alloc,accounted_release};
    adapter *a=NULL;scale_output *output=NULL;
    int setup=memory.alloc(memory.ctx,sizeof(*a),(void **)&a);
    if (!setup) setup=memory.alloc(memory.ctx,sizeof(*output),(void **)&output);
    if (setup) {
        if (a) memory.release(memory.ctx,a,sizeof(*a));
        free(records);return 2;
    }
    memset(a,0,sizeof(*a));memset(output,0,sizeof(*output));a->memory=memory;
    a->identity=true;a->life=&life;a->batch=64;a->sink_fail_at=a->cursor_fail_at=SIZE_MAX;
    int rc;
    if (objects) {
        rc=evaluate_stream(a,&stream);
        if (!rc) puts(a->text);
        if (a->text) memory.release(memory.ctx,a->text,a->capacity);
    } else {
        pgwt_waits_input in={PGWT_STREAM_VALID,&stream,true,7,0,terminal.ts,{false,0}};
        pgwt_waits_cursor cursor={a,rewind_life,next_record};
        size_t *totals=output->totals;pgwt_waits_sink sink={output,scale_sink};pgwt_waits_result out;
        rc=pgwt_waits_evaluate(&in,&cursor,&memory,&sink,&out);
        if (!rc && (out.verdict!=PGWT_STREAM_VALID || out.source_token!=&stream ||
            totals[1]!=(indexed ? n*3/8 : calls ? n : 1) ||
            totals[2]!=(indexed ? n : calls ? n : n/2))) rc=-4;
        if (!rc) printf("{\"charged_bytes\":%zu,\"observations\":%zu,\"sources\":%zu,\"work\":%llu}\n",
                        account.peak,totals[1],totals[2],(unsigned long long)evaluation_work);
    }
    bool identity=a->identity;
    memory.release(memory.ctx,output,sizeof(*output));memory.release(memory.ctx,a,sizeof(*a));
    free(records);
    return rc || account.used || account.bad_release || !identity ? 2 : 0;
}
/* Resource qualification bypasses staged JSON but uses the same charged
 * cursor/source sink. Thus an engine allowance failure is observed before
 * any callback, rather than a later adapter serialization allocation. */
static int direct_resource(adapter *a, const pgwt_stream_result *stream)
{
    scale_output *output=NULL;
    int rc=a->memory.alloc(a->memory.ctx,sizeof(*output),(void **)&output);
    if (rc) return rc;
    uint64_t stop=0;
    for (size_t i=0;i<stream->run_record_count;++i)
        if (stream->run_records[i].kind==78) stop=stream->run_records[i].ts;
    for (size_t i=0;i<stream->lifetime_count && !rc;++i) {
        a->life=&stream->lifetimes[i];memset(output,0,sizeof(*output));
        pgwt_waits_input in={stream->reason,stream,true,a->life->pid,a->life->lifetime_index,
                            stop,{a->life->has_exit,a->life->exit_stamp}};
        pgwt_waits_cursor cursor={a,rewind_life,next_record};
        pgwt_waits_sink sink={output,scale_sink};pgwt_waits_result out;
        rc=pgwt_waits_evaluate(&in,&cursor,&a->memory,&sink,&out);
        a->emits+=output->totals[1];
        a->identity &= rc ? out.verdict==PGWT_STREAM_INTERNAL_ERROR && !out.source_token :
                            out.verdict==stream->reason && out.source_token==stream;
    }
    a->memory.release(a->memory.ctx,output,sizeof(*output));
    return rc;
}
int main(int argc, char **argv)
{
    if (argc==2 && !strcmp(argv[1],"--api-test")) return api_test();
    if ((argc==4 || argc==5) && !strcmp(argv[1],"--scale")) {
        if (argc==5 && strcmp(argv[4],"--objects")) {
            char *end=NULL;work_limit=strtoull(argv[4],&end,10);
            if (!end || *end || !work_limit) return 2;
        }
        return scale_test(argv[2],argv[3],argc==5 && !strcmp(argv[4],"--objects"));
    }
    bool direct=argc==2 && !strcmp(argv[1],"--direct-resource");
    if (argc!=1 && !direct) return 2;
    setvbuf(stdin,NULL,_IONBF,0);setvbuf(stdout,NULL,_IONBF,0);
    unsigned char header[74];
    for (;;) {
        size_t got=fread(header,1,sizeof(header),stdin);
        if (!got && feof(stdin)) return ferror(stdout) ? 2 : 0;
        if (got!=sizeof(header) || header[1]>1) return 2;
        uint64_t length=get64(header+10);
        if (length>SIZE_MAX) return 2;
        unsigned char *bytes=length ? malloc((size_t)length) : NULL;
        if (length && (!bytes || fread(bytes,1,(size_t)length,stdin)!=length)) { free(bytes);return 2; }
        uint64_t before=hash_bytes(1,bytes,(size_t)length);
        pgwt_stream_result stream;
        if (pgwt_stream_validate(bytes,(size_t)length,(pgwt_stream_writer){
            (pgwt_stream_close)header[0],header[1]!=0,get64(header+2)},&stream)) { free(bytes);return 2; }
        uint64_t saved=stream_hash(&stream);
        accountant account={0};account.limit=(size_t)get64(header+18);
        account.fail_at=(size_t)get64(header+26);account.fail_code=-(int)get64(header+58);
        if (account.fail_code!=-1 && account.fail_code!=-2) return 2;
        pgwt_waits_memory memory={&account,accounted_alloc,accounted_release};
        adapter *a=NULL;int rc=memory.alloc(memory.ctx,sizeof(*a),(void **)&a);
        bool identity=true,nonmutation=true;size_t emits=0;
        mutant_reached=false;evaluation_work=0;
        if (!rc) {
            memset(a,0,sizeof(*a));a->memory=memory;a->identity=true;
            a->sink_fail_at=(size_t)get64(header+34);a->cursor_fail_at=(size_t)get64(header+42);
            a->batch=(size_t)get64(header+50);a->sink_code=a->cursor_code=-(int)get64(header+66);
            if (!a->batch || a->sink_code < -5 || a->sink_code > -1) return 2;
            if (direct) { rc=direct_resource(a,&stream);identity=a->identity;emits=a->emits; }
            else {
            rc=evaluate_stream(a,&stream);identity=a->identity;emits=a->emits;
            }
            nonmutation=before==hash_bytes(1,bytes,(size_t)length) && saved==stream_hash(&stream);
        }
        const char *name=exec_name(rc);if (!name) return 2;
        if (rc==-1) fprintf(stderr,"RESOURCE_LIMIT limit=%zu used=%zu requested=%zu\n",account.limit,account.used,account.requested);
        printf("{\"exec\":\"%s\",\"result\":",name);
        bool published=!rc && a && a->text;
        if (published) fputs(a->text,stdout);else fputs("null",stdout);
        bool refusal_no_payload=!rc || !published;
        if (a) {
            if (a->text) memory.release(memory.ctx,a->text,a->capacity);
            memory.release(memory.ctx,a,sizeof(*a));
        }
        printf(",\"checks\":{\"input_unchanged\":%s,\"source_identity_preserved\":%s,\"refusal_has_no_payload\":%s},"
               "\"used\":%zu,\"peak\":%zu,\"allocations\":%zu,\"emits\":%zu,\"mutant_reached\":%s,\"work\":%llu}\n",
               nonmutation ? "true" : "false",identity ? "true" : "false",refusal_no_payload ? "true" : "false",
               account.used,account.peak,account.calls,emits,mutant_reached ? "true" : "false",(unsigned long long)evaluation_work);
        pgwt_stream_result_free(&stream);free(bytes);
        if (account.used || account.bad_release || ferror(stdout)) return 2;
    }
}
