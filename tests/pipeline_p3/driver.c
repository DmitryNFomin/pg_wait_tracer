/* Binary transport under the unchanged JSONL P0 Python adapter. Windows have
 * a strict validity bit decided by the logical adapter, never a coerced bound.
 * Header: two bytes + fourteen u64 controls; name; (valid,l,r)*windows; bytes.
 * All native files/builds live in the runner's external temporary directory. */
#include "adapter.c"
#include <time.h>
static uint64_t get64(const unsigned char *p)
{ uint64_t n=0;for (unsigned i=0;i<8;++i) n|=(uint64_t)p[i]<<(8*i);return n; }
static const char *execution(int rc)
{
    switch(rc) { case 0:return "OK";case -1:return "LIMIT";case -2:return "OOM";case -3:return "IO";
    case -4:return "ARGUMENT";case -5:return "CANCELLED";default:return NULL; }
}
/* Machine-readable preparation is emitted only in explicit inspection mode.
 * W objects themselves are losslessly persisted in the session and compared
 * separately below using their complete native fields and provenance. */
static void json_string(FILE *f,const char *s) { if (s) fprintf(f,"\"%s\"",s);else fputs("null",f); }
static void json_word(FILE *f,pgwt_a_word word)
{ if (word.known) fprintf(f,"%" PRIu32,word.value);else fputs("null",f); }
static int inspect(session *s)
{
    int rc=session_rewind(s);if (rc) return rc;
    fputs("[",stdout);bool first=true,eof=false;pgwt_a_item item;
    for (;;) {
        rc=session_next(s,&item,&eof);if (rc) return rc;if (eof) break;
        if (!first) fputs(",",stdout);
        first=false;
        fprintf(stdout,"{\"tag\":%d,\"id\":%" PRIu64 ",\"observation_id\":",item.tag,item.id);
        if (item.observation_id.present) fprintf(stdout,"%" PRIu64,item.observation_id.value);else fputs("null",stdout);
        fputs(",\"raw_ordinal\":",stdout);
        if (item.raw_ordinal.present) fprintf(stdout,"%" PRIu64,item.raw_ordinal.value);else fputs("null",stdout);
        fputs(",\"value\":",stdout);
        switch(item.tag) {
        case PGWT_A_LIFE:
            fprintf(stdout,"{\"pid\":%" PRIu32 ",\"index\":%" PRIu64 ",\"start\":",item.value.life.input.pid,item.value.life.input.lifetime_index);
            if (item.value.life.a.present) fprintf(stdout,"%" PRIu64,item.value.life.a.value);else fputs("null",stdout);
            fprintf(stdout,",\"boundary\":%" PRIu64 ",\"exit\":%s}",item.value.life.b,item.value.life.ends_at_exit ? "true":"false");break;
        case PGWT_A_OBSERVATION: {
            const pgwt_waits_observation *o=&item.value.observation;
            fprintf(stdout,"{\"id\":%" PRIu64 ",\"kind\":",o->id);json_string(stdout,o->kind);fputs(",\"word\":",stdout);
            if (o->word_unknown) json_string(stdout,"unknown");else fprintf(stdout,"%" PRIu32,o->word);
            const char *keys[]={"word_status","timing_source","call_family","start_status","end_status","ownership"};
            const char *str[]={o->word_status,o->timing_source,o->call_family,o->start_status,o->end_status,o->ownership};
            for (unsigned i=0;i<6;++i) { fprintf(stdout,",\"%s\":",keys[i]);json_string(stdout,str[i]); }
            fprintf(stdout,",\"observed_at\":%" PRIu64 ",\"episode\":%" PRIu64 ",\"no_kernel_wait\":%s",o->observed_at,o->episode,o->no_kernel_wait ? "true":"false");
            const char *okeys[]={"syscall","start","end","end_upper","duration_ns","call_seq"};
            pgwt_waits_optional values[]={o->syscall,o->start,o->end,o->end_upper,o->duration_ns,o->call_seq};
            for (unsigned i=0;i<6;++i) { fprintf(stdout,",\"%s\":",okeys[i]);if (values[i].present) fprintf(stdout,"%" PRIu64,values[i].value);else fputs("null",stdout); }
            fputs(",\"notes\":[",stdout);for (size_t i=0;i<o->note_count;++i) { if (i) fputs(",",stdout);json_string(stdout,o->notes[i]); }
            fputs("],\"source_seqs\":[",stdout);
            for (uint64_t at=0;at<o->source_seqs.count;) {
                size_t got=0;rc=o->source_seqs.read(o->source_seqs.ctx,at,s->chunk,64,&got);if (rc) return rc;
                if (!got || got>o->source_seqs.count-at) return -4;
                for (size_t i=0;i<got;++i) fprintf(stdout,"%s%" PRIu32,(at || i) ? ",":"",s->chunk[i]);
                at+=got;
            }
            fputs("]}",stdout);break;
        }
        case PGWT_A_SUPPORT:
            fprintf(stdout,"{\"interval\":[%" PRIu64 ",%" PRIu64 "],\"word\":",item.value.support.s,item.value.support.e);
            json_word(stdout,item.value.support.word);fputs(",\"cause\":",stdout);json_string(stdout,item.value.support.cause);
            fprintf(stdout,",\"named\":%s,\"uncertain\":%s,\"unclassified\":%s}",item.value.support.named ? "true":"false",item.value.support.uncertain ? "true":"false",item.value.support.unclassified ? "true":"false");break;
        case PGWT_A_MASK:fprintf(stdout,"[%" PRIu64 ",%" PRIu64 "]",item.value.mask.s,item.value.mask.e);break;
        case PGWT_A_BOUNDARY:fprintf(stdout,"[%" PRIu64 ",%" PRIu32 "]",item.value.boundary.stamp,item.value.boundary.roles);break;
        case PGWT_A_SNAPSHOT:fprintf(stdout,"[%" PRIu64 ",%" PRIu64 ",%" PRIu64 "]",item.value.snapshot.stamp,item.value.snapshot.p,item.value.snapshot.s);break;
        case PGWT_A_SEGMENT:
            fprintf(stdout,"{\"interval\":[%" PRIu64 ",%" PRIu64 "],\"class\":",item.value.segment.s,item.value.segment.e);
            json_string(stdout,item.value.segment.row.class_name);fputs(",\"word\":",stdout);json_word(stdout,item.value.segment.row.word);
            fputs(",\"cause\":",stdout);json_string(stdout,item.value.segment.row.cause);
            fprintf(stdout,",\"reasons\":%" PRIu32 ",\"cpu\":%" PRIu64 ",\"rq\":%" PRIu64 ",\"asleep\":%" PRIu64 "}",
                item.value.segment.reasons,item.value.segment.cpu,item.value.segment.rq,item.value.segment.asleep);break;
        case PGWT_A_COUNT:
            fprintf(stdout,"{\"stamp\":%" PRIu64 ",\"category\":",item.value.count.stamp);json_string(stdout,item.value.count.category);
            fputs(",\"word\":",stdout);json_word(stdout,item.value.count.word);fputs("}",stdout);break;
        case PGWT_A_ROW:
            fputs("{\"class\":",stdout);json_string(stdout,item.value.row.class_name);fputs(",\"cause\":",stdout);json_string(stdout,item.value.row.cause);
            fputs(",\"word\":",stdout);json_word(stdout,item.value.row.word);fputs("}",stdout);break;
        case PGWT_A_QUALIFICATION:json_string(stdout,item.value.qualification);break;
        }
        fputs("}",stdout);
    }
    fputs("]",stdout);return 0;
}
static int evaluate(adapter *a,const pgwt_stream_result *stream,const pgwt_a_window *windows,size_t n,const char *name)
{
    int rc=prepare_stream(a,stream);if (rc) return rc;
    pgwt_a_cursor cursor={&a->prepared,session_rewind,session_next};pgwt_a_json json={&a->output,json_write};
    rc=literal(&a->output,"[");
    for (size_t i=0;i<n && !rc;++i) {
        if (i) rc=literal(&a->output,",");
        if (!rc) rc=pgwt_accounting_query(stream->reason,&a->wake,&cursor,windows[i],name,i,&a->raw.memory,&json);
    }
    if (!rc) rc=literal(&a->output,"]");
    return rc;
}
static int api_test(void)
{
    pgwt_waits_input in={0};in.source_token=&in;pgwt_waits_result out;
    if (pgwt_accounting_prepare(NULL,NULL,NULL,NULL,NULL,&out)!=-4 || out.source_token || out.verdict!=PGWT_STREAM_INTERNAL_ERROR) return 1;
    for (int i=0;i<PGWT_STREAM_INTERNAL_ERROR;++i) {
        in.upstream=(pgwt_stream_reason)i;in.has_lifetime=i!=0;
        if (pgwt_accounting_prepare(&in,NULL,NULL,NULL,NULL,&out) || out.verdict!=in.upstream || out.source_token!=&in) return 1;
    }
    puts("API PASS");return 0;
}
static int scale_test(const char *shape,const char *size,bool objects,bool window_cost)
{
    char *end=NULL;unsigned long long parsed=strtoull(size,&end,10);
    if (!end || *end || parsed<8 || parsed>1000000) return 2;
    size_t n=(size_t)parsed;
    bool calls=!strcmp(shape,"calls"),store=!strcmp(shape,"same_store"),words=!strcmp(shape,"words"),
        masks=!strcmp(shape,"masks_snapshots");
    if (!calls && !store && !words && !masks) return 2;
    pgwt_stream_record *records=calloc(n,sizeof(*records));if (!records) return 2;
    for (size_t i=0;i<n;++i) {
        pgwt_stream_record *r=&records[i];r->pid=7;r->seq=(uint32_t)(i+1);r->flags=16|(i==0 ? 8:0);
        r->ts=3*i+2;r->end=r->ts;r->val=UINT32_C(0x05000001);
        if (store) { r->kind=1;r->end=4096;if (i==0 || i==n-1) r->val=0; }
        else if (masks) {
            switch(i%4) {
            case 0:r->kind=20;++r->end;break;
            case 1:r->kind=61;++r->end;r->val=1;break;
            case 2:r->kind=30;r->val=0;break;
            default:r->kind=1;r->end=4096;r->val=0;break;
            }
        } else { r->kind=20;++r->end;if (words) r->val+=(uint32_t)i; }
    }
    pgwt_stream_lifetime life={7,0,false,0,records,n};
    pgwt_stream_record run[2]={{0},{0}};run[0].kind=73;run[0].flags=16;
    run[1].kind=78;run[1].flags=16;run[1].ts=run[1].end=run[1].pre1=n*3+10;
    pgwt_stream_result stream={0};stream.lifetimes=&life;stream.lifetime_count=1;stream.run_records=run;stream.run_record_count=2;
    accountant ac={0};ac.limit=1073741824;ac.alloc_at=SIZE_MAX;ac.code=-5;
    for (unsigned i=0;i<6;++i) ac.fail[i]=UINT64_MAX;
    pgwt_accounting_memory memory={&ac,accounted_alloc,accounted_release};adapter *a=NULL;
    int rc=memory.alloc(memory.ctx,sizeof(*a),(void **)&a);
    if (!rc) {
        memset(a,0,sizeof(*a));a->identity=true;a->raw.memory=a->output.memory=memory;
        a->output.discard=!objects;rc=session_open(&a->prepared,memory,&stream);a->prepared.query_only=true;
        if (!rc) rc=prepare_stream(a,&stream);
    }
    uint64_t total_items=0,occupation=0,named=0,uncovered=0,counts=0;
    size_t peak=0;uint64_t query_items=0,output_bytes=0,hash=0;
    if (!rc) {
        for (unsigned i=0;i<10;++i) total_items+=a->prepared.tag_counts[i];
        /* Independently check partition and count invariants over emitted
         * records. Query-only staging drops unused tags after checking their
         * IDs/order; it changes no query-relevant value. */
        rc=session_rewind(&a->prepared);bool eof=false;pgwt_a_item item;
        while (!rc) {
            rc=session_next(&a->prepared,&item,&eof);if (rc || eof) break;
            if (item.tag==PGWT_A_SEGMENT) {
                uint64_t length=item.value.segment.e-item.value.segment.s;occupation+=length;
                if (!strcmp(item.value.segment.row.class_name,"named_wait")) named+=length;
                if (!strcmp(item.value.segment.row.class_name,"uncovered")) uncovered+=length;
            } else if (item.tag==PGWT_A_COUNT) ++counts;
        }
        if (!rc && (occupation!=3*n+8 || named!=(store ? 3*n-6:masks ? (n+3)/4:n) ||
                    uncovered!=(masks ? (n+2)/4:0) || counts!=(store ? 1:masks ? (n+3)/4:n))) rc=-4;
        pgwt_a_cursor cursor={&a->prepared,session_rewind,session_next};pgwt_a_json json={&a->output,json_write};
        visits[2]=0;
        if (window_cost) {
            pgwt_a_window windows[]={{true,0,n*3+11},{true,2,3},{true,n*3+12,n*3+13}};
            const char *names[]={"full","one_ns","exterior"};
            for (unsigned w=0;w<3 && !rc;++w) {
                visits[0]=visits[2]=0;a->output.n=0;a->output.hash=0;
                clock_t started=clock();
                rc=pgwt_accounting_query(PGWT_STREAM_VALID,&a->wake,&cursor,windows[w],"scale",0,&memory,&json);
                printf("WINDOW_COST shape=%s N=%zu rows=%zu query_Z=%" PRIu64 " window=%s extent=%" PRIu64
                       " visits=%" PRIu64 " cursor_reads=%" PRIu64 " output_bytes=%zu cpu_seconds=%.6f\n",
                       shape,n,words ? n+4:(size_t)5,a->prepared.count,names[w],windows[w].r-windows[w].l,
                       visits[0],visits[2],a->output.n,(double)(clock()-started)/CLOCKS_PER_SEC);
            }
        } else if (!rc) rc=pgwt_accounting_query(PGWT_STREAM_VALID,&a->wake,&cursor,(pgwt_a_window){true,0,n*3+11},
                                          "scale",0,&memory,&json);
        query_items=a->prepared.count;output_bytes=a->output.n;hash=a->output.hash;peak=ac.peak;
        if (!rc && objects) puts((const char *)a->output.p);
    }
    bool identity=!a || a->identity;
    if (a) {
        int closed=session_close(&a->prepared);if (!rc) rc=closed;buffer_free(&a->output);
        memory.release(memory.ctx,a,sizeof(*a));
    }
    free(records);
    if (rc || ac.used || ac.bad_release || !identity) { fprintf(stderr,"SCALE execution=%s used=%zu\n",execution(rc),ac.used);return 2; }
    if (!objects && !window_cost) printf("{\"N\":%zu,\"O\":%zu,\"P\":%zu,\"R\":0,\"Z\":%" PRIu64 ",\"query_Z\":%" PRIu64
        ",\"comparisons\":%" PRIu64 ",\"provenance\":%" PRIu64 ",\"query_visits\":%" PRIu64
        ",\"peak\":%zu,\"output_bytes\":%" PRIu64 ",\"output_hash\":%" PRIu64 "}\n",
        n,store ? (size_t)1:masks ? (n+3)/4:n,store ? n-1:masks ? (n+3)/4:n,total_items,query_items,
        visits[0],visits[1],visits[2],peak,output_bytes,hash);
    return 0;
}
int main(int argc,char **argv)
{
    if (argc==2 && !strcmp(argv[1],"--api-test")) return api_test();
    if (argc==4 && !strcmp(argv[1],"--window-cost")) return scale_test(argv[2],argv[3],false,true);
    if ((argc==4 || argc==5) && !strcmp(argv[1],"--scale")) {
        bool objects=argc==5 && !strcmp(argv[4],"--objects");
        if (argc==5 && !objects) {
            char *end=NULL;visit_limit=strtoull(argv[4],&end,10);
            if (!end || *end || !visit_limit) return 2;
        }
        return scale_test(argv[2],argv[3],objects,false);
    }
    if (argc!=1) return 2;
    setvbuf(stdin,NULL,_IONBF,0);setvbuf(stdout,NULL,_IONBF,0);
    unsigned char header[114];
    for (;;) {
        size_t got=fread(header,1,sizeof(header),stdin);if (!got && feof(stdin)) return ferror(stdout) ? 2:0;
        if (got!=sizeof(header) || header[1]>1) return 2;
        uint64_t fields[14];for (unsigned i=0;i<14;++i) fields[i]=get64(header+2+8*i);
        uint64_t length=fields[1],nw=fields[12],ns=fields[13];
        if (length>SIZE_MAX || !nw || nw>SIZE_MAX/sizeof(pgwt_a_window) || ns>SIZE_MAX-1) return 2;
        char *name=malloc((size_t)ns+1);pgwt_a_window *windows=calloc((size_t)nw,sizeof(*windows));
        unsigned char *input=length ? malloc((size_t)length):NULL;
        if (!name || !windows || (length && !input)) return 2;
        if (fread(name,1,(size_t)ns,stdin)!=ns) return 2;
        name[ns]=0;
        for (size_t i=0;i<nw;++i) {
            unsigned char w[17];if (fread(w,1,sizeof(w),stdin)!=sizeof(w) || w[0]>1) return 2;
            windows[i]=(pgwt_a_window){w[0]!=0,get64(w+1),get64(w+9)};
        }
        if (length && fread(input,1,(size_t)length,stdin)!=length) return 2;
        uint64_t before=hash_bytes(1,input,(size_t)length);pgwt_stream_result stream;reached=false;
        if (pgwt_stream_validate(input,(size_t)length,(pgwt_stream_writer){(pgwt_stream_close)header[0],header[1]!=0,fields[0]},&stream)) return 2;
        uint64_t saved=stream_hash(&stream);memset(visits,0,sizeof(visits));
        accountant ac={0};ac.limit=(size_t)fields[2];ac.alloc_at=(size_t)fields[3];ac.code=-(int)fields[10];
        if (ac.code < -5 || ac.code > -1) return 2;
        ac.fail[SINK]=fields[4];ac.fail[RAW]=fields[5];ac.fail[SOURCE]=fields[6];ac.fail[FEED]=fields[7];
        ac.fail[SESSION]=fields[8];ac.fail[JSON]=fields[9];
        pgwt_accounting_memory memory={&ac,accounted_alloc,accounted_release};adapter *a=NULL;
        int rc=memory.alloc(memory.ctx,sizeof(*a),(void **)&a);bool identity=true;
        if (!rc) {
            memset(a,0,sizeof(*a));a->identity=true;a->raw.w_unchanged=true;
            a->raw.memory=a->output.memory=memory;a->raw.mode=(unsigned)fields[11];
            rc=session_open(&a->prepared,memory,&stream);
            if (!rc) rc=evaluate(a,&stream,windows,(size_t)nw,name);
            identity=a->identity;
        }
        bool nonmutation=before==hash_bytes(1,input,(size_t)length) && saved==stream_hash(&stream) && (!a || a->raw.w_unchanged);
        /* Inspection is a separate successful test-only path, without injected
         * faults. It never substitutes for the production complete A answer. */
        bool inspection=fields[11]==1 && !rc;
        if (!inspection && a) { int closed=session_close(&a->prepared);if (!rc) rc=closed; }
        if (rc==-1) fprintf(stderr,"RESOURCE_LIMIT limit=%zu used=%zu requested=%zu\n",ac.limit,ac.used,ac.requested);
        const char *exec=execution(rc);if (!exec) return 2;
        printf("{\"exec\":\"%s\",\"result\":",exec);
        bool published=!rc && a && a->output.p;
        if (published) fputs((const char *)a->output.p,stdout);else fputs("null",stdout);
        fputs(",\"prepared\":",stdout);
        if (inspection) { if (inspect(&a->prepared)) return 2; }
        else fputs("null",stdout);
        if (a) { if (session_close(&a->prepared)) return 2;buffer_free(&a->output);memory.release(memory.ctx,a,sizeof(*a)); }
        printf(",\"checks\":{\"input_unchanged\":%s,\"source_identity_preserved\":%s,\"refusal_has_no_payload\":%s},\"stats\":{\"used\":%zu,\"peak\":%zu,\"allocations\":%zu,\"calls\":[",
            nonmutation ? "true":"false",identity ? "true":"false",(!rc || !published) ? "true":"false",ac.used,ac.peak,ac.allocations);
        for (unsigned i=0;i<6;++i) printf("%s%" PRIu64,i ? ",":"",ac.calls[i]);
        printf("],\"visits\":[%" PRIu64 ",%" PRIu64 ",%" PRIu64 "],\"mutant_reached\":%s}}\n",visits[0],visits[1],visits[2],reached ? "true":"false");
        pgwt_stream_result_free(&stream);free(input);free(name);free(windows);
        if (ac.used || ac.bad_release || ferror(stdout)) return 2;
    }
}
