/* Test adapter. Source bytes and the reviewed A1 projection are immutable
 * caller input. Every evaluator, session, cursor and JSON buffer uses account.
 * Ordinals here are canonical TEST ordinals, not physical file positions.
 * Session files are private temporary files: pointer fields are zero on disk;
 * the borrowed source token is restored from session metadata on replay. */
#include "pure_accounting.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>

static uint64_t visits[3];
static bool reached;
static uint64_t visit_limit=UINT64_MAX;
void pgwt_a_test_visit(unsigned kind)
{
    if (kind<3) ++visits[kind];
    if (kind==0 && visits[0]>visit_limit) {
        fprintf(stderr,"SCALE_COUNTER_LIMIT comparisons=%" PRIu64 " bound=%" PRIu64 "\n",visits[0],visit_limit);
        exit(1);
    }
}
void pgwt_a_mutant_reached(void) { reached=true; }
typedef union { max_align_t alignment;struct { size_t bytes; } h; } allocation;
typedef struct {
    size_t limit,used,peak,requested,allocations,alloc_at;
    uint64_t calls[6],fail[6];int code;bool bad_release;
} accountant;
enum { RAW, SOURCE, FEED, SINK, SESSION, JSON };
static int fault(accountant *a,unsigned type)
{ return a->calls[type]++==a->fail[type] ? a->code:0; }
static int accounted_alloc(void *ctx,size_t n,void **out)
{
    accountant *a=ctx;*out=NULL;
    if (n>SIZE_MAX-sizeof(allocation)) return -4;
    size_t charge=n+sizeof(allocation);a->requested=charge;
    if (charge>a->limit-a->used) return -1;
    if (a->allocations++==a->alloc_at) return a->code;
    allocation *p=malloc(charge);if (!p) return -2;
    p->h.bytes=n;a->used+=charge;if (a->used>a->peak) a->peak=a->used;
    *out=p+1;return 0;
}
static void accounted_release(void *ctx,void *ptr,size_t n)
{
    accountant *a=ctx;allocation *p=(allocation *)ptr-1;
    if (p->h.bytes!=n || n+sizeof(*p)>a->used) { a->bad_release=true;return; }
    a->used-=n+sizeof(*p);free(p);
}
#define CHECK(x) do { int rc_=(x);if (rc_) return rc_; } while (0)
typedef struct { pgwt_accounting_memory memory;unsigned char *p;size_t n,cap;uint64_t hash;bool discard; } buffer;
static int bytes(buffer *b,const void *ptr,size_t n)
{
    accountant *a=b->memory.ctx;CHECK(fault(a,JSON));
    const unsigned char *p=ptr;
    if (b->discard) {
        for (size_t i=0;i<n;++i) b->hash=(b->hash^p[i])*UINT64_C(1099511628211);
        b->n+=n;return 0;
    }
    if (n>SIZE_MAX-b->n-1) return -4;
    size_t need=b->n+n+1;
    if (need>b->cap) {
        size_t cap=b->cap ? b->cap:256;
        while (cap<need) { if (cap>SIZE_MAX/2) return -4;cap*=2; }
        void *copy=NULL;CHECK(b->memory.alloc(b->memory.ctx,cap,&copy));
        if (b->n) memcpy(copy,b->p,b->n);
        if (b->p) b->memory.release(b->memory.ctx,b->p,b->cap);
        b->p=copy;b->cap=cap;
    }
    memcpy(b->p+b->n,p,n);b->n+=n;b->p[b->n]=0;return 0;
}
static int json_write(void *ctx,const unsigned char *p,size_t n) { return bytes(ctx,p,n); }
static int literal(buffer *b,const char *s) { return bytes(b,s,strlen(s)); }
static void buffer_free(buffer *b)
{ if (b->p) b->memory.release(b->memory.ctx,b->p,b->cap);b->p=NULL;b->cap=b->n=0; }

static const char *const vocabulary[]={NULL,
 "completed_kernel_call","unclassified_call","store_wait","diagnostic","end_not_observed","open_at_stop","point",
 "entry","exit","store","unknown","latch","kernel_call","store_probe","none","epoll","file",
 "observed","unobserved","unobserved_bounded","unknown_at_stop","kernel",
 "address_coverage_lost","ambiguous_entry_failure","call_overlap","first_store_start_unknown",
 "latch_completion","may_still_be_open","missing_entry_failure","ownership_unknown",
 "retry_without_observed_call","retry","stop_precedes_observation","store_call_overlap",
 "store_coverage_lost","terminated","timeout_completion","trailing_store_at_exit","word_read_at_exit","word_unknown",
 "named_wait","unclassified_kernel_call","ownership_not_established","outside_wait","uncovered",
 "ownership_conflict","end_unobserved","start_unknown","end_bounded",
 "completed_waits","point_events","unclassified_calls","ends_not_observed","unattributed_completions",
 "AFTER_STORE_DURING_ADDRESS_LOSS","CALL_OVERLAP","EVIDENCE_AFTER_BOUNDARY","OFFCPU_EXCEEDS_SEGMENT",
 "SNAPSHOT_CONFLICT","STORE_CALL_OVERLAP","TOTAL_REGRESSION"};
static int code(const char *s,uint32_t *out)
{
    if (!s) { *out=0;return 0; }
    for (size_t i=1;i<sizeof(vocabulary)/sizeof(vocabulary[0]);++i)
        if (!strcmp(vocabulary[i],s)) { *out=(uint32_t)i;return 0; }
    return -4;
}
/* Fixed metadata followed by an exact uint32 provenance array. Every pointer
 * in item is explicitly cleared before writing this private native format. */
typedef struct { pgwt_a_item item;uint32_t strings[32]; } disk_item;
typedef struct {
    pgwt_accounting_memory memory;FILE *file;const void *token;
    uint64_t next_offset,source_offset,count,tag_counts[10],source_count,file_offset;
    unsigned char *io_buffer;
    disk_item disk;const char *notes[25];uint32_t chunk[64];
    /* Charge libc's fixed FILE/lock/allocator control as well as our explicit
     * I/O buffer. This reservation is owned through the adapter accountant. */
    unsigned char stdio_reservation[sizeof(FILE)+512];
    bool query_only;size_t emitted;unsigned last_tag;uint64_t next_ids[10];
} session;
static int session_seek(session *s,uint64_t offset)
{
    CHECK(fault(s->memory.ctx,SESSION));
    if (offset>LONG_MAX) return -4;
    if (s->file_offset==offset) return 0;
    if (fseek(s->file,(long)offset,SEEK_SET)) return -3;
    s->file_offset=offset;return 0;
}
static int session_read(session *s,void *p,size_t n)
{
    CHECK(fault(s->memory.ctx,SESSION));size_t got=fread(p,1,n,s->file);s->file_offset+=got;
    return got==n ? 0:-3;
}
static int session_write(session *s,const void *p,size_t n)
{
    CHECK(fault(s->memory.ctx,SESSION));size_t put=fwrite(p,1,n,s->file);s->file_offset+=put;
    return put==n ? 0:-3;
}
static int session_open(session *s,pgwt_accounting_memory m,const void *token)
{
    memset(s,0,sizeof(*s));s->memory=m;s->token=token;CHECK(fault(m.ctx,SESSION));
    CHECK(m.alloc(m.ctx,65536,(void **)&s->io_buffer));
    s->file=tmpfile();if (!s->file) return -3;
    if (setvbuf(s->file,(char *)s->io_buffer,_IOFBF,65536)) return -3;
    return 0;
}
static int session_close(session *s)
{
    int rc=0;
    if (s->file) { rc=fault(s->memory.ctx,SESSION);if (fclose(s->file) && !rc) rc=-3;s->file=NULL; }
    if (s->io_buffer) { s->memory.release(s->memory.ctx,s->io_buffer,65536);s->io_buffer=NULL; }
    return rc;
}
static int session_sources(void *ctx,uint64_t index,uint32_t *out,size_t cap,size_t *got)
{
    session *s=ctx;CHECK(fault(s->memory.ctx,SOURCE));*got=0;
    if (index>s->source_count || (cap && !out)) return -4;
    size_t n=(size_t)((s->source_count-index)<cap ? s->source_count-index:cap);
    if (index>UINT64_MAX/4 || s->source_offset>UINT64_MAX-index*4) return -4;
    CHECK(session_seek(s,s->source_offset+index*4));CHECK(session_read(s,out,n*4));*got=n;return 0;
}
static int session_emit(void *ctx,const pgwt_a_item *item)
{
    session *s=ctx;CHECK(fault(s->memory.ctx,SINK));
    if ((unsigned)item->tag>PGWT_A_QUALIFICATION) return -4;
    if (item->tag==PGWT_A_LIFE) { memset(s->next_ids,0,sizeof(s->next_ids));s->last_tag=0; }
    if ((unsigned)item->tag<s->last_tag || item->id!=s->next_ids[item->tag]++) return -4;
    s->last_tag=(unsigned)item->tag;++s->emitted;++s->tag_counts[item->tag];
    if (s->query_only && item->tag!=PGWT_A_LIFE && item->tag!=PGWT_A_SEGMENT &&
        item->tag!=PGWT_A_COUNT && item->tag!=PGWT_A_ROW && item->tag!=PGWT_A_QUALIFICATION) return 0;
    disk_item *d=&s->disk;memset(d,0,sizeof(*d));d->item=*item;
    uint64_t sources=0;
    switch(item->tag) {
    case PGWT_A_LIFE:d->item.value.life.input.source_token=NULL;break;
    case PGWT_A_OBSERVATION: {
        const pgwt_waits_observation *o=&item->value.observation;
        const char *str[]={o->kind,o->word_status,o->timing_source,o->call_family,o->start_status,o->end_status,o->ownership};
        for (size_t i=0;i<7;++i) CHECK(code(str[i],&d->strings[i]));
        if (o->note_count>25) return -4;
        for (size_t i=0;i<o->note_count;++i) CHECK(code(o->notes[i],&d->strings[7+i]));
        pgwt_waits_observation *copy=&d->item.value.observation;
        copy->kind=copy->word_status=copy->timing_source=copy->call_family=NULL;
        copy->start_status=copy->end_status=copy->ownership=NULL;copy->notes=NULL;
        copy->source_seqs.ctx=NULL;copy->source_seqs.read=NULL;sources=o->source_seqs.count;
        break;
    }
    case PGWT_A_SUPPORT:CHECK(code(item->value.support.cause,&d->strings[0]));d->item.value.support.cause=NULL;break;
    case PGWT_A_SEGMENT:
        CHECK(code(item->value.segment.row.class_name,&d->strings[0]));CHECK(code(item->value.segment.row.cause,&d->strings[1]));
        d->item.value.segment.row.class_name=d->item.value.segment.row.cause=NULL;break;
    case PGWT_A_COUNT:CHECK(code(item->value.count.category,&d->strings[0]));d->item.value.count.category=NULL;break;
    case PGWT_A_ROW:
        CHECK(code(item->value.row.class_name,&d->strings[0]));CHECK(code(item->value.row.cause,&d->strings[1]));
        d->item.value.row.class_name=d->item.value.row.cause=NULL;break;
    case PGWT_A_QUALIFICATION:CHECK(code(item->value.qualification,&d->strings[0]));d->item.value.qualification=NULL;break;
    default:break;
    }
    CHECK(session_write(s,d,sizeof(*d)));
    for (uint64_t at=0;at<sources;) {
        size_t got=0;CHECK(item->value.observation.source_seqs.read(item->value.observation.source_seqs.ctx,at,s->chunk,64,&got));
        if (!got || got>64 || got>sources-at) return -4;
        CHECK(session_write(s,s->chunk,got*sizeof(*s->chunk)));at+=got;
    }
    ++s->count;return 0;
}
static int session_rewind(void *ctx)
{ session *s=ctx;s->next_offset=0;return session_seek(s,0); }
static int session_next(void *ctx,pgwt_a_item *item,bool *eof)
{
    session *s=ctx;CHECK(session_seek(s,s->next_offset));
    CHECK(fault(s->memory.ctx,SESSION));size_t n=fread(&s->disk,1,sizeof(s->disk),s->file);s->file_offset+=n;
    if (!n && feof(s->file)) { *eof=true;return 0; }
    if (n!=sizeof(s->disk)) return -3;
    *eof=false;
    *item=s->disk.item;s->next_offset+=sizeof(s->disk);
    const uint32_t *codes=s->disk.strings;
    for (unsigned i=0;i<32;++i) if (codes[i]>=sizeof(vocabulary)/sizeof(vocabulary[0])) return -4;
    switch(item->tag) {
    case PGWT_A_LIFE:item->value.life.input.source_token=s->token;break;
    case PGWT_A_OBSERVATION: {
        pgwt_waits_observation *o=&item->value.observation;
        o->kind=vocabulary[codes[0]];o->word_status=vocabulary[codes[1]];o->timing_source=vocabulary[codes[2]];
        o->call_family=vocabulary[codes[3]];o->start_status=vocabulary[codes[4]];o->end_status=vocabulary[codes[5]];o->ownership=vocabulary[codes[6]];
        if (o->note_count>25 || o->source_seqs.count>UINT64_MAX/4 || s->next_offset>UINT64_MAX-o->source_seqs.count*4) return -4;
        for (size_t i=0;i<o->note_count;++i) s->notes[i]=vocabulary[codes[7+i]];
        o->notes=s->notes;s->source_offset=s->next_offset;s->source_count=o->source_seqs.count;
        o->source_seqs.ctx=s;o->source_seqs.read=session_sources;s->next_offset+=s->source_count*4;break;
    }
    case PGWT_A_SUPPORT:item->value.support.cause=vocabulary[codes[0]];break;
    case PGWT_A_SEGMENT:item->value.segment.row.class_name=vocabulary[codes[0]];item->value.segment.row.cause=vocabulary[codes[1]];break;
    case PGWT_A_COUNT:item->value.count.category=vocabulary[codes[0]];break;
    case PGWT_A_ROW:item->value.row.class_name=vocabulary[codes[0]];item->value.row.cause=vocabulary[codes[1]];break;
    case PGWT_A_QUALIFICATION:item->value.qualification=vocabulary[codes[0]];break;
    default:break;
    }
    return 0;
}
typedef struct {
    pgwt_accounting_memory memory;const pgwt_stream_record *records;size_t n,pos;
    pgwt_waits_input input;const pgwt_waits_sink *destination;
    unsigned mode;size_t feed_emits;bool w_unchanged;
} raw_cursor;
static int raw_rewind(void *ctx)
{ raw_cursor *c=ctx;CHECK(fault(c->memory.ctx,RAW));c->pos=0;return 0; }
static int raw_next(void *ctx,pgwt_stream_record *record,uint64_t *ordinal,bool *eof)
{
    raw_cursor *c=ctx;CHECK(fault(c->memory.ctx,RAW));*eof=c->pos==c->n;
    if (!*eof) { *record=c->records[c->pos];*ordinal=c->pos++;if (c->mode==6) ++record->pid; }return 0;
}
typedef struct { accountant *account;pgwt_waits_sources source;unsigned mode; } source_proxy;
static int proxy_read(void *ctx,uint64_t index,uint32_t *out,size_t capacity,size_t *got)
{
    source_proxy *p=ctx;CHECK(fault(p->account,SOURCE));
    if (p->mode==5) { *got=0;return 0; }
    size_t chunk=p->mode==8 ? 1:p->mode==9 ? 2:p->mode==10 ? 3:capacity;
    if (capacity>chunk) capacity=chunk;
    return p->source.read(p->source.ctx,index,out,capacity,got);
}
static int feed_emit(void *ctx,pgwt_waits_action action,const pgwt_waits_observation *observation)
{
    raw_cursor *c=ctx;CHECK(fault(c->memory.ctx,FEED));
    pgwt_waits_observation o=*observation;source_proxy proxy={c->memory.ctx,o.source_seqs,c->mode};
    o.source_seqs.ctx=&proxy;o.source_seqs.read=proxy_read;
    if (c->mode==3) action=PGWT_WAITS_DELETE;
    if (c->mode==4 && c->feed_emits) o.id=0;
    ++c->feed_emits;
    pgwt_waits_observation saved=o;
    int rc=c->destination->emit(c->destination->ctx,action,&o);
    c->w_unchanged &= !memcmp(&saved,&o,sizeof(o));return rc;
}
static int feed_replay(void *ctx,const pgwt_waits_sink *sink,pgwt_waits_result *result)
{
    raw_cursor *c=ctx;CHECK(fault(c->memory.ctx,FEED));c->destination=sink;
    pgwt_waits_cursor cursor={c,raw_rewind,raw_next};pgwt_waits_sink proxy={c,feed_emit};
    int rc=pgwt_waits_evaluate(&c->input,&cursor,&c->memory,&proxy,result);
    if (!rc && c->mode==2) result->source_token=c;
    if (!rc && c->mode==7) result->verdict=PGWT_STREAM_MALFORMED_INPUT;
    return rc;
}
static uint64_t hash_bytes(uint64_t h,const void *ptr,size_t n)
{ const unsigned char *p=ptr;for (size_t i=0;i<n;++i) h=(h^p[i])*UINT64_C(1099511628211);return h; }
static uint64_t stream_hash(const pgwt_stream_result *s)
{
    uint64_t h=hash_bytes(1,s,sizeof(*s));
    for (size_t i=0;i<s->lifetime_count;++i) {
        const pgwt_stream_lifetime *l=&s->lifetimes[i];h=hash_bytes(h,l,sizeof(*l));
        h=hash_bytes(h,l->observations,l->observation_count*sizeof(*l->observations));
    }
    return hash_bytes(h,s->run_records,s->run_record_count*sizeof(*s->run_records));
}
typedef struct { session prepared;buffer output;raw_cursor raw;pgwt_a_wake wake;bool identity; } adapter;
static int prepare_stream(adapter *a,const pgwt_stream_result *stream)
{
    pgwt_accounting_memory m=a->raw.memory;a->identity=true;a->raw.w_unchanged=true;
    pgwt_waits_result out;
    if (stream->reason!=PGWT_STREAM_VALID) {
        pgwt_waits_input in={stream->reason,stream,false,0,0,0,{false,0}};
        CHECK(pgwt_accounting_prepare(&in,NULL,NULL,NULL,NULL,&out));
        a->identity=out.verdict==stream->reason && out.source_token==stream;return 0;
    }
    raw_cursor *r=&a->raw;r->records=stream->run_records;r->n=stream->run_record_count;
    pgwt_waits_cursor cursor={r,raw_rewind,raw_next};CHECK(pgwt_accounting_wake(&cursor,&m,&a->wake));
    uint64_t stop=0;
    for (size_t i=0;i<stream->run_record_count;++i) if (stream->run_records[i].kind==78) stop=stream->run_records[i].ts;
    for (size_t i=0;i<stream->lifetime_count;++i) {
        const pgwt_stream_lifetime *life=&stream->lifetimes[i];
        r->input=(pgwt_waits_input){PGWT_STREAM_VALID,stream,true,life->pid,life->lifetime_index,stop,{life->has_exit,life->exit_stamp}};
        pgwt_waits_input original=r->input;
        r->records=life->observations;r->n=life->observation_count;
        pgwt_a_waits feed={r,feed_replay};pgwt_a_sink sink={&a->prepared,session_emit};
        int rc=pgwt_accounting_prepare(&r->input,&cursor,&feed,&m,&sink,&out);
        a->identity &= !memcmp(&original,&r->input,sizeof(original));
        if (rc) a->identity &= out.verdict==PGWT_STREAM_INTERNAL_ERROR && out.source_token==NULL;
        else a->identity &= out.verdict==stream->reason && out.source_token==stream;
        if (rc) return rc;
    }
    return 0;
}
#undef CHECK
