/* pure-accounting-v1 r2. W decides ownership; this layer partitions its
 * original evidence and publishes only whole, reason-free scheduler segments.
 * No reference implementation is linked or included here. */
#include "pure_accounting.h"
#include <inttypes.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>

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
static void unique_rows(vector *v)
{
    PGWT_REBUILD_SORT("A.rowcmp:v", (v)->n, (v)->width, (v)->n ? 1 : 0, 0);sort(v,rowcmp,NULL);size_t n=0;pgwt_a_row *p=v->p;
    for (size_t i=0;i<v->n;++i) { VISIT(0);if (!n || rowcmp(&p[i],&p[n-1],NULL)) p[n++]=p[i]; }
    v->n=n;
}
typedef struct { pgwt_stream_record r;uint64_t ordinal;bool conflict; } raw;
typedef struct {
    uint64_t s,e,observation,ordinal;pgwt_a_word word;
    size_t word_index;int cause;bool named,uncertain,unclassified,from_w,active;
} support;
typedef struct { uint64_t s,e,ordinal; } interval;
typedef struct { uint64_t t,p,s; } snapshot;
typedef struct { uint64_t t,p,s;bool conflict; } pair;
typedef struct { uint64_t t;size_t index;unsigned type,roles; } event;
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
static int seqcmp(const void *a,const void *b,void *ctx)
{
    const raw *p=((prepare *)ctx)->raws.p;
    return CMP(p[*(const size_t *)a].r.seq,p[*(const size_t *)b].r.seq);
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
static void union_intervals(vector *v)
{
    PGWT_REBUILD_SORT("A.intervalcmp:v", (v)->n, (v)->width, (v)->n ? 1 : 0, 0);sort(v,intervalcmp,NULL);interval *p=v->p;size_t n=0;
    for (size_t i=0;i<v->n;++i) {
        VISIT(0);if (p[i].s>=p[i].e) continue;
        if (n && p[i].s<=p[n-1].e) p[n-1].e=hi(p[n-1].e,p[i].e);
        else p[n++]=p[i];
    }
    v->n=n;
}
static bool masked(vector *v,uint64_t s,uint64_t e)
{
    if (s>=e) return false;
    interval *p=v->p;size_t l=0,r=v->n;
    while (l<r) { size_t mid=l+(r-l)/2;VISIT(0);if (p[mid].e<=s) l=mid+1;else r=mid; }
    VISIT(0);return l<v->n && p[l].s<e;
}
static bool inside(vector *v,uint64_t t)
{
    interval *p=v->p;size_t l=0,r=v->n;
    while (l<r) { size_t mid=l+(r-l)/2;VISIT(0);if (p[mid].e<=t) l=mid+1;else r=mid; }
    VISIT(0);return l<v->n && p[l].s<=t;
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
static int read_raw(prepare *p,pgwt_waits_cursor *c)
{
    TRY(c->rewind(c->ctx));bool eof=false;
    for (;;) {
        raw v={0};TRY(c->next(c->ctx,&v.r,&v.ordinal,&eof));if (eof) break;
        VISIT(0);
        if (v.r.pid!=p->in->pid) return -4;
        TRY(push(p->m,&p->raws,&v));size_t i=p->raws.n-1;
        if (v.r.seq) TRY(push(p->m,&p->seqs,&i));
        if (evidence(v.r.kind)) {
            if (v.r.ts<=p->b && (!p->a.present || v.r.ts<p->a.value)) p->a=opt(v.r.ts);
            if (v.r.ts>p->b) p->quals|=1u<<2;
        }
        if (span(v.r.kind) && v.r.end>p->b) p->quals|=1u<<2;
        if (v.r.kind==61 || v.r.kind==68) {
            interval m={v.r.ts,v.r.end,v.ordinal};
            TRY(push(p->m,&p->masks,&m));
            TRY(push(p->m,v.r.kind==61 ? &p->loss61:&p->loss68,&m));
        }
    }
    PGWT_REBUILD_SORT("A.seqcmp:&p->seqs", (&p->seqs)->n, (&p->seqs)->width, (&p->seqs)->n ? 1 : 0, 0);sort(&p->seqs,seqcmp,p);raw *records=p->raws.p;size_t *idx=p->seqs.p;
    for (size_t i=1;i<p->seqs.n;++i) {
        VISIT(0);
        if (records[idx[i-1]].r.seq==records[idx[i]].r.seq) return -4;
    }
    union_intervals(&p->loss61);union_intervals(&p->loss68);
    for (size_t i=0;i<p->raws.n;++i) {
        VISIT(0);
        const pgwt_stream_record *r=&records[i].r;
        if (r->kind==1) {
            bool address=inside(&p->loss68,r->ts);
            if (address && !(r->flags&64)) p->quals|=1u<<0;
            if (!inside(&p->loss61,r->ts) && (!address || (r->flags&64)))
                TRY(push(p->m,&p->eligible,&r->ts));
        }
    }
    PGWT_REBUILD_SORT("A.u64cmp:&p->eligible", (&p->eligible)->n, (&p->eligible)->width, (&p->eligible)->n ? 1 : 0, 0);sort(&p->eligible,u64cmp,NULL);
    for (size_t i=0;i<p->raws.n;++i) {
        VISIT(0);
        const pgwt_stream_record *r=&records[i].r;
        if (r->kind!=60 || (r->val&255)!=4) continue;
        size_t l=0,h=p->eligible.n;uint64_t *stamps=p->eligible.p;
        while (l<h) { size_t mid=l+(h-l)/2;VISIT(0);if (stamps[mid]<r->ts) l=mid+1;else h=mid; }
        interval m={r->ts,l<p->eligible.n && stamps[l]<=p->b ? stamps[l]:p->b,records[i].ordinal};
        TRY(push(p->m,&p->masks,&m));
    }
    release(p->m,&p->loss61);release(p->m,&p->loss68);release(p->m,&p->eligible);
    return 0;
}

/* R07/R17-R20. Consume every borrowed W field/provenance before callback
 * return. In particular membership alone marks a raw 62/63 conflict: an
 * anchor need not overlap the store fragment whose source set contains it. */
static int observation(void *ctx,pgwt_waits_action action,const pgwt_waits_observation *o)
{
    prepare *p=ctx;
    if (action!=PGWT_WAITS_UPSERT || !o || !o->kind || !o->timing_source ||
        !o->ownership || !o->end_status || (!p->retained_sources && !o->source_seqs.read) ||
        (o->note_count && !o->notes) || (p->have_id && o->id<=p->last_id)) return -4;
    p->have_id=true;p->last_id=o->id;
    bool kernel=eq(o->timing_source,"kernel_call"),store=eq(o->timing_source,"store_probe");
    bool call_note=note(o,"call_overlap"),store_note=note(o,"store_call_overlap");
    if (call_note) p->quals|=1u<<1;
    if (store_note) p->quals|=1u<<5;
    pgwt_waits_optional interrupted=p->retained_interruption;uint32_t previous=0;
    for (uint64_t at=0;!p->retained_sources && at<o->source_seqs.count;) {
        size_t got=0;TRY(o->source_seqs.read(o->source_seqs.ctx,at,p->sources,64,&got));
        if (!got || got>64 || got>o->source_seqs.count-at) return -4;
        for (size_t j=0;j<got;++j) {
            VISIT(1);uint32_t seq=p->sources[j];if (seq<=previous) return -4;previous=seq;
            raw *r=by_seq(p,seq);if (!r) return -4;
            if (((kernel && call_note) || (store && store_note)) &&
                (r->r.kind==62 || r->r.kind==63)) r->conflict=true;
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
    TRY(push(p->m,&p->supports,&s));
    if (s.word.known) {
        pgwt_a_row row={classes[0],NULL,s.word};TRY(push(p->m,&p->rows,&row));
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
     * window or boundary filtering happens during preparation. */
    if (has_count) TRY(push(p->m,&p->counts,&c));
    pgwt_a_item item={0};item.tag=PGWT_A_OBSERVATION;item.id=p->observations;
    item.observation_id=opt(o->id);item.value.observation=*o;
    if (p->observations==UINT64_MAX) return -4;
    ++p->observations;return emit(p,&item);
}

static int raw_start_cmp(const void *a,const void *b,void *ctx)
{
    raw *r=((prepare *)ctx)->raws.p;size_t x=*(const size_t *)a,y=*(const size_t *)b;
    int c=CMP(r[x].r.ts,r[y].r.ts);return c ? c:CMP(x,y);
}
/* R07/R22 narrow fallback only: mark a raw call if an earlier positive span
 * extends across its start or the next positive span begins before its end.
 * This detects every participating raw-only interval without pairwise scans. */
static int raw_supports(prepare *p)
{
    raw *records=p->raws.p;
    for (size_t i=0;i<p->raws.n;++i) {
        VISIT(0);
        if ((records[i].r.kind==62 || records[i].r.kind==63) &&
            records[i].r.ts<records[i].r.end) TRY(push(p->m,&p->heap,&i));
    }
    PGWT_REBUILD_SORT("A.raw_start_cmp:&p->heap", (&p->heap)->n, (&p->heap)->width, (&p->heap)->n ? 1 : 0, 0);sort(&p->heap,raw_start_cmp,p);size_t *idx=p->heap.p;uint64_t furthest=0;
    for (size_t i=0;i<p->heap.n;++i) {
        raw *r=&records[idx[i]];VISIT(0);
        if (furthest>r->r.ts || (i+1<p->heap.n && records[idx[i+1]].r.ts<r->r.end)) {
            r->conflict=true;p->quals|=1u<<1;
        }
        furthest=hi(furthest,r->r.end);
    }
    p->heap.n=0;
    for (size_t i=0;i<p->raws.n;++i) {
        VISIT(0);
        if (records[i].r.kind!=62 && records[i].r.kind!=63) continue;
        support s={0};s.s=records[i].r.ts;s.e=records[i].r.end;s.ordinal=records[i].ordinal;
        s.uncertain=records[i].conflict;s.cause=s.uncertain ? 0:-1;
        TRY(push(p->m,&p->supports,&s));
    }
    idx=p->seqs.p;
    for (size_t i=0;i<p->seqs.n;++i) {
        VISIT(0);
        if (records[idx[i]].r.kind!=67) continue;
        raw *r=&records[idx[i]];support s={0};s.s=s.e=r->r.ts;
        if (i) { const pgwt_stream_record *prev=&records[idx[i-1]].r;s.s=span(prev->kind) ? prev->end:prev->ts; }
        s.ordinal=r->ordinal;s.uncertain=true;s.cause=2;TRY(push(p->m,&p->supports,&s));
    }
    return 0;
}
static int snapcmp(const void *a,const void *b,void *ctx)
{
    const snapshot *x=a,*y=b;(void)ctx;int c=CMP(x->t,y->t);if (c) return c;
    c=CMP(x->p,y->p);return c ? c:CMP(x->s,y->s);
}
static int add_snapshot(prepare *p,uint64_t t,uint64_t rq,uint64_t asleep)
{
    if (!p->a.present || t<p->a.value || t>p->b) return 0;
    snapshot s={t,rq,asleep};return push(p->m,&p->snapshots,&s);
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
static int collect_snapshots(prepare *p)
{
    raw *records=p->raws.p;
    for (size_t i=0;i<p->raws.n;++i) {
        VISIT(0);
        const pgwt_stream_record *r=&records[i].r;unsigned k=r->kind;
        if (k==20 || k==22 || k==53 || k==54 || k==62 || k==63 || k==66) {
            TRY(add_snapshot(p,r->ts,r->pre0,r->slp0));TRY(add_snapshot(p,r->end,r->pre1,r->slp1));
        } else if (k==1 || k==30 || k==31 || k==32 || k==50 || k==67)
            TRY(add_snapshot(p,r->ts,r->pre0,r->slp0));
        else if (k==68 && (r->val==1 || r->val==2)) TRY(add_snapshot(p,r->end,r->pre0,r->slp0));
    }
    PGWT_REBUILD_SORT("A.snapcmp:&p->snapshots", (&p->snapshots)->n, (&p->snapshots)->width, (&p->snapshots)->n ? 1 : 0, 0);sort(&p->snapshots,snapcmp,NULL);snapshot *s=p->snapshots.p;size_t n=0;
    for (size_t i=0;i<p->snapshots.n;++i) { VISIT(0);if (!n || snapcmp(&s[i],&s[n-1],NULL)) s[n++]=s[i]; }
    p->snapshots.n=n;
    for (size_t i=0;i<n;) {
        VISIT(0);
        size_t j=i+1;while (j<n && s[j].t==s[i].t) { VISIT(0);++j; }
        pair v={s[i].t,s[i].p,s[i].s,j-i>1};TRY(push(p->m,&p->pairs,&v));
        if (v.conflict) p->quals|=1u<<4;
        i=j;
    }
    pair *pairs=p->pairs.p;
    /* Conflicting stamps stay in the adjacency list (R13). */
    for (size_t i=1;i<p->pairs.n;++i) {
        VISIT(0);
        unsigned bits=arithmetic(&pairs[i-1],&pairs[i],pairs[i].t-pairs[i-1].t,NULL,NULL);
        if (bits&(1u<<4)) p->quals|=1u<<6;
        if (bits&(1u<<5)) p->quals|=1u<<3;
    }
    return 0;
}
static const pair *find_pair(prepare *p,uint64_t t)
{
    pair *v=p->pairs.p;size_t l=0,r=p->pairs.n;
    while (l<r) { size_t mid=l+(r-l)/2;VISIT(0);if (v[mid].t<t) l=mid+1;else r=mid; }
    VISIT(0);return l<p->pairs.n && v[l].t==t ? &v[l]:NULL;
}
static int eventcmp(const void *a,const void *b,void *ctx)
{
    const event *x=a,*y=b;(void)ctx;int c=CMP(x->t,y->t);if (c) return c;
    c=CMP(x->type,y->type);return c ? c:CMP(x->index,y->index);
}
static int add_event(prepare *p,uint64_t t,size_t index,unsigned type,unsigned roles)
{
    if (!p->a.present || t<p->a.value || t>p->b) return 0;
    event e={t,index,type,roles};return push(p->m,&p->events,&e);
}
static int endpoints(prepare *p,uint64_t s,uint64_t e,size_t idx,unsigned begin,unsigned end,unsigned role)
{
    if (!p->a.present) return 0;
    uint64_t a=p->a.value,b=p->b;
    if (hi(s,a)<lo(e,b)) {
        TRY(add_event(p,hi(s,a),idx,begin,s>=a ? role:0));
        TRY(add_event(p,lo(e,b),idx,end,e<=b ? role:0));
    } else {
        TRY(add_event(p,s,0,0,role));TRY(add_event(p,e,0,0,role));
    }
    return 0;
}
static int collect_events(prepare *p)
{
    if (!p->a.present) return 0;
    TRY(add_event(p,p->a.value,0,0,1));TRY(add_event(p,p->b,0,0,1));
    support *s=p->supports.p;
    for (size_t i=0;i<p->supports.n;++i) {
        VISIT(0);
        TRY(endpoints(p,s[i].s,s[i].e,i,2,1,2));
        uint64_t w=s[i].word.known ? (uint64_t)s[i].word.value+1:0;
        if (s[i].uncertain) TRY(push(p->m,&p->words,&w));
    }
    interval *m=p->masks.p;
    for (size_t i=0;i<p->masks.n;++i) { VISIT(0);TRY(endpoints(p,m[i].s,m[i].e,i,4,3,4)); }
    raw *r=p->raws.p;
    for (size_t i=0;i<p->raws.n;++i) { VISIT(0);if (barrier(&r[i].r)) TRY(add_event(p,r[i].r.ts,0,0,8)); }
    pair *sp=p->pairs.p;
    for (size_t i=0;i<p->pairs.n;++i) { VISIT(0);TRY(add_event(p,sp[i].t,0,0,16)); }
    PGWT_REBUILD_SORT("A.eventcmp:&p->events", (&p->events)->n, (&p->events)->width, (&p->events)->n ? 1 : 0, 0);sort(&p->events,eventcmp,NULL);PGWT_REBUILD_SORT("A.u64cmp:&p->words", (&p->words)->n, (&p->words)->width, (&p->words)->n ? 1 : 0, 0);sort(&p->words,u64cmp,NULL);
    uint64_t *w=p->words.p;size_t n=0;
    for (size_t i=0;i<p->words.n;++i) { VISIT(0);if (!n || w[i]!=w[n-1]) w[n++]=w[i]; }
    p->words.n=n;TRY(reserve(p->m,&p->word_counts,n));p->word_counts.n=n;
    if (n) memset(p->word_counts.p,0,n*sizeof(size_t));
    for (size_t i=0;i<p->supports.n;++i) {
        VISIT(0);
        if (!s[i].uncertain) continue;
        uint64_t value=s[i].word.known ? (uint64_t)s[i].word.value+1:0;size_t l=0,h=n;
        while (l<h) { size_t mid=l+(h-l)/2;VISIT(0);if (w[mid]<value) l=mid+1;else h=mid; }
        if (l==n) return -4;
        s[i].word_index=l;
    }
    return 0;
}
static int heap_add(prepare *p,size_t value)
{
    TRY(push(p->m,&p->heap,&value));size_t *h=p->heap.p,i=p->heap.n-1;
    while (i) { size_t parent=(i-1)/2;VISIT(0);if (h[parent]<=value) break;
        h[i]=h[parent];i=parent; }
    h[i]=value;return 0;
}
static void heap_clean(prepare *p)
{
    size_t *h=p->heap.p;support *s=p->supports.p;
    while (p->heap.n && !s[h[0]].active) {
        VISIT(0);size_t value=h[--p->heap.n],i=0;
        while (i<p->heap.n/2) {
            size_t child=i*2+1;VISIT(0);
            if (child+1<p->heap.n && h[child+1]<h[child]) ++child;
            if (h[child]>=value) break;
            h[i]=h[child];i=child;
        }
        if (p->heap.n) h[i]=value;
    }
}
static int multiplicity(size_t *n,bool insert)
{ if (insert) { if (*n==SIZE_MAX) return -4;++*n; } else { if (!*n) return -4;--*n; }return 0; }
/* R09/R10/R13/R14. Each endpoint updates active cause/word multiplicities.
 * Equal-class neighboring segments remain distinct. */
static int sweep(prepare *p)
{
    event *ev=p->events.p;support *sup=p->supports.p;size_t active_masks=0,unclassified=0;
    size_t active_causes[5]={0},distinct=0,word_xor=0,*wc=p->word_counts.p;
    uint64_t boundary_id=0;
    for (size_t at=0;at<p->events.n;) {
        VISIT(0);
        size_t end=at+1;unsigned roles=ev[at].roles;
        while (end<p->events.n && ev[end].t==ev[at].t) { VISIT(0);roles|=ev[end].roles;++end; }
        for (size_t j=at;j<end;++j) {
            VISIT(0);unsigned type=ev[j].type;
            if (type==3 || type==4) TRY(multiplicity(&active_masks,type==4));
            else if (type==1 || type==2) {
                support *s=&sup[ev[j].index];bool insert=type==2;s->active=insert;
                if (s->uncertain) {
                    TRY(multiplicity(&active_causes[s->cause],insert));
                    size_t index=s->word_index;bool was=wc[index]!=0;TRY(multiplicity(&wc[index],insert));
                    bool now=wc[index]!=0;
                    if (was!=now) { TRY(multiplicity(&distinct,now));word_xor^=index; }
                }
                if (s->named && insert) TRY(heap_add(p,ev[j].index));
                if (s->unclassified) TRY(multiplicity(&unclassified,insert));
            }
        }
        pgwt_a_item item={0};item.tag=PGWT_A_BOUNDARY;item.id=boundary_id++;
        item.value.boundary.stamp=ev[at].t;item.value.boundary.roles=roles;TRY(emit(p,&item));
        if (end<p->events.n) {
            segment s={0};s.s=ev[at].t;s.e=ev[end].t;heap_clean(p);
            if (active_masks) s.row.class_name=classes[4];
            else if (distinct) {
                s.row.class_name=classes[2];
                for (unsigned c=0;c<5;++c) if (active_causes[c]) { s.row.cause=causes[c];break; }
                if (!s.row.cause) return -4;
                uint64_t value=distinct==1 ? ((uint64_t *)p->words.p)[word_xor]:0;
                if (value) s.row.word=(pgwt_a_word){true,(uint32_t)(value-1)};
                TRY(push(p->m,&p->rows,&s.row));
            } else if (p->heap.n) {
                s.row.class_name=classes[0];s.row.word=sup[((size_t *)p->heap.p)[0]].word;
            } else s.row.class_name=unclassified ? classes[1]:classes[3];
            if (eq(s.row.class_name,classes[4])) s.reasons|=1u<<0;
            if (eq(s.row.class_name,classes[2])) s.reasons|=1u<<1;
            const pair *left=find_pair(p,s.s),*right=find_pair(p,s.e);
            if (!left || !right) s.reasons|=1u<<2;
            if ((left && left->conflict) || (right && right->conflict)) s.reasons|=1u<<3;
            s.reasons|=arithmetic(left,right,s.e-s.s,&s.rq,&s.asleep);
            if (left && right && !left->conflict && !right->conflict && !(s.reasons&((1u<<4)|(1u<<5))))
                s.cpu=s.e-s.s-s.rq-s.asleep;
            TRY(push(p->m,&p->segments,&s));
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
static int output_supports(prepare *p)
{
    support *s=p->supports.p;
    for (size_t i=0;i<p->supports.n;++i) {
        VISIT(0);
        pgwt_a_item item={0};item.tag=PGWT_A_SUPPORT;item.id=i;
        if (s[i].from_w) item.observation_id=opt(s[i].observation);else item.raw_ordinal=opt(s[i].ordinal);
        item.value.support.s=s[i].s;item.value.support.e=s[i].e;item.value.support.word=s[i].word;
        item.value.support.cause=s[i].cause<0 ? NULL:causes[s[i].cause];
        item.value.support.named=s[i].named;item.value.support.uncertain=s[i].uncertain;
        item.value.support.unclassified=s[i].unclassified;TRY(emit(p,&item));
    }
    interval *m=p->masks.p;
    for (size_t i=0;i<p->masks.n;++i) {
        VISIT(0);
        pgwt_a_item item={0};item.tag=PGWT_A_MASK;item.id=i;item.raw_ordinal=opt(m[i].ordinal);
        item.value.mask.s=m[i].s;item.value.mask.e=m[i].e;TRY(emit(p,&item));
    }
    /* Reuse the now-emitted originals to build the completion intersection
     * index. Support geometry and count decisions are still original, never
     * envelope/window-clipped (R17). */
    union_intervals(&p->masks);count *c=p->counts.p;size_t j=0;
    for (size_t i=0;i<p->counts.n;++i) {
        VISIT(0);
        if (c[i].category!=0) continue;
        while (j<p->supports.n && (!s[j].from_w || s[j].observation<c[i].observation)) { VISIT(0);++j; }
        if (j==p->supports.n || s[j].observation!=c[i].observation) return -4;
        if (masked(&p->masks,s[j].s,s[j].e)) c[i].category=5;
    }
    return 0;
}
static int output_tail(prepare *p)
{
    snapshot *sp=p->snapshots.p;
    for (size_t i=0;i<p->snapshots.n;++i) {
        VISIT(0);
        pgwt_a_item item={0};item.tag=PGWT_A_SNAPSHOT;item.id=i;
        item.value.snapshot.stamp=sp[i].t;item.value.snapshot.p=sp[i].p;item.value.snapshot.s=sp[i].s;
        TRY(emit(p,&item));
    }
    segment *s=p->segments.p;
    for (size_t i=0;i<p->segments.n;++i) {
        VISIT(0);
        pgwt_a_item item={0};item.tag=PGWT_A_SEGMENT;item.id=i;
        item.value.segment.s=s[i].s;item.value.segment.e=s[i].e;item.value.segment.row=s[i].row;
        item.value.segment.reasons=s[i].reasons;item.value.segment.cpu=s[i].cpu;
        item.value.segment.rq=s[i].rq;item.value.segment.asleep=s[i].asleep;TRY(emit(p,&item));
    }
    PGWT_REBUILD_SORT("A.countcmp:&p->counts", (&p->counts)->n, (&p->counts)->width, (&p->counts)->n ? 1 : 0, 0);sort(&p->counts,countcmp,NULL);count *c=p->counts.p;
    for (size_t i=0;i<p->counts.n;++i) {
        VISIT(0);
        pgwt_a_item item={0};item.tag=PGWT_A_COUNT;item.id=i;item.observation_id=opt(c[i].observation);
        item.value.count.stamp=c[i].t;item.value.count.category=categories[c[i].category];
        item.value.count.word=c[i].word;TRY(emit(p,&item));
    }
    for (unsigned i=1;i<5;++i) {
        pgwt_a_row row={classes[i],NULL,{false,0}};TRY(push(p->m,&p->rows,&row));
    }
    unique_rows(&p->rows);pgwt_a_row *r=p->rows.p;
    for (size_t i=0;i<p->rows.n;++i) {
        VISIT(0);
        pgwt_a_item item={0};item.tag=PGWT_A_ROW;item.id=i;item.value.row=r[i];TRY(emit(p,&item));
    }
    uint64_t id=0;
    for (unsigned i=0;i<7;++i) if (p->quals&(1u<<i)) {
        pgwt_a_item item={0};item.tag=PGWT_A_QUALIFICATION;item.id=id++;
        item.value.qualification=qualifications[i];TRY(emit(p,&item));
    }
    return 0;
}
static int prepare_inner(prepare *p,pgwt_waits_cursor *cursor,const pgwt_a_waits *feed)
{
    TRY(read_raw(p,cursor));
    pgwt_a_item item={0};item.tag=PGWT_A_LIFE;item.value.life.input=*p->in;
    item.value.life.a=p->a;item.value.life.b=p->b;
    item.value.life.ends_at_exit=p->in->exit_stamp.present && p->in->exit_stamp.value<=p->in->stop;
    TRY(emit(p,&item));
    pgwt_waits_sink sink={p,observation};pgwt_waits_result result={PGWT_STREAM_INTERNAL_ERROR,NULL};
    TRY(feed->replay(feed->ctx,&sink,&result));
    if (result.verdict!=p->in->upstream || result.source_token!=p->in->source_token) return -4;
    TRY(raw_supports(p));TRY(collect_snapshots(p));
    /* Events must capture every original mask endpoint before the mask
     * buffer is reused as a union index by output_supports. */
    TRY(collect_events(p));TRY(output_supports(p));
    release(p->m,&p->raws);release(p->m,&p->seqs);release(p->m,&p->masks);
    PGWT_REBUILD_PHASE("A_prepare", 0, 0);
    PGWT_REBUILD_PHASE("A_sweep", 0, 1);
    TRY(sweep(p));
    PGWT_REBUILD_PHASE("A_sweep", 0, 0);
    PGWT_REBUILD_PHASE("A_tail", 0, 1);
    release(p->m,&p->events);release(p->m,&p->word_counts);release(p->m,&p->words);release(p->m,&p->heap);
    return output_tail(p);
}
int pgwt_accounting_prepare(const pgwt_waits_input *in,pgwt_waits_cursor *cursor,const pgwt_a_waits *feed,
 const pgwt_accounting_memory *memory,const pgwt_a_sink *sink,pgwt_waits_result *out)
{
    if (!out) return -4;
    *out=(pgwt_waits_result){PGWT_STREAM_INTERNAL_ERROR,NULL};
    if (!in || !in->source_token || in->upstream<PGWT_STREAM_VALID || in->upstream>=PGWT_STREAM_INTERNAL_ERROR) return -4;
    if (in->upstream!=PGWT_STREAM_VALID || !in->has_lifetime) {
        *out=(pgwt_waits_result){in->upstream,in->source_token};return 0;
    }
    if (!memory_ok(memory) || !cursor || !cursor->rewind || !cursor->next || !feed || !feed->replay || !sink || !sink->emit) return -4;
    PGWT_REBUILD_PHASE("A_prepare", 0, 1);
    prepare *p=NULL;int rc=memory->alloc(memory->ctx,sizeof(*p),(void **)&p);if (rc) return rc;if (!p) return -2;
    memset(p,0,sizeof(*p));p->m=memory;p->in=in;p->sink=sink;
    p->b=in->exit_stamp.present ? lo(in->stop,in->exit_stamp.value):in->stop;
    p->raws.width=sizeof(raw);p->seqs.width=sizeof(size_t);p->supports.width=sizeof(support);
    p->masks.width=p->loss61.width=p->loss68.width=sizeof(interval);p->eligible.width=sizeof(uint64_t);
    p->snapshots.width=sizeof(snapshot);p->pairs.width=sizeof(pair);p->events.width=sizeof(event);
    p->segments.width=sizeof(segment);p->counts.width=sizeof(count);p->rows.width=sizeof(pgwt_a_row);
    p->words.width=sizeof(uint64_t);p->word_counts.width=p->heap.width=sizeof(size_t);
    rc=prepare_inner(p,cursor,feed);
    vector *vectors[]={&p->raws,&p->seqs,&p->supports,&p->masks,&p->loss61,&p->loss68,&p->eligible,
        &p->snapshots,&p->pairs,&p->events,&p->segments,&p->counts,&p->rows,&p->words,&p->word_counts,&p->heap};
    for (size_t i=0;i<sizeof(vectors)/sizeof(vectors[0]);++i) release(memory,vectors[i]);
    memory->release(memory->ctx,p,sizeof(*p));
    PGWT_REBUILD_PHASE("A_tail", 0, 0);
    if (!rc) *out=(pgwt_waits_result){in->upstream,in->source_token};
    return rc;
}
/* P6 uses the same W-to-support/count reducer after W has validated and
 * indexed provenance. The interruption is the original barrier, not a cut. */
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
    int rc=observation(&p,PGWT_WAITS_UPSERT,o);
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
            rc=add_event(&p,item.value.boundary.stamp,0,0,item.value.boundary.roles);
    }
    snapshot *sp=p.snapshots.p;
    for (size_t i=0;i<p.snapshots.n && !rc;) {
        size_t j=i+1;while (j<p.snapshots.n && sp[j].t==sp[i].t) { VISIT(0);++j; }
        pair v={sp[i].t,sp[i].p,sp[i].s,j-i>1};rc=push(memory,&p.pairs,&v);i=j;
    }
    if (!rc) rc=collect_events(&p);
    /* The local left edge is an existing genuine boundary, not a new LIFE
     * envelope edge. Right is the actual candidate envelope end. */
    event *events=p.events.p;
    for (size_t i=0;i<p.events.n && !rc;++i) {
        VISIT(0);if (events[i].t==region.l) events[i].roles=(events[i].roles&~1u)|start_roles;
    }
    if (!rc) rc=sweep(&p);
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
