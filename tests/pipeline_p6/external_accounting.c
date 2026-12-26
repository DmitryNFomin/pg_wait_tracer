#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#include "pure_accounting_external.h"
#include "pure_sort.h"
#include "rebuild_memory_runtime.h"
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <limits.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

int p6_disk_mkstemp(char *);
size_t p6_disk_fwrite(const void *,size_t,size_t,FILE *);
int p6_disk_remove(const char *);

#define REQUIRE(x) do { if (!(x)) { fprintf(stderr,"ASSERT %s:%d: %s\n",__FILE__,__LINE__,#x);exit(1); } } while (0)
#define CHECK(x) do { int rc_=(x);if (rc_) return rc_; } while (0)
int oracle_pgwt_waits_evaluate(const pgwt_waits_input *,pgwt_waits_cursor *,const pgwt_waits_memory *,const pgwt_waits_sink *,pgwt_waits_result *);
int oracle_pgwt_accounting_prepare(const pgwt_waits_input *,pgwt_waits_cursor *,const pgwt_a_waits *,const pgwt_accounting_memory *,const pgwt_a_sink *,pgwt_waits_result *);
typedef struct {
    unsigned char old_sha256[32],new_sha256[32];
    uint64_t old_items,new_items,differences;int old_execution,new_execution;
} p6_external_identity;

/* Failure tracing is outside the product allocation counter. Every baseline
 * call site/occurrence can be selected; cleanup remains observable afterward. */
static bool tracing,persistent_remove,persistent_sort_remove,failed_callback,cleanup_pair,extra_close_failure;
static bool tail_phase,fail_tail_write;
static uint64_t event_number,fail_at,hit,events[32];
static int injected_code=-5;
static unsigned last_operation;
enum { ALLOC,REWIND,NEXT,SOURCE,FEED,SINK,CREATE,OPEN,SEEK,READ,WRITE,FLUSH,CLOSE,REMOVE,SETBUF,
       SORT_CREATE,SORT_READ,SORT_WRITE,SORT_CLOSE,SORT_REMOVE,SORT_SEEK,FD_CLOSE,OPERATIONS };
static const char *const operation_names[OPERATIONS]={"allocation","rewind","next","source","feed","sink",
    "mkstemp","fdopen","fseeko","fread","fwrite","fflush","fclose","remove","setvbuf",
    "sort.mkstemp","sort.read","sort.write","sort.close","sort.remove","sort.seek","fd.close"};
static unsigned trace_operations[200000];
static bool fault(unsigned operation)
{
    if (!tracing) return false;
    REQUIRE(operation<OPERATIONS);++events[operation];last_operation=operation;
    REQUIRE(event_number<sizeof(trace_operations)/sizeof(trace_operations[0]));
    trace_operations[event_number++]=operation;
    bool tail_failure=fail_tail_write && operation==WRITE && tail_phase;
    if (tail_failure) fail_tail_write=false;
    bool fail=tail_failure || event_number==fail_at || (persistent_remove && operation==REMOVE) ||
        (persistent_sort_remove && operation==SORT_REMOVE) || (extra_close_failure && operation==FD_CLOSE);
    if (fail) { ++hit;failed_callback=true;errno=ENOSPC;if (cleanup_pair && operation==SINK) persistent_remove=true; }
    return fail;
}
unsigned pgwt_a_external_retain;
static uint64_t inventory[32],active_peak,word_slots;static unsigned inventory_count;
void pgwt_a_external_dictionary(uint64_t count) { word_slots=count; }
void pgwt_a_external_active_peak(uint64_t count) { active_peak=count; }
void pgwt_a_external_sort_family(const char *name) { printf("A_SORT_FAMILY name=%s\n",name); }
void pgwt_a_external_mutant_reached(void) { puts("A_MUTANT_REACHED"); }
static const char *inventory_names[32];
void pgwt_a_external_inventory(const char *name,uint64_t count)
{
    REQUIRE(inventory_count<32);inventory_names[inventory_count]=name;inventory[inventory_count++]=count;
}
static const char *phase_stack[8];static unsigned phase_depth;
void p6_memory_phase(const char *,unsigned,int);
void p6_a_phase(const char *name,unsigned detail,int begin)
{
    REQUIRE(detail==0);
    if (begin) { REQUIRE(phase_depth<8);phase_stack[phase_depth++]=name; }
    else { REQUIRE(phase_depth && !strcmp(phase_stack[phase_depth-1],name));--phase_depth; }
    if (!strcmp(name,"A_tail")) tail_phase=begin!=0;
    p6_memory_phase(name,detail,begin);
}
static int allocate(void *ctx,size_t n,void **out)
{
    *out=NULL;if (fault(ALLOC)) return injected_code;
    int rc=p6_memory_alloc(ctx,n,out);
    if (rc==-1) {
        p6_account *a=ctx;
        fprintf(stderr,"RESOURCE_LIMIT limit=%" PRIu64 " used=%" PRIu64 " requested=%zu\n",a->limit,a->used,n);
    }
    if (rc) failed_callback=true;
    return rc;
}
static void deallocate(void *ctx,void *p,size_t n) { p6_memory_release(ctx,p,n); }
int p6_a_mkstemp(char *p) { return fault(CREATE) ? -1:p6_disk_mkstemp(p); }
FILE *p6_a_fdopen(int fd,const char *mode) { return fault(OPEN) ? NULL:fdopen(fd,mode); }
int p6_a_fseeko(FILE *f,off_t offset,int whence) { return fault(SEEK) ? -1:fseeko(f,offset,whence); }
size_t p6_a_fread(void *p,size_t width,size_t count,FILE *f) { return fault(READ) ? 0:fread(p,width,count,f); }
size_t p6_a_fwrite(const void *p,size_t width,size_t count,FILE *f) { return fault(WRITE) ? 0:p6_disk_fwrite(p,width,count,f); }
int p6_a_fflush(FILE *f) { return fault(FLUSH) ? -1:fflush(f); }
int p6_a_close(int fd) { bool fail=fault(FD_CLOSE);int rc=close(fd);return fail ? -1:rc; }
int p6_a_fclose(FILE *f) { bool fail=fault(CLOSE);int rc=fclose(f);return fail ? -1:rc; }
int p6_a_remove(const char *p) { return fault(REMOVE) ? -1:p6_disk_remove(p); }
int p6_a_setvbuf(FILE *f,char *p,int mode,size_t n) { return fault(SETBUF) ? -1:setvbuf(f,p,mode,n); }
int pgwt_sort_test_mkstemp(char *);
ssize_t pgwt_sort_test_read(int,void *,size_t);
ssize_t pgwt_sort_test_write(int,const void *,size_t);
int pgwt_sort_test_close(int);
int pgwt_sort_test_unlink(const char *);
off_t pgwt_sort_test_seek(int,off_t,int);
int p6_a_sort_mkstemp(char *p) { return fault(SORT_CREATE) ? -1:pgwt_sort_test_mkstemp(p); }
ssize_t p6_a_sort_read(int fd,void *p,size_t n) { return fault(SORT_READ) ? -1:pgwt_sort_test_read(fd,p,n); }
ssize_t p6_a_sort_write(int fd,const void *p,size_t n) { return fault(SORT_WRITE) ? -1:pgwt_sort_test_write(fd,p,n); }
int p6_a_sort_close(int fd) { bool fail=fault(SORT_CLOSE);int rc=pgwt_sort_test_close(fd);return fail ? -1:rc; }
int p6_a_sort_unlink(const char *p) { return fault(SORT_REMOVE) ? -1:pgwt_sort_test_unlink(p); }
off_t p6_a_sort_seek(int fd,off_t o,int w) { return fault(SORT_SEEK) ? -1:pgwt_sort_test_seek(fd,o,w); }
static uint64_t diagnostic_count;static char first_diagnostic[64];
static void report(void *ctx,const char *op,int error)
{
    REQUIRE(ctx==&diagnostic_count);REQUIRE(error!=0);
    if (!diagnostic_count) { REQUIRE(strlen(op)<sizeof(first_diagnostic));strcpy(first_diagnostic,op); }
    ++diagnostic_count;
}

/* Pinned W output is copied before measurement. String/source storage is a
 * private disk tape, replayed unchanged into both A implementations. */
typedef struct {
    pgwt_waits_observation o;char strings[7][64],notes[32][64];
} saved_observation;
typedef struct feed_tape {
    struct feed_tape *tail;
    FILE *file;uint64_t count,source_offset;uint64_t repeat,stamp_stride,seq_stride,id_stride;
    uint64_t episode,ordinal_base;const pgwt_waits_input *in;
    const char *note_pointers[32];saved_observation current;
} feed_tape;
static const char *const *observation_strings(const pgwt_waits_observation *o,const char **out)
{
    out[0]=o->kind;out[1]=o->word_status;out[2]=o->timing_source;out[3]=o->call_family;
    out[4]=o->start_status;out[5]=o->end_status;out[6]=o->ownership;return out;
}
static int save_wait(void *ctx,pgwt_waits_action action,const pgwt_waits_observation *o)
{
    feed_tape *t=ctx;REQUIRE(action==PGWT_WAITS_UPSERT);saved_observation s={0};s.o=*o;
    const char *strings[7];observation_strings(o,strings);
    for (unsigned i=0;i<7;++i) {
        REQUIRE(!strings[i] || strlen(strings[i])<64);
        if (strings[i]) strcpy(s.strings[i],strings[i]);
    }
    REQUIRE(o->note_count<=32);
    for (size_t i=0;i<o->note_count;++i) { REQUIRE(strlen(o->notes[i])<64);strcpy(s.notes[i],o->notes[i]); }
    REQUIRE(fwrite(&s,sizeof(s),1,t->file)==1);
    for (uint64_t at=0;at<o->source_seqs.count;) {
        uint32_t values[64];size_t got=0;CHECK(o->source_seqs.read(o->source_seqs.ctx,at,values,64,&got));
        REQUIRE(got && got<=64 && got<=o->source_seqs.count-at);
        REQUIRE(fwrite(values,sizeof(*values),got,t->file)==got);at+=got;
    }
    ++t->count;return 0;
}
static int replay_sources(void *ctx,uint64_t index,uint32_t *values,size_t capacity,size_t *got)
{
    feed_tape *t=ctx;*got=0;if (fault(SOURCE)) return injected_code;
    if (index>t->current.o.source_seqs.count) return -4;
    uint64_t n=t->current.o.source_seqs.count-index;if (n>capacity) n=capacity;
    off_t saved=ftello(t->file);REQUIRE(saved>=0);
    REQUIRE(!fseeko(t->file,(off_t)(t->source_offset+index*4),SEEK_SET));
    REQUIRE(fread(values,sizeof(*values),(size_t)n,t->file)==n);REQUIRE(!fseeko(t->file,saved,SEEK_SET));
    for (size_t i=0;i<n;++i) values[i]+=(uint32_t)(t->episode*t->seq_stride);
    *got=(size_t)n;return 0;
}
static int replay_waits(void *ctx,const pgwt_waits_sink *sink,pgwt_waits_result *out)
{
    feed_tape *t=ctx;if (fault(FEED)) return injected_code;
    for (uint64_t episode=0;episode<t->repeat;++episode) {
        t->episode=episode;REQUIRE(!fseeko(t->file,0,SEEK_SET));
        for (uint64_t i=0;i<t->count;++i) {
            saved_observation *s=&t->current;REQUIRE(fread(s,sizeof(*s),1,t->file)==1);
            t->source_offset=(uint64_t)ftello(t->file);pgwt_waits_observation o=s->o;
            o.kind=s->strings[0][0] ? s->strings[0]:NULL;o.word_status=s->strings[1][0] ? s->strings[1]:NULL;
            o.timing_source=s->strings[2][0] ? s->strings[2]:NULL;o.call_family=s->strings[3][0] ? s->strings[3]:NULL;
            o.start_status=s->strings[4][0] ? s->strings[4]:NULL;o.end_status=s->strings[5][0] ? s->strings[5]:NULL;
            o.ownership=s->strings[6][0] ? s->strings[6]:NULL;
            for (size_t j=0;j<o.note_count;++j) t->note_pointers[j]=s->notes[j];
            o.notes=t->note_pointers;
            o.source_seqs.ctx=t;o.source_seqs.read=replay_sources;
            uint64_t shift=episode*t->stamp_stride;
            o.id+=episode*t->id_stride;o.observed_at+=shift;if (o.episode) o.episode+=episode*t->seq_stride;
            if (o.start.present) o.start.value+=shift;
            if (o.end.present) o.end.value+=shift;
            if (o.end_upper.present) o.end_upper.value+=shift;
            if (o.call_seq.present) o.call_seq.value+=episode*t->seq_stride;
            CHECK(sink->emit(sink->ctx,PGWT_WAITS_UPSERT,&o));
            REQUIRE(!fseeko(t->file,(off_t)(t->source_offset+s->o.source_seqs.count*4),SEEK_SET));
        }
    }
    if (t->tail) return replay_waits(t->tail,sink,out);
    *out=(pgwt_waits_result){t->in->upstream,t->in->source_token};return 0;
}

typedef struct {
    const pgwt_stream_record *records;uint64_t n,at,ordinal_base;
    bool generated;unsigned shape;uint64_t seed,origin,terminal;
} raw_input;
/* Repeated closed, bounded episodes keep catalog and active-dependency
 * cardinality fixed. Separate seeds perturb snapshots, overlaps and order. */
static void rich_record(uint64_t index,unsigned shape,uint64_t seed,pgwt_stream_record *r)
{
    static const unsigned kinds[32]={1,1,62,20,22,1,61,1,68,1,60,1,63,62,67,30,
        32,1,66,66,66,31,1,1,20,20,22,20,1,61,68,1};
    uint64_t episode=index/32,j=index%32,base=episode*1000;
    memset(r,0,sizeof(*r));r->pid=7;r->seq=(uint32_t)(index+1);r->flags=index ? 16:24;
    r->kind=(uint16_t)kinds[j];r->ts=base+10+j*20;r->end=r->ts;
    r->val=UINT32_C(0x05000001)+(uint32_t)((j+seed)%2);
    if (r->kind==1) { r->end=4096;r->flags|=64;if (j==0 || j==5 || j==17 || j==23 || j==31) r->val=0; }
    else if (r->kind==20 || r->kind==22 || r->kind==53 || r->kind==54 ||
             r->kind==61 || r->kind==62 || r->kind==63 || r->kind==66 || r->kind==68) r->end=r->ts+12;
    if (j==13) r->ts-=15;
    if (j==8) { r->ts=base+140;r->end=base+182; }
    if (j==7 && shape==1) r->flags&=(uint16_t)~64u;
    if (r->kind==61) r->val=1;
    if (r->kind==68) r->val=1;
    if (r->kind==60) r->val=4;
    if (r->kind==32) r->val=UINT32_C(0x05000001);
    if (r->kind==30 || r->kind==31 || r->kind==62 || r->kind==63) r->val=0;
    if (shape==1) {
        r->pre0=r->ts/3;r->pre1=r->end/3;r->slp0=r->ts/4;r->slp1=r->end/4;
        if (j==25) { r->ts=base+490;r->end=base+505;r->pre0=3;r->pre1=1; }
    }
    if (r->kind==1 || r->kind==30 || r->kind==31 || r->kind==32 || r->kind==67 || r->kind==68) {
        r->pre1=r->pre0;r->slp1=r->slp0;
    }
    if (r->kind==61) r->slp1=0;
    if (r->kind==67) r->val=232;
    if (r->kind==22 || r->kind==54) r->val=UINT32_C(0x0a000011);
    if (j==26) { r->flags|=256;r->val=0; }
    if (r->kind==53 || r->kind==54) r->flags|=32|2048;
    if (r->kind==66) r->flags|=32;
    if (r->kind==60) { r->val=0x404;r->pre0=UINT64_C(1)<<63;r->pre1=1;r->slp0=0;r->slp1=r->end; }
    if ((seed&(UINT64_C(1)<<63)) && r->val && (r->kind==1 || r->kind==20 || r->kind==66)) r->val+=(uint32_t)(index*2);
}
static void tail_record(uint64_t index,unsigned shape,uint64_t stop,pgwt_stream_record *r)
{
    uint64_t j=index%32;
    if (j==30) {
        r->kind=(uint16_t)(shape ? 54:53);r->flags=16|32|2048;r->end=stop;
        r->val=shape ? UINT32_C(0x0a000011):UINT32_C(0x05000001);
    } else if (j==31) {
        r->kind=20;r->flags=16;r->ts=stop+5;r->end=stop+17;r->val=UINT32_C(0x05000001);
    }
}

static int raw_rewind_external(void *ctx)
{
    raw_input *r=ctx;if (fault(REWIND)) return injected_code;
    r->at=0;return 0;
}
static int raw_next_external(void *ctx,pgwt_stream_record *out,uint64_t *ordinal,bool *eof)
{
    raw_input *r=ctx;if (fault(NEXT)) return injected_code;
    *eof=r->at==r->n;
    if (!*eof) {
        if (r->generated) {
            uint64_t index=r->origin+r->at;rich_record(index,r->shape,r->seed,out);
            if (r->terminal && index>=(r->terminal/1000)*32-32) tail_record(index,r->shape,r->terminal,out);
        } else *out=r->records[r->at];
        *ordinal=r->ordinal_base+r->at++;
    }
    return 0;
}
static int build_feed(feed_tape *t,raw_input *raw,const pgwt_waits_input *in)
{
    memset(t,0,sizeof(*t));t->file=tmpfile();REQUIRE(t->file);t->in=in;t->repeat=1;
    pgwt_waits_cursor cursor={raw,raw_rewind_external,raw_next_external};pgwt_waits_sink sink={t,save_wait};
    p6_account a={0,0,UINT64_MAX};pgwt_waits_memory memory={&a,p6_memory_alloc,p6_memory_release};
    pgwt_waits_result out;int rc=oracle_pgwt_waits_evaluate(in,&cursor,&memory,&sink,&out);
    REQUIRE(!a.used);REQUIRE(!rc);REQUIRE(out.verdict==in->upstream && out.source_token==in->source_token);
    REQUIRE(!fflush(t->file));t->id_stride=t->count;return 0;
}

/* The W-order mutant enters this bounded deep-copy adapter from the product
 * emit site. It invokes the real sink in second/first order, preserving every
 * field and source rather than merely changing a digest or an identifier. */
static pgwt_a_item held_item;static saved_observation held_wait;
static uint32_t held_sources[512];static const char *held_notes[32];static bool have_held,held_present[7];
static int held_read(void *ctx,uint64_t at,uint32_t *out,size_t cap,size_t *got)
{
    (void)ctx;REQUIRE(at<=held_wait.o.source_seqs.count);
    uint64_t n=held_wait.o.source_seqs.count-at;if (n>cap) n=cap;
    memcpy(out,held_sources+at,(size_t)n*sizeof(*out));*got=(size_t)n;return 0;
}
int pgwt_a_external_reorder(const void *sink_pointer,const void *item_pointer)
{
    const pgwt_a_sink *sink=sink_pointer;const pgwt_a_item *item=item_pointer;
    if (!have_held) {
        held_item=*item;held_wait.o=item->value.observation;const char *strings[7];
        observation_strings(&item->value.observation,strings);
        for (unsigned i=0;i<7;++i) {
            held_present[i]=strings[i]!=NULL;
            REQUIRE(!strings[i] || strlen(strings[i])<64);if (strings[i]) strcpy(held_wait.strings[i],strings[i]);
        }
        REQUIRE(held_wait.o.note_count<=32 && held_wait.o.source_seqs.count<=512);
        for (size_t i=0;i<held_wait.o.note_count;++i) {
            REQUIRE(strlen(held_wait.o.notes[i])<64);strcpy(held_wait.notes[i],held_wait.o.notes[i]);held_notes[i]=held_wait.notes[i];
        }
        for (uint64_t at=0;at<held_wait.o.source_seqs.count;) {
            size_t got=0;CHECK(held_wait.o.source_seqs.read(held_wait.o.source_seqs.ctx,at,held_sources+at,512-(size_t)at,&got));
            REQUIRE(got && got<=held_wait.o.source_seqs.count-at);at+=got;
        }
        pgwt_waits_observation *o=&held_item.value.observation;
        o->kind=held_present[0] ? held_wait.strings[0]:NULL;o->word_status=held_present[1] ? held_wait.strings[1]:NULL;o->timing_source=held_present[2] ? held_wait.strings[2]:NULL;
        o->call_family=held_present[3] ? held_wait.strings[3]:NULL;o->start_status=held_present[4] ? held_wait.strings[4]:NULL;o->end_status=held_present[5] ? held_wait.strings[5]:NULL;o->ownership=held_present[6] ? held_wait.strings[6]:NULL;
        o->notes=held_notes;o->source_seqs.read=held_read;o->source_seqs.ctx=NULL;
        have_held=true;return 0;
    }
    have_held=false;pgwt_a_external_mutant_reached();CHECK(sink->emit(sink->ctx,item));
    return sink->emit(sink->ctx,&held_item);
}

/* Canonical ordered output, with explicit field encodings rather than native
 * padding or addresses. Staging and comparison use bounded file buffers. */
typedef struct { FILE *file;uint64_t count,tag_counts[10];bool failed;const void *token;unsigned classes,causes,categories,reasons,qualifications; } canonical;
static void word64(FILE *f,uint64_t value)
{
    unsigned char bytes[8];for (unsigned i=0;i<8;++i) bytes[i]=(unsigned char)(value>>(i*8));
    REQUIRE(fwrite(bytes,1,8,f)==8);
}
static void text_field(FILE *f,const char *s)
{ word64(f,s ? strlen(s)+1:0);if (s) REQUIRE(fwrite(s,1,strlen(s)+1,f)==strlen(s)+1); }
static void optional_field(FILE *f,pgwt_waits_optional value)
{ word64(f,value.present);word64(f,value.value); }
static void word_field(FILE *f,pgwt_a_word value)
{ word64(f,value.known);word64(f,value.value); }
static void row_field(FILE *f,pgwt_a_row row)
{ text_field(f,row.class_name);text_field(f,row.cause);word_field(f,row.word); }
static int canonical_emit(void *ctx,const pgwt_a_item *item)
{
    canonical *c=ctx;REQUIRE(!c->failed && !failed_callback);
    if (fault(SINK)) { c->failed=true;failed_callback=true;return injected_code; }
    REQUIRE(item->tag>=0 && item->tag<10);++c->count;++c->tag_counts[item->tag];FILE *f=c->file;
    if (item->tag==PGWT_A_LIFE) REQUIRE(item->value.life.input.source_token==c->token);
    static const char *const classes_here[]={"named_wait","unclassified_kernel_call","ownership_not_established","outside_wait","uncovered"};
    static const char *const causes_here[]={"ownership_conflict","end_unobserved","start_unknown","end_bounded","open_at_stop"};
    static const char *const categories_here[]={"completed_waits","point_events","unclassified_calls","ends_not_observed","open_at_stop","unattributed_completions"};
    static const char *const quals_here[]={"AFTER_STORE_DURING_ADDRESS_LOSS","CALL_OVERLAP","EVIDENCE_AFTER_BOUNDARY",
        "OFFCPU_EXCEEDS_SEGMENT","SNAPSHOT_CONFLICT","STORE_CALL_OVERLAP","TOTAL_REGRESSION"};
    if (item->tag==PGWT_A_QUALIFICATION) for (unsigned i=0;i<7;++i)
        if (!strcmp(item->value.qualification,quals_here[i])) c->qualifications|=1u<<i;
    const char *cause=item->tag==PGWT_A_SUPPORT ? item->value.support.cause:NULL;
    if (item->tag==PGWT_A_SEGMENT) {
        c->reasons|=item->value.segment.reasons;cause=item->value.segment.row.cause;
        for (unsigned i=0;i<5;++i) if (!strcmp(item->value.segment.row.class_name,classes_here[i])) c->classes|=1u<<i;
    }
    if (cause) for (unsigned i=0;i<5;++i) if (!strcmp(cause,causes_here[i])) c->causes|=1u<<i;
    if (item->tag==PGWT_A_COUNT) for (unsigned i=0;i<6;++i)
        if (!strcmp(item->value.count.category,categories_here[i])) c->categories|=1u<<i;
    if (!f) return 0;
    word64(f,item->tag);word64(f,item->id);optional_field(f,item->observation_id);optional_field(f,item->raw_ordinal);
    switch (item->tag) {
    case PGWT_A_LIFE: {
        const pgwt_waits_input *in=&item->value.life.input;
        word64(f,in->upstream);word64(f,in->has_lifetime);word64(f,in->pid);word64(f,in->lifetime_index);
        word64(f,in->stop);optional_field(f,in->exit_stamp);optional_field(f,item->value.life.a);
        word64(f,item->value.life.b);word64(f,item->value.life.ends_at_exit);break;
    }
    case PGWT_A_OBSERVATION: {
        const pgwt_waits_observation *o=&item->value.observation;const char *strings[7];observation_strings(o,strings);
        word64(f,o->id);word64(f,o->observed_at);word64(f,o->episode);word64(f,o->word);
        word64(f,o->word_unknown);word64(f,o->no_kernel_wait);
        for (unsigned i=0;i<7;++i) text_field(f,strings[i]);
        optional_field(f,o->syscall);optional_field(f,o->start);optional_field(f,o->end);optional_field(f,o->end_upper);
        optional_field(f,o->duration_ns);optional_field(f,o->call_seq);word64(f,o->note_count);
        for (size_t i=0;i<o->note_count;++i) text_field(f,o->notes[i]);
        word64(f,o->source_seqs.count);
        for (uint64_t at=0;at<o->source_seqs.count;) {
            uint32_t values[64];size_t got=0;CHECK(o->source_seqs.read(o->source_seqs.ctx,at,values,64,&got));
            REQUIRE(got && got<=64 && got<=o->source_seqs.count-at);
            for (size_t i=0;i<got;++i) word64(f,values[i]);
            at+=got;
        }
        break;
    }
    case PGWT_A_SUPPORT:
        word64(f,item->value.support.s);word64(f,item->value.support.e);word_field(f,item->value.support.word);
        text_field(f,item->value.support.cause);word64(f,item->value.support.named);word64(f,item->value.support.uncertain);
        word64(f,item->value.support.unclassified);break;
    case PGWT_A_MASK:word64(f,item->value.mask.s);word64(f,item->value.mask.e);break;
    case PGWT_A_BOUNDARY:word64(f,item->value.boundary.stamp);word64(f,item->value.boundary.roles);break;
    case PGWT_A_SNAPSHOT:word64(f,item->value.snapshot.stamp);word64(f,item->value.snapshot.p);word64(f,item->value.snapshot.s);break;
    case PGWT_A_SEGMENT:
        word64(f,item->value.segment.s);word64(f,item->value.segment.e);row_field(f,item->value.segment.row);
        word64(f,item->value.segment.reasons);word64(f,item->value.segment.cpu);word64(f,item->value.segment.rq);
        word64(f,item->value.segment.asleep);break;
    case PGWT_A_COUNT:word64(f,item->value.count.stamp);text_field(f,item->value.count.category);word_field(f,item->value.count.word);break;
    case PGWT_A_ROW:row_field(f,item->value.row);break;
    case PGWT_A_QUALIFICATION:text_field(f,item->value.qualification);break;
    }
    return 0;
}

/* SHA-256 utility from evidence_codec.c; it is not an expected-value authority. */
typedef struct { uint32_t h[8]; uint64_t bytes; unsigned char b[64]; size_t used; } sha;
static uint32_t rotr(uint32_t x, unsigned n) { return (x >> n) | (x << (32-n)); }
static void sha_block(sha *s, const unsigned char *p)
{
    static const uint32_t k[64] = {
        0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
        0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
        0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
        0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
        0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
        0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
        0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
        0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
    uint32_t w[64];
    for (unsigned i=0;i<16;++i)
        w[i]=(uint32_t)p[4*i]<<24 | (uint32_t)p[4*i+1]<<16 | (uint32_t)p[4*i+2]<<8 | p[4*i+3];
    for (unsigned i=16;i<64;++i) {
        uint32_t a=w[i-15], b=w[i-2];
        w[i]=w[i-16]+(rotr(a,7)^rotr(a,18)^(a>>3))+w[i-7]+(rotr(b,17)^rotr(b,19)^(b>>10));
    }
    uint32_t a=s->h[0],b=s->h[1],c=s->h[2],d=s->h[3],e=s->h[4],f=s->h[5],g=s->h[6],h=s->h[7];
    for (unsigned i=0;i<64;++i) {
        uint32_t t=h+(rotr(e,6)^rotr(e,11)^rotr(e,25))+((e&f)^(~e&g))+k[i]+w[i];
        uint32_t u=(rotr(a,2)^rotr(a,13)^rotr(a,22))+((a&b)^(a&c)^(b&c));
        h=g;g=f;f=e;e=d+t;d=c;c=b;b=a;a=t+u;
    }
    s->h[0]+=a;s->h[1]+=b;s->h[2]+=c;s->h[3]+=d;s->h[4]+=e;s->h[5]+=f;s->h[6]+=g;s->h[7]+=h;
}
static sha sha_init(void)
{
    sha s = {{0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19},0,{0},0};
    return s;
}
static void sha_update(sha *s, const unsigned char *p, size_t n)
{
    s->bytes += n;
    while (n) {
        size_t take = n < 64-s->used ? n : 64-s->used;
        memcpy(s->b+s->used,p,take);p+=take;n-=take;s->used+=take;
        if (s->used==64) { sha_block(s,s->b);s->used=0; }
    }
}
static void sha_end(sha *s, unsigned char out[32])
{
    uint64_t bits=s->bytes*8;
    s->b[s->used++]=0x80;
    if (s->used>56) { memset(s->b+s->used,0,64-s->used);sha_block(s,s->b);s->used=0; }
    memset(s->b+s->used,0,56-s->used);
    for (unsigned i=0;i<8;++i) s->b[63-i]=(unsigned char)(bits>>(8*i));
    sha_block(s,s->b);
    for (unsigned i=0;i<32;++i) out[i]=(unsigned char)(s->h[i/4]>>(24-8*(i%4)));
}
static void finish_canonical(canonical *c,pgwt_waits_result result,int execution,const pgwt_waits_input *in,unsigned char digest[32])
{
    word64(c->file,c->count);for (unsigned i=0;i<10;++i) word64(c->file,c->tag_counts[i]);
    word64(c->file,(uint64_t)execution);word64(c->file,result.verdict);
    word64(c->file,result.source_token==in->source_token);word64(c->file,result.source_token==NULL);
    REQUIRE(!fflush(c->file));REQUIRE(!fseeko(c->file,0,SEEK_SET));sha h=sha_init();
    unsigned char buffer[4096];size_t n;
    while ((n=fread(buffer,1,sizeof(buffer),c->file))!=0) sha_update(&h,buffer,n);
    REQUIRE(!ferror(c->file));sha_end(&h,digest);
}
int p6_external_accounting_identity(const pgwt_b_env *env,const pgwt_waits_input *in,
    pgwt_waits_cursor *cursor,const pgwt_a_waits *feed,p6_external_identity *identity)
{
    inventory_count=0;active_peak=word_slots=0;memset(identity,0,sizeof(*identity));canonical old={0},current={0};old.file=tmpfile();current.file=tmpfile();old.token=current.token=in->source_token;
    REQUIRE(old.file && current.file);pgwt_a_sink old_sink={&old,canonical_emit},new_sink={&current,canonical_emit};
    pgwt_waits_result old_result,new_result;
    identity->old_execution=oracle_pgwt_accounting_prepare(in,cursor,feed,&env->config->memory,&old_sink,&old_result);
    identity->new_execution=pgwt_accounting_prepare_external(env,in,cursor,feed,&new_sink,&new_result);
    finish_canonical(&old,old_result,identity->old_execution,in,identity->old_sha256);
    finish_canonical(&current,new_result,identity->new_execution,in,identity->new_sha256);
    identity->old_items=old.count;identity->new_items=current.count;
    REQUIRE(!fseeko(old.file,0,SEEK_SET) && !fseeko(current.file,0,SEEK_SET));
    unsigned char a[4096],b[4096];
    for (;;) {
        size_t na=fread(a,1,sizeof(a),old.file),nb=fread(b,1,sizeof(b),current.file),n=na<nb ? na:nb;
        for (size_t i=0;i<n;++i) if (a[i]!=b[i]) ++identity->differences;
        identity->differences+=na>nb ? na-nb:nb-na;if (!na && !nb) break;
    }
    REQUIRE(!ferror(old.file) && !ferror(current.file));REQUIRE(!fclose(old.file) && !fclose(current.file));
    return 0;
}
static void hex_digest(const unsigned char digest[32])
{ for (unsigned i=0;i<32;++i) printf("%02x",digest[i]); }
static void identity_line(const p6_external_identity *identity,const char *label)
{
    printf("A_IDENTITY label=%s old_sha256=",label);hex_digest(identity->old_sha256);
    printf(" new_sha256=");hex_digest(identity->new_sha256);
    printf(" old_items=%" PRIu64 " new_items=%" PRIu64 " old_execution=%d new_execution=%d differences=%" PRIu64 "\n",
        identity->old_items,identity->new_items,identity->old_execution,identity->new_execution,identity->differences);
}
static void clean_residuals(const char *directory,bool expect_residual)
{
    DIR *d=opendir(directory);REQUIRE(d);struct dirent *entry;uint64_t count=0;
    while ((entry=readdir(d))!=NULL) {
        if (!strcmp(entry->d_name,".") || !strcmp(entry->d_name,"..")) continue;
        char path[4096];int n=snprintf(path,sizeof(path),"%s/%s",directory,entry->d_name);
        REQUIRE(n>0 && (size_t)n<sizeof(path));++count;
        if (expect_residual) { printf("A_RESIDUAL path=%s\n",path);REQUIRE(!p6_disk_remove(path)); }
    }
    REQUIRE(!closedir(d));REQUIRE(expect_residual ? count>0:count==0);
}
static int measured(const pgwt_b_env *env,const pgwt_waits_input *in,pgwt_waits_cursor *cursor,
                    const pgwt_a_waits *feed,uint64_t records,const char *label,bool print_measure)
{
    p6_account *account=env->config->memory.ctx;canonical *c=NULL;
    REQUIRE(!p6_memory_alloc(account,sizeof(*c),(void **)&c));memset(c,0,sizeof(*c));c->token=in->source_token;
    pgwt_a_sink sink={c,canonical_emit};pgwt_waits_result result;
    inventory_count=0;active_peak=word_slots=0;diagnostic_count=0;first_diagnostic[0]=0;failed_callback=false;
    uint64_t entry=account->used;if (print_measure) p6_memory_begin(account);
    int rc=pgwt_accounting_prepare_external(env,in,cursor,feed,&sink,&result);
    if (print_measure) REQUIRE(p6_memory_end(label,records,in->pid,rc)==(rc ? 2:0));
    REQUIRE(phase_depth==0);
    REQUIRE(account->used==entry);REQUIRE(!p6_disk_verify(env->config->scratch_dir));
    if (!rc) REQUIRE(result.verdict==in->upstream && result.source_token==in->source_token);
    else REQUIRE(result.verdict==PGWT_STREAM_INTERNAL_ERROR && !result.source_token);
    if (print_measure && !rc) printf("A_SHAPE catalog_rows=%" PRIu64 " active_peak=%" PRIu64 " dictionary_slots=%" PRIu64 "\n",c->tag_counts[PGWT_A_ROW],active_peak,word_slots);
    if (print_measure && !rc) printf("A_SEMANTICS classes=%u causes=%u categories=%u reasons=%u qualifications=%u\n",c->classes,c->causes,c->categories,c->reasons,c->qualifications);
    p6_memory_release(account,c,sizeof(*c));
    return rc;
}
static void put_little(unsigned char *p,uint64_t value,unsigned n)
{ for (unsigned i=0;i<n;++i) p[i]=(unsigned char)(value>>(8*i)); }
static void encode_record(unsigned char *p,const pgwt_stream_record *r)
{
    const uint64_t fields[]={r->ts,r->end,r->pre0,r->pre1,r->slp0,r->slp1};
    for (unsigned i=0;i<6;++i) put_little(p+8*i,fields[i],8);
    put_little(p+48,r->pid,4);put_little(p+52,r->val,4);put_little(p+56,r->seq,4);
    put_little(p+60,r->kind,2);put_little(p+62,r->flags,2);
}
static void admit(uint64_t n,unsigned shape,uint64_t seed)
{
    REQUIRE(n<(SIZE_MAX/64)-2);unsigned char *bytes=calloc((size_t)n+2,64);REQUIRE(bytes);
    for (uint64_t i=0;i<n;++i) { pgwt_stream_record r;rich_record(i,shape,seed,&r);if (i>=n-32) tail_record(i,shape,n/32*1000,&r);encode_record(bytes+i*64,&r); }
    pgwt_stream_record end={0};end.kind=73;end.flags=16;encode_record(bytes+n*64,&end);
    end.kind=78;end.ts=end.end=end.pre1=n/32*1000;encode_record(bytes+(n+1)*64,&end);
    pgwt_stream_writer writer={PGWT_STREAM_CLOSE_OK,true,0};pgwt_stream_result stream;
    REQUIRE(!pgwt_stream_validate(bytes,((size_t)n+2)*64,writer,&stream));
    if (stream.reason!=PGWT_STREAM_VALID) fprintf(stderr,"ADMISSION reason=%s\n",pgwt_stream_reason_name(stream.reason));
    REQUIRE(stream.reason==PGWT_STREAM_VALID && stream.lifetime_count==1 && stream.lifetimes[0].observation_count==n);
    pgwt_stream_result_free(&stream);free(bytes);printf("A_ADMITTED records=%" PRIu64 " shape=%u\n",n,shape);
}
static int scale_mode(int argc,char **argv)
{
    REQUIRE(argc==9);uint64_t n=strtoull(argv[2],NULL,10);unsigned shape=(unsigned)strtoul(argv[3],NULL,10);
    const char *directory=argv[4];size_t buffer=(size_t)strtoull(argv[5],NULL,10);unsigned fan=(unsigned)strtoul(argv[6],NULL,10);
    pgwt_a_external_retain=(unsigned)strtoul(argv[7],NULL,10);uint64_t seed=strtoull(argv[8],NULL,10);
    REQUIRE(n>=32 && n%32==0 && n<=UINT32_MAX);admit(n,shape,seed);
    p6_account account={0,0,UINT64_MAX};pgwt_life_config config={{&account,allocate,deallocate},directory,buffer,fan};
    pgwt_b_env env={&config,&diagnostic_count,report};pgwt_waits_input in={PGWT_STREAM_VALID,&account,true,7,0,n/32*1000,{false,0}};
    raw_input raw={.n=32,.ordinal_base=UINT64_C(1)<<33,.generated=true,.shape=shape,.seed=seed};
    pgwt_waits_input episode=in;episode.stop=1000;feed_tape tape;CHECK(build_feed(&tape,&raw,&episode));
    tape.repeat=n/32-1;tape.stamp_stride=1000;tape.seq_stride=32;tape.id_stride=32;tape.in=&in;
    raw_input tail_raw=raw;tail_raw.origin=n-32;tail_raw.terminal=in.stop;
    feed_tape tail;CHECK(build_feed(&tail,&tail_raw,&in));tape.tail=&tail;
    raw.n=n;raw.terminal=in.stop;pgwt_waits_cursor cursor={&raw,raw_rewind_external,raw_next_external};pgwt_a_waits feed={&tape,replay_waits};
    if (!strcmp(argv[1],"--scale-identity")) {
        p6_external_identity id;CHECK(p6_external_accounting_identity(&env,&in,&cursor,&feed,&id));
        char label[80];snprintf(label,sizeof(label),"large_%u_%" PRIu64,shape,n);identity_line(&id,label);
        REQUIRE(!id.old_execution && !id.new_execution && !id.differences && id.old_items==id.new_items && !memcmp(id.old_sha256,id.new_sha256,32));
    } else {
        int rc=measured(&env,&in,&cursor,&feed,n,"external_A",true);REQUIRE(!rc);
    }
    printf("A_ACTIVE peak=%" PRIu64 "\n",active_peak);
    for (unsigned i=0;i<inventory_count;++i) printf("A_FAMILY name=%s records=%" PRIu64 "\n",inventory_names[i],inventory[i]);
    REQUIRE(!fclose(tape.file) && !fclose(tail.file));clean_residuals(directory,false);REQUIRE(!account.used && !p6_disk_current());
    puts("MEMORY_DONE execution=0 residual_charged=0 residual_scratch=0");return 0;
}
static int identity_mode(int argc,char **argv)
{
    REQUIRE(argc==7);uint64_t n=strtoull(argv[2],NULL,10),seed=strtoull(argv[3],NULL,10);
    p6_account a={0,0,UINT64_MAX};pgwt_life_config config={{&a,allocate,deallocate},argv[4],(size_t)strtoull(argv[5],NULL,10),(unsigned)strtoul(argv[6],NULL,10)};
    pgwt_b_env env={&config,&diagnostic_count,report};pgwt_waits_input in={PGWT_STREAM_VALID,&a,true,7,0,(n/32+1)*1000,{false,0}};
    raw_input raw={.n=n,.ordinal_base=UINT64_C(1)<<33,.generated=true,.shape=(unsigned)(seed%2),.seed=seed};feed_tape tape;CHECK(build_feed(&tape,&raw,&in));
    pgwt_waits_cursor cursor={&raw,raw_rewind_external,raw_next_external};pgwt_a_waits feed={&tape,replay_waits};p6_external_identity id;
    CHECK(p6_external_accounting_identity(&env,&in,&cursor,&feed,&id));identity_line(&id,"generated");
    REQUIRE(!id.old_execution && !id.new_execution && !id.differences && id.old_items==id.new_items && !memcmp(id.old_sha256,id.new_sha256,32));
    if (seed&(UINT64_C(1)<<63)) { REQUIRE(word_slots>64);printf("A_DICTIONARY_FALLBACK PASS slots=%" PRIu64 "\n",word_slots); }
    for (int reason=0;reason<PGWT_STREAM_INTERNAL_ERROR;++reason) {
        pgwt_waits_input closed=in;closed.upstream=(pgwt_stream_reason)reason;closed.has_lifetime=reason!=PGWT_STREAM_VALID;
        CHECK(p6_external_accounting_identity(&env,&closed,(void *)1,(void *)1,&id));
        char label[64];snprintf(label,sizeof(label),"short_circuit_%d",reason);identity_line(&id,label);
        REQUIRE(!id.old_execution && !id.new_execution && !id.differences && !id.old_items && !id.new_items && !memcmp(id.old_sha256,id.new_sha256,32));
    }
    REQUIRE(!fclose(tape.file));REQUIRE(!a.used);clean_residuals(argv[4],false);return 0;
}
/* Batch transport uses validated immutable raw recordings/fixtures. */
static uint64_t get64(const unsigned char *p)
{
    uint64_t value=0;for (unsigned i=0;i<8;++i) value|=(uint64_t)p[i]<<(8*i);
    return value;
}
static int batch_mode(int argc,char **argv)
{
    REQUIRE(argc==3);unsigned char header[24];uint64_t cases=0,lifetimes=0;
    while (fread(header,1,sizeof(header),stdin)==sizeof(header)) {
        uint64_t length=get64(header),close=get64(header+8),errors=get64(header+16);
        REQUIRE(length<=SIZE_MAX);unsigned char *bytes=malloc((size_t)length);REQUIRE(bytes || !length);
        REQUIRE(fread(bytes,1,(size_t)length,stdin)==length);pgwt_stream_result stream;
        pgwt_stream_writer writer={(pgwt_stream_close)close,errors!=UINT64_MAX,errors};
        REQUIRE(!pgwt_stream_validate(bytes,(size_t)length,writer,&stream));free(bytes);
        for (size_t i=0;i<(stream.reason==PGWT_STREAM_VALID ? stream.lifetime_count:1);++i) {
            p6_account a={0,0,UINT64_MAX};pgwt_life_config config={{&a,allocate,deallocate},argv[2],4096,2};
            pgwt_b_env env={&config,&diagnostic_count,report};pgwt_waits_input in={stream.reason,&stream,false,0,0,0,{false,0}};
            raw_input raw={0};
            if (stream.reason==PGWT_STREAM_VALID) {
                pgwt_stream_lifetime *life=&stream.lifetimes[i];in.has_lifetime=true;in.pid=life->pid;
                in.lifetime_index=life->lifetime_index;in.exit_stamp=(pgwt_waits_optional){life->has_exit,life->exit_stamp};
                for (size_t j=0;j<stream.run_record_count;++j) if (stream.run_records[j].kind==78) in.stop=stream.run_records[j].ts;
                raw.records=life->observations;raw.n=life->observation_count;raw.ordinal_base=UINT64_C(1)<<33;
            }
            feed_tape tape;CHECK(build_feed(&tape,&raw,&in));pgwt_waits_cursor cursor={&raw,raw_rewind_external,raw_next_external};
            pgwt_a_waits feed={&tape,replay_waits};p6_external_identity id;
            CHECK(p6_external_accounting_identity(&env,&in,&cursor,&feed,&id));
            identity_line(&id,"batch");REQUIRE(!id.old_execution && !id.new_execution && !id.differences && id.old_items==id.new_items && !memcmp(id.old_sha256,id.new_sha256,32));
            if (!strcmp(argv[1],"--recording")) {
                char label[80];snprintf(label,sizeof(label),"short_lifetime_%u_%" PRIu64,in.pid,in.lifetime_index);
                REQUIRE(!measured(&env,&in,&cursor,&feed,raw.n,label,true));
                printf("A_SHORT_LIFETIME pid=%u index=%" PRIu64 " records=%" PRIu64 "\n",in.pid,in.lifetime_index,raw.n);
            }
            REQUIRE(!a.used);REQUIRE(!fclose(tape.file));clean_residuals(argv[2],false);++lifetimes;
        }
        pgwt_stream_result_free(&stream);++cases;
    }
    REQUIRE(feof(stdin));printf("A_BATCH PASS histories=%" PRIu64 " lifetimes=%" PRIu64 "\n",cases,lifetimes);return 0;
}
static int null_allocation(void *ctx,size_t n,void **out) { (void)ctx;(void)n;*out=NULL;return 0; }
static uint64_t outer_reports;
static void outer_report(void *ctx,const char *op,int error)
{ REQUIRE(ctx==&outer_reports && error && !strncmp(op,"P1.",3));++outer_reports; }
static int scope_tests(const pgwt_b_env *env,const pgwt_waits_input *in,pgwt_waits_cursor *cursor,
                       const pgwt_a_waits *feed,uint64_t target)
{
    void *old_owner;pgwt_b_disk_report old_report;
    pgwt_sort_build_disk_scope(&outer_reports,outer_report,&old_owner,&old_report);
    for (unsigned null=0;null<2;++null) {
        pgwt_b_env nested=*env;if (null) nested.disk_error=NULL;
        outer_reports=0;fail_at=target;event_number=hit=0;tracing=true;
        REQUIRE(measured(&nested,in,cursor,feed,256,"scope",true)==-3);tracing=false;
        REQUIRE(hit==1 && outer_reports==(null ? 1u:0u));
        void *seen_owner;pgwt_b_disk_report seen_report;
        pgwt_sort_build_disk_scope(&outer_reports,outer_report,&seen_owner,&seen_report);
        REQUIRE(seen_owner==&outer_reports && seen_report==outer_report);
    }
    void *ignored_owner;pgwt_b_disk_report ignored_report;
    pgwt_sort_build_disk_scope(old_owner,old_report,&ignored_owner,&ignored_report);
    puts("A_INJECTION PASS nested_and_null_reporter_scope restored=true");return 0;
}
static int failures_mode(int argc,char **argv)
{
    REQUIRE(argc==3);p6_account a={0,0,UINT64_MAX};pgwt_life_config config={{&a,allocate,deallocate},argv[2],4096,2};
    pgwt_b_env env={&config,&diagnostic_count,report};pgwt_waits_input in={PGWT_STREAM_VALID,&a,true,7,0,17000,{false,0}};
    raw_input raw={.n=256,.ordinal_base=UINT64_C(1)<<33,.generated=true,.shape=1,.seed=(UINT64_C(1)<<63)|7};feed_tape tape;CHECK(build_feed(&tape,&raw,&in));
    pgwt_waits_cursor cursor={&raw,raw_rewind_external,raw_next_external};pgwt_a_waits feed={&tape,replay_waits};
    tracing=true;event_number=fail_at=0;REQUIRE(!measured(&env,&in,&cursor,&feed,256,"baseline",true));tracing=false;REQUIRE(word_slots>64);
    uint64_t baseline=event_number;unsigned *operations=malloc((size_t)baseline*sizeof(*operations));REQUIRE(operations);
    memcpy(operations,trace_operations,(size_t)baseline*sizeof(*operations));uint64_t baseline_counts[32];memcpy(baseline_counts,events,sizeof(events));
    REQUIRE(!fflush(stdout));int saved_stdout=dup(STDOUT_FILENO),quiet=open("/dev/null",O_WRONLY);
    REQUIRE(saved_stdout>=0 && quiet>=0 && dup2(quiet,STDOUT_FILENO)>=0);REQUIRE(!close(quiet));
    for (uint64_t target=1;target<=baseline;++target) {
        fail_at=target;event_number=hit=0;failed_callback=false;tracing=true;
        int rc=measured(&env,&in,&cursor,&feed,256,"injection",true);tracing=false;
        REQUIRE(hit==1);unsigned op=operations[target-1];REQUIRE(rc==(op<=SINK ? -5:-3));
        clean_residuals(argv[2],false);REQUIRE(!a.used);
        if (op==ALLOC) {
            event_number=hit=0;injected_code=-2;tracing=true;
            REQUIRE(measured(&env,&in,&cursor,&feed,256,"allocation_OOM",true)==-2);
            tracing=false;injected_code=-5;REQUIRE(hit==1);clean_residuals(argv[2],false);
        }
    }
    REQUIRE(!fflush(stdout) && dup2(saved_stdout,STDOUT_FILENO)>=0 && !close(saved_stdout));
    for (unsigned op=0;op<OPERATIONS;++op) if (baseline_counts[op])
        printf("A_INJECTION PASS operation=%s sites=%" PRIu64 " charge_balance=0 result=INTERNAL_ERROR/null sink_after_failure=0 phases=balanced\n",operation_names[op],baseline_counts[op]);
    uint64_t first_sink=0,first_sort=0,first_open=0;
    for (uint64_t i=0;i<baseline;++i) {
        if (!first_open && operations[i]==OPEN) first_open=i+1;
        if (!first_sink && operations[i]==SINK) first_sink=i+1;
        if (!first_sort && operations[i]==SORT_CREATE) first_sort=i+1;
    }
    REQUIRE(first_sink && first_sort && first_open);free(operations);fail_at=0;event_number=hit=0;persistent_remove=true;tracing=true;
    REQUIRE(measured(&env,&in,&cursor,&feed,256,"persistent_remove",true)==-3);tracing=false;persistent_remove=false;
    REQUIRE(hit>1 && diagnostic_count>0);clean_residuals(argv[2],true);REQUIRE(!a.used && !p6_disk_current());
    puts("A_INJECTION PASS persistent_remove failure=IO residual_paths=identified charge_balance=0");
    event_number=hit=0;persistent_sort_remove=true;tracing=true;
    REQUIRE(measured(&env,&in,&cursor,&feed,256,"persistent_sort_remove",true)==-3);
    tracing=persistent_sort_remove=false;REQUIRE(hit>1);clean_residuals(argv[2],true);
    puts("A_INJECTION PASS persistent_sort_remove failure=IO residual_paths=identified charge_balance=0");
    event_number=hit=0;fail_at=first_open;extra_close_failure=tracing=true;
    REQUIRE(measured(&env,&in,&cursor,&feed,256,"fdopen_close_pair",true)==-3);
    tracing=extra_close_failure=false;REQUIRE(hit==2 && !strcmp(first_diagnostic,"P6.fdopen"));clean_residuals(argv[2],false);
    puts("A_INJECTION PASS fdopen_then_close_error first_diagnostic=P6.fdopen charge_balance=0");
    fail_at=first_sink;event_number=hit=0;cleanup_pair=true;tracing=true;
    REQUIRE(measured(&env,&in,&cursor,&feed,256,"cleanup_pair",true)==-5);
    tracing=cleanup_pair=persistent_remove=false;REQUIRE(hit>1);clean_residuals(argv[2],true);
    puts("A_INJECTION PASS cleanup_after_sink_error first_error=-5 charge_balance=0 residual_paths=identified");
    fail_at=0;event_number=0;a.peak=0;REQUIRE(!measured(&env,&in,&cursor,&feed,256,"fit_probe",true));
    uint64_t fit=a.peak;a.limit=fit;REQUIRE(!measured(&env,&in,&cursor,&feed,256,"exact_fit",true));
    a.limit=fit-1;REQUIRE(measured(&env,&in,&cursor,&feed,256,"one_under",true)==-1);a.limit=UINT64_MAX;
    printf("A_INJECTION PASS exact_fit=%" PRIu64 " one_byte_under=LIMIT\n",fit);
    extern int pgwt_a_external_test_offsets(const pgwt_b_env *);
    REQUIRE(!pgwt_a_external_test_offsets(&env));REQUIRE(!a.used);clean_residuals(argv[2],false);
    puts("A_INJECTION PASS ordinals_gt_2p32 offsets_gt_2p32 overflow=ARGUMENT charge_balance=0");
    CHECK(scope_tests(&env,&in,&cursor,&feed,first_sort));
    /* Closed refusal paths must tolerate inaccessible callback/environment pointers. */
    for (int reason=0;reason<PGWT_STREAM_INTERNAL_ERROR;++reason) {
        pgwt_waits_input refused=in;refused.upstream=(pgwt_stream_reason)reason;refused.has_lifetime=reason!=0;
        pgwt_waits_result out;REQUIRE(!pgwt_accounting_prepare_external((void *)1,&refused,(void *)1,(void *)1,(void *)1,&out));
        REQUIRE(out.verdict==refused.upstream && out.source_token==in.source_token);
    }
    puts("A_INJECTION PASS refusal_and_no_lifetime poisoned_environment=untouched");
    pgwt_waits_result argument_result;
    REQUIRE(pgwt_accounting_prepare_external((void *)1,(void *)1,(void *)1,(void *)1,(void *)1,NULL)==-4);
    REQUIRE(pgwt_accounting_prepare_external((void *)1,NULL,(void *)1,(void *)1,(void *)1,&argument_result)==-4);
    REQUIRE(argument_result.verdict==PGWT_STREAM_INTERNAL_ERROR && !argument_result.source_token);
    REQUIRE(pgwt_accounting_prepare_external(NULL,&in,(void *)1,(void *)1,(void *)1,&argument_result)==-4);
    REQUIRE(argument_result.verdict==PGWT_STREAM_INTERNAL_ERROR && !argument_result.source_token);
    canonical ignored={0};pgwt_a_sink ignored_sink={&ignored,canonical_emit};
    REQUIRE(pgwt_accounting_prepare_external(&env,&in,NULL,&feed,&ignored_sink,&argument_result)==-4);
    REQUIRE(pgwt_accounting_prepare_external(&env,&in,&cursor,NULL,&ignored_sink,&argument_result)==-4);
    REQUIRE(pgwt_accounting_prepare_external(&env,&in,&cursor,&feed,NULL,&argument_result)==-4);
    REQUIRE(argument_result.verdict==PGWT_STREAM_INTERNAL_ERROR && !argument_result.source_token && !phase_depth);
    puts("A_INJECTION PASS invalid_arguments=ARGUMENT result=INTERNAL_ERROR/null");
    pgwt_life_config null_config=config;null_config.memory.alloc=null_allocation;
    pgwt_b_env null_env=env;null_env.config=&null_config;
    REQUIRE(measured(&null_env,&in,&cursor,&feed,256,"null_allocation",true)==-2);
    puts("A_INJECTION PASS allocation_success_null=OOM all_allocation_sites=OOM_and_CANCELLED");
    /* A small catalog leaves its append block for cleanup to flush. Its
     * failure must refuse even after earlier private outputs succeeded. */
    fail_at=event_number=0;tracing=false;raw.seed&=~(UINT64_C(1)<<63);
    feed_tape plain;CHECK(build_feed(&plain,&raw,&in));pgwt_a_waits deferred={&plain,replay_waits};
    event_number=hit=0;fail_tail_write=tracing=true;
    REQUIRE(measured(&env,&in,&cursor,&deferred,256,"deferred_append_flush",true)==-3);
    tracing=fail_tail_write=false;REQUIRE(hit==1 && word_slots && word_slots<=64);
    REQUIRE(!strcmp(first_diagnostic,"P6.fwrite"));clean_residuals(argv[2],false);REQUIRE(!a.used);
    REQUIRE(!fclose(plain.file));
    puts("A_INJECTION PASS deferred_append_flush failure=IO result=INTERNAL_ERROR/null charge_balance=0");
    fail_at=event_number=0;REQUIRE(!fclose(tape.file));return 0;
}
typedef struct { pgwt_a_waits original;bool token; } feed_result_fault;
static int mismatched_feed_result(void *ctx,const pgwt_waits_sink *sink,pgwt_waits_result *out)
{
    feed_result_fault *f=ctx;CHECK(f->original.replay(f->original.ctx,sink,out));
    if (f->token) out->source_token=f;
    else out->verdict=PGWT_STREAM_UNFINISHED;
    return 0;
}
static int feed_result_mode(int argc,char **argv)
{
    REQUIRE(argc==4);REQUIRE(!strcmp(argv[3],"token") || !strcmp(argv[3],"verdict"));
    p6_account a={0,0,UINT64_MAX};pgwt_life_config config={{&a,allocate,deallocate},argv[2],4096,2};
    pgwt_b_env env={&config,&diagnostic_count,report};pgwt_waits_input in={PGWT_STREAM_VALID,&a,true,7,0,17000,{false,0}};
    raw_input raw={.n=64,.generated=true,.shape=1,.seed=7};feed_tape tape;CHECK(build_feed(&tape,&raw,&in));
    pgwt_waits_cursor cursor={&raw,raw_rewind_external,raw_next_external};
    feed_result_fault faulted={{&tape,replay_waits},!strcmp(argv[3],"token")};
    pgwt_a_waits feed={&faulted,mismatched_feed_result};canonical observed={0};
    observed.file=tmpfile();REQUIRE(observed.file);observed.token=in.source_token;
    pgwt_a_sink sink={&observed,canonical_emit};pgwt_waits_result result;
    int rc=pgwt_accounting_prepare_external(&env,&in,&cursor,&feed,&sink,&result);
    REQUIRE(!fclose(observed.file));REQUIRE(!fclose(tape.file));
    REQUIRE(!a.used && !phase_depth);clean_residuals(argv[2],false);
    bool rejected=rc==-4 && result.verdict==PGWT_STREAM_INTERNAL_ERROR && !result.source_token;
    printf("A_FEED_RESULT kind=%s rc=%d assertion=FEED_RESULT_MATCH result=%s\n",argv[3],rc,rejected ? "GREEN":"RED");
    return rejected ? 0:1;
}
int main(int argc,char **argv)
{
    REQUIRE(argc>=2);
    sha hash=sha_init();unsigned char digest[32];sha_update(&hash,(const unsigned char *)"abc",3);sha_end(&hash,digest);
    static const unsigned char expected[32]={0xba,0x78,0x16,0xbf,0x8f,0x01,0xcf,0xea,0x41,0x41,0x40,0xde,0x5d,0xae,0x22,0x23,
        0xb0,0x03,0x61,0xa3,0x96,0x17,0x7a,0x9c,0xb4,0x10,0xff,0x61,0xf2,0x00,0x15,0xad};
    REQUIRE(!memcmp(digest,expected,32));
    if (!strcmp(argv[1],"--scale") || !strcmp(argv[1],"--scale-identity")) return scale_mode(argc,argv);
    if (!strcmp(argv[1],"--identity")) return identity_mode(argc,argv);
    if (!strcmp(argv[1],"--batch") || !strcmp(argv[1],"--recording")) return batch_mode(argc,argv);
    if (!strcmp(argv[1],"--failures")) return failures_mode(argc,argv);
    if (!strcmp(argv[1],"--feed-result")) return feed_result_mode(argc,argv);
    return 2;
}
