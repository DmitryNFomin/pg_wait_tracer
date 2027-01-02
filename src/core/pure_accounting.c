#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
#ifndef _POSIX_C_SOURCE
#define _POSIX_C_SOURCE 200809L
#endif
#ifdef __APPLE__
#ifndef _DARWIN_C_SOURCE
#define _DARWIN_C_SOURCE
#endif
#endif
#endif
/* pure-accounting-v1 r2. W decides ownership; this layer partitions its
 * original evidence and publishes only whole, reason-free scheduler segments.
 * No reference implementation is linked or included here. */
#include "pure_accounting.h"
#include <inttypes.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
#include "pure_accounting_external.h"
#include "pure_sort.h"
#include <errno.h>
#include <stdlib.h>
#include <sys/types.h>
#include <unistd.h>
#endif

#ifndef PGWT_REBUILD_PHASE
#define PGWT_REBUILD_PHASE(name, detail, begin) ((void)0)
#endif
#ifndef PGWT_REBUILD_SORT
#define PGWT_REBUILD_SORT(name, count, width, runs, passes) ((void)0)
#endif
#ifdef PGWT_ACCOUNTING_TEST
/* Test builds count variable-size record/row/note scans, ordered comparison/
 * index visits, provenance entries and query cursor reads at their use. */
extern void pgwt_a_test_visit(unsigned);
#define VISIT(n) pgwt_a_test_visit(n)
#else
#define VISIT(n) ((void)0)
#endif
#define TRY(x) do { int rc_=(x); if (rc_) return rc_; } while (0)
static const char *const classes[]={"named_wait","unclassified_kernel_call",
    "ownership_not_established","outside_wait","uncovered"};
static const char *const causes[]={"ownership_conflict","end_unobserved",
    "start_unknown","end_bounded","open_at_stop"};
static const char *const reasons[]={"UNCOVERED","OWNERSHIP_NOT_ESTABLISHED",
    "MISSING_SNAPSHOT","SNAPSHOT_CONFLICT","TOTAL_REGRESSION","OFFCPU_EXCEEDS_SEGMENT",
    "MISSING_WAKE_COUNTER","MULTIPLE_WAKE_COUNTERS","MISSING_WAKE","WINDOW_CUT"};
static const unsigned reason_order[]={2,8,6,7,5,1,3,4,0,9};
static const char *const qualifications[]={"AFTER_STORE_DURING_ADDRESS_LOSS","CALL_OVERLAP",
    "EVIDENCE_AFTER_BOUNDARY","OFFCPU_EXCEEDS_SEGMENT","SNAPSHOT_CONFLICT",
    "STORE_CALL_OVERLAP","TOTAL_REGRESSION"};
static const char *const categories[]={"completed_waits","point_events","unclassified_calls",
    "ends_not_observed","open_at_stop","unattributed_completions"};
static bool eq(const char *a,const char *b) { return a && !strcmp(a,b); }
static uint64_t lo(uint64_t a,uint64_t b) { return a<b ? a:b; }
static uint64_t hi(uint64_t a,uint64_t b) { return a>b ? a:b; }
static pgwt_waits_optional opt(uint64_t n) { return (pgwt_waits_optional){true,n}; }
static bool memory_ok(const pgwt_accounting_memory *m)
{ return m && m->alloc && m->release; }

/* Four portable base-2^32 limbs. Checked carry, exact subtraction and decimal
 * division avoid compiler-specific wide types and floating point (R24).
 * Counts and reason multiplicities use this same arithmetic as durations. */
typedef struct { uint32_t v[4]; } number;
static number num(uint64_t n) { return (number){{(uint32_t)n,(uint32_t)(n>>32),0,0}}; }
static bool zero(number a) { return !(a.v[0]|a.v[1]|a.v[2]|a.v[3]); }
static int ncmp(number a,number b)
{ for (unsigned i=4;i--;) if (a.v[i]!=b.v[i]) return a.v[i]<b.v[i] ? -1:1; return 0; }
static int add(number *a,number b)
{
    number out=*a; uint64_t carry=0;
    for (unsigned i=0;i<4;++i) {
        uint64_t v=(uint64_t)out.v[i]+b.v[i]+carry;
        out.v[i]=(uint32_t)v; carry=v>>32;
    }
    if (carry) return -4;
    *a=out; return 0;
}
static number sub(number a,number b)
{
    uint64_t borrow=0;
    for (unsigned i=0;i<4;++i) {
        uint64_t rhs=(uint64_t)b.v[i]+borrow, lhs=a.v[i];
        a.v[i]=(uint32_t)(lhs-rhs); borrow=lhs<rhs;
    }
    return a;
}

typedef struct { void *p; size_t n,cap,width; } vector;
static int reserve(const pgwt_accounting_memory *m,vector *v,size_t need)
{
    if (need<=v->cap) return 0;
    size_t cap=v->cap ? v->cap:8;
    while (cap<need) { if (cap>SIZE_MAX/2) return -4; cap*=2; }
    if (!v->width || cap>SIZE_MAX/v->width) return -4;
    void *p=NULL; TRY(m->alloc(m->ctx,cap*v->width,&p));
    if (!p) return -2;
    if (v->n) memcpy(p,v->p,v->n*v->width);
    if (v->p) m->release(m->ctx,v->p,v->cap*v->width);
    v->p=p;v->cap=cap;return 0;
}
static int push(const pgwt_accounting_memory *m,vector *v,const void *p)
{
    if (v->n==SIZE_MAX) return -4;
    TRY(reserve(m,v,v->n+1));memcpy((unsigned char *)v->p+v->n*v->width,p,v->width);
    ++v->n;return 0;
}
static void release(const pgwt_accounting_memory *m,vector *v)
{ if (v->p) m->release(m->ctx,v->p,v->cap*v->width);v->p=NULL;v->n=v->cap=0; }
/* In-place heapsort: constant workspace, no library-owned sort allocation. */
typedef int (*compare)(const void *,const void *,void *);
static int cmp_at(vector *v,size_t a,size_t b,compare cmp,void *ctx)
{ VISIT(0);return cmp((char *)v->p+a*v->width,(char *)v->p+b*v->width,ctx); }
static void swap_at(vector *v,size_t a,size_t b)
{
    unsigned char *x=(unsigned char *)v->p+a*v->width,*y=(unsigned char *)v->p+b*v->width;
    for (size_t j=0;j<v->width;++j) { unsigned char t=x[j];x[j]=y[j];y[j]=t; }
}
static void sift(vector *v,size_t root,size_t end,compare cmp,void *ctx)
{
    while (root<end/2) {
        size_t child=root*2+1;
        if (child+1<end && cmp_at(v,child,child+1,cmp,ctx)<0) ++child;
        if (cmp_at(v,root,child,cmp,ctx)>=0) break;
        swap_at(v,root,child);root=child;
    }
}
static void sort(vector *v,compare cmp,void *ctx)
{
    if (v->n<2) return;
    for (size_t i=v->n/2;i--;) sift(v,i,v->n,cmp,ctx);
    for (size_t end=v->n;--end;) { swap_at(v,0,end);sift(v,0,end,cmp,ctx); }
}
#define CMP(a,b) (((a)>(b))-((a)<(b)))
static int u64cmp(const void *a,const void *b,void *ctx)
{ (void)ctx;return CMP(*(const uint64_t *)a,*(const uint64_t *)b); }
static int wordcmp(pgwt_a_word a,pgwt_a_word b)
{ int c=CMP(a.known,b.known);return c ? c:(a.known ? CMP(a.value,b.value):0); }
static int class_index(const char *s)
{ for (int i=0;i<5;++i) if (eq(s,classes[i])) return i;return -1; }
static int cause_index(const char *s)
{ for (int i=0;i<5;++i) if (eq(s,causes[i])) return i;return -1; }
static int rowcmp(const void *a,const void *b,void *ctx)
{
    VISIT(0); /* Catalog ordering and query lookups are actual key work too. */
    const pgwt_a_row *x=a,*y=b;(void)ctx;
    int c=CMP(class_index(x->class_name),class_index(y->class_name));
    if (c) return c;
    if (x->cause || y->cause) {
        c=strcmp(x->cause ? x->cause:"",y->cause ? y->cause:"");if (c) return c;
    }
    return wordcmp(x->word,y->word);
}

typedef struct { pgwt_stream_record r;uint64_t ordinal;bool conflict; } raw;
typedef struct { raw value;uint64_t rank; } raw_position;
typedef struct {
    uint64_t s,e,observation,ordinal;pgwt_a_word word;
    size_t word_index;int cause;bool named,uncertain,unclassified,from_w,active;
} support;
typedef struct { uint64_t s,e,ordinal; } interval;
typedef struct { uint64_t t,p,s; } snapshot;
typedef struct { uint64_t t,p,s;bool conflict; } pair;
typedef struct { uint64_t t;size_t index;unsigned type,roles; } event;
typedef struct { uint64_t t,index;unsigned type,roles; } sweep_event;
typedef struct { uint64_t s,e,cpu,rq,asleep;pgwt_a_row row;uint32_t reasons; } segment;
typedef struct { uint64_t t,observation;pgwt_a_word word;unsigned category; } count;
typedef struct {
    const pgwt_accounting_memory *m;const pgwt_waits_input *in;const pgwt_a_sink *sink;
    vector raws,seqs,supports,masks,loss61,loss68,eligible,snapshots,pairs,events,segments,
        counts,rows,words,word_counts,heap;
    pgwt_waits_optional a;uint64_t b,last_id,observations;bool have_id;
    unsigned quals;uint32_t sources[64];
    bool retained_sources;pgwt_waits_optional retained_interruption;
    /* Charge a conservative bound for bounded automatic call-frame workspace
     * (items, scalar sorting frames and cleanup descriptors). No recursion. */
    unsigned char frame_reservation[4096];
} prepare;
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
enum ae_family {
    AE_RAW, AE_SEQUENCE, AE_LOSS61, AE_LOSS68, AE_ELIGIBLE, AE_MASK,
    AE_UNION, AE_SUPPORT, AE_SNAPSHOT, AE_PAIR, AE_EVENT, AE_SEGMENT,
    AE_COUNT, AE_ROW, AE_WORD, AE_WORD_COUNT, AE_HEAP, AE_RAW_START,
    AE_JOIN, AE_ENDED, AE_FAMILIES
};
static const char *const ae_names[AE_FAMILIES]={
    "raw","sequence","loss61","loss68","eligible","original_mask",
    "union_mask","support","snapshot","pair","event","segment",
    "count","row_candidate","word","word_count","heap","raw_start",
    "provenance_join","ended_support"
};
typedef raw_position ae_raw;
typedef struct { uint64_t t, index; unsigned type, roles; } ae_event;
typedef union {
    ae_raw r; support s; interval i; snapshot snap; pair pair_value;
    ae_event event_value; segment segment_value; count count_value;
    pgwt_a_row row; uint64_t u;
} ae_value;
typedef struct {
    FILE *file; char *path; size_t path_bytes, width;
    uint64_t count, position; unsigned direction; bool owned;
    unsigned char buffer[4096],pending[4096];
    size_t pending_count;uint64_t pending_begin;
    unsigned char stdio_reservation[sizeof(FILE)+512];
} ae_tape;
#ifdef PGWT_A_EXTERNAL_TEST
extern unsigned pgwt_a_external_retain;
extern void pgwt_a_external_inventory(const char *,uint64_t);
extern void pgwt_a_external_active_peak(uint64_t);
extern void pgwt_a_external_sort_family(const char *);
extern void pgwt_a_external_dictionary(uint64_t);
typedef struct ae_retention { struct ae_retention *next; unsigned char bytes[4096]; } ae_retention;
#endif
typedef struct {
    const pgwt_b_env *env; const pgwt_waits_input *in; const pgwt_a_sink *sink;
    ae_tape tapes[AE_FAMILIES]; pgwt_sort *sorter;
    pgwt_waits_optional a; uint64_t b, observations, last_observation;
    bool have_observation,copying; unsigned quals;
    uint64_t families[AE_FAMILIES],active_peak,active;
    ae_raw sequence_cache[64];size_t sequence_cached;
    pair pair_head;uint64_t pair_cursor;bool pair_loaded;
    uint64_t word_cache[64];
#ifdef PGWT_A_EXTERNAL_TEST
    ae_retention *retention; uint64_t retained;
#endif
    unsigned char frames[16384];
} ae_prepare;
static int ae_read(ae_prepare *,unsigned,uint64_t,void *);
static int ae_write(ae_prepare *,unsigned,uint64_t,const void *);
static int ae_append(ae_prepare *,unsigned,const void *);
static int ae_sorted(ae_prepare *,unsigned);
static int ae_drop(ae_prepare *,ae_tape *);
static int ae_seen(ae_prepare *,unsigned);
static int ae_sequence(ae_prepare *,uint32_t,ae_raw *);
static int ae_word_index(ae_prepare *,pgwt_a_word,uint64_t *);
#endif

typedef enum { A_RESIDENT, A_EXTERNAL } accounting_backend;
typedef struct {
    accounting_backend backend;
    prepare *resident;
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    ae_prepare *external;
#endif
} accounting_access;
typedef struct {
    accounting_backend backend;
    vector *resident;
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    ae_prepare *external;
    unsigned family;
#endif
} interval_access;
typedef enum { RAW_ARRIVAL, RAW_SEQUENCE } raw_order;
typedef struct {
    const pgwt_waits_input *in;
    pgwt_waits_optional a;
    uint64_t b;
    unsigned quals;
} raw_input_state;
static inline accounting_access resident_raw_access(prepare *p)
{ return (accounting_access){.backend=A_RESIDENT,.resident=p}; }
static inline interval_access resident_intervals(vector *v)
{ return (interval_access){.backend=A_RESIDENT,.resident=v}; }
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
static inline accounting_access external_raw_access(ae_prepare *p)
{ return (accounting_access){.backend=A_EXTERNAL,.external=p}; }
static inline interval_access external_intervals(ae_prepare *p,unsigned family)
{ return (interval_access){.backend=A_EXTERNAL,.external=p,.family=family}; }
#endif
/* Transport only: reads copy into caller-owned descriptors and writes are
 * explicit. External tape positions and resident indexes remain private. */
static inline void raw_visit(accounting_access a)
{ if (a.backend==A_RESIDENT) { VISIT(0); } }
static inline void interval_visit(interval_access v)
{ if (v.backend==A_RESIDENT) { VISIT(0); } }
static inline raw_input_state raw_state_read(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        ae_prepare *p=a.external;return (raw_input_state){p->in,p->a,p->b,p->quals};
    }
#endif
    prepare *p=a.resident;return (raw_input_state){p->in,p->a,p->b,p->quals};
}
static inline void raw_state_write(accounting_access a,const raw_input_state *v)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        a.external->a=v->a;a.external->b=v->b;a.external->quals=v->quals;return;
    }
#endif
    a.resident->a=v->a;a.resident->b=v->b;a.resident->quals=v->quals;
}
static inline uint64_t raw_count(accounting_access a,raw_order order)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return a.external->tapes[order==RAW_SEQUENCE ? AE_SEQUENCE:AE_RAW].count;
#endif
    return order==RAW_SEQUENCE ? a.resident->seqs.n:a.resident->raws.n;
}
static inline int raw_read(accounting_access a,raw_order order,uint64_t rank,raw *out)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        ae_raw v;TRY(ae_read(a.external,order==RAW_SEQUENCE ? AE_SEQUENCE:AE_RAW,rank,&v));
        *out=v.value;return 0;
    }
#endif
    prepare *p=a.resident;
    if (rank>SIZE_MAX || rank>=raw_count(a,order)) return -4;
    size_t index=order==RAW_SEQUENCE ? ((size_t *)p->seqs.p)[(size_t)rank]:(size_t)rank;
    if (index>=p->raws.n) return -4;
    *out=((raw *)p->raws.p)[index];return 0;
}
static inline int raw_append(accounting_access a,const raw *v,uint64_t rank)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        ae_raw item={*v,rank};return ae_append(a.external,AE_RAW,&item);
    }
#else
    (void)rank;
#endif
    return push(a.resident->m,&a.resident->raws,v);
}
static inline int raw_sequence_append(accounting_access a,const raw *v,uint64_t rank)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        ae_raw item={*v,rank};return ae_append(a.external,AE_SEQUENCE,&item);
    }
#else
    (void)v;
#endif
    if (rank>SIZE_MAX) return -4;
    size_t index=(size_t)rank;return push(a.resident->m,&a.resident->seqs,&index);
}
static inline int raw_start_append(accounting_access a,const raw *v,uint64_t rank)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        ae_raw item={*v,rank};return ae_append(a.external,AE_RAW_START,&item);
    }
#else
    (void)a;(void)v;(void)rank;
#endif
    return 0;
}
static inline interval_access loss_intervals(accounting_access a,bool address)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return external_intervals(a.external,address ? AE_LOSS68:AE_LOSS61);
#endif
    return resident_intervals(address ? &a.resident->loss68:&a.resident->loss61);
}
static inline int raw_mask_append(accounting_access a,const interval *v)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_append(a.external,AE_MASK,v);
#endif
    return push(a.resident->m,&a.resident->masks,v);
}
static inline int raw_loss_append(accounting_access a,bool address,const interval *v)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_append(a.external,address ? AE_LOSS68:AE_LOSS61,v);
#endif
    return push(a.resident->m,address ? &a.resident->loss68:&a.resident->loss61,v);
}
static inline uint64_t eligible_count(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return a.external->tapes[AE_ELIGIBLE].count;
#endif
    return a.resident->eligible.n;
}
static inline int eligible_read(accounting_access a,uint64_t rank,uint64_t *out)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_read(a.external,AE_ELIGIBLE,rank,out);
#endif
    if (rank>SIZE_MAX || rank>=a.resident->eligible.n) return -4;
    *out=((uint64_t *)a.resident->eligible.p)[(size_t)rank];return 0;
}
static inline int eligible_append(accounting_access a,const uint64_t *stamp)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_append(a.external,AE_ELIGIBLE,stamp);
#endif
    return push(a.resident->m,&a.resident->eligible,stamp);
}
static inline int eligible_sort(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_sorted(a.external,AE_ELIGIBLE);
#endif
    prepare *p=a.resident;
    PGWT_REBUILD_SORT("A.u64cmp:&p->eligible", (&p->eligible)->n, (&p->eligible)->width, (&p->eligible)->n ? 1 : 0, 0);sort(&p->eligible,u64cmp,NULL);
    return 0;
}
static inline int raw_indexes_release(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        TRY(ae_drop(a.external,&a.external->tapes[AE_LOSS61]));
        TRY(ae_drop(a.external,&a.external->tapes[AE_LOSS68]));
        return ae_drop(a.external,&a.external->tapes[AE_ELIGIBLE]);
    }
#endif
    prepare *p=a.resident;
    release(p->m,&p->loss61);release(p->m,&p->loss68);release(p->m,&p->eligible);return 0;
}
static int seqcmp(const void *a,const void *b,void *ctx)
{
    const raw *x=a,*y=b;(void)ctx;
    return CMP(x->r.seq,y->r.seq);
}
static int resident_seqcmp(const void *a,const void *b,void *ctx)
{
    const raw *p=((prepare *)ctx)->raws.p;
    return seqcmp(&p[*(const size_t *)a],&p[*(const size_t *)b],NULL);
}
static inline int raw_sequence_sort(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_sorted(a.external,AE_SEQUENCE);
#endif
    prepare *p=a.resident;
    PGWT_REBUILD_SORT("A.seqcmp:&p->seqs", (&p->seqs)->n, (&p->seqs)->width, (&p->seqs)->n ? 1 : 0, 0);sort(&p->seqs,resident_seqcmp,p);
    return 0;
}
static raw *by_seq(prepare *p,uint32_t seq)
{
    size_t l=0,r=p->seqs.n;size_t *idx=p->seqs.p;raw *records=p->raws.p;
    while (l<r) { size_t mid=l+(r-l)/2;VISIT(0);
        if (records[idx[mid]].r.seq<seq) l=mid+1;else r=mid; }
    VISIT(0);
    return l<p->seqs.n && records[idx[l]].r.seq==seq ? &records[idx[l]]:NULL;
}
static int intervalcmp(const void *a,const void *b,void *ctx)
{
    const interval *x=a,*y=b;(void)ctx;int c=CMP(x->s,y->s);return c ? c:CMP(x->e,y->e);
}
static inline uint64_t interval_count(interval_access v)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (v.backend==A_EXTERNAL) return v.external->tapes[v.family].count;
#endif
    return v.resident->n;
}
static inline int interval_read(interval_access v,uint64_t rank,interval *out)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (v.backend==A_EXTERNAL) return ae_read(v.external,v.family,rank,out);
#endif
    if (rank>SIZE_MAX || rank>=v.resident->n) return -4;
    *out=((interval *)v.resident->p)[(size_t)rank];return 0;
}
static inline int interval_write(interval_access v,uint64_t rank,const interval *value)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (v.backend==A_EXTERNAL) return ae_write(v.external,v.family,rank,value);
#endif
    if (rank>SIZE_MAX || rank>=v.resident->n) return -4;
    ((interval *)v.resident->p)[(size_t)rank]=*value;return 0;
}
static inline int interval_resize(interval_access v,uint64_t count)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (v.backend==A_EXTERNAL) { v.external->tapes[v.family].count=count;return 0; }
#endif
    if (count>SIZE_MAX) return -4;
    v.resident->n=(size_t)count;return 0;
}
static inline int interval_sort(interval_access table)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (table.backend==A_EXTERNAL) return ae_sorted(table.external,table.family);
#endif
    vector *v=table.resident;
    PGWT_REBUILD_SORT("A.intervalcmp:v", (v)->n, (v)->width, (v)->n ? 1 : 0, 0);sort(v,intervalcmp,NULL);return 0;
}
static int union_intervals(interval_access v)
{
    TRY(interval_sort(v));uint64_t n=0,total=interval_count(v);
    interval previous={0};bool have=false;
    for (uint64_t i=0;i<total;++i) {
        interval current;interval_visit(v);TRY(interval_read(v,i,&current));
        if (current.s>=current.e) continue;
        if (have && current.s<=previous.e) previous.e=hi(previous.e,current.e);
        else {
            if (have) { TRY(interval_write(v,n,&previous));++n; }
            previous=current;have=true;
        }
    }
    if (have) { TRY(interval_write(v,n,&previous));++n; }
    return interval_resize(v,n);
}
static int masked(interval_access masks,uint64_t s,uint64_t e,bool *out)
{
    *out=false;if (s>=e) return 0;
    uint64_t left=0,right=interval_count(masks);interval v;
    while (left<right) {
        uint64_t mid=left+(right-left)/2;interval_visit(masks);TRY(interval_read(masks,mid,&v));
        if (v.e<=s) left=mid+1;else right=mid;
    }
    interval_visit(masks);
    if (left<interval_count(masks)) { TRY(interval_read(masks,left,&v));*out=v.s<e; }
    return 0;
}
static int inside(interval_access v,uint64_t t,bool *out)
{
    uint64_t l=0,r=interval_count(v);interval current;
    while (l<r) {
        uint64_t mid=l+(r-l)/2;interval_visit(v);TRY(interval_read(v,mid,&current));
        if (current.e<=t) l=mid+1;else r=mid;
    }
    interval_visit(v);*out=false;
    if (l<interval_count(v)) { TRY(interval_read(v,l,&current));*out=current.s<=t; }
    return 0;
}
static bool evidence(unsigned k)
{
    switch(k) { case 1:case 20:case 22:case 30:case 31:case 32:case 50:case 53:
    case 54:case 61:case 62:case 63:case 66:case 67:case 68:return true;default:return false; }
}
static bool span(unsigned k)
{ return k==20 || k==22 || k==53 || k==54 || k==61 || k==62 || k==63 || k==66 || k==68; }
static bool barrier(const pgwt_stream_record *r)
{ return r->kind==61 || r->kind==68 || (r->kind==60 && (r->val&255)==4); }
static bool note(const pgwt_waits_observation *o,const char *s)
{ for (size_t i=0;i<o->note_count;++i) { VISIT(0);if (eq(o->notes[i],s)) return true; }return false; }
static int emit(prepare *p,pgwt_a_item *item) { return p->sink->emit(p->sink->ctx,item); }

/* R05/R08/R11/R22. Raw input is copied once and separately sequence-indexed.
 * Loss unions answer store eligibility; original masks remain untouched. */
static int read_raw(accounting_access access,pgwt_waits_cursor *c)
{
    raw_input_state state=raw_state_read(access),*p=&state;
    TRY(c->rewind(c->ctx));bool eof=false;
    for (;;) {
        raw v={0};TRY(c->next(c->ctx,&v.r,&v.ordinal,&eof));if (eof) break;
        raw_visit(access);
        if (v.r.pid!=p->in->pid) return -4;
        uint64_t rank=raw_count(access,RAW_ARRIVAL);TRY(raw_append(access,&v,rank));
        if (v.r.seq) TRY(raw_sequence_append(access,&v,rank));
        if (evidence(v.r.kind)) {
            if (v.r.ts<=p->b && (!p->a.present || v.r.ts<p->a.value)) p->a=opt(v.r.ts);
            if (v.r.ts>p->b) p->quals|=1u<<2;
        }
        if (span(v.r.kind) && v.r.end>p->b) p->quals|=1u<<2;
        if (v.r.kind==61 || v.r.kind==68) {
            interval m={v.r.ts,v.r.end,v.ordinal};
            TRY(raw_mask_append(access,&m));
            TRY(raw_loss_append(access,v.r.kind==68,&m));
        }
        /* Only the external backend materializes this storage index here;
         * resident raw_supports keeps its existing index lifecycle. */
        if ((v.r.kind==62 || v.r.kind==63) && v.r.ts<v.r.end)
            TRY(raw_start_append(access,&v,rank));
    }
    TRY(raw_sequence_sort(access));raw previous={0};
    if (raw_count(access,RAW_SEQUENCE)) TRY(raw_read(access,RAW_SEQUENCE,0,&previous));
    for (uint64_t i=1;i<raw_count(access,RAW_SEQUENCE);++i) {
        raw current;raw_visit(access);TRY(raw_read(access,RAW_SEQUENCE,i,&current));
        if (previous.r.seq==current.r.seq) return -4;
        previous=current;
    }
    TRY(union_intervals(loss_intervals(access,false)));TRY(union_intervals(loss_intervals(access,true)));
    for (uint64_t i=0;i<raw_count(access,RAW_ARRIVAL);++i) {
        raw v;raw_visit(access);TRY(raw_read(access,RAW_ARRIVAL,i,&v));
        const pgwt_stream_record *r=&v.r;
        if (r->kind==1) {
            bool address,loss;TRY(inside(loss_intervals(access,true),r->ts,&address));
            if (address && !(r->flags&64)) p->quals|=1u<<0;
            TRY(inside(loss_intervals(access,false),r->ts,&loss));
            if (!loss && (!address || (r->flags&64))) TRY(eligible_append(access,&r->ts));
        }
    }
    TRY(eligible_sort(access));
    for (uint64_t i=0;i<raw_count(access,RAW_ARRIVAL);++i) {
        raw v;raw_visit(access);TRY(raw_read(access,RAW_ARRIVAL,i,&v));
        const pgwt_stream_record *r=&v.r;
        if (r->kind!=60 || (r->val&255)!=4) continue;
        uint64_t l=0,h=eligible_count(access),stamp=p->b;
        while (l<h) {
            uint64_t mid=l+(h-l)/2;raw_visit(access);TRY(eligible_read(access,mid,&stamp));
            if (stamp<r->ts) l=mid+1;else h=mid;
        }
        stamp=p->b;
        if (l<eligible_count(access)) { TRY(eligible_read(access,l,&stamp));stamp=lo(stamp,p->b); }
        interval m={r->ts,stamp,v.ordinal};TRY(raw_mask_append(access,&m));
    }
    raw_state_write(access,p);
    return raw_indexes_release(access);
}

static inline int raw_arrival_write(accounting_access a,uint64_t rank,const raw *value)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        ae_raw v={*value,rank};return ae_write(a.external,AE_RAW,rank,&v);
    }
#endif
    if (rank>SIZE_MAX || rank>=a.resident->raws.n) return -4;
    ((raw *)a.resident->raws.p)[(size_t)rank]=*value;return 0;
}
/* Either typed output may be omitted; selection and row construction belong
 * to the reducer, while this adapter only appends supplied descriptors. */
static inline int raw_output_append(accounting_access a,const support *value,const pgwt_a_row *row)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        if (row) TRY(ae_append(a.external,AE_ROW,row));
        return value ? ae_append(a.external,AE_SUPPORT,value):0;
    }
#endif
    if (row) TRY(push(a.resident->m,&a.resident->rows,row));
    return value ? push(a.resident->m,&a.resident->supports,value):0;
}
static inline int count_append(accounting_access a,const count *value)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_append(a.external,AE_COUNT,value);
#endif
    return push(a.resident->m,&a.resident->counts,value);
}
/* The reducer's scalar state travels in a bounded local descriptor. It is
 * written back before the sink, the only nested call that may observe it.
 * The retained adapter is the raw-free resident instance of the same state. */
typedef struct {
    const pgwt_waits_input *in;const pgwt_a_sink *sink;
    uint64_t b,last_id,observations;bool have_id;unsigned quals;
    bool retained_sources;pgwt_waits_optional retained_interruption;
} observation_state;
static inline observation_state observation_read(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        ae_prepare *p=a.external;
        return (observation_state){p->in,p->sink,p->b,p->last_observation,p->observations,
            p->have_observation,p->quals,false,{false,0}};
    }
#endif
    prepare *p=a.resident;
    return (observation_state){p->in,p->sink,p->b,p->last_id,p->observations,p->have_id,p->quals,
        p->retained_sources,p->retained_interruption};
}
static inline void observation_write(accounting_access a,const observation_state *v)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        ae_prepare *p=a.external;p->have_observation=v->have_id;p->last_observation=v->last_id;
        p->observations=v->observations;p->quals=v->quals;return;
    }
#endif
    prepare *p=a.resident;p->have_id=v->have_id;p->last_id=v->last_id;
    p->observations=v->observations;p->quals=v->quals;
}
/* Provenance transport only. The resident buffer and per-source charge stay
 * where they were; the external lookup records its join family. */
static inline uint32_t *source_buffer(accounting_access a,uint32_t *local)
{ return a.backend==A_RESIDENT ? a.resident->sources:local; }
static inline void source_visit(accounting_access a)
{ if (a.backend==A_RESIDENT) { VISIT(1); } }
static inline int raw_source(accounting_access a,uint32_t seq,raw_position *out)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        TRY(ae_sequence(a.external,seq,out));return ae_seen(a.external,AE_JOIN);
    }
#endif
    prepare *p=a.resident;raw *r=by_seq(p,seq);if (!r) return -4;
    out->value=*r;out->rank=(uint64_t)(r-(raw *)p->raws.p);return 0;
}

/* R07/R17-R20. Consume every borrowed W field/provenance before callback
 * return. In particular membership alone marks a raw 62/63 conflict: an
 * anchor need not overlap the store fragment whose source set contains it.
 * One reducer serves the resident, retained and external entry points. */
static int observation(void *ctx,pgwt_waits_action action,const pgwt_waits_observation *o)
{
    accounting_access access=*(const accounting_access *)ctx;
    observation_state state=observation_read(access),*p=&state;
    if (action!=PGWT_WAITS_UPSERT || !o || !o->kind || !o->timing_source ||
        !o->ownership || !o->end_status || (!p->retained_sources && !o->source_seqs.read) ||
        (o->note_count && !o->notes) || (p->have_id && o->id<=p->last_id)) return -4;
    p->have_id=true;p->last_id=o->id;
    bool kernel=eq(o->timing_source,"kernel_call"),store=eq(o->timing_source,"store_probe");
    bool call_note=note(o,"call_overlap"),store_note=note(o,"store_call_overlap");
    if (call_note) p->quals|=1u<<1;
    if (store_note) p->quals|=1u<<5;
    pgwt_waits_optional interrupted=p->retained_interruption;uint32_t previous=0,local[64];
    uint32_t *sources=source_buffer(access,local);
    for (uint64_t at=0;!p->retained_sources && at<o->source_seqs.count;) {
        size_t got=0;TRY(o->source_seqs.read(o->source_seqs.ctx,at,sources,64,&got));
        if (!got || got>64 || got>o->source_seqs.count-at) return -4;
        for (size_t j=0;j<got;++j) {
            source_visit(access);uint32_t seq=sources[j];if (seq<=previous) return -4;previous=seq;
            raw_position source;TRY(raw_source(access,seq,&source));raw *r=&source.value;
            if (((kernel && call_note) || (store && store_note)) &&
                (r->r.kind==62 || r->r.kind==63)) {
                raw current;TRY(raw_read(access,RAW_ARRIVAL,source.rank,&current));
                current.conflict=true;TRY(raw_arrival_write(access,source.rank,&current));
            }
            if (barrier(&r->r) && r->r.ts>=o->observed_at &&
                (!interrupted.present || r->r.ts<interrupted.value)) interrupted=opt(r->r.ts);
        }
        at+=got;
    }
    support s={0};s.cause=-1;s.from_w=true;s.observation=o->id;s.word=(pgwt_a_word){!o->word_unknown,o->word};
    if (store || eq(o->timing_source,"point")) s.s=o->observed_at;
    else { if (!o->start.present) return -4;s.s=o->start.value; }
    bool loss_end=false;
    if (eq(o->kind,"point") || note(o,"stop_precedes_observation")) s.e=s.s;
    else if (eq(o->end_status,"observed")) { if (!o->end.present) return -4;s.e=o->end.value; }
    else if (eq(o->end_status,"unobserved_bounded")) { if (!o->end_upper.present) return -4;s.e=o->end_upper.value; }
    else if (eq(o->end_status,"unknown_at_stop")) s.e=p->in->stop;
    else { if (!interrupted.present) return -4;s.e=interrupted.value;loss_end=true; }
    s.named=(eq(o->kind,"completed_kernel_call") && eq(o->ownership,"kernel")) ||
        (eq(o->kind,"store_wait") && eq(o->ownership,"store") && o->duration_ns.present);
    s.uncertain=(kernel && (eq(o->kind,"end_not_observed") || eq(o->kind,"open_at_stop") ||
        eq(o->ownership,"unknown"))) || (store && !s.named);
    s.unclassified=eq(o->kind,"unclassified_call") && eq(o->ownership,"kernel");
    if ((kernel && eq(o->ownership,"unknown")) || (store && store_note)) s.cause=0;
    else if (loss_end) s.cause=1;
    else if (store && !o->start.present) s.cause=2;
    else if (eq(o->end_status,"unobserved_bounded")) s.cause=3;
    else if (eq(o->end_status,"unknown_at_stop")) s.cause=4;
    /* Stop-before-observation diagnostics can have an empty uncertain
     * support without an occupation cause; they never enter the sweep. */
    if (s.uncertain && s.cause<0 && s.s<s.e) return -4;
    TRY(raw_output_append(access,&s,NULL));
    if (s.word.known) {
        pgwt_a_row row={classes[0],NULL,s.word};TRY(raw_output_append(access,NULL,&row));
    }
    count c={0};c.observation=o->id;c.word=s.word;bool has_count=true;
    if ((eq(o->kind,"completed_kernel_call") || eq(o->kind,"store_wait")) && eq(o->end_status,"observed")) {
        c.t=o->end.value;c.category=5; /* original-mask attribution follows below */
        if (s.named) c.category=0;
    } else if (eq(o->kind,"point")) { c.t=o->observed_at;c.category=1; }
    else if (eq(o->kind,"unclassified_call")) { c.t=o->end.value;c.category=2; }
    else if (eq(o->kind,"open_at_stop")) { c.t=p->in->stop;c.category=4; }
    else if (eq(o->kind,"end_not_observed") || eq(o->end_status,"unobserved_bounded")) { c.t=o->end_upper.value;c.category=3; }
    else if (loss_end) { c.t=s.e;c.category=3; }
    else has_count=false;
    /* Each count links its original support by equal observation ID; no
     * window or boundary filtering happens during preparation. The complete
     * count stream is appended in reducer order on every backend. */
    if (has_count) TRY(count_append(access,&c));
    pgwt_a_item item={0};item.tag=PGWT_A_OBSERVATION;item.id=p->observations;
    item.observation_id=opt(o->id);item.value.observation=*o;
    if (p->observations==UINT64_MAX) return -4;
    ++p->observations;observation_write(access,p);
    return p->sink->emit(p->sink->ctx,&item);
}

static int raw_start_cmp(const void *a,const void *b,void *ctx)
{
    const raw_position *x=a,*y=b;(void)ctx;
    int c=CMP(x->value.r.ts,y->value.r.ts);return c ? c:CMP(x->rank,y->rank);
}
static int resident_raw_start_cmp(const void *a,const void *b,void *ctx)
{
    const raw *records=((prepare *)ctx)->raws.p;
    size_t i=*(const size_t *)a,j=*(const size_t *)b;
    raw_position x={records[i],i},y={records[j],j};
    return raw_start_cmp(&x,&y,NULL);
}
/* Ingestion has already materialized the external start index. The resident
 * index uses the existing reusable heap and is built in raw_supports. */
static inline bool raw_start_materialized(accounting_access a)
{ return a.backend==A_EXTERNAL; }
static inline int raw_start_index_append(accounting_access a,uint64_t rank)
{
    if (rank>SIZE_MAX) return -4;
    size_t index=(size_t)rank;return push(a.resident->m,&a.resident->heap,&index);
}
static inline uint64_t raw_start_count(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return a.external->tapes[AE_RAW_START].count;
#endif
    return a.resident->heap.n;
}
static inline int raw_start_sort(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_sorted(a.external,AE_RAW_START);
#endif
    prepare *p=a.resident;
    PGWT_REBUILD_SORT("A.raw_start_cmp:&p->heap", (&p->heap)->n, (&p->heap)->width, (&p->heap)->n ? 1 : 0, 0);sort(&p->heap,resident_raw_start_cmp,p);
    return 0;
}
static inline int raw_start_read(accounting_access a,uint64_t index,raw_position *out)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_read(a.external,AE_RAW_START,index,out);
#endif
    if (index>SIZE_MAX || index>=a.resident->heap.n) return -4;
    out->rank=((size_t *)a.resident->heap.p)[(size_t)index];
    return raw_read(a,RAW_ARRIVAL,out->rank,&out->value);
}
static inline int raw_start_clear(accounting_access a,bool release_index)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return release_index ? ae_drop(a.external,&a.external->tapes[AE_RAW_START]):0;
#else
    (void)release_index;
#endif
    a.resident->heap.n=0;return 0;
}
/* R07/R22 narrow fallback only: mark a raw call if an earlier positive span
 * extends across its start or the next positive span begins before its end.
 * This detects every participating raw-only interval without pairwise scans. */
static int raw_supports(accounting_access access)
{
    raw_input_state state=raw_state_read(access),*p=&state;
    if (!raw_start_materialized(access)) for (uint64_t i=0;i<raw_count(access,RAW_ARRIVAL);++i) {
        raw v;raw_visit(access);TRY(raw_read(access,RAW_ARRIVAL,i,&v));
        if ((v.r.kind==62 || v.r.kind==63) && v.r.ts<v.r.end)
            TRY(raw_start_index_append(access,i));
    }
    TRY(raw_start_sort(access));uint64_t furthest=0;
    for (uint64_t i=0;i<raw_start_count(access);++i) {
        raw_position current,next;TRY(raw_start_read(access,i,&current));
        raw *r=&current.value;raw_visit(access);bool overlaps_next=false;
        if (i+1<raw_start_count(access)) {
            TRY(raw_start_read(access,i+1,&next));overlaps_next=next.value.r.ts<r->r.end;
        }
        if (furthest>r->r.ts || overlaps_next) {
            TRY(raw_read(access,RAW_ARRIVAL,current.rank,r));
            r->conflict=true;p->quals|=1u<<1;
            TRY(raw_arrival_write(access,current.rank,r));
        }
        furthest=hi(furthest,r->r.end);
    }
    TRY(raw_start_clear(access,false));
    for (uint64_t i=0;i<raw_count(access,RAW_ARRIVAL);++i) {
        raw v;raw_visit(access);TRY(raw_read(access,RAW_ARRIVAL,i,&v));
        if (v.r.kind!=62 && v.r.kind!=63) continue;
        support s={0};s.s=v.r.ts;s.e=v.r.end;s.ordinal=v.ordinal;
        s.uncertain=v.conflict;s.cause=s.uncertain ? 0:-1;
        TRY(raw_output_append(access,&s,NULL));
    }
    raw previous={0};
    for (uint64_t i=0;i<raw_count(access,RAW_SEQUENCE);++i) {
        raw v;raw_visit(access);TRY(raw_read(access,RAW_SEQUENCE,i,&v));
        if (v.r.kind==67) {
            raw *r=&v;support s={0};s.s=s.e=r->r.ts;
            if (i) { const pgwt_stream_record *prev=&previous.r;s.s=span(prev->kind) ? prev->end:prev->ts; }
            s.ordinal=r->ordinal;s.uncertain=true;s.cause=2;TRY(raw_output_append(access,&s,NULL));
        }
        previous=v;
    }
    raw_state_write(access,p);return raw_start_clear(access,true);
}
/* Raw supports are admitted only after the complete feed has replayed and its
 * verdict and source token match ingestion. Later phases remain backend-owned. */
static int raw_support_phase(accounting_access access,const pgwt_waits_result *result)
{
    const pgwt_waits_input *in=raw_state_read(access).in;
    if (result->verdict!=in->upstream || result->source_token!=in->source_token) return -4;
    return raw_supports(access);
}
static int snapcmp(const void *a,const void *b,void *ctx)
{
    const snapshot *x=a,*y=b;(void)ctx;int c=CMP(x->t,y->t);if (c) return c;
    c=CMP(x->p,y->p);return c ? c:CMP(x->s,y->s);
}
/* Snapshot and pair transport only: reads copy into caller-owned
 * descriptors and writes are explicit. Record kinds, the window, keep-first
 * deduplication, conflicts and adjacency are decided by add_snapshot and
 * collect_snapshots. Each backend keeps its own snapshot sort. */
static inline uint64_t snapshot_count(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return a.external->tapes[AE_SNAPSHOT].count;
#endif
    return a.resident->snapshots.n;
}
static inline int snapshot_append(accounting_access a,const snapshot *v)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_append(a.external,AE_SNAPSHOT,v);
#endif
    return push(a.resident->m,&a.resident->snapshots,v);
}
static inline int snapshot_read(accounting_access a,uint64_t rank,snapshot *out)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_read(a.external,AE_SNAPSHOT,rank,out);
#endif
    if (rank>SIZE_MAX || rank>=a.resident->snapshots.n) return -4;
    *out=((snapshot *)a.resident->snapshots.p)[(size_t)rank];return 0;
}
static inline int snapshot_write(accounting_access a,uint64_t rank,const snapshot *value)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_write(a.external,AE_SNAPSHOT,rank,value);
#endif
    if (rank>SIZE_MAX || rank>=a.resident->snapshots.n) return -4;
    ((snapshot *)a.resident->snapshots.p)[(size_t)rank]=*value;return 0;
}
static inline int snapshot_resize(accounting_access a,uint64_t count)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) { a.external->tapes[AE_SNAPSHOT].count=count;return 0; }
#endif
    if (count>SIZE_MAX) return -4;
    a.resident->snapshots.n=(size_t)count;return 0;
}
static inline int snapshot_sort(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_sorted(a.external,AE_SNAPSHOT);
#endif
    prepare *p=a.resident;
    PGWT_REBUILD_SORT("A.snapcmp:&p->snapshots", (&p->snapshots)->n, (&p->snapshots)->width, (&p->snapshots)->n ? 1 : 0, 0);sort(&p->snapshots,snapcmp,NULL);
    return 0;
}
static inline uint64_t pair_count(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return a.external->tapes[AE_PAIR].count;
#endif
    return a.resident->pairs.n;
}
static inline int pair_append(accounting_access a,const pair *v)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_append(a.external,AE_PAIR,v);
#endif
    return push(a.resident->m,&a.resident->pairs,v);
}
static inline int pair_read(accounting_access a,uint64_t rank,pair *out)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_read(a.external,AE_PAIR,rank,out);
#endif
    if (rank>SIZE_MAX || rank>=a.resident->pairs.n) return -4;
    *out=((pair *)a.resident->pairs.p)[(size_t)rank];return 0;
}
/* The one snapshot constructor for every preparation: the window guard, then
 * a zero-initialized value appended in arrival order. */
static int add_snapshot(accounting_access access,uint64_t t,uint64_t rq,uint64_t asleep)
{
    raw_input_state state=raw_state_read(access),*p=&state;
    if (!p->a.present || t<p->a.value || t>p->b) return 0;
    snapshot s={0};s.t=t;s.p=rq;s.s=asleep;return snapshot_append(access,&s);
}
static unsigned arithmetic(const pair *a,const pair *b,uint64_t length,uint64_t *rq,uint64_t *asleep)
{
    if (!a || !b || a->conflict || b->conflict) return 0;
    if (b->p<a->p || b->s<a->s) return 1u<<4;
    uint64_t dp=b->p-a->p,ds=b->s-a->s;
    number sum=num(dp);if (add(&sum,num(ds)) || ncmp(sum,num(length))>0) return 1u<<5;
    if (rq) *rq=dp;
    if (asleep) *asleep=ds;
    return 0;
}
/* One snapshot and pair authority for the resident and external preparations.
 * Snapshots are taken in raw arrival order, sorted by the backend, reduced
 * keep-first, grouped by stamp into pairs, then checked for adjacency. The
 * scalar state travels in a local descriptor written back at the end; no
 * nested call here writes it. */
static int collect_snapshots(accounting_access access)
{
    raw_input_state state=raw_state_read(access),*p=&state;
    for (uint64_t i=0;i<raw_count(access,RAW_ARRIVAL);++i) {
        raw record;raw_visit(access);TRY(raw_read(access,RAW_ARRIVAL,i,&record));
        const pgwt_stream_record *r=&record.r;unsigned k=r->kind;
        if (k==20 || k==22 || k==53 || k==54 || k==62 || k==63 || k==66) {
            TRY(add_snapshot(access,r->ts,r->pre0,r->slp0));TRY(add_snapshot(access,r->end,r->pre1,r->slp1));
        } else if (k==1 || k==30 || k==31 || k==32 || k==50 || k==67)
            TRY(add_snapshot(access,r->ts,r->pre0,r->slp0));
        else if (k==68 && (r->val==1 || r->val==2)) TRY(add_snapshot(access,r->end,r->pre0,r->slp0));
    }
    TRY(snapshot_sort(access));uint64_t n=0;snapshot kept={0};
    for (uint64_t i=0;i<snapshot_count(access);++i) { snapshot v;raw_visit(access);TRY(snapshot_read(access,i,&v));if (!n || snapcmp(&v,&kept,NULL)) { if (n!=i) TRY(snapshot_write(access,n,&v));++n;kept=v; } }
    TRY(snapshot_resize(access,n));
    for (uint64_t i=0;i<n;) {
        raw_visit(access);
        snapshot first,next;TRY(snapshot_read(access,i,&first));uint64_t j=i+1;
        while (j<n) { TRY(snapshot_read(access,j,&next));if (next.t!=first.t) break;raw_visit(access);++j; }
        pair v={first.t,first.p,first.s,j-i>1};TRY(pair_append(access,&v));
        if (v.conflict) p->quals|=1u<<4;
        i=j;
    }
    uint64_t pairs=pair_count(access);
    /* Conflicting stamps stay in the adjacency list (R13). */
    for (uint64_t i=1;i<pairs;++i) {
        raw_visit(access);
        pair before,after;TRY(pair_read(access,i-1,&before));TRY(pair_read(access,i,&after));
        unsigned bits=arithmetic(&before,&after,after.t-before.t,NULL,NULL);
        if (bits&(1u<<4)) p->quals|=1u<<6;
        if (bits&(1u<<5)) p->quals|=1u<<3;
    }
    raw_state_write(access,p);
    return 0;
}
/* Backend lower-bound transport. Exact equality belongs to find_pair. */
static inline int pair_seek(accounting_access a,uint64_t t,uint64_t *rank,pair *candidate)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        ae_prepare *p=a.external;
        while (!p->pair_loaded || p->pair_head.t<t) {
            if (p->pair_cursor==p->tapes[AE_PAIR].count) { *rank=p->tapes[AE_PAIR].count;return 0; }
            TRY(ae_read(p,AE_PAIR,p->pair_cursor++,&p->pair_head));p->pair_loaded=true;
        }
        *rank=p->pair_cursor-1;*candidate=p->pair_head;return 0;
    }
#endif
    uint64_t l=0,r=pair_count(a);
    while (l<r) {
        uint64_t mid=l+(r-l)/2;pair v;raw_visit(a);TRY(pair_read(a,mid,&v));
        if (v.t<t) l=mid+1;else r=mid;
    }
    *rank=l;if (l<pair_count(a)) TRY(pair_read(a,l,candidate));return 0;
}
static int find_pair(accounting_access access,uint64_t t,pair *out,bool *found)
{
    uint64_t l;TRY(pair_seek(access,t,&l,out));
    raw_visit(access);*found=l<pair_count(access) && out->t==t;return 0;
}
static int eventcmp(const void *a,const void *b,void *ctx)
{
    const event *x=a,*y=b;(void)ctx;int c=CMP(x->t,y->t);if (c) return c;
    c=CMP(x->type,y->type);return c ? c:CMP(x->index,y->index);
}
/* Event, word and support transport only: reads copy into caller-owned
 * descriptors and writes are explicit. The window guard, which records give
 * events, endpoint clipping and roles, which supports give a word, keep-first
 * word deduplication and the word lookup are decided by add_event, endpoints
 * and collect_events. Each backend keeps its own event and word sort. */
static inline int event_append(accounting_access a,uint64_t t,uint64_t index,unsigned type,unsigned roles)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        ae_event v={t,index,type,roles};return ae_append(a.external,AE_EVENT,&v);
    }
#endif
    if (index>SIZE_MAX) return -4;
    event e={t,(size_t)index,type,roles};return push(a.resident->m,&a.resident->events,&e);
}
static inline int event_sort(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_sorted(a.external,AE_EVENT);
#endif
    prepare *p=a.resident;
    PGWT_REBUILD_SORT("A.eventcmp:&p->events", (&p->events)->n, (&p->events)->width, (&p->events)->n ? 1 : 0, 0);sort(&p->events,eventcmp,NULL);
    return 0;
}
static inline uint64_t support_count(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return a.external->tapes[AE_SUPPORT].count;
#endif
    return a.resident->supports.n;
}
static inline int support_read(accounting_access a,uint64_t rank,support *out)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_read(a.external,AE_SUPPORT,rank,out);
#endif
    if (rank>SIZE_MAX || rank>=a.resident->supports.n) return -4;
    *out=((support *)a.resident->supports.p)[(size_t)rank];return 0;
}
static inline int support_write(accounting_access a,uint64_t rank,const support *value)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_write(a.external,AE_SUPPORT,rank,value);
#endif
    if (rank>SIZE_MAX || rank>=a.resident->supports.n) return -4;
    ((support *)a.resident->supports.p)[(size_t)rank]=*value;return 0;
}
static inline interval_access mask_intervals(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return external_intervals(a.external,AE_MASK);
#endif
    return resident_intervals(&a.resident->masks);
}
static inline interval_access completion_intervals(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return external_intervals(a.external,AE_UNION);
#endif
    return resident_intervals(&a.resident->masks);
}
static inline uint64_t count_count(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return a.external->tapes[AE_COUNT].count;
#endif
    return a.resident->counts.n;
}
static inline int count_read(accounting_access a,uint64_t rank,count *out)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_read(a.external,AE_COUNT,rank,out);
#endif
    if (rank>SIZE_MAX || rank>=a.resident->counts.n) return -4;
    *out=((count *)a.resident->counts.p)[(size_t)rank];return 0;
}
static inline int count_write(accounting_access a,uint64_t rank,const count *value)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        if (rank>=a.external->tapes[AE_COUNT].count) return -4;
        return ae_write(a.external,AE_COUNT,rank,value);
    }
#endif
    if (rank>SIZE_MAX || rank>=a.resident->counts.n) return -4;
    ((count *)a.resident->counts.p)[(size_t)rank]=*value;return 0;
}
static inline uint64_t word_count(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return a.external->tapes[AE_WORD].count;
#endif
    return a.resident->words.n;
}
static inline int word_append(accounting_access a,const uint64_t *v)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_append(a.external,AE_WORD,v);
#endif
    return push(a.resident->m,&a.resident->words,v);
}
static inline int word_read(accounting_access a,uint64_t rank,uint64_t *out)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_read(a.external,AE_WORD,rank,out);
#endif
    if (rank>SIZE_MAX || rank>=a.resident->words.n) return -4;
    *out=((uint64_t *)a.resident->words.p)[(size_t)rank];return 0;
}
static inline int word_write(accounting_access a,uint64_t rank,const uint64_t *value)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_write(a.external,AE_WORD,rank,value);
#endif
    if (rank>SIZE_MAX || rank>=a.resident->words.n) return -4;
    ((uint64_t *)a.resident->words.p)[(size_t)rank]=*value;return 0;
}
static inline int word_sort(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_sorted(a.external,AE_WORD);
#endif
    prepare *p=a.resident;
    PGWT_REBUILD_SORT("A.u64cmp:&p->words", (&p->words)->n, (&p->words)->width, (&p->words)->n ? 1 : 0, 0);sort(&p->words,u64cmp,NULL);
    return 0;
}
/* One zero multiplicity per kept word: the external route appends it while
 * deduplicating; the resident route sizes its counts once afterwards. */
static inline int word_count_append(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) { uint64_t z=0;return ae_append(a.external,AE_WORD_COUNT,&z); }
#endif
    (void)a;return 0;
}
static inline int word_dictionary_resize(accounting_access a,uint64_t n)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        a.external->tapes[AE_WORD].count=n;
#ifdef PGWT_A_EXTERNAL_TEST
        pgwt_a_external_dictionary(n);
#endif
        return 0;
    }
#endif
    prepare *p=a.resident;
    if (n>p->words.n) return -4;
    p->words.n=(size_t)n;TRY(reserve(p->m,&p->word_counts,(size_t)n));p->word_counts.n=(size_t)n;
    if (n) memset(p->word_counts.p,0,(size_t)n*sizeof(size_t));
    return 0;
}
/* The resident sweep reads each uncertain support's stored word index; the
 * external sweep looks the word up per event (ae_word_index). This policy
 * selects whether collect_events runs its index pass, never what it means. */
typedef enum { WORD_INDEX_STORED, WORD_INDEX_LOOKUP } word_index_policy;
static inline word_index_policy word_index_traversal(accounting_access a)
{ return a.backend==A_EXTERNAL ? WORD_INDEX_LOOKUP:WORD_INDEX_STORED; }
/* The one event constructor for every preparation: the window guard, then
 * the event appended in construction order. */
static int add_event(accounting_access access,uint64_t t,uint64_t index,unsigned type,unsigned roles)
{
    raw_input_state state=raw_state_read(access),*p=&state;
    if (!p->a.present || t<p->a.value || t>p->b) return 0;
    return event_append(access,t,index,type,roles);
}
static int endpoints(accounting_access access,uint64_t s,uint64_t e,uint64_t idx,unsigned begin,unsigned end,unsigned role)
{
    raw_input_state state=raw_state_read(access),*p=&state;
    if (!p->a.present) return 0;
    uint64_t a=p->a.value,b=p->b;
    if (hi(s,a)<lo(e,b)) {
        TRY(add_event(access,hi(s,a),idx,begin,s>=a ? role:0));
        TRY(add_event(access,lo(e,b),idx,end,e<=b ? role:0));
    } else {
        TRY(add_event(access,s,0,0,role));TRY(add_event(access,e,0,0,role));
    }
    return 0;
}
/* One event and word authority for the resident, retained-region and
 * external preparations. Events are appended after any already present,
 * sorted by the backend, and words are reduced keep-first. The scalar state
 * is read once; no nested call writes it. Raw input is reached only through
 * the typed access: the retained region has no raw records. */
static int collect_events(accounting_access access)
{
    raw_input_state state=raw_state_read(access),*p=&state;
    if (!p->a.present) return 0;
    TRY(add_event(access,p->a.value,0,0,1));TRY(add_event(access,p->b,0,0,1));
    for (uint64_t i=0;i<support_count(access);++i) {
        support s;raw_visit(access);TRY(support_read(access,i,&s));
        TRY(endpoints(access,s.s,s.e,i,2,1,2));
        uint64_t w=s.word.known ? (uint64_t)s.word.value+1:0;
        if (s.uncertain) TRY(word_append(access,&w));
    }
    interval_access masks=mask_intervals(access);
    for (uint64_t i=0;i<interval_count(masks);++i) {
        interval m;raw_visit(access);TRY(interval_read(masks,i,&m));TRY(endpoints(access,m.s,m.e,i,4,3,4));
    }
    for (uint64_t i=0;i<raw_count(access,RAW_ARRIVAL);++i) {
        raw r;raw_visit(access);TRY(raw_read(access,RAW_ARRIVAL,i,&r));if (barrier(&r.r)) TRY(add_event(access,r.r.ts,0,0,8));
    }
    for (uint64_t i=0;i<pair_count(access);++i) {
        pair sp;raw_visit(access);TRY(pair_read(access,i,&sp));TRY(add_event(access,sp.t,0,0,16));
    }
    TRY(event_sort(access));TRY(word_sort(access));
    uint64_t n=0,previous=0,total=word_count(access);
    for (uint64_t i=0;i<total;++i) {
        uint64_t value;raw_visit(access);TRY(word_read(access,i,&value));
        if (!n || value!=previous) { TRY(word_write(access,n,&value));++n;previous=value;TRY(word_count_append(access)); }
    }
    TRY(word_dictionary_resize(access,n));
    if (word_index_traversal(access)==WORD_INDEX_LOOKUP) return 0;
    for (uint64_t i=0;i<support_count(access);++i) {
        support s;raw_visit(access);TRY(support_read(access,i,&s));
        if (!s.uncertain) continue;
        uint64_t value=s.word.known ? (uint64_t)s.word.value+1:0,l=0,h=n;
        while (l<h) { uint64_t mid=l+(h-l)/2,w;raw_visit(access);TRY(word_read(access,mid,&w));if (w<value) l=mid+1;else h=mid; }
        if (l==n) return -4;
        s.word_index=(size_t)l;TRY(support_write(access,i,&s));
    }
    return 0;
}
/* Heap transport only. Ordering, child selection and activity decisions live
 * in heap_add and heap_clean; resident storage keeps its raw-index reuse. */
static inline uint64_t heap_count(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return a.external->tapes[AE_HEAP].count;
#endif
    return a.resident->heap.n;
}
static inline int heap_append(accounting_access a,uint64_t value)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_append(a.external,AE_HEAP,&value);
#endif
    if (value>SIZE_MAX) return -4;
    size_t v=(size_t)value;return push(a.resident->m,&a.resident->heap,&v);
}
static inline int heap_read(accounting_access a,uint64_t rank,uint64_t *out)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_read(a.external,AE_HEAP,rank,out);
#endif
    if (rank>SIZE_MAX || rank>=a.resident->heap.n) return -4;
    *out=((size_t *)a.resident->heap.p)[(size_t)rank];return 0;
}
static inline int heap_write(accounting_access a,uint64_t rank,uint64_t value)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_write(a.external,AE_HEAP,rank,&value);
#endif
    if (rank>SIZE_MAX || rank>=a.resident->heap.n || value>SIZE_MAX) return -4;
    ((size_t *)a.resident->heap.p)[(size_t)rank]=(size_t)value;return 0;
}
static inline void heap_shorten(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) { --a.external->tapes[AE_HEAP].count;return; }
#endif
    --a.resident->heap.n;
}
static int heap_add(accounting_access access,uint64_t value)
{
    TRY(heap_append(access,value));uint64_t i=heap_count(access)-1,leaf=i;
    while (i) {
        uint64_t parent=(i-1)/2,parent_value;raw_visit(access);
        TRY(heap_read(access,parent,&parent_value));
        if (parent_value<=value) break;
        TRY(heap_write(access,i,parent_value));i=parent;
    }
    return i==leaf ? 0:heap_write(access,i,value);
}
static int heap_clean(accounting_access access)
{
    while (heap_count(access)) {
        uint64_t root;TRY(heap_read(access,0,&root));
        support winner;TRY(support_read(access,root,&winner));
        if (winner.active) break;
        raw_visit(access);uint64_t value;TRY(heap_read(access,heap_count(access)-1,&value));
        heap_shorten(access);uint64_t i=0;
        while (i<heap_count(access)/2) {
            uint64_t child=i*2+1,child_value;raw_visit(access);
            TRY(heap_read(access,child,&child_value));
            if (child+1<heap_count(access)) {
                uint64_t right;TRY(heap_read(access,child+1,&right));
                if (right<child_value) { ++child;child_value=right; }
            }
            if (child_value>=value) break;
            TRY(heap_write(access,i,child_value));i=child;
        }
        if (heap_count(access)) TRY(heap_write(access,i,value));
    }
    return 0;
}
static int multiplicity(size_t *n,bool insert)
{ if (insert) { if (*n==SIZE_MAX) return -4;++*n; } else { if (!*n) return -4;--*n; }return 0; }
/* Sweep transport: bounded descriptor copies and explicit writes. */
static inline uint64_t event_count(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return a.external->tapes[AE_EVENT].count;
#endif
    return a.resident->events.n;
}
static inline int event_read(accounting_access a,uint64_t rank,sweep_event *out)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        ae_event v;TRY(ae_read(a.external,AE_EVENT,rank,&v));
        *out=(sweep_event){v.t,v.index,v.type,v.roles};return 0;
    }
#endif
    if (rank>SIZE_MAX || rank>=a.resident->events.n) return -4;
    event v=((event *)a.resident->events.p)[(size_t)rank];
    *out=(sweep_event){v.t,v.index,v.type,v.roles};return 0;
}
static inline int word_index_read(accounting_access a,const support *s,uint64_t *out)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_word_index(a.external,s->word,out);
#endif
    (void)a;*out=s->word_index;return 0;
}
static inline int word_count_read(accounting_access a,uint64_t index,size_t *out)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        uint64_t n;
        if (index<64) n=a.external->word_cache[index];
        else TRY(ae_read(a.external,AE_WORD_COUNT,index,&n));
        if (n>SIZE_MAX) return -4;
        *out=(size_t)n;return 0;
    }
#endif
    if (index>SIZE_MAX || index>=a.resident->word_counts.n) return -4;
    *out=((size_t *)a.resident->word_counts.p)[(size_t)index];return 0;
}
static inline int word_count_write(accounting_access a,uint64_t index,size_t value)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        uint64_t n=value;
        if (index<64) a.external->word_cache[index]=n;
        else TRY(ae_write(a.external,AE_WORD_COUNT,index,&n));
        return ae_seen(a.external,AE_WORD_COUNT);
    }
#endif
    if (index>SIZE_MAX || index>=a.resident->word_counts.n) return -4;
    ((size_t *)a.resident->word_counts.p)[(size_t)index]=value;return 0;
}
static inline int support_activity_write(accounting_access a,uint64_t rank,const support *s,bool insert)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        ae_prepare *p=a.external;
        if (insert) { if (p->active==UINT64_MAX) return -4;++p->active;if (p->active>p->active_peak) p->active_peak=p->active; }
        else { if (!p->active) return -4;--p->active; }
        TRY(support_write(a,rank,s));
        if (!insert) TRY(ae_seen(p,AE_ENDED));
        if (s->uncertain && (s->cause<0 || s->cause>=5)) return -4;
        return 0;
    }
#endif
    (void)insert;return support_write(a,rank,s);
}
static inline int item_emit(accounting_access a,pgwt_a_item *item)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return a.external->sink->emit(a.external->sink->ctx,item);
#endif
    return emit(a.resident,item);
}
static inline int row_append(accounting_access a,const pgwt_a_row *value)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_append(a.external,AE_ROW,value);
#endif
    return push(a.resident->m,&a.resident->rows,value);
}
static inline int row_sort(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_sorted(a.external,AE_ROW);
#endif
    vector *v=&a.resident->rows;
    PGWT_REBUILD_SORT("A.rowcmp:v", (v)->n, (v)->width, (v)->n ? 1 : 0, 0);sort(v,rowcmp,NULL);
    return 0;
}
static inline uint64_t row_count(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return a.external->tapes[AE_ROW].count;
#endif
    return a.resident->rows.n;
}
static inline int row_read(accounting_access a,uint64_t rank,pgwt_a_row *out)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_read(a.external,AE_ROW,rank,out);
#endif
    if (rank>SIZE_MAX || rank>=a.resident->rows.n) return -4;
    *out=((pgwt_a_row *)a.resident->rows.p)[(size_t)rank];return 0;
}
static inline int row_write(accounting_access a,uint64_t rank,const pgwt_a_row *value)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return -4;
#endif
    if (rank>SIZE_MAX || rank>=a.resident->rows.n) return -4;
    ((pgwt_a_row *)a.resident->rows.p)[(size_t)rank]=*value;return 0;
}
static inline int row_resize(accounting_access a,uint64_t count)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return -4;
#endif
    if (count>SIZE_MAX || count>a.resident->rows.n) return -4;
    a.resident->rows.n=(size_t)count;return 0;
}
static int output_row(accounting_access access,uint64_t id,const pgwt_a_row *row)
{
    raw_visit(access);
    pgwt_a_item item={0};item.tag=PGWT_A_ROW;item.id=id;item.value.row=*row;
    return item_emit(access,&item);
}
static int unique_rows(accounting_access access,bool stream_rows)
{
    TRY(row_sort(access));uint64_t n=0;pgwt_a_row kept={0};
    for (uint64_t i=0;i<row_count(access);++i) {
        raw_visit(access);pgwt_a_row v;TRY(row_read(access,i,&v));
        if (!n || rowcmp(&v,&kept,NULL)) {
            if (stream_rows) { TRY(output_row(access,n,&v)); }
            else { TRY(row_write(access,n,&v)); }
            kept=v;++n;
        }
    }
    if (!stream_rows) TRY(row_resize(access,n));
    return 0;
}
static inline uint64_t segment_count(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return a.external->tapes[AE_SEGMENT].count;
#endif
    return a.resident->segments.n;
}
static inline int segment_transfer(accounting_access a,uint64_t rank,segment *out,const segment *value)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        if (!value) return ae_read(a.external,AE_SEGMENT,rank,out);
        return ae_write(a.external,AE_SEGMENT,rank,value);
    }
#endif
    prepare *p=a.resident;
    if (rank>SIZE_MAX || rank>p->segments.n) return -4;
    if (!value) {
        if (rank==p->segments.n) return -4;
        *out=((segment *)p->segments.p)[(size_t)rank];
    } else if (rank<p->segments.n) ((segment *)p->segments.p)[(size_t)rank]=*value;
    else {
        segment s=*value;
            TRY(push(p->m,&p->segments,&s));
    }
    return 0;
}
static inline int segment_append(accounting_access a,const segment *value)
{ return segment_transfer(a,segment_count(a),NULL,value); }
/* R09/R10/R13/R14. Each endpoint updates active cause/word multiplicities.
 * Equal-class neighboring segments remain distinct. */
static int sweep(accounting_access access)
{
    size_t active_masks=0,unclassified=0;
    size_t active_causes[5]={0},distinct=0;uint64_t word_xor=0;
    uint64_t boundary_id=0;
    for (uint64_t at=0;at<event_count(access);) {
        raw_visit(access);sweep_event first,next={0};TRY(event_read(access,at,&first));
        uint64_t end=at+1;unsigned roles=first.roles;
        while (end<event_count(access)) {
            TRY(event_read(access,end,&next));if (next.t!=first.t) break;
            raw_visit(access);roles|=next.roles;++end;
        }
        for (uint64_t j=at;j<end;++j) {
            raw_visit(access);sweep_event ev;TRY(event_read(access,j,&ev));unsigned type=ev.type;
            if (type==3 || type==4) TRY(multiplicity(&active_masks,type==4));
            else if (type==1 || type==2) {
                support s;TRY(support_read(access,ev.index,&s));bool insert=type==2;s.active=insert;
                TRY(support_activity_write(access,ev.index,&s,insert));
                if (s.uncertain) {
                    TRY(multiplicity(&active_causes[s.cause],insert));
                    uint64_t index;size_t count;TRY(word_index_read(access,&s,&index));TRY(word_count_read(access,index,&count));bool was=count!=0;TRY(multiplicity(&count,insert));
                    TRY(word_count_write(access,index,count));bool now=count!=0;
                    if (was!=now) { TRY(multiplicity(&distinct,now));word_xor^=index; }
                }
                if (s.named && insert) TRY(heap_add(access,ev.index));
                if (s.unclassified) TRY(multiplicity(&unclassified,insert));
            }
        }
        pgwt_a_item item={0};item.tag=PGWT_A_BOUNDARY;item.id=boundary_id++;
        item.value.boundary.stamp=first.t;item.value.boundary.roles=roles;TRY(item_emit(access,&item));
        if (end<event_count(access)) {
            segment s={0};s.s=first.t;s.e=next.t;TRY(heap_clean(access));
            if (active_masks) s.row.class_name=classes[4];
            else if (distinct) {
                s.row.class_name=classes[2];
                for (unsigned c=0;c<5;++c) if (active_causes[c]) { s.row.cause=causes[c];break; }
                if (!s.row.cause) return -4;
                uint64_t value=0;if (distinct==1) TRY(word_read(access,word_xor,&value));
                if (value) s.row.word=(pgwt_a_word){true,(uint32_t)(value-1)};
                TRY(row_append(access,&s.row));
            } else if (heap_count(access)) {
                uint64_t rank;support winner;TRY(heap_read(access,0,&rank));TRY(support_read(access,rank,&winner));
                s.row.class_name=classes[0];s.row.word=winner.word;
            } else s.row.class_name=unclassified ? classes[1]:classes[3];
            if (eq(s.row.class_name,classes[4])) s.reasons|=1u<<0;
            if (eq(s.row.class_name,classes[2])) s.reasons|=1u<<1;
            pair left_value={0},right_value={0};bool have_left,have_right;
            TRY(find_pair(access,s.s,&left_value,&have_left));TRY(find_pair(access,s.e,&right_value,&have_right));
            const pair *left=have_left ? &left_value:NULL,*right=have_right ? &right_value:NULL;
            if (!left || !right) s.reasons|=1u<<2;
            if ((left && left->conflict) || (right && right->conflict)) s.reasons|=1u<<3;
            s.reasons|=arithmetic(left,right,s.e-s.s,&s.rq,&s.asleep);
            if (left && right && !left->conflict && !right->conflict && !(s.reasons&((1u<<4)|(1u<<5))))
                s.cpu=s.e-s.s-s.rq-s.asleep;
            TRY(segment_append(access,&s));
        }
        at=end;
    }
    return 0;
}
static int countcmp(const void *a,const void *b,void *ctx)
{
    const count *x=a,*y=b;(void)ctx;int c=CMP(x->t,y->t);if (c) return c;
    c=CMP(x->observation,y->observation);return c ? c:strcmp(categories[x->category],categories[y->category]);
}
static inline int count_sort(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) return ae_sorted(a.external,AE_COUNT);
#endif
    prepare *p=a.resident;
    PGWT_REBUILD_SORT("A.countcmp:&p->counts", (&p->counts)->n, (&p->counts)->width, (&p->counts)->n ? 1 : 0, 0);sort(&p->counts,countcmp,NULL);
    return 0;
}
static int output_supports(accounting_access access,bool union_ready)
{
    for (uint64_t i=0;i<support_count(access);++i) {
        raw_visit(access);support v;TRY(support_read(access,i,&v));
        pgwt_a_item item={0};item.tag=PGWT_A_SUPPORT;item.id=i;
        if (v.from_w) item.observation_id=opt(v.observation);else item.raw_ordinal=opt(v.ordinal);
        item.value.support.s=v.s;item.value.support.e=v.e;item.value.support.word=v.word;
        item.value.support.cause=v.cause<0 ? NULL:causes[v.cause];
        item.value.support.named=v.named;item.value.support.uncertain=v.uncertain;
        item.value.support.unclassified=v.unclassified;TRY(item_emit(access,&item));
    }
    interval_access masks=mask_intervals(access);
    for (uint64_t i=0;i<interval_count(masks);++i) {
        raw_visit(access);interval v;TRY(interval_read(masks,i,&v));
        pgwt_a_item item={0};item.tag=PGWT_A_MASK;item.id=i;item.raw_ordinal=opt(v.ordinal);
        item.value.mask.s=v.s;item.value.mask.e=v.e;TRY(item_emit(access,&item));
    }
    /* Reuse the now-emitted originals to build the completion intersection
     * index. Support geometry and count decisions are still original, never
     * envelope/window-clipped (R17). */
    interval_access union_masks=completion_intervals(access);
    if (!union_ready) TRY(union_intervals(union_masks));
    uint64_t j=0;count current={0};count *c=&current;const size_t i=0;bool intersects=false;
    for (uint64_t rank=0;rank<count_count(access);++rank) {
        raw_visit(access);TRY(count_read(access,rank,&current));
        if (c[i].category!=0) continue;
        support v={0};
        while (j<support_count(access)) {
            TRY(support_read(access,j,&v));
            if (v.from_w && v.observation>=c[i].observation) break;
            raw_visit(access);++j;
        }
        if (j==support_count(access) || v.observation!=c[i].observation) return -4;
        TRY(masked(union_masks,v.s,v.e,&intersects));
        if (intersects) { c[i].category=5;TRY(count_write(access,rank,&c[i])); }
    }
    return 0;
}
static int output_tail(accounting_access access,bool stream_rows)
{
    for (uint64_t i=0;i<snapshot_count(access);++i) {
        raw_visit(access);snapshot v;TRY(snapshot_read(access,i,&v));
        pgwt_a_item item={0};item.tag=PGWT_A_SNAPSHOT;item.id=i;
        item.value.snapshot.stamp=v.t;item.value.snapshot.p=v.p;item.value.snapshot.s=v.s;
        TRY(item_emit(access,&item));
    }
    for (uint64_t i=0;i<segment_count(access);++i) {
        raw_visit(access);segment v;TRY(segment_transfer(access,i,&v,NULL));
        pgwt_a_item item={0};item.tag=PGWT_A_SEGMENT;item.id=i;
        item.value.segment.s=v.s;item.value.segment.e=v.e;item.value.segment.row=v.row;
        item.value.segment.reasons=v.reasons;item.value.segment.cpu=v.cpu;
        item.value.segment.rq=v.rq;item.value.segment.asleep=v.asleep;TRY(item_emit(access,&item));
    }
    TRY(count_sort(access));
    for (uint64_t i=0;i<count_count(access);++i) {
        raw_visit(access);count v;TRY(count_read(access,i,&v));
        pgwt_a_item item={0};item.tag=PGWT_A_COUNT;item.id=i;item.observation_id=opt(v.observation);
        item.value.count.stamp=v.t;item.value.count.category=categories[v.category];
        item.value.count.word=v.word;TRY(item_emit(access,&item));
    }
    for (unsigned i=1;i<5;++i) {
        pgwt_a_row row={classes[i],NULL,{false,0}};TRY(row_append(access,&row));
    }
    TRY(unique_rows(access,stream_rows));
    if (!stream_rows) for (uint64_t i=0;i<row_count(access);++i) {
        pgwt_a_row v;TRY(row_read(access,i,&v));TRY(output_row(access,i,&v));
    }
    uint64_t id=0;
    for (unsigned i=0;i<7;++i) if (raw_state_read(access).quals&(1u<<i)) {
        pgwt_a_item item={0};item.tag=PGWT_A_QUALIFICATION;item.id=id++;
        item.value.qualification=qualifications[i];TRY(item_emit(access,&item));
    }
    return 0;
}
static inline int prepare_union_copy(accounting_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        ae_prepare *p=a.external;
        for (uint64_t i=0;i<p->tapes[AE_MASK].count;++i) {
            interval v;TRY(ae_read(p,AE_MASK,i,&v));TRY(ae_append(p,AE_UNION,&v));
        }
    }
#else
    (void)a;
#endif
    return 0;
}
static inline int prepare_release(accounting_access a,unsigned stage)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==A_EXTERNAL) {
        ae_prepare *p=a.external;
        if (stage==1) {
            const unsigned done[]={AE_RAW,AE_SEQUENCE,AE_MASK,AE_UNION};
            for (unsigned i=0;i<sizeof(done)/sizeof(done[0]);++i) TRY(ae_drop(p,&p->tapes[done[i]]));
        } else {
            const unsigned done[]={AE_EVENT,AE_SUPPORT,AE_PAIR,AE_WORD,AE_WORD_COUNT,AE_HEAP};
            for (unsigned i=0;i<sizeof(done)/sizeof(done[0]);++i) TRY(ae_drop(p,&p->tapes[done[i]]));
        }
        return 0;
    }
#endif
    prepare *p=a.resident;
    if (stage==1) { release(p->m,&p->raws);release(p->m,&p->seqs);release(p->m,&p->masks); }
    else { release(p->m,&p->events);release(p->m,&p->word_counts);release(p->m,&p->words);release(p->m,&p->heap); }
    return 0;
}
static int prepare_inner(accounting_access access,pgwt_waits_cursor *cursor,const pgwt_a_waits *feed,
 bool early_union,bool stream_rows,unsigned *phase)
{
    TRY(read_raw(access,cursor));
    raw_input_state state=raw_state_read(access);
    pgwt_a_item item={0};item.tag=PGWT_A_LIFE;item.value.life.input=*state.in;
    item.value.life.a=state.a;item.value.life.b=state.b;
    item.value.life.ends_at_exit=state.in->exit_stamp.present && state.in->exit_stamp.value<=state.in->stop;
    TRY(item_emit(access,&item));
    pgwt_waits_sink sink={&access,observation};pgwt_waits_result result={PGWT_STREAM_INTERNAL_ERROR,NULL};
    TRY(feed->replay(feed->ctx,&sink,&result));
    TRY(raw_support_phase(access,&result));TRY(collect_snapshots(access));
    /* Events must capture every original mask endpoint before the mask
     * buffer is reused as a union index by output_supports. */
    /* External storage around the shared event construction: the original
     * masks are copied to the union tape before any event is appended, and
     * the union index is built after the word work. */
    bool union_ready=false;
    if (early_union) TRY(prepare_union_copy(access));
    TRY(collect_events(access));
    if (early_union) { TRY(union_intervals(completion_intervals(access)));union_ready=true; }
    TRY(output_supports(access,union_ready));
    TRY(prepare_release(access,1));
    PGWT_REBUILD_PHASE("A_prepare", 0, 0);
    PGWT_REBUILD_PHASE("A_sweep", 0, 1);*phase=1;
    TRY(sweep(access));
    PGWT_REBUILD_PHASE("A_sweep", 0, 0);
    PGWT_REBUILD_PHASE("A_tail", 0, 1);*phase=2;
    TRY(prepare_release(access,2));
    return output_tail(access,stream_rows);
}
static int prepare_admission(const pgwt_waits_input *in,pgwt_waits_result *out,
 bool *active,uint64_t *boundary)
{
    *active=false;
    if (!out) return -4;
    *out=(pgwt_waits_result){PGWT_STREAM_INTERNAL_ERROR,NULL};
    if (!in || !in->source_token || in->upstream<PGWT_STREAM_VALID || in->upstream>=PGWT_STREAM_INTERNAL_ERROR) return -4;
    if (in->upstream!=PGWT_STREAM_VALID || !in->has_lifetime) {
        *out=(pgwt_waits_result){in->upstream,in->source_token};return 0;
    }
    *boundary=in->exit_stamp.present ? lo(in->stop,in->exit_stamp.value):in->stop;
    *active=true;return 0;
}
static bool prepare_callbacks(pgwt_waits_cursor *cursor,const pgwt_a_waits *feed,const pgwt_a_sink *sink)
{
    return cursor && cursor->rewind && cursor->next && feed && feed->replay && sink && sink->emit;
}
int pgwt_accounting_prepare(const pgwt_waits_input *in,pgwt_waits_cursor *cursor,const pgwt_a_waits *feed,
 const pgwt_accounting_memory *memory,const pgwt_a_sink *sink,pgwt_waits_result *out)
{
    bool active=false;uint64_t boundary=0;
    int admitted=prepare_admission(in,out,&active,&boundary);
    if (admitted || !active) return admitted;
    if (!memory_ok(memory) || !prepare_callbacks(cursor,feed,sink)) return -4;
    PGWT_REBUILD_PHASE("A_prepare", 0, 1);
    prepare *p=NULL;int rc=memory->alloc(memory->ctx,sizeof(*p),(void **)&p);if (rc) return rc;if (!p) return -2;
    memset(p,0,sizeof(*p));p->m=memory;p->in=in;p->sink=sink;
    p->b=boundary;
    p->raws.width=sizeof(raw);p->seqs.width=sizeof(size_t);p->supports.width=sizeof(support);
    p->masks.width=p->loss61.width=p->loss68.width=sizeof(interval);p->eligible.width=sizeof(uint64_t);
    p->snapshots.width=sizeof(snapshot);p->pairs.width=sizeof(pair);p->events.width=sizeof(event);
    p->segments.width=sizeof(segment);p->counts.width=sizeof(count);p->rows.width=sizeof(pgwt_a_row);
    p->words.width=sizeof(uint64_t);p->word_counts.width=p->heap.width=sizeof(size_t);
    unsigned phase=0;rc=prepare_inner(resident_raw_access(p),cursor,feed,false,false,&phase);
    vector *vectors[]={&p->raws,&p->seqs,&p->supports,&p->masks,&p->loss61,&p->loss68,&p->eligible,
        &p->snapshots,&p->pairs,&p->events,&p->segments,&p->counts,&p->rows,&p->words,&p->word_counts,&p->heap};
    for (size_t i=0;i<sizeof(vectors)/sizeof(vectors[0]);++i) release(memory,vectors[i]);
    memory->release(memory->ctx,p,sizeof(*p));
    PGWT_REBUILD_PHASE("A_tail", 0, 0);
    if (!rc) *out=(pgwt_waits_result){in->upstream,in->source_token};
    return rc;
}
/* P6 uses the same W-to-support/count reducer after W has validated and
 * indexed provenance. The interruption is the original barrier, not a cut.
 * This export carries at most one count: a reduction with more is refused
 * before any output is published, and its temporary storage is released. */
static int retained_ignore(void *ctx,const pgwt_a_item *item)
{ (void)ctx;(void)item;return 0; }
int pgwt_accounting_retained_observation(const pgwt_waits_input *in,
 const pgwt_waits_observation *o,pgwt_waits_optional interruption,
 const pgwt_accounting_memory *memory,pgwt_a_item *support_out,pgwt_a_item *count_out,bool *has_count)
{
    prepare p;
    memset(&p,0,sizeof(p));p.m=memory;p.in=in;
    pgwt_a_sink sink={NULL,retained_ignore};p.sink=&sink;
    p.retained_sources=true;p.retained_interruption=interruption;
    p.supports.width=sizeof(support);p.counts.width=sizeof(count);p.rows.width=sizeof(pgwt_a_row);
    accounting_access access=resident_raw_access(&p);
    int rc=observation(&access,PGWT_WAITS_UPSERT,o);
    if (!rc && p.counts.n>1) rc=-4;
    if (!rc) {
        support *v=p.supports.p;
        memset(support_out,0,sizeof(*support_out));support_out->tag=PGWT_A_SUPPORT;
        support_out->observation_id=opt(v->observation);
        support_out->value.support.s=v->s;support_out->value.support.e=v->e;
        support_out->value.support.word=v->word;
        support_out->value.support.cause=v->cause<0 ? NULL:causes[v->cause];
        support_out->value.support.named=v->named;support_out->value.support.uncertain=v->uncertain;
        support_out->value.support.unclassified=v->unclassified;
        *has_count=p.counts.n!=0;
        if (*has_count) {
            count *c=p.counts.p;memset(count_out,0,sizeof(*count_out));count_out->tag=PGWT_A_COUNT;
            count_out->observation_id=opt(c->observation);count_out->value.count.stamp=c->t;
            count_out->value.count.category=categories[c->category];count_out->value.count.word=c->word;
        }
    }
    release(memory,&p.supports);release(memory,&p.counts);release(memory,&p.rows);return rc;
}
/* Partition only changed evidence. Original support/mask extents and endpoint
 * groups come from the retained indexes. The batch sweep and arithmetic are
 * shared; no new numerical evaluator is introduced. */
int pgwt_accounting_retained_region(pgwt_a_cursor *evidence,pgwt_a_window region,
 uint32_t start_roles,const pgwt_accounting_memory *memory,const pgwt_a_sink *sink)
{
    prepare p;
    memset(&p,0,sizeof(p));p.m=memory;p.sink=sink;p.a=opt(region.l);p.b=region.r;
    p.supports.width=sizeof(support);p.masks.width=sizeof(interval);p.snapshots.width=sizeof(snapshot);
    p.pairs.width=sizeof(pair);p.events.width=sizeof(event);p.segments.width=sizeof(segment);
    p.rows.width=sizeof(pgwt_a_row);p.words.width=sizeof(uint64_t);
    p.word_counts.width=p.heap.width=sizeof(size_t);
    int rc=evidence->rewind(evidence->ctx);bool eof=false;
    while (!rc) {
        pgwt_a_item item;rc=evidence->next(evidence->ctx,&item,&eof);if (rc || eof) break;
        VISIT(0);
        if (item.tag==PGWT_A_SUPPORT) {
            support v={0};v.s=item.value.support.s;v.e=item.value.support.e;
            v.word=item.value.support.word;v.named=item.value.support.named;
            v.uncertain=item.value.support.uncertain;v.unclassified=item.value.support.unclassified;
            v.cause=item.value.support.cause ? cause_index(item.value.support.cause):-1;
            rc=push(memory,&p.supports,&v);
        } else if (item.tag==PGWT_A_MASK) {
            interval v={item.value.mask.s,item.value.mask.e,0};rc=push(memory,&p.masks,&v);
        } else if (item.tag==PGWT_A_SNAPSHOT) {
            snapshot v={0};v.t=item.value.snapshot.stamp;v.p=item.value.snapshot.p;v.s=item.value.snapshot.s;
            rc=push(memory,&p.snapshots,&v);
        } else if (item.tag==PGWT_A_BOUNDARY)
            rc=add_event(resident_raw_access(&p),item.value.boundary.stamp,0,0,item.value.boundary.roles);
    }
    snapshot *sp=p.snapshots.p;
    for (size_t i=0;i<p.snapshots.n && !rc;) {
        size_t j=i+1;while (j<p.snapshots.n && sp[j].t==sp[i].t) { VISIT(0);++j; }
        pair v={sp[i].t,sp[i].p,sp[i].s,j-i>1};rc=push(memory,&p.pairs,&v);i=j;
    }
    if (!rc) rc=collect_events(resident_raw_access(&p));
    /* The local left edge is an existing genuine boundary, not a new LIFE
     * envelope edge. Right is the actual candidate envelope end. */
    event *events=p.events.p;
    for (size_t i=0;i<p.events.n && !rc;++i) {
        VISIT(0);if (events[i].t==region.l) events[i].roles=(events[i].roles&~1u)|start_roles;
    }
    if (!rc) rc=sweep(resident_raw_access(&p));
    segment *segments=p.segments.p;
    for (size_t i=0;i<p.segments.n && !rc;++i) {
        VISIT(0);pgwt_a_item item={0};item.tag=PGWT_A_SEGMENT;item.id=i;
        item.value.segment.s=segments[i].s;item.value.segment.e=segments[i].e;
        item.value.segment.row=segments[i].row;item.value.segment.reasons=segments[i].reasons;
        item.value.segment.cpu=segments[i].cpu;item.value.segment.rq=segments[i].rq;
        item.value.segment.asleep=segments[i].asleep;rc=emit(&p,&item);
    }
    vector *vectors[]={&p.supports,&p.masks,&p.snapshots,&p.pairs,&p.events,&p.segments,
        &p.rows,&p.words,&p.word_counts,&p.heap};
    for (size_t i=0;i<sizeof(vectors)/sizeof(vectors[0]);++i) release(memory,vectors[i]);
    return rc;
}
int pgwt_accounting_wake(pgwt_waits_cursor *cursor,const pgwt_accounting_memory *memory,pgwt_a_wake *out)
{
    if (!out) return -4;
    *out=(pgwt_a_wake){0};
    if (!cursor || !cursor->rewind || !cursor->next || !memory_ok(memory)) return -4;
    pgwt_stream_record *r=NULL;TRY(memory->alloc(memory->ctx,sizeof(*r),(void **)&r));if (!r) return -2;
    int rc=cursor->rewind(cursor->ctx);unsigned count=0;uint64_t value=0;bool positive=false;
    while (!rc) {
        bool eof=false;uint64_t ordinal=0;rc=cursor->next(cursor->ctx,r,&ordinal,&eof);if (rc || eof) break;
        VISIT(0);
        if (r->kind==73) { if (count<2) ++count;value=r->end;positive|=r->end>0; }
    }
    memory->release(memory->ctx,r,sizeof(*r));if (rc) return rc;
    out->state=count==0 ? "absent":count>1 ? "multiple":value ? "positive":"zero";
    out->value=(pgwt_waits_optional){count==1,value};out->downward_bias=positive;return 0;
}

/* Query implementation below deliberately has no raw-record dependency. */
typedef struct { number length,split,cpu,rq,asleep,reason[10]; } figures;
typedef struct { pgwt_a_row key;figures f;number counts[2]; } query_row;
typedef struct {
    uint32_t pid;uint64_t index,b;pgwt_waits_optional a;bool exit;
    size_t begin,end;unsigned quals;number counts[6];
} query_life;
typedef struct {
    const pgwt_accounting_memory *memory;const pgwt_a_json *json;
    vector lives,rows;pgwt_a_item item;pgwt_a_window window;
    char format[512],digits[40];unsigned char frame_reservation[4096];
} query;
static int text(query *q,const char *s)
{ return q->json->write(q->json->ctx,(const unsigned char *)s,strlen(s)); }
static int formatted(query *q,const char *fmt,...)
{
    va_list ap;va_start(ap,fmt);int n=vsnprintf(q->format,sizeof(q->format),fmt,ap);va_end(ap);
    if (n<0 || (size_t)n>=sizeof(q->format)) return -4;
    return q->json->write(q->json->ctx,(const unsigned char *)q->format,(size_t)n);
}
static int string(query *q,const char *s)
{
    if (!s) return text(q,"null");
    TRY(text(q,"\""));
    const unsigned char *p=(const unsigned char *)s,*start=p;
    while (*p) {
        if (*p<32 || *p=='"' || *p=='\\') {
            if (p>start) TRY(q->json->write(q->json->ctx,start,(size_t)(p-start)));
            if (*p<32) TRY(formatted(q,"\\u%04x",(unsigned)*p));
            else TRY(formatted(q,"\\%c",*p));
            start=++p;
        } else {
            ++p;
            if ((size_t)(p-start)==256) { TRY(q->json->write(q->json->ctx,start,256));start=p; }
        }
    }
    if (p>start) TRY(q->json->write(q->json->ctx,start,(size_t)(p-start)));
    return text(q,"\"");
}
static int integer(query *q,number value)
{
    size_t n=0;
    do {
        uint64_t rem=0;
        for (unsigned i=4;i--;) {
            uint64_t current=(rem<<32)|value.v[i];value.v[i]=(uint32_t)(current/10);rem=current%10;
        }
        q->digits[n++]=(char)('0'+rem);
    } while (!zero(value));
    for (size_t i=0;i<n/2;++i) { char t=q->digits[i];q->digits[i]=q->digits[n-1-i];q->digits[n-1-i]=t; }
    return q->json->write(q->json->ctx,(const unsigned char *)q->digits,n);
}
static int word_json(query *q,pgwt_a_word word)
{ return word.known ? integer(q,num(word.value)):text(q,"null"); }
static int canonical_row(pgwt_a_row *r)
{
    int c=class_index(r->class_name);if (c<0) return -4;r->class_name=classes[c];
    if (r->cause) {
        int cause=cause_index(r->cause);if (c!=2 || cause<0) return -4;r->cause=causes[cause];
    }
    if (c==0 && (!r->word.known || r->cause)) return -4;
    if (c!=0 && c!=2 && r->word.known) return -4;
    return 0;
}
static int cursor_next(pgwt_a_cursor *cursor,pgwt_a_item *item,bool *eof)
{ TRY(cursor->next(cursor->ctx,item,eof));if (!*eof) { VISIT(0);VISIT(2); }return 0; }
/* Pass 1 copies closed-vocabulary catalog keys; no cursor-owned pointers are
 * retained. Qualifications are lifetime facts, independent of the window.
 * Numeric word searches below are bounded by the fixed 32-bit key width,
 * plus the five closed causes/classes, rather than raw lifetime size. */
static int catalogs(query *q,pgwt_a_cursor *cursor)
{
    TRY(cursor->rewind(cursor->ctx));bool eof=false;size_t current=SIZE_MAX;
    for (;;) {
        TRY(cursor_next(cursor,&q->item,&eof));if (eof) break;
        pgwt_a_item *item=&q->item;
        if (item->tag==PGWT_A_LIFE) {
            const pgwt_waits_input *in=&item->value.life.input;
            if (in->upstream!=PGWT_STREAM_VALID || !in->has_lifetime || !in->source_token) return -4;
            query_life life={0};life.pid=in->pid;life.index=in->lifetime_index;
            life.a=item->value.life.a;life.b=item->value.life.b;life.exit=item->value.life.ends_at_exit;
            if (life.a.present && life.a.value>life.b) return -4;
            if (current!=SIZE_MAX) {
                query_life *prev=&((query_life *)q->lives.p)[current];prev->end=q->rows.n;
                if (life.pid<prev->pid || (life.pid==prev->pid && life.index<=prev->index)) return -4;
            }
            life.begin=q->rows.n;TRY(push(q->memory,&q->lives,&life));current=q->lives.n-1;
        } else {
            if (current==SIZE_MAX) return -4;
            query_life *life=&((query_life *)q->lives.p)[current];
            if (item->tag==PGWT_A_ROW) {
                query_row row={0};row.key=item->value.row;TRY(canonical_row(&row.key));
                if (q->rows.n>life->begin && rowcmp(&((query_row *)q->rows.p)[q->rows.n-1].key,&row.key,NULL)>=0) return -4;
                TRY(push(q->memory,&q->rows,&row));
            } else if (item->tag==PGWT_A_QUALIFICATION) {
                int found=-1;for (unsigned i=0;i<7;++i) if (eq(item->value.qualification,qualifications[i])) found=(int)i;
                if (found<0) return -4;
                life->quals|=1u<<(unsigned)found;
            } else if (item->tag<PGWT_A_OBSERVATION || item->tag>PGWT_A_QUALIFICATION) return -4;
        }
    }
    if (current!=SIZE_MAX) ((query_life *)q->lives.p)[current].end=q->rows.n;
    return 0;
}
static query_row *find_row(query *q,const query_life *life,pgwt_a_row key)
{
    query_row *rows=q->rows.p;size_t l=life->begin,r=life->end;
    while (l<r) { size_t mid=l+(r-l)/2;int c=rowcmp(&rows[mid].key,&key,NULL);
        if (c<0) l=mid+1;else r=mid; }
    return l<life->end && !rowcmp(&rows[l].key,&key,NULL) ? &rows[l]:NULL;
}
static int contribution(figures *f,uint64_t length,uint32_t bits,const pgwt_a_item *item)
{
    TRY(add(&f->length,num(length)));
    if (!bits) {
        TRY(add(&f->split,num(length)));TRY(add(&f->cpu,num(item->value.segment.cpu)));
        TRY(add(&f->rq,num(item->value.segment.rq)));TRY(add(&f->asleep,num(item->value.segment.asleep)));
    } else for (unsigned i=0;i<10;++i) if (bits&(1u<<i)) TRY(add(&f->reason[i],num(1)));
    return 0;
}
/* R14-R21. Pass 2 visits each segment once and counts once. Parent uncertainty
 * accumulates that same segment once, without nullable-child arithmetic. */
static int accumulate(query *q,pgwt_a_cursor *cursor,const pgwt_a_wake *wake)
{
    TRY(cursor->rewind(cursor->ctx));bool eof=false;size_t current=SIZE_MAX;
    query_life *lives=q->lives.p;
    for (;;) {
        TRY(cursor_next(cursor,&q->item,&eof));if (eof) break;
        pgwt_a_item *item=&q->item;
        if (item->tag==PGWT_A_LIFE) {
            current=current==SIZE_MAX ? 0:current+1;if (current>=q->lives.n) return -4;
            if (item->value.life.input.pid!=lives[current].pid || item->value.life.input.lifetime_index!=lives[current].index) return -4;
            continue;
        }
        if (current==SIZE_MAX) return -4;
        query_life *life=&lives[current];
        if (item->tag==PGWT_A_SEGMENT) {
            uint64_t s=item->value.segment.s,e=item->value.segment.e;
            if (s>=e || !life->a.present || s<life->a.value || e>life->b || item->value.segment.reasons&~1023u) return -4;
            uint64_t left=hi(s,q->window.l),right=lo(e,q->window.r);if (left>=right) continue;
            uint64_t length=right-left;uint32_t bits=item->value.segment.reasons;
            if (eq(wake->state,"absent")) bits|=1u<<6;
            if (eq(wake->state,"multiple")) bits|=1u<<7;
            if (wake->downward_bias) bits|=1u<<8;
            if (length<e-s) bits|=1u<<9;
            pgwt_a_row key=item->value.segment.row;TRY(canonical_row(&key));
            query_row *row=find_row(q,life,key);if (!row) return -4;
            TRY(contribution(&row->f,length,bits,item));
            if (eq(key.class_name,classes[2])) {
                if (!key.cause) return -4;
                key.cause=NULL;key.word=(pgwt_a_word){false,0};
                row=find_row(q,life,key);if (!row) return -4;TRY(contribution(&row->f,length,bits,item));
            }
        } else if (item->tag==PGWT_A_COUNT) {
            uint64_t t=item->value.count.stamp;if (t<q->window.l || t>=q->window.r || t>life->b) continue;
            int category=-1;for (int i=0;i<6;++i) if (eq(item->value.count.category,categories[i])) category=i;
            if (category<0) return -4;
            if (category<2) {
                pgwt_a_row key={classes[0],NULL,item->value.count.word};query_row *row=find_row(q,life,key);
                if (!row) return -4;
                TRY(add(&row->counts[category],num(1)));
            } else TRY(add(&life->counts[category],num(1)));
        }
    }
    return (q->lives.n==0 ? current==SIZE_MAX:current==q->lives.n-1) ? 0:-4;
}
static int triple(query *q,const figures *f,bool available)
{
    TRY(text(q,"{\"on_cpu_ns\":"));if (available) TRY(integer(q,f->cpu));else TRY(text(q,"null"));
    TRY(text(q,",\"run_queue_ns\":"));if (available) TRY(integer(q,f->rq));else TRY(text(q,"null"));
    TRY(text(q,",\"asleep_ns\":"));if (available) TRY(integer(q,f->asleep));else TRY(text(q,"null"));
    return text(q,"}");
}
static int scheduler(query *q,const figures *f)
{
    if (ncmp(f->split,f->length)>0) return -4;
    TRY(text(q,"{\"basis\":\"measured\",\"split_ns\":"));TRY(integer(q,f->split));
    TRY(text(q,",\"not_split_ns\":"));TRY(integer(q,sub(f->length,f->split)));
    TRY(text(q,",\"measured\":"));TRY(triple(q,f,!zero(f->split) || zero(f->length)));
    TRY(text(q,",\"total\":"));TRY(triple(q,f,ncmp(f->length,f->split)==0));
    TRY(text(q,",\"reasons\":["));bool first=true;
    for (unsigned j=0;j<10;++j) { unsigned i=reason_order[j];if (zero(f->reason[i])) continue;
        if (!first) TRY(text(q,","));
        first=false;TRY(string(q,reasons[i])); }
    return text(q,"]}");
}
static int named_counts(query *q,const query_row *row)
{
    TRY(text(q,"{\"basis\":\"observed\",\"completed_waits\":"));TRY(integer(q,row->counts[0]));
    TRY(text(q,",\"point_events\":"));TRY(integer(q,row->counts[1]));return text(q,"}");
}
static int render_life(query *q,query_life *life)
{
    TRY(formatted(q,"{\"pid\":%" PRIu32 ",\"lifetime_index\":%" PRIu64 ",\"coverage\":{\"start_ns\":",life->pid,life->index));
    if (life->a.present) TRY(integer(q,num(life->a.value)));else TRY(text(q,"null"));
    TRY(formatted(q,",\"end_ns\":%" PRIu64 ",\"end_kind\":\"%s\",\"window_ns\":",life->b,life->exit ? "exit":"stop"));
    uint64_t l=life->a.present ? hi(life->a.value,q->window.l):0,r=lo(life->b,q->window.r);
    uint64_t length=life->a.present && l<r ? r-l:0;
    TRY(integer(q,num(length)));TRY(text(q,",\"outside_envelope_ns\":"));
    TRY(integer(q,num(q->window.r-q->window.l-length)));TRY(text(q,",\"reason\":"));
    TRY(string(q,life->a.present ? NULL:"NO_ACCOUNTING_EVIDENCE"));TRY(text(q,"},\"qualifications\":["));
    bool first=true;
    for (unsigned i=0;i<7;++i) if (life->quals&(1u<<i)) {
        if (!first) TRY(text(q,","));
        first=false;TRY(string(q,qualifications[i]));
    }
    TRY(text(q,"],\"classes\":["));query_row *rows=q->rows.p;first=true;
    for (size_t i=life->begin;i<life->end;++i) {
        VISIT(0);
        query_row *row=&rows[i];if (row->key.cause) continue;
        if (!first) TRY(text(q,","));
        first=false;
        TRY(text(q,"{\"class\":"));TRY(string(q,row->key.class_name));TRY(text(q,",\"word\":"));
        TRY(word_json(q,row->key.word));TRY(text(q,",\"ns\":"));TRY(integer(q,row->f.length));
        TRY(text(q,",\"scheduler\":"));TRY(scheduler(q,&row->f));TRY(text(q,",\"counts\":"));
        if (eq(row->key.class_name,classes[0])) {
            TRY(named_counts(q,row));TRY(add(&life->counts[0],row->counts[0]));TRY(add(&life->counts[1],row->counts[1]));
        } else TRY(text(q,"null"));
        TRY(text(q,",\"subrows\":"));
        if (eq(row->key.class_name,classes[2])) {
            TRY(text(q,"["));bool child_first=true;
            for (size_t j=i+1;j<life->end && eq(rows[j].key.class_name,classes[2]);++j) {
                VISIT(0);
                query_row *child=&rows[j];if (!child->key.cause) return -4;
                if (!child_first) TRY(text(q,","));
                child_first=false;
                TRY(text(q,"{\"cause\":"));TRY(string(q,child->key.cause));TRY(text(q,",\"word\":"));
                TRY(word_json(q,child->key.word));TRY(text(q,",\"ns\":"));TRY(integer(q,child->f.length));
                TRY(text(q,",\"scheduler\":"));TRY(scheduler(q,&child->f));TRY(text(q,"}"));
            }
            TRY(text(q,"]"));
        } else TRY(text(q,"null"));
        TRY(text(q,"}"));
    }
    TRY(text(q,"],\"counts\":{\"basis\":\"observed\",\"observed\":{"));
    for (unsigned i=0;i<6;++i) {
        if (i) TRY(text(q,","));
        TRY(string(q,categories[i]));TRY(text(q,":"));TRY(integer(q,life->counts[i]));
    }
    return text(q,"},\"population_totals\":null,\"reason\":\"POPULATION_NOT_CERTIFIED\"}}");
}
static int query_inner(query *q,pgwt_stream_reason reason,const pgwt_a_wake *wake,pgwt_a_cursor *cursor,
 const char *scenario,uint64_t index)
{
    bool invalid=reason!=PGWT_STREAM_VALID,bad_window=!q->window.valid || q->window.l>=q->window.r;
    if (!invalid && !bad_window) { TRY(catalogs(q,cursor));TRY(accumulate(q,cursor,wake)); }
    TRY(text(q,"{\"scenario\":"));TRY(string(q,scenario));
    TRY(formatted(q,",\"window_index\":%" PRIu64 ",\"status\":\"%s\",\"reason\":",index,
        invalid ? "INVALID_STREAM":bad_window ? "INVALID_WINDOW":"OK"));
    TRY(string(q,invalid ? pgwt_stream_reason_name(reason):bad_window ? "INVALID_WINDOW":NULL));
    TRY(text(q,",\"missing_wake\":"));
    if (invalid || bad_window) return text(q,"null,\"lifetimes\":[]}");
    TRY(text(q,"{\"state\":"));TRY(string(q,wake->state));TRY(text(q,",\"value\":"));
    if (wake->value.present) TRY(integer(q,num(wake->value.value)));else TRY(text(q,"null"));
    TRY(text(q,",\"rq_direction\":"));TRY(string(q,wake->downward_bias ? "downward_bias":"not_asserted"));
    TRY(text(q,",\"reason\":"));TRY(string(q,eq(wake->state,"absent") ? reasons[6]:eq(wake->state,"multiple") ? reasons[7]:NULL));
    TRY(text(q,"},\"lifetimes\":["));query_life *lives=q->lives.p;
    for (size_t i=0;i<q->lives.n;++i) { VISIT(0);if (i) TRY(text(q,","));TRY(render_life(q,&lives[i])); }
    return text(q,"]}");
}
int pgwt_accounting_query(pgwt_stream_reason reason,const pgwt_a_wake *wake,pgwt_a_cursor *cursor,
 pgwt_a_window window,const char *scenario,uint64_t window_index,const pgwt_accounting_memory *memory,const pgwt_a_json *json)
{
    if (reason<PGWT_STREAM_VALID || reason>=PGWT_STREAM_INTERNAL_ERROR || !scenario ||
        !memory_ok(memory) || !json || !json->write) return -4;
    if (reason==PGWT_STREAM_VALID && window.valid && window.l<window.r) {
        if (!wake || (!eq(wake->state,"absent") && !eq(wake->state,"multiple") &&
            !eq(wake->state,"zero") && !eq(wake->state,"positive")) || !cursor || !cursor->rewind || !cursor->next) return -4;
    }
    query *q=NULL;TRY(memory->alloc(memory->ctx,sizeof(*q),(void **)&q));if (!q) return -2;
    memset(q,0,sizeof(*q));q->memory=memory;q->json=json;q->window=window;
    q->lives.width=sizeof(query_life);q->rows.width=sizeof(query_row);
    int rc=query_inner(q,reason,wake,cursor,scenario,window_index);
    release(memory,&q->lives);release(memory,&q->rows);memory->release(memory->ctx,q,sizeof(*q));return rc;
}
/* Private P6 numerical transport. Bit 13 carries O1 finality only inside
 * this adapter; ordinary A cursors and the four public batch APIs never see
 * it. Sufficient statistics retain multiplicities, not nullable answers. */
#ifndef PGWT_LIFE_WORK
#define PGWT_LIFE_WORK(kind, n) ((void)0)
#endif
typedef struct { figures f; number final, extra[3]; } live_figures;
typedef struct { pgwt_a_row key; live_figures f; number counts[2][2]; } live_row;
typedef struct live_node {
    struct live_node *left,*right;live_row row;uint64_t key,id;size_t leases;unsigned height;bool written;
} live_node;
typedef struct {
    vector rows;size_t leases;uint64_t next_id,family;bool written;
} live_base;
typedef struct {
    query print;
    pgwt_accounting_memory memory;
    vector rows;
    pgwt_a_item life;
    number counts[2][6];
    number label_count[2];
    unsigned labels;
    size_t leases,extra_rows;
    live_base *base;live_node *root;
} live_state;
static const char *const live_extra[]={"ASOF_HORIZON","ASOF_PENDING","ASOF_SPLIT_NOT_CHECKED"};
static int live_class(const char *s)
{
    PGWT_LIFE_WORK(0, 1);
    return eq(s,"pending") ? 5:class_index(s);
}
/* A base row catalog is immutable after build. Generations share it and an
 * AVL overlay; writes copy only a search path. History is never copied merely
 * because a new row/segment arrives. Node IDs also address checkpoint deltas. */
static uint64_t live_key(pgwt_a_row key)
{
    return ((uint64_t)live_class(key.class_name) << 32) | (eq(key.class_name,"named_wait") ? key.word.value : 0);
}
static void live_node_release(live_state *s,live_node *node)
{
    if (!node || --node->leases) return;
    live_node_release(s,node->left);live_node_release(s,node->right);
    s->memory.release(s->memory.ctx,node,sizeof(*node));
}
static int live_node_private(live_state *s,live_node **slot)
{
    live_node *node=*slot;
    if (node->leases==1) return 0;
    if (s->base->next_id==UINT64_MAX || (node->left && node->left->leases==SIZE_MAX) ||
        (node->right && node->right->leases==SIZE_MAX)) return -4;
    live_node *copy=NULL;TRY(s->memory.alloc(s->memory.ctx,sizeof(*copy),(void **)&copy));
    if (!copy) return -2;
    *copy=*node;copy->leases=1;copy->id=++s->base->next_id;copy->written=false;
    if (copy->left) ++copy->left->leases;
    if (copy->right) ++copy->right->leases;
    --node->leases;*slot=copy;return 0;
}
static unsigned live_height(live_node *node) { return node ? node->height:0; }
static void live_height_update(live_node *node)
{
    unsigned a=live_height(node->left),b=live_height(node->right);
    node->height=(a>b ? a:b)+1;
}
static void live_rotate_right(live_node **slot)
{
    live_node *node=*slot,*left=node->left;
    node->left=left->right;left->right=node;live_height_update(node);live_height_update(left);*slot=left;
}
static void live_rotate_left(live_node **slot)
{
    live_node *node=*slot,*right=node->right;
    node->right=right->left;right->left=node;live_height_update(node);live_height_update(right);*slot=right;
}
static int live_balance_row(live_state *s,live_node **slot)
{
    live_node *node=*slot;live_height_update(node);
    if (live_height(node->left)>live_height(node->right)+1) {
        TRY(live_node_private(s,&node->left));
        if (live_height(node->left->right)>live_height(node->left->left)) {
            TRY(live_node_private(s,&node->left->right));live_rotate_left(&node->left);
        }
        live_rotate_right(slot);
    } else if (live_height(node->right)>live_height(node->left)+1) {
        TRY(live_node_private(s,&node->right));
        if (live_height(node->right->left)>live_height(node->right->right)) {
            TRY(live_node_private(s,&node->right->left));live_rotate_right(&node->right);
        }
        live_rotate_left(slot);
    }
    return 0;
}
static live_row *live_base_find(live_state *s,pgwt_a_row key)
{
    live_row *rows=s->rows.p;uint64_t wanted=live_key(key);size_t lo=0,hi=s->rows.n;
    while (lo<hi) {
        PGWT_LIFE_WORK(0,1);size_t mid=lo+(hi-lo)/2;
        if (live_key(rows[mid].key)<wanted) lo=mid+1;
        else hi=mid;
    }
    return lo<s->rows.n && live_key(rows[lo].key)==wanted ? &rows[lo]:NULL;
}
static live_row *live_find(live_state *s,pgwt_a_row key)
{
    uint64_t wanted=live_key(key);live_node *node=s->root;
    while (node) {
        PGWT_LIFE_WORK(0,1);
        if (wanted==node->key) return &node->row;
        node=wanted<node->key ? node->left:node->right;
    }
    return live_base_find(s,key);
}
static int live_edit_row(live_state *s,live_node **slot,uint64_t key,const live_row *initial,live_row **out)
{
    PGWT_LIFE_WORK(0,1);
    if (!*slot) {
        if (!initial) {
            unsigned category=(unsigned)(key>>32);if (category>5) return -4;
            pgwt_a_row lookup={category==5 ? "pending":classes[category],NULL,{category==0,(uint32_t)key}};
            initial=live_base_find(s,lookup);if (!initial) return -4;
        }
        if (s->base->next_id==UINT64_MAX) return -4;
        live_node *node=NULL;TRY(s->memory.alloc(s->memory.ctx,sizeof(*node),(void **)&node));
        if (!node) return -2;
        memset(node,0,sizeof(*node));node->row=*initial;node->key=key;
        node->leases=node->height=1;node->id=++s->base->next_id;*slot=node;*out=&node->row;return 0;
    }
    TRY(live_node_private(s,slot));live_node *node=*slot;node->written=false;
    if (key==node->key) { node->written=false;*out=&node->row;return 0; }
    if (key<node->key) TRY(live_edit_row(s,&node->left,key,initial,out));
    else TRY(live_edit_row(s,&node->right,key,initial,out));
    return live_balance_row(s,slot);
}
static int live_writable(live_state *s,pgwt_a_row key,live_row **out)
{
    if (!s->base) { *out=live_base_find(s,key);return *out ? 0:-4; }
    return live_edit_row(s,&s->root,live_key(key),NULL,out);
}
typedef struct {
    live_state *state;size_t base_at;live_node *next,*path[64],*pending;unsigned depth;
} live_rows_cursor;
static int live_rows_next(live_rows_cursor *c,live_row **row,bool *eof)
{
    while (!c->pending && c->next) {
        PGWT_LIFE_WORK(0,1);if (c->depth==64) return -4;
        c->path[c->depth++]=c->next;c->next=c->next->left;
    }
    if (!c->pending && c->depth) {
        c->pending=c->path[--c->depth];c->next=c->pending->right;
    }
    live_row *base=c->state->rows.p;
    bool have_base=c->base_at<c->state->rows.n;
    *eof=!have_base && !c->pending;if (*eof) return 0;
    PGWT_LIFE_WORK(0,1);
    uint64_t base_key=have_base ? live_key(base[c->base_at].key):UINT64_MAX;
    if (have_base && (!c->pending || base_key<c->pending->key)) *row=&base[c->base_at++];
    else {
        if (have_base && base_key==c->pending->key) ++c->base_at;
        *row=&c->pending->row;c->pending=NULL;
    }
    return 0;
}

/* Endpoint arithmetic remains the same authority as batch preparation. */
uint32_t pgwt_accounting_live_arithmetic(bool ap,bool ac,uint64_t p0,uint64_t s0,
 bool bp,bool bc,uint64_t p1,uint64_t s1,uint64_t length,uint64_t *cpu,uint64_t *rq,uint64_t *asleep)
{
    pair a={0,p0,s0,ac},b={0,p1,s1,bc};
    unsigned bits=0;
    PGWT_LIFE_WORK(0, 1);
    if (!ap || !bp) bits|=1u<<2;
    if ((ap && ac) || (bp && bc)) bits|=1u<<3;
    bits|=arithmetic(ap ? &a:NULL,bp ? &b:NULL,length,rq,asleep);
    if (!bits) *cpu=length-*rq-*asleep;
    return bits;
}
static int live_change(number *target,number value,bool insert)
{
    PGWT_LIFE_WORK(0, 1);
    if (insert) return add(target,value);
    if (ncmp(*target,value)<0) return -4;
    *target=sub(*target,value);
    return 0;
}
static int live_apply_item(live_state *s,const pgwt_a_item *item,pgwt_a_window window,bool insert)
{
    if (item->tag==PGWT_A_SEGMENT) {
        uint64_t l=hi(item->value.segment.s,window.l),r=lo(item->value.segment.e,window.r);
        if (l>=r) return 0;
        live_row *row=NULL;TRY(live_writable(s,item->value.segment.row,&row));
        uint32_t bits=item->value.segment.reasons&8191u;
        if (r-l<item->value.segment.e-item->value.segment.s) bits|=1u<<9;
        figures delta;
        memset(&delta,0,sizeof(delta));
        TRY(contribution(&delta,r-l,bits,item));
        TRY(live_change(&row->f.f.length,delta.length,insert));
        TRY(live_change(&row->f.f.split,delta.split,insert));
        TRY(live_change(&row->f.f.cpu,delta.cpu,insert));
        TRY(live_change(&row->f.f.rq,delta.rq,insert));
        TRY(live_change(&row->f.f.asleep,delta.asleep,insert));
        for (unsigned i=0;i<10;++i) {
            PGWT_LIFE_WORK(0, 1);
            TRY(live_change(&row->f.f.reason[i],delta.reason[i],insert));
        }
        if (item->value.segment.reasons&(1u<<13)) TRY(live_change(&row->f.final,num(r-l),insert));
        for (unsigned i=0;i<3;++i) {
            PGWT_LIFE_WORK(0, 1);
            if (bits&(1u<<(10+i))) TRY(live_change(&row->f.extra[i],num(1),insert));
        }
        if (eq(item->value.segment.row.class_name,"pending")) {
            int label=eq(item->value.segment.row.cause,"NO_RECORD_SINCE_H") ? 0:
                eq(item->value.segment.row.cause,"OPEN_STORE_FRAGMENT") ? 1:-1;
            if (label<0) return -4;
            TRY(live_change(&s->label_count[label],num(1),insert));
        }
        s->labels=(!zero(s->label_count[0]) ? 1u:0u)|(!zero(s->label_count[1]) ? 2u:0u);
    } else if (item->tag==PGWT_A_COUNT) {
        uint64_t t=item->value.count.stamp;
        if (t<window.l || t>=window.r || t>s->life.value.life.b) return 0;
        int category=-1;
        for (unsigned i=0;i<6;++i) {
            PGWT_LIFE_WORK(0, 1);
            if (eq(item->value.count.category,categories[i])) category=(int)i;
        }
        if (category < 0) return -4;
        if (category==4) return 0;
        live_row *row=NULL;
        if (category<2) {
            TRY(live_writable(s,(pgwt_a_row){classes[0],NULL,item->value.count.word},&row));
        }
        for (unsigned final=0;final<2;++final) {
            PGWT_LIFE_WORK(0, 1);
            if (final && !item->raw_ordinal.present) continue;
            TRY(live_change(&s->counts[final][category],num(1),insert));
            if (row) TRY(live_change(&row->counts[final][category],num(1),insert));
        }
    }
    return 0;
}
static int live_build_inner(live_state *s,pgwt_a_cursor *cursor)
{
    query *q=&s->print;
    TRY(cursor->rewind(cursor->ctx));
    bool eof=false,found=false;
    for (;;) {
        PGWT_LIFE_WORK(0, 1);
        TRY(cursor->next(cursor->ctx,&q->item,&eof));
        if (eof) break;
        if (q->item.tag==PGWT_A_LIFE) {
            if (found) return -4;
            found=true;
            s->life=q->item;
        } else if (q->item.tag==PGWT_A_ROW && !q->item.value.row.cause) {
            live_row row;
            memset(&row,0,sizeof(row));
            row.key=q->item.value.row;
            TRY(canonical_row(&row.key));
            TRY(push(&s->memory,&s->rows,&row));
        }
    }
    if (!found) return -4;
    live_row pending;
    memset(&pending,0,sizeof(pending));
    pending.key.class_name="pending";
    TRY(push(&s->memory,&s->rows,&pending));
    TRY(cursor->rewind(cursor->ctx));
    for (;;) {
        PGWT_LIFE_WORK(0, 1);
        TRY(cursor->next(cursor->ctx,&q->item,&eof));
        if (eof) break;
        TRY(live_apply_item(s,&q->item,q->window,true));
    }
    return 0;
}
int pgwt_accounting_live_build(pgwt_a_cursor *cursor,pgwt_a_window window,
 const pgwt_accounting_memory *memory,void **out)
{
    if (out) *out=NULL;
    if (!out || !memory_ok(memory) || !cursor || !cursor->rewind || !cursor->next ||
        !window.valid || window.l>=window.r) return -4;
    live_state *s=NULL;
    TRY(memory->alloc(memory->ctx,sizeof(*s),(void **)&s));
    if (!s) return -2;
    memset(s,0,sizeof(*s));
    s->memory=*memory;
    s->print.memory=&s->memory;
    s->print.window=window;
    s->rows.width=sizeof(live_row);s->leases=1;
    int rc=live_build_inner(s,cursor);
    if (!rc) rc=memory->alloc(memory->ctx,sizeof(*s->base),(void **)&s->base);
    if (!rc && !s->base) rc=-2;
    if (!rc) { memset(s->base,0,sizeof(*s->base));s->base->leases=1;s->base->rows=s->rows; }
    if (rc) {
        release(memory,&s->rows);
        memory->release(memory->ctx,s,sizeof(*s));
        return rc;
    }
    *out=s;
    return 0;
}
void pgwt_accounting_live_close(void *state)
{
    live_state *s=state;
    if (!s || --s->leases) return;
    pgwt_accounting_memory memory=s->memory;
    live_node_release(s,s->root);
    if (s->base) {
        if (!--s->base->leases) {
            release(&memory,&s->base->rows);memory.release(memory.ctx,s->base,sizeof(*s->base));
        }
    } else release(&memory,&s->rows);
    memory.release(memory.ctx,s,sizeof(*s));
}
int pgwt_accounting_live_retain(void *state)
{
    live_state *s=state;if (!s) return 0;
    if (s->leases==SIZE_MAX) return -4;
    ++s->leases;return 0;
}
int pgwt_accounting_live_clone(void *state,pgwt_a_window window,
 const pgwt_accounting_memory *memory,void **out)
{
    if (out) *out=NULL;
    if (!state || !out || !memory_ok(memory) || !window.valid || window.l>=window.r) return -4;
    live_state *old=state,*s=NULL;
    if (!old->base || old->base->leases==SIZE_MAX || (old->root && old->root->leases==SIZE_MAX)) return -4;
    TRY(memory->alloc(memory->ctx,sizeof(*s),(void **)&s));if (!s) return -2;
    *s=*old;s->leases=1;s->memory=*memory;s->print.memory=&s->memory;s->print.window=window;
    ++s->base->leases;if (s->root) ++s->root->leases;
    *out=s;return 0;
}
int pgwt_accounting_live_adjust(void *state,pgwt_a_cursor *cursor,pgwt_a_window clip,bool insert)
{
    live_state *s=state;
    if (!s || !cursor || !cursor->rewind || !cursor->next) return -4;
    TRY(cursor->rewind(cursor->ctx));
    bool eof=false;
    for (;;) {
        PGWT_LIFE_WORK(0, 1);
        TRY(cursor->next(cursor->ctx,&s->print.item,&eof));
        if (eof) return 0;
        if (insert && s->print.item.tag==PGWT_A_LIFE) s->life=s->print.item;
        TRY(live_apply_item(s,&s->print.item,clip,insert));
    }
}
int pgwt_accounting_live_catalog(void *state,pgwt_a_cursor *cursor)
{
    live_state *s=state;if (!s || !cursor) return -4;
    TRY(cursor->rewind(cursor->ctx));bool eof=false;
    for (;;) {
        pgwt_a_item item;TRY(cursor->next(cursor->ctx,&item,&eof));if (eof) return 0;
        if (item.tag!=PGWT_A_ROW || item.value.row.cause || live_find(s,item.value.row)) continue;
        live_row row;memset(&row,0,sizeof(row));row.key=item.value.row;
        TRY(canonical_row(&row.key));live_row *inserted=NULL;
        TRY(live_edit_row(s,&s->root,live_key(row.key),&row,&inserted));++s->extra_rows;
    }
}
int pgwt_accounting_live_adjust_pair(void *first,void *second,pgwt_a_cursor *cursor,
 pgwt_a_window a,pgwt_a_window b,bool insert)
{
    live_state *left=first,*right=second;
    if (!left || !cursor || !cursor->rewind || !cursor->next) return -4;
    TRY(cursor->rewind(cursor->ctx));bool eof=false;
    for (;;) {
        PGWT_LIFE_WORK(0,1);pgwt_a_item item;TRY(cursor->next(cursor->ctx,&item,&eof));if (eof) return 0;
        TRY(live_apply_item(left,&item,a,insert));
        if (right && right!=left) TRY(live_apply_item(right,&item,b,insert));
    }
}
int pgwt_accounting_live_reclip(void *state,pgwt_a_cursor *cursor,pgwt_a_window before,pgwt_a_window after)
{
    live_state *s=state;if (!s || !cursor || !cursor->rewind || !cursor->next) return -4;
    TRY(cursor->rewind(cursor->ctx));bool eof=false;
    for (;;) {
        PGWT_LIFE_WORK(0,1);pgwt_a_item item;TRY(cursor->next(cursor->ctx,&item,&eof));if (eof) return 0;
        TRY(live_apply_item(s,&item,before,false));TRY(live_apply_item(s,&item,after,true));
    }
}
int pgwt_accounting_live_context(void *state,const pgwt_a_item *life)
{
    if (!state || !life || life->tag!=PGWT_A_LIFE) return -4;
    PGWT_LIFE_WORK(0, 1);
    ((live_state *)state)->life=*life;
    return 0;
}
void pgwt_accounting_live_family(void *state,uint64_t family)
{ if (state) ((live_state *)state)->base->family=family; }
static int live_checkpoint_row(const live_row *source,const pgwt_a_json *bytes)
{
    struct {
        uint32_t category,word;bool known;live_figures figures;number counts[2][2];
    } row;
    memset(&row,0,sizeof(row));row.category=(uint32_t)live_class(source->key.class_name);
    row.word=source->key.word.value;row.known=source->key.word.known;row.figures=source->f;
    memcpy(row.counts,source->counts,sizeof(row.counts));
    return bytes->write(bytes->ctx,(const unsigned char *)&row,sizeof(row));
}
static int live_checkpoint_nodes(live_node *node,const pgwt_a_json *bytes)
{
    if (!node || node->written) return 0;
    PGWT_LIFE_WORK(0,1);
    TRY(live_checkpoint_nodes(node->left,bytes));TRY(live_checkpoint_nodes(node->right,bytes));
    uint64_t header[3]={node->id,node->left ? node->left->id:0,node->right ? node->right->id:0};
    TRY(bytes->write(bytes->ctx,(const unsigned char *)header,sizeof(header)));
    TRY(live_checkpoint_row(&node->row,bytes));node->written=true;return 0;
}
int pgwt_accounting_live_checkpoint(void *state,const pgwt_a_json *bytes)
{
    live_state *s=state;
    if (!s || !bytes || !bytes->write) return -4;
    struct {
        uint64_t magic,l,r,index,b,rows,family,root,base_rows;
        bool base_present;
        uint32_t pid,labels;
        pgwt_waits_optional a;
        bool exit;
        number counts[2][6];
        number label_count[2];
    } header;
    memset(&header,0,sizeof(header));
    header.magic=UINT64_C(0x5047575441434331);
    header.l=s->print.window.l;
    header.r=s->print.window.r;
    header.index=s->life.value.life.input.lifetime_index;
    header.b=s->life.value.life.b;
    header.rows=s->rows.n+s->extra_rows;header.family=s->base->family;
    header.root=s->root ? s->root->id:0;header.base_rows=s->rows.n;header.base_present=!s->base->written;
    header.pid=s->life.value.life.input.pid;
    header.labels=s->labels;
    header.a=s->life.value.life.a;
    header.exit=s->life.value.life.ends_at_exit;
    memcpy(header.counts,s->counts,sizeof(header.counts));
    memcpy(header.label_count,s->label_count,sizeof(header.label_count));
    TRY(bytes->write(bytes->ctx,(const unsigned char *)&header,sizeof(header)));
    if (!s->base->written) {
        live_row *rows=s->rows.p;
        for (size_t i=0;i<s->rows.n;++i) { PGWT_LIFE_WORK(0,1);TRY(live_checkpoint_row(&rows[i],bytes)); }
        s->base->written=true;
    }
    return live_checkpoint_nodes(s->root,bytes);
}

static uint32_t live_wake(const pgwt_a_wake *wake)
{
    uint32_t bits=0;
    PGWT_LIFE_WORK(0, 1);
    if (eq(wake->state,"absent")) bits|=1u<<6;
    if (eq(wake->state,"multiple")) bits|=1u<<7;
    if (wake->downward_bias) bits|=1u<<8;
    return bits;
}
static int live_reason_json(query *q,const live_figures *f)
{
    bool first=true;
    TRY(text(q,"["));
    for (unsigned j=0;j<13;++j) {
        PGWT_LIFE_WORK(0, 1);
        unsigned i=j<3 ? j+10:reason_order[j-3];
        number value=i<10 ? f->f.reason[i]:f->extra[i-10];
        if (zero(value)) continue;
        if (!first) TRY(text(q,","));
        first=false;
        TRY(string(q,i<10 ? reasons[i]:live_extra[i-10]));
    }
    return text(q,"]");
}
static void live_apply_wake(live_figures *f,const pgwt_a_wake *wake)
{
    uint32_t bits=live_wake(wake);
    if (!bits || zero(f->f.length)) return;
    for (unsigned i=6;i<9;++i) {
        PGWT_LIFE_WORK(0, 1);
        if (bits&(1u<<i)) f->f.reason[i]=num(1);
    }
    f->f.split=num(0);
    f->f.cpu=f->f.rq=f->f.asleep=num(0);
}
static int live_scheduler(query *q,const live_figures *source,const pgwt_a_wake *wake)
{
    live_figures f=*source;
    live_apply_wake(&f,wake);
    TRY(text(q,"{\"split_ns\":"));
    TRY(integer(q,f.f.split));
    TRY(text(q,",\"not_split_ns\":"));
    TRY(integer(q,sub(f.f.length,f.f.split)));
    TRY(text(q,",\"measured\":"));
    TRY(triple(q,&f.f,!zero(f.f.split) || zero(f.f.length)));
    TRY(text(q,",\"total\":"));
    TRY(triple(q,&f.f,ncmp(f.f.length,f.f.split)==0));
    TRY(text(q,",\"reasons\":"));
    TRY(live_reason_json(q,&f));
    return text(q,"}");
}
static int live_counts_json(query *q,const number *counts,unsigned n)
{
    TRY(text(q,"{"));
    for (unsigned i=0;i<n;++i) {
        PGWT_LIFE_WORK(0, 1);
        if (i) TRY(text(q,","));
        TRY(string(q,categories[i]));
        TRY(text(q,":"));
        TRY(integer(q,counts[i]));
    }
    return text(q,"}");
}
static int live_pair_json(query *q,const number *observed,const number *final,unsigned n)
{
    TRY(text(q,"{\"observed\":"));
    TRY(live_counts_json(q,observed,n));
    TRY(text(q,",\"final\":"));
    TRY(live_counts_json(q,final,n));
    return text(q,"}");
}
int pgwt_accounting_live_render(void *state,const pgwt_a_wake *wake,const pgwt_a_json *json)
{
    live_state *s=state;
    if (!s || !wake || !json || !json->write) return -4;
    query *q=&s->print;
    q->json=json;
    const pgwt_a_item *life=&s->life;
    TRY(formatted(q,"{\"pid\":%" PRIu32 ",\"lifetime_index\":%" PRIu64 ",\"coverage\":{\"start_ns\":",
        life->value.life.input.pid,life->value.life.input.lifetime_index));
    if (life->value.life.a.present) TRY(integer(q,num(life->value.life.a.value)));
    else TRY(text(q,"null"));
    TRY(formatted(q,",\"end_ns\":%" PRIu64 ",\"end_kind\":\"%s\",\"window_ns\":",
        life->value.life.b,life->value.life.ends_at_exit ? "exit":"checkpoint"));
    uint64_t l=life->value.life.a.present ? hi(life->value.life.a.value,q->window.l):0;
    uint64_t r=lo(life->value.life.b,q->window.r);
    uint64_t length=life->value.life.a.present && l<r ? r-l:0;
    TRY(integer(q,num(length)));
    TRY(text(q,",\"outside_envelope_ns\":"));
    TRY(integer(q,num(q->window.r-q->window.l-length)));
    TRY(text(q,",\"reason\":"));
    TRY(string(q,life->value.life.a.present ? NULL:"NO_ACCOUNTING_EVIDENCE"));
    TRY(text(q,"},\"labels\":["));
    if (s->labels&1) TRY(string(q,"NO_RECORD_SINCE_H"));
    if (s->labels==3) TRY(text(q,","));
    if (s->labels&2) TRY(string(q,"OPEN_STORE_FRAGMENT"));
    TRY(text(q,"],\"rows\":["));
    live_rows_cursor cursor={0};cursor.state=s;cursor.next=s->root;
    for (size_t i=0;;++i) {
        live_row *row=NULL;bool eof;TRY(live_rows_next(&cursor,&row,&eof));if (eof) break;
        if (i) TRY(text(q,","));
        TRY(text(q,"{\"class\":"));
        TRY(string(q,row->key.class_name));
        TRY(text(q,",\"word\":"));
        TRY(word_json(q,row->key.word));
        TRY(text(q,",\"ns\":"));
        TRY(integer(q,row->f.f.length));
        TRY(text(q,",\"final_ns\":"));
        TRY(integer(q,row->f.final));
        TRY(text(q,",\"scheduler\":"));
        TRY(live_scheduler(q,&row->f,wake));
        TRY(text(q,",\"counts\":"));
        if (eq(row->key.class_name,classes[0])) TRY(live_pair_json(q,row->counts[0],row->counts[1],2));
        else TRY(text(q,"null"));
        TRY(text(q,"}"));
    }
    TRY(text(q,"],\"counts\":"));
    TRY(live_pair_json(q,s->counts[0],s->counts[1],6));
    return text(q,"}");
}
int pgwt_accounting_live_segments(pgwt_a_cursor *cursor,pgwt_a_window window,const pgwt_a_wake *wake,
 const pgwt_accounting_memory *memory,const pgwt_a_json *json)
{
    if (!cursor || !cursor->rewind || !cursor->next || !memory_ok(memory) || !wake || !json || !json->write) return -4;
    query *q=NULL;
    TRY(memory->alloc(memory->ctx,sizeof(*q),(void **)&q));
    if (!q) return -2;
    memset(q,0,sizeof(*q));
    q->json=json;
    q->window=window;
    int rc=cursor->rewind(cursor->ctx);
    if (!rc) rc=text(q,"[");
    bool eof=false,first=true;
    while (!rc) {
        PGWT_LIFE_WORK(0, 1);
        rc=cursor->next(cursor->ctx,&q->item,&eof);
        if (rc || eof) break;
        pgwt_a_item *item=&q->item;
        if (item->tag!=PGWT_A_SEGMENT) continue;
        uint64_t l=hi(item->value.segment.s,window.l),r=lo(item->value.segment.e,window.r);
        if (l>=r) continue;
        uint32_t bits=(item->value.segment.reasons&8191u)|live_wake(wake);
        if (r-l<item->value.segment.e-item->value.segment.s) bits|=1u<<9;
        if (!first) rc=text(q,",");
        first=false;
        if (!rc) rc=formatted(q,"{\"start_ns\":%" PRIu64 ",\"end_ns\":%" PRIu64
            ",\"clipped_start_ns\":%" PRIu64 ",\"clipped_end_ns\":%" PRIu64 ",\"class\":",
            item->value.segment.s,item->value.segment.e,l,r);
        if (!rc) rc=string(q,item->value.segment.row.class_name);
        if (!rc) rc=text(q,",\"word\":");
        if (!rc) rc=word_json(q,item->value.segment.row.word);
        if (!rc) rc=text(q,",\"cause\":");
        if (!rc) rc=string(q,item->value.segment.row.cause);
        if (!rc) rc=formatted(q,",\"final\":%s,\"split\":",item->value.segment.reasons&(1u<<13) ? "true":"false");
        live_figures f;
        memset(&f,0,sizeof(f));
        f.f.cpu=num(item->value.segment.cpu);
        f.f.rq=num(item->value.segment.rq);
        f.f.asleep=num(item->value.segment.asleep);
        if (!rc) rc=bits ? text(q,"null"):triple(q,&f.f,true);
        if (!rc) rc=text(q,",\"split_reasons\":");
        for (unsigned i=0;i<13;++i) {
            PGWT_LIFE_WORK(0, 1);
            if (bits&(1u<<i)) {
                if (i<10) f.f.reason[i]=num(1);
                else f.extra[i-10]=num(1);
            }
        }
        if (!rc) rc=live_reason_json(q,&f);
        if (!rc) rc=text(q,"}");
    }
    if (!rc) rc=text(q,"]");
    memory->release(memory->ctx,q,sizeof(*q));
    return rc;
}
#undef TRY
#undef CMP

#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
#define AE_TRY(x) do { int status_=(x); if (status_) return status_; } while (0)
#define AE_CMP(a,b) (((a)>(b))-((a)<(b)))

/* Private, call-scoped disk tables. No table has a resident history index.
 * Sort comparisons use aligned copies: pure_sort payloads are byte aligned.
 * The reservation covers scalar call frames and sort-copy temporaries. */
static int ae_disk(ae_prepare *p,const char *op,int error)
{
    if (p->env->disk_error) p->env->disk_error(p->env->diagnostic_ctx,op,error);
    return -3;
}
static int ae_seen(ae_prepare *p,unsigned family)
{
    if (p->copying) return 0;
    if (p->families[family]==UINT64_MAX) return -4;
    ++p->families[family];
#ifdef PGWT_A_EXTERNAL_TEST
    if (pgwt_a_external_retain==family+1 && !(p->retained++%4096)) {
        ae_retention *v=NULL;
        AE_TRY(p->env->config->memory.alloc(p->env->config->memory.ctx,sizeof(*v),(void **)&v));
        if (!v) return -2;
        v->next=p->retention;p->retention=v;
    }
#endif
    return 0;
}
static int ae_position(ae_prepare *,ae_tape *,uint64_t,unsigned);
static int ae_flush(ae_prepare *,ae_tape *);
static int ae_drop(ae_prepare *p,ae_tape *t)
{
    int rc=0;
    if (t->file) {
        rc=ae_flush(p,t);
        if (fflush(t->file)) { int flushed=ae_disk(p,"P6.fflush",errno);if (!rc) rc=flushed; }
        if (fclose(t->file)) { int closed=ae_disk(p,"P6.fclose",errno);if (!rc) rc=closed; }
        t->file=NULL;
    }
    if (t->owned) {
        if (remove(t->path)) {
            int saved=errno;rc=ae_disk(p,"P6.remove",saved);
            /* Retry a transient cleanup failure, but retain the first error.
             * Persistent failure leaves this exact mkstemp path on disk. */
            if (remove(t->path)) (void)ae_disk(p,"P6.remove",errno);
        }
        t->owned=false;
    }
    if (t->path) p->env->config->memory.release(p->env->config->memory.ctx,t->path,t->path_bytes);
    t->path=NULL;t->count=0;t->position=0;t->direction=0;t->pending_count=0;
    return rc;
}
static int ae_open(ae_prepare *p,ae_tape *t)
{
    const char *directory=p->env->config->scratch_dir;
    size_t n=strlen(directory);
    if (n>SIZE_MAX-32) return -4;
    t->path_bytes=n+32;
    AE_TRY(p->env->config->memory.alloc(p->env->config->memory.ctx,t->path_bytes,(void **)&t->path));
    if (!t->path) return -2;
    int printed=snprintf(t->path,t->path_bytes,"%s/pgwt-a-XXXXXX",directory);
    if (printed<0 || (size_t)printed>=t->path_bytes) return -4;
    int fd=mkstemp(t->path);
    if (fd<0) return ae_disk(p,"P6.mkstemp",errno);
    t->owned=true;t->file=fdopen(fd,"w+b");
    if (!t->file) {
        int saved=errno;
        int rc=ae_disk(p,"P6.fdopen",saved);
        if (close(fd)) (void)ae_disk(p,"P6.close",errno);
        return rc;
    }
    if (setvbuf(t->file,(char *)t->buffer,_IOFBF,sizeof(t->buffer)))
        return ae_disk(p,"P6.setvbuf",errno);
    return 0;
}
static int ae_position(ae_prepare *p,ae_tape *t,uint64_t rank,unsigned direction)
{
    if (!t->width || rank>UINT64_MAX/t->width) return -4;
    uint64_t bytes=rank*t->width;off_t offset=(off_t)bytes;
    if (offset<0 || (uint64_t)offset!=bytes) return -4;
    if (t->position!=rank || t->direction!=direction) {
        if (fseeko(t->file,offset,SEEK_SET)) return ae_disk(p,"P6.fseeko",errno);
        t->position=rank;t->direction=direction;
    }
    return 0;
}
/* Appends share a fixed, charged write-behind block. Reads and overwrites
 * flush it before touching the backing file; cleanup includes its failures. */
static int ae_flush(ae_prepare *p,ae_tape *t)
{
    if (!t->pending_count) return 0;
    AE_TRY(ae_position(p,t,t->pending_begin,2));
    if (fwrite(t->pending,t->width,t->pending_count,t->file)!=t->pending_count)
        return ae_disk(p,"P6.fwrite",errno);
    t->position+=t->pending_count;t->pending_count=0;return 0;
}
static int ae_read(ae_prepare *p,unsigned family,uint64_t rank,void *value)
{
    ae_tape *t=&p->tapes[family];
    if (rank>=t->count || !t->file) return -4;
    AE_TRY(ae_flush(p,t));AE_TRY(ae_position(p,t,rank,1));
    if (fread(value,t->width,1,t->file)!=1) return ae_disk(p,"P6.fread",errno);
    ++t->position;return 0;
}
static int ae_write(ae_prepare *p,unsigned family,uint64_t rank,const void *value)
{
    ae_tape *t=&p->tapes[family];
    if (rank>t->count || rank==UINT64_MAX || !t->width || t->width>sizeof(t->pending)) return -4;
    if (rank+1>UINT64_MAX/t->width) return -4;
    uint64_t end=(rank+1)*t->width;off_t checked=(off_t)end;
    if (checked<0 || (uint64_t)checked!=end) return -4;
    if (!t->file) AE_TRY(ae_open(p,t));
    if (rank==t->count) {
        if (t->pending_count==sizeof(t->pending)/t->width) AE_TRY(ae_flush(p,t));
        if (!t->pending_count) t->pending_begin=rank;
        memcpy(t->pending+t->pending_count*t->width,value,t->width);
        ++t->pending_count;++t->count;return ae_seen(p,family);
    }
    AE_TRY(ae_flush(p,t));AE_TRY(ae_position(p,t,rank,2));
    if (fwrite(value,t->width,1,t->file)!=1) return ae_disk(p,"P6.fwrite",errno);
    ++t->position;return 0;
}
static int ae_append(ae_prepare *p,unsigned family,const void *value)
{ return ae_write(p,family,p->tapes[family].count,value); }
static int ae_order(const void *a,const void *b,void *ctx)
{
    unsigned family=*(const unsigned *)ctx;ae_value x,y;
    size_t width=sizeof(uint64_t);
    switch (family) {
    case AE_SEQUENCE:case AE_RAW_START:width=sizeof(ae_raw);break;
    case AE_LOSS61:case AE_LOSS68:case AE_UNION:width=sizeof(interval);break;
    case AE_SNAPSHOT:width=sizeof(snapshot);break;
    case AE_EVENT:width=sizeof(ae_event);break;
    case AE_COUNT:width=sizeof(count);break;
    case AE_ROW:width=sizeof(pgwt_a_row);break;
    default:break;
    }
    memcpy(&x,a,width);memcpy(&y,b,width);
    if (family==AE_SEQUENCE) return seqcmp(&x.r.value,&y.r.value,NULL);
    if (family==AE_RAW_START) {
        return raw_start_cmp(&x.r,&y.r,NULL);
    }
    if (family==AE_LOSS61 || family==AE_LOSS68 || family==AE_UNION)
        return intervalcmp(&x.i,&y.i,NULL);
    if (family==AE_SNAPSHOT) return snapcmp(&x.snap,&y.snap,NULL);
    if (family==AE_EVENT) {
        event l={x.event_value.t,(size_t)x.event_value.index,x.event_value.type,x.event_value.roles};
        event r={y.event_value.t,(size_t)y.event_value.index,y.event_value.type,y.event_value.roles};
        return eventcmp(&l,&r,NULL);
    }
    if (family==AE_COUNT) return countcmp(&x.count_value,&y.count_value,NULL);
    if (family==AE_ROW) return rowcmp(&x.row,&y.row,NULL);
    return AE_CMP(x.u,y.u);
}
static int ae_sorted(ae_prepare *p,unsigned family)
{
    ae_tape *t=&p->tapes[family];const pgwt_life_config *c=p->env->config;
    pgwt_sort_config config={t->width,c->buffer_bytes,c->fan_in,c->scratch_dir,
        {c->memory.ctx,c->memory.alloc,c->memory.release},ae_order,&family};
#ifdef PGWT_A_EXTERNAL_TEST
    pgwt_a_external_sort_family(ae_names[family]);
#endif
    _Static_assert(PGWT_LB_FITS(ae_value), "external buffer must fit ae_value");
    int rc=pgwt_sort_open(&config,&p->sorter);
    ae_value value;
    for (uint64_t i=0;!rc && i<t->count;++i) {
        rc=ae_read(p,family,i,&value);
        if (!rc) rc=pgwt_sort_push(p->sorter,&value);
    }
    if (!rc) rc=pgwt_sort_finish(p->sorter);
    /* The original tape is no longer needed. Reuse its charged path/buffer
     * descriptor after closing it; no history-sized sort manifest in RAM. */
    if (!rc) rc=ae_drop(p,t);
    bool eof=false;
    while (!rc) {
        rc=pgwt_sort_next(p->sorter,&value,&eof);
        if (rc || eof) break;
        /* Sorting is not an additional logical family record. */
        p->copying=true;rc=ae_append(p,family,&value);p->copying=false;
    }
    if (p->sorter) { int closed=pgwt_sort_close(p->sorter);p->sorter=NULL;if (!rc) rc=closed; }
    return rc;
}
static int ae_sequence(ae_prepare *p,uint32_t seq,ae_raw *out)
{
    /* A fixed read-through block accelerates local provenance episodes.
     * Sequence records are immutable after their uniqueness check. */
    if (p->sequence_cached && seq>=p->sequence_cache[0].value.r.seq &&
        seq<=p->sequence_cache[p->sequence_cached-1].value.r.seq) {
        size_t left=0,right=p->sequence_cached;
        while (left<right) {
            size_t mid=left+(right-left)/2;
            if (p->sequence_cache[mid].value.r.seq<seq) left=mid+1;else right=mid;
        }
        if (left==p->sequence_cached || p->sequence_cache[left].value.r.seq!=seq) return -4;
        *out=p->sequence_cache[left];return 0;
    }
    uint64_t left=0,right=p->tapes[AE_SEQUENCE].count;
    while (left<right) {
        uint64_t mid=left+(right-left)/2;AE_TRY(ae_read(p,AE_SEQUENCE,mid,out));
        if (out->value.r.seq<seq) left=mid+1;else right=mid;
    }
    if (left==p->tapes[AE_SEQUENCE].count) return -4;
    AE_TRY(ae_read(p,AE_SEQUENCE,left,out));if (out->value.r.seq!=seq) return -4;
    uint64_t begin=left-left%64,available=p->tapes[AE_SEQUENCE].count-begin;
    p->sequence_cached=available<64 ? (size_t)available:64;
    for (size_t i=0;i<p->sequence_cached;++i)
        AE_TRY(ae_read(p,AE_SEQUENCE,begin+i,&p->sequence_cache[i]));
    return 0;
}
static int ae_word_index(ae_prepare *p,pgwt_a_word word,uint64_t *out)
{
    uint64_t value=word.known ? (uint64_t)word.value+1:0,left=0,right=p->tapes[AE_WORD].count;
    while (left<right) {
        uint64_t mid=left+(right-left)/2,w;AE_TRY(ae_read(p,AE_WORD,mid,&w));
        if (w<value) left=mid+1;else right=mid;
    }
    if (left==p->tapes[AE_WORD].count) return -4;
    *out=left;return 0;
}

int pgwt_accounting_prepare_external(const pgwt_b_env *env,const pgwt_waits_input *in,
    pgwt_waits_cursor *cursor,const pgwt_a_waits *feed,const pgwt_a_sink *sink,pgwt_waits_result *out)
{
    bool active=false;uint64_t boundary=0;
    int admitted=prepare_admission(in,out,&active,&boundary);
    if (admitted || !active) return admitted;
    if (!env || !env->config || !memory_ok(&env->config->memory) || !env->config->scratch_dir ||
        !prepare_callbacks(cursor,feed,sink)) return -4;
    const pgwt_accounting_memory *memory=&env->config->memory;
    void *previous_owner=NULL;pgwt_b_disk_report previous_report=NULL;
    if (env->disk_error) pgwt_sort_build_disk_scope(env->diagnostic_ctx,env->disk_error,&previous_owner,&previous_report);
    PGWT_REBUILD_PHASE("A_prepare",0,1);
    ae_prepare *p=NULL;int rc=memory->alloc(memory->ctx,sizeof(*p),(void **)&p);unsigned phase=0;
    if (!rc && !p) rc=-2;
    if (!rc) {
        memset(p,0,sizeof(*p));p->env=env;p->in=in;p->sink=sink;
        p->b=boundary;
        for (unsigned i=0;i<AE_FAMILIES;++i) p->tapes[i].width=sizeof(uint64_t);
        p->tapes[AE_RAW].width=p->tapes[AE_SEQUENCE].width=p->tapes[AE_RAW_START].width=sizeof(ae_raw);
        p->tapes[AE_LOSS61].width=p->tapes[AE_LOSS68].width=p->tapes[AE_MASK].width=p->tapes[AE_UNION].width=sizeof(interval);
        p->tapes[AE_SUPPORT].width=sizeof(support);p->tapes[AE_SNAPSHOT].width=sizeof(snapshot);
        p->tapes[AE_PAIR].width=sizeof(pair);p->tapes[AE_EVENT].width=sizeof(ae_event);
        p->tapes[AE_SEGMENT].width=sizeof(segment);p->tapes[AE_COUNT].width=sizeof(count);p->tapes[AE_ROW].width=sizeof(pgwt_a_row);
        rc=prepare_inner(external_raw_access(p),cursor,feed,true,true,&phase);
        if (p->sorter) { int closed=pgwt_sort_close(p->sorter);if (!rc) rc=closed; }
        for (unsigned i=0;i<AE_FAMILIES;++i) { int closed=ae_drop(p,&p->tapes[i]);if (!rc) rc=closed; }
#ifdef PGWT_A_EXTERNAL_TEST
        for (unsigned i=0;i<AE_FAMILIES;++i) pgwt_a_external_inventory(ae_names[i],p->families[i]);
        pgwt_a_external_active_peak(p->active_peak);
        while (p->retention) {
            ae_retention *v=p->retention;p->retention=v->next;memory->release(memory->ctx,v,sizeof(*v));
        }
#else
        (void)ae_names;
#endif
        memory->release(memory->ctx,p,sizeof(*p));
    }
    if (phase==0) { PGWT_REBUILD_PHASE("A_prepare",0,0); }
    else if (phase==1) { PGWT_REBUILD_PHASE("A_sweep",0,0); }
    else { PGWT_REBUILD_PHASE("A_tail",0,0); }
    if (env->disk_error) {
        void *ignored_owner;pgwt_b_disk_report ignored_report;
        pgwt_sort_build_disk_scope(previous_owner,previous_report,&ignored_owner,&ignored_report);
    }
    if (!rc) {
        *out=(pgwt_waits_result){in->upstream,in->source_token};
    }
    return rc;
}
#ifdef PGWT_A_EXTERNAL_TEST
/* Sparse offsets exercise the same checked tape accessors as the stage. */
int pgwt_a_external_test_offsets(const pgwt_b_env *env)
{
    const pgwt_accounting_memory *m=&env->config->memory;ae_prepare *p=NULL;
    int rc=m->alloc(m->ctx,sizeof(*p),(void **)&p);if (rc) return rc;if (!p) return -2;
    memset(p,0,sizeof(*p));p->env=env;p->tapes[AE_RAW].width=sizeof(uint64_t);
    uint64_t rank=(UINT64_C(1)<<32)/sizeof(uint64_t)+7,value=UINT64_C(0x5782fa6720eae761),read_back=0;
    p->tapes[AE_RAW].count=rank;
    rc=ae_write(p,AE_RAW,rank,&value);
    if (!rc) rc=ae_read(p,AE_RAW,rank,&read_back);
    if (!rc && read_back!=value) rc=-4;
    if (!rc && ae_position(p,&p->tapes[AE_RAW],UINT64_MAX,1)!=-4) rc=-4;
    if (!rc && ae_write(p,AE_RAW,UINT64_MAX,&value)!=-4) rc=-4;
    int closed=ae_drop(p,&p->tapes[AE_RAW]);if (!rc) rc=closed;
    m->release(m->ctx,p,sizeof(*p));return rc;
}
#endif

#endif
