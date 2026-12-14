#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#include "pure_accounting.h"
#include "pure_normalize.h"
#include "rebuild_memory_runtime.h"
#include <inttypes.h>
#include <stdlib.h>
#include <string.h>

#define TRY(x) do { int rc_=(x);if (rc_) return rc_; } while (0)
typedef struct { uint64_t n, at; } generated;
static void generated_record(uint64_t i,pgwt_stream_record *r)
{
    memset(r,0,sizeof(*r));
    r->kind=20;r->pid=7;r->seq=(uint32_t)(i+1);r->flags=i ? 16:24;
    r->ts=3*i+2;r->end=r->ts+1;r->val=UINT32_C(0x05000001);
}
static int generated_rewind(void *ctx) { ((generated *)ctx)->at=0;return 0; }
static int generated_next(void *ctx,pgwt_stream_record *r,uint64_t *ordinal,bool *eof)
{
    generated *g=ctx;*eof=g->at==g->n;
    if (!*eof) { *ordinal=g->at;generated_record(g->at++,r); }
    return 0;
}
typedef struct { pgwt_waits_cursor inner;uint64_t at, maximum; } counting;
static int counting_rewind(void *ctx)
{
    counting *c=ctx;c->at=0;return c->inner.rewind(c->inner.ctx);
}
static int counting_next(void *ctx,pgwt_stream_record *r,uint64_t *ordinal,bool *eof)
{
    counting *c=ctx;int rc=c->inner.next(c->inner.ctx,r,ordinal,eof);
    if (!rc && !*eof && ++c->at>c->maximum) c->maximum=c->at;
    return rc;
}
static int count_rows(void *ctx,const pgwt_a_item *item)
{ if (item->tag==PGWT_A_ROW) ++*(uint64_t *)ctx;return 0; }
static int rebuild(p6_account *account,const char *label,const char *scratch,
                   pgwt_waits_input in,pgwt_waits_cursor cursor,size_t buffer,unsigned fan_in)
{
    pgwt_life_config config={{account,p6_memory_alloc,p6_memory_release},scratch,buffer,fan_in};
    printf("REBUILD_SORT_CONFIG buffer_bytes=%zu fan_in=%u\n",buffer,fan_in);
    pgwt_life_cut cut={in.stop,in.exit_stamp.present && in.exit_stamp.value<in.stop ? in.exit_stamp.value:in.stop,
                      {false,0},{false,0},in.exit_stamp,true};
    pgwt_life *seed=NULL,*built=NULL;
    TRY(pgwt_life_open(&config,&in,&seed));
    counting counted={cursor,0,0};
    pgwt_waits_cursor complete={&counted,counting_rewind,counting_next};
    p6_memory_begin(account);
    int rc=pgwt_life_rebuild(seed,&complete,&cut,&built);
    int measured=p6_memory_end(label,counted.maximum,in.pid,rc);
    if (!rc) rc=p6_disk_verify(scratch);
    uint64_t rows=0;pgwt_a_sink sink={&rows,count_rows};
    if (!rc) rc=pgwt_life_replay(built,&sink);
    printf("REBUILD_SHAPE records=%" PRIu64 " rows=%" PRIu64 " pid=%u\n",counted.maximum,rows,in.pid);
    int closed=pgwt_life_close(built);if (!rc) rc=closed;
    closed=pgwt_life_close(seed);if (!rc) rc=closed;
    return rc ? rc:measured;
}

/* The transport retains one record. Legacy kind-90 checkpoints are consumed
 * whole, preserving original ordinals and physical offsets for the normalizer.
 * This is the same framing as pure_pipeline_load/replay.py and engine.c. */
typedef struct {
    uint64_t declared, logical, physical, ordinal, record_ordinal, record_offset;
    unsigned char record[64];size_t served;bool generated;uint64_t n;
} source;
static uint64_t little(const unsigned char *p,unsigned n)
{ uint64_t v=0;for (unsigned i=0;i<n;++i) v|=(uint64_t)p[i]<<(8*i);return v; }
static void put(unsigned char *p,uint64_t v,unsigned n)
{ for (unsigned i=0;i<n;++i) p[i]=(unsigned char)(v>>(8*i)); }
static int source_next(source *s)
{
    if (s->generated) {
        pgwt_stream_record r={0};
        uint64_t i=s->ordinal;
        if (i<s->n) generated_record(i,&r);
        else if (i==s->n) { r.kind=73;r.flags=16; }
        else if (i==s->n+1) { r.kind=78;r.flags=16;r.ts=r.end=r.pre1=3*s->n+10; }
        else return -3;
        memset(s->record,0,64);
        put(s->record,r.ts,8);put(s->record+8,r.end,8);put(s->record+24,r.pre1,8);
        put(s->record+48,r.pid,4);put(s->record+52,r.val,4);put(s->record+56,r.seq,4);
        put(s->record+60,r.kind,2);put(s->record+62,r.flags,2);
    } else for (;;) {
        size_t got=fread(s->record,1,64,stdin);
        if (!got && feof(stdin) && !ferror(stdin)) return 1;
        if (got!=64) return -3;
        if (little(s->record+60,2)!=90) break;
        uint64_t size=little(s->record+56,4);
        if (size<64 || size%64 || size>64+((34+512+4*4096)*8+324+63)/64*64) return -3;
        unsigned char discard[4096];
        for (uint64_t left=size-64;left;) {
            size_t n=left<sizeof(discard) ? (size_t)left:sizeof(discard);
            if (fread(discard,1,n,stdin)!=n) return -3;
            left-=n;
        }
        ++s->ordinal;s->physical+=size;
    }
    s->record_ordinal=s->ordinal++;s->record_offset=s->physical;s->physical+=64;s->served=0;
    return 0;
}
static int source_read(void *ctx,uint64_t offset,unsigned char *out,size_t cap,size_t *got)
{
    source *s=ctx;*got=0;
    if (offset!=s->logical || offset>=s->declared || !cap) return -4;
    if (s->served==64) { int rc=source_next(s);if (rc) return rc==1 ? -3:rc; }
    size_t n=64-s->served;if (n>cap) n=cap;
    memcpy(out,s->record+s->served,n);s->served+=n;s->logical+=n;*got=n;return 0;
}
static int source_origin(void *ctx,uint64_t index,uint64_t *ordinal,uint64_t *offset)
{
    source *s=ctx;if (index!=s->logical/64-1) return -4;
    *ordinal=s->record_ordinal;*offset=s->record_offset;return 0;
}
static int normalized(p6_account *account,const char *scratch,const char *label,
                      source *src,pgwt_stream_writer writer,size_t buffer,unsigned fan_in,bool reach_only)
{
    pgwt_waits_memory memory={account,p6_memory_alloc,p6_memory_release};
    pgwt_normalize_source input={src,src->declared,source_read,source_origin};
    pgwt_normalize_config config={memory,scratch,buffer,fan_in};
    pgwt_normalize_input in={src,writer,PGWT_NORMALIZE_WHOLE,0};
    pgwt_normalize *session=NULL;pgwt_normalize_result result;
    p6_memory_sort_report(label,buffer,fan_in);
    int rc=pgwt_normalize_build(&config,&in,&input,&session,&result);
    if (!rc && (!session || result.verdict!=PGWT_STREAM_VALID || src->logical!=src->declared)) {
        fprintf(stderr,"NORMALIZE_REFUSED verdict=%u\n",(unsigned)result.verdict);rc=-4;
    }
    if (!rc && !src->generated) {
        int drained=source_next(src);if (drained!=1) rc=drained ? drained:-4;
        printf("RECORDING_INPUT raw_bytes=%" PRIu64 " records=%" PRIu64 "\n",src->physical,src->ordinal);
    }
    if (!rc) rc=p6_disk_verify(scratch);
    for (uint64_t i=0;session && i<result.lifetime_count && !rc;++i) {
        pgwt_waits_input life_in;pgwt_normalize_cursor *lease=NULL;pgwt_waits_cursor cursor;
        rc=pgwt_normalize_lifetime(session,i,&life_in);
        if (!rc) rc=pgwt_normalize_cursor_open(session,false,i,&lease,&cursor);
        char name[256];int n=snprintf(name,sizeof(name),"%s:%" PRIu64,label,i);
        if (n<0 || (size_t)n>=sizeof(name)) rc=-4;
        if (!rc) rc=rebuild(account,name,scratch,life_in,cursor,reach_only && buffer==4096 ? 4096:65536,reach_only ? fan_in:8);
        if (lease) { int closed=pgwt_normalize_cursor_close(lease);if (!rc) rc=closed; }
    }
    if (session) { int closed=pgwt_normalize_close(session);if (!rc) rc=closed; }
    return rc;
}
static int control(p6_account *a,uint64_t n,unsigned defect)
{
    void *fixed=NULL,*temporary=NULL;
    p6_memory_begin(a);
    int rc=p6_memory_alloc(a,4096,&fixed);
    if (!rc && defect==1) rc=p6_memory_alloc(a,(size_t)n,&temporary);
    if (!rc && defect>=2) p6_libc_probe(defect-2);
    p6_memory_release(a,temporary,(size_t)n);p6_memory_release(a,fixed,4096);
    return p6_memory_end("double",n,7,rc);
}
int main(int argc,char **argv)
{
    p6_account account={0,0,UINT64_C(1073741824)};int rc=2;
    if (argc==4 && !strcmp(argv[1],"--control")) {
        rc=control(&account,strtoull(argv[2],NULL,10),(unsigned)strtoul(argv[3],NULL,10));
    } else if (argc==4 && !strcmp(argv[1],"--synthetic")) {
        generated g={strtoull(argv[2],NULL,10),0};
        pgwt_waits_input in={PGWT_STREAM_VALID,&g,true,7,0,3*g.n+10,{false,0}};
        pgwt_waits_cursor cursor={&g,generated_rewind,generated_next};
        rc=rebuild(&account,"synthetic",argv[3],in,cursor,65536,8);
    } else if (argc==6 && !strcmp(argv[1],"--sort-reach")) {
        source src={0};src.n=strtoull(argv[2],NULL,10);src.generated=true;
        src.declared=(src.n+2)*64;src.served=64;
        pgwt_stream_writer writer={PGWT_STREAM_CLOSE_OK,true,0};
        rc=normalized(&account,argv[3],"synthetic",&src,writer,(size_t)strtoull(argv[4],NULL,10),
                      (unsigned)strtoul(argv[5],NULL,10),true);
    } else if (argc==7 && !strcmp(argv[1],"--recording")) {
        source src={0};src.declared=strtoull(argv[4],NULL,10);src.served=64;
        pgwt_stream_writer writer={!strcmp(argv[5],"OK") ? PGWT_STREAM_CLOSE_OK:
            !strcmp(argv[5],"ERROR") ? PGWT_STREAM_CLOSE_ERROR:PGWT_STREAM_CLOSE_UNKNOWN,strcmp(argv[6],"unknown")!=0,
            strtoull(argv[6],NULL,10)};
        rc=normalized(&account,argv[3],argv[2],&src,writer,8388608,16,false);
    }
    printf("MEMORY_DONE execution=%d residual_charged=%" PRIu64 " residual_scratch=%" PRIu64 "\n",
           rc,account.used,p6_disk_current());
    return rc || account.used || p6_disk_current() ? 2:0;
}
