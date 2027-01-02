#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
#ifdef __APPLE__
#ifndef _DARWIN_C_SOURCE
#define _DARWIN_C_SOURCE
#endif
#endif
#ifndef _POSIX_C_SOURCE
#define _POSIX_C_SOURCE 200809L
#endif
#endif
#include "pure_waits.h"
#include <string.h>

#ifndef PGWT_REBUILD_SORT
#define PGWT_REBUILD_SORT(name, count, width, runs, passes) ((void)0)
#endif
#ifndef PGWT_WAITS_WORK
#define PGWT_WAITS_WORK(n) ((void)0)
#endif

/* Whole-lifetime metadata, never an array of output objects. Sorted interval
 * indexes prune unrelated records. Dense hostile relations may still require
 * quadratic work, but disjoint supports do not. */
#define NONE SIZE_MAX
/* Conservative charge for automatic record/observation copies and bounded
 * call frames (two balanced index traversals, at most size_t bits each).
 * It is reserved along with work, before any work
 * starts, and released with it. This is an allocation bound, not an RSS bound. */
#define FIXED_WORKSPACE 32768
typedef enum { FR_NONE, FR_CLOSED, FR_LOSS, FR_EXIT, FR_STOP, FR_BEFORE } disposition;
typedef struct {
    pgwt_stream_record r;
    uint64_t ordinal, episode, boundary, anchor;
    size_t owner, predecessor, closing, failure, candidate_count;
    size_t event_position, first_owned, next_owned;
    disposition fragment;
    bool anchored, start_known, conflict, consumed, point, store_eligible;
} entry;
typedef struct {
    size_t *items;
    uint64_t *maximum; /* implicit balanced tree: subtree maximum endpoint */
    size_t count;
} intervals;
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
typedef struct x_work x_work;
#endif
typedef struct {
    const pgwt_waits_memory *memory;
    entry *entries;
    size_t count, capacity;
    size_t *sequence, *events;
    size_t sequence_count, event_count;
    size_t *failures, failure_count;
    size_t *anchor_sources, anchor_count;
    intervals supports, fragments, extents;
    unsigned char *selected;
    size_t *touched, touched_count;
    uint32_t *sources;
    size_t source_count;
    const char *notes[20];
    size_t note_count;
} work;

typedef enum { WAIT_RESIDENT, WAIT_EXTERNAL } wait_backend;
typedef struct {
    wait_backend backend;
    work *resident;
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    x_work *external;
#endif
} wait_access;
static inline wait_access resident_access(work *w)
{ return (wait_access){.backend=WAIT_RESIDENT,.resident=w}; }
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
static inline wait_access external_access(x_work *x)
{ return (wait_access){.backend=WAIT_EXTERNAL,.external=x}; }
#endif
/* Accessors only transport descriptors and index positions. Reducers never
 * borrow cache pointers, and writes preserve backend-only metadata. */
typedef enum { WAIT_SEQUENCE, WAIT_EVENTS, WAIT_FAILURES, WAIT_SUPPORTS,
               WAIT_EXTENTS, WAIT_FRAGMENTS } wait_index;
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
static entry external_entry_read(x_work *, size_t);
static void external_entry_write(x_work *, size_t, const entry *);
static size_t external_count(x_work *);
static size_t external_index_count(x_work *, wait_index);
static size_t external_index_id(x_work *, wait_index, size_t);
static void external_event_write(x_work *, size_t, size_t);
static void external_event_resize(x_work *, size_t);
static void external_anchor_write(x_work *, size_t, size_t);
static uint64_t external_maximum_read(x_work *, wait_index, size_t);
static void external_maximum_write(x_work *, wait_index, size_t, uint64_t);
static bool external_ok(x_work *);
static work *external_notes(x_work *);
static size_t external_anchor_count(x_work *);
static size_t external_anchor_id(x_work *, size_t);
static void external_ownership_event(x_work *);
static void x_select(x_work *, size_t);
static void external_matching_event(x_work *);
static int external_error(x_work *);
static void external_source_insert(x_work *, size_t);
static void external_source_erase(x_work *, size_t, size_t);
static void external_sources_clear(x_work *);
static pgwt_waits_sources external_sources(x_work *, bool);
static void x_clear_sources(x_work *);
static void external_emission_event(x_work *, const pgwt_waits_observation *);
#endif
static inline bool access_ok(wait_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==WAIT_EXTERNAL) return external_ok(a.external);
#else
    (void)a;
#endif
    return true;
}
static inline size_t entry_count(wait_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==WAIT_EXTERNAL) return external_count(a.external);
#endif
    return a.resident->count;
}
static inline entry entry_read(wait_access a, size_t id)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==WAIT_EXTERNAL) return external_entry_read(a.external,id);
#endif
    return a.resident->entries[id];
}
static inline void entry_write(wait_access a, size_t id, const entry *e)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==WAIT_EXTERNAL) { external_entry_write(a.external,id,e);return; }
#endif
    a.resident->entries[id]=*e;
}
static inline size_t ordered_count(wait_access a, wait_index index)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==WAIT_EXTERNAL) return external_index_count(a.external,index);
#endif
    switch (index) {
    case WAIT_SEQUENCE: return a.resident->sequence_count;
    case WAIT_EVENTS: return a.resident->event_count;
    case WAIT_FAILURES: return a.resident->failure_count;
    case WAIT_SUPPORTS: return a.resident->supports.count;
    case WAIT_EXTENTS: return a.resident->extents.count;
    case WAIT_FRAGMENTS: return a.resident->fragments.count;
    }
    return 0;
}
static inline size_t ordered_id(wait_access a, wait_index index, size_t position)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==WAIT_EXTERNAL) return external_index_id(a.external,index,position);
#endif
    switch (index) {
    case WAIT_SEQUENCE: return a.resident->sequence[position];
    case WAIT_EVENTS: return a.resident->events[position];
    case WAIT_FAILURES: return a.resident->failures[position];
    case WAIT_SUPPORTS: return a.resident->supports.items[position];
    case WAIT_EXTENTS: return a.resident->extents.items[position];
    case WAIT_FRAGMENTS: return a.resident->fragments.items[position];
    }
    return NONE;
}
static inline void event_write(wait_access a, size_t position, size_t id)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==WAIT_EXTERNAL) { external_event_write(a.external,position,id);return; }
#endif
    a.resident->events[position]=id;
}
static inline void event_resize(wait_access a, size_t count)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==WAIT_EXTERNAL) { external_event_resize(a.external,count);return; }
#endif
    a.resident->event_count=count;
}
static inline void anchor_write(wait_access a, size_t position, size_t id)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==WAIT_EXTERNAL) { external_anchor_write(a.external,position,id);return; }
#endif
    a.resident->anchor_sources[position]=id;
}
static inline void matching_event(wait_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==WAIT_EXTERNAL) external_matching_event(a.external);
#else
    (void)a;
#endif
}
/* Notes stay in the bounded reducer workspace; provenance membership stays
 * in the actual backend, including on the external call-observation route. */
static inline work *notes_work(wait_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==WAIT_EXTERNAL) return external_notes(a.external);
#endif
    return a.resident;
}
static inline size_t anchor_count(wait_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==WAIT_EXTERNAL) return external_anchor_count(a.external);
#endif
    return a.resident->anchor_count;
}
static inline size_t anchor_id(wait_access a, size_t position)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==WAIT_EXTERNAL) return external_anchor_id(a.external,position);
#endif
    return a.resident->anchor_sources[position];
}
static inline void ownership_event(wait_access a)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==WAIT_EXTERNAL) external_ownership_event(a.external);
#else
    (void)a;
#endif
}
static size_t lower_stamp(wait_access a, wait_index index, uint64_t stamp)
{
    size_t lo=0,hi=ordered_count(a,index);
    while (lo<hi && access_ok(a)) {
        PGWT_WAITS_WORK(1);
        size_t mid=lo+(hi-lo)/2;
        entry e=entry_read(a,ordered_id(a,index,mid));
        if (e.r.ts<stamp) lo=mid+1; else hi=mid;
    }
    return lo;
}

static pgwt_waits_optional some(uint64_t n)
{ return (pgwt_waits_optional){true,n}; }
static bool call(const pgwt_stream_record *r)
{ return r->kind==20 || r->kind==22 || r->kind==53 || r->kind==54 || r->kind==66; }
static bool support(const pgwt_stream_record *r)
{ return call(r) || r->kind==62 || r->kind==63; }
static unsigned hook(const pgwt_stream_record *r) { return r->val&255; }
static bool extent(const pgwt_stream_record *r) { return r->kind==61 || r->kind==68; }
static bool barrier(const pgwt_stream_record *r)
{ return extent(r) || (r->kind==60 && hook(r)==4); }
static bool overlap(uint64_t a, uint64_t b, uint64_t c, uint64_t d)
{ return (a>c?a:c) < (b<d?b:d); } /* R19/R20: strict, empty supports excluded. */
static bool exceptional(const pgwt_stream_record *r)
{
    return ((r->kind==20 || r->kind==22) && (r->flags&(128|256))) ||
           ((r->kind==53 || r->kind==54 || r->kind==66) && (r->flags&256)) ||
           r->kind==62 || r->kind==63;
}
/* R07/R08: both degrees of the complete lifetime-local relation matter. */
static bool candidate(const pgwt_stream_record *f, const pgwt_stream_record *o)
{
    if (!exceptional(o) || f->kind!=60 || ((f->val>>8)&255)!=2 ||
        (hook(f)!=1 && hook(f)!=2) || f->ts!=o->ts || f->seq>=o->seq) return false;
    if (o->kind==20 || o->kind==53 || o->kind==62) return hook(f)==1;
    if (o->kind==22 || o->kind==54 || o->kind==63 || (o->flags&4)) return hook(f)==2;
    return true;
}
static size_t match(wait_access a, size_t index, size_t *degree)
{
    size_t found=NONE;
    *degree=0;
    entry outcome=entry_read(a,index);
    if (!exceptional(&outcome.r)) return NONE;
    uint64_t stamp=outcome.r.ts;
    size_t begin=lower_stamp(a,WAIT_FAILURES,stamp);
    for (size_t k=begin;access_ok(a) && k<ordered_count(a,WAIT_FAILURES);++k) {
        PGWT_WAITS_WORK(1);
        size_t j=ordered_id(a,WAIT_FAILURES,k);
        entry failure=entry_read(a,j);
        if (failure.r.ts>stamp) break;
        if (candidate(&failure.r,&outcome.r)) { found=j; ++*degree; }
    }
    if (*degree!=1) return NONE;
    size_t users=0;
    entry failure=entry_read(a,found);
    begin=lower_stamp(a,WAIT_SUPPORTS,stamp);
    for (size_t k=begin;access_ok(a) && k<ordered_count(a,WAIT_SUPPORTS);++k) {
        PGWT_WAITS_WORK(1);
        size_t j=ordered_id(a,WAIT_SUPPORTS,k);
        entry other=entry_read(a,j);
        if (other.r.ts>stamp) break;
        if (candidate(&failure.r,&other.r)) ++users;
    }
    return users==1 ? found : NONE;
}
static void identify_calls(wait_access a)
{
    /* R03: resolve call identity/provenance before constructing stores and
     * qualifying ownership. Raw call stamps/flags are the call descriptors;
     * closed-schema objects are materialized only for their sink callback. */
    for (size_t i=0;access_ok(a) && i<entry_count(a);++i) {
        PGWT_WAITS_WORK(1);
        entry e=entry_read(a,i);
        if (call(&e.r)) {
            e.failure=match(a,i,&e.candidate_count);
            if (exceptional(&e.r)) matching_event(a);
            entry_write(a,i,&e);
        }
    }
}
static entry initialize_entry(pgwt_stream_record r, uint64_t ordinal)
{
    entry e={0}; e.r=r; e.ordinal=ordinal; e.episode=r.seq;
    e.owner=e.predecessor=e.closing=e.failure=NONE;
    e.event_position=e.first_owned=e.next_owned=NONE;
    return e;
}
static int allocate(work *w, size_t count, size_t width, void **out)
{
    if (count && width>SIZE_MAX/count) return -4;
    *out=NULL;
    if (!count) return 0;
    int rc=w->memory->alloc(w->memory->ctx,count*width,out);
    if (rc) return rc;
    return *out ? 0 : -2;
}
static void release(work *w, void *p, size_t bytes)
{ if (p) w->memory->release(w->memory->ctx,p,bytes); }
static int append(work *w, pgwt_stream_record r, uint64_t ordinal)
{
    if (w->count==w->capacity) {
        if (w->capacity>SIZE_MAX/2) return -4;
        size_t cap=w->capacity ? w->capacity*2 : 8;
        entry *p=NULL;
        int rc=allocate(w,cap,sizeof(*p),(void **)&p);
        if (rc) return rc;
        if (w->count) memcpy(p,w->entries,w->count*sizeof(*p));
        release(w,w->entries,w->capacity*sizeof(*p));
        w->entries=p; w->capacity=cap;
    }
    w->entries[w->count++]=initialize_entry(r,ordinal);
    return 0;
}
static bool index_member(wait_index index, const entry *e)
{
    const pgwt_stream_record *r=&e->r;
    switch (index) {
    case WAIT_SEQUENCE: return r->seq!=0;
    case WAIT_EVENTS: return r->kind==1 || barrier(r);
    case WAIT_FAILURES: return r->kind==60;
    case WAIT_SUPPORTS: return support(r);
    case WAIT_EXTENTS: return extent(r);
    case WAIT_FRAGMENTS: return e->fragment!=FR_NONE;
    }
    return false;
}
/* In-place heapsort, with constant workspace; no library sorting allocation. */
/* Resident indexes are stable on equal ordinals; external sort keys carry
 * their physical identity as the final tie. Both orders are decided here. */
static bool less(const entry *a, const entry *b, unsigned mode, size_t tie_a, size_t tie_b)
{
    PGWT_WAITS_WORK(1);
    const pgwt_stream_record *x=&a->r,*y=&b->r;
    if (mode) {
        if (x->ts!=y->ts) return x->ts<y->ts;
        if (mode==1 && barrier(x)!=barrier(y)) return barrier(x);
    }
    if (x->seq!=y->seq) return x->seq<y->seq;
    if (a->ordinal!=b->ordinal) return a->ordinal<b->ordinal;
    return tie_a<tie_b;
}
static inline bool less_at(work *w, size_t a, size_t b, unsigned mode)
{
    entry x=entry_read(resident_access(w),a),y=entry_read(resident_access(w),b);
    return less(&x,&y,mode,0,0);
}
static void sift(work *w, size_t *v, size_t root, size_t n, unsigned mode)
{
    while (root<n/2) {
        PGWT_WAITS_WORK(1);
        size_t child=root*2+1;
        if (child+1<n && less_at(w,v[child],v[child+1],mode)) ++child;
        if (!less_at(w,v[root],v[child],mode)) break;
        size_t t=v[root];v[root]=v[child];v[child]=t;root=child;
    }
}
static void sort(work *w, size_t *v, size_t n, unsigned mode)
{
    /* Canonical sequence order and ordinary recorder event/support order often
     * already agree with the index. Avoid heapsort's repeated random access to
     * the much larger entry table in that case, including long source runs. */
    if (n<2) return;
    size_t ordered=1;
    while (ordered<n && !less_at(w,v[ordered],v[ordered-1],mode)) ++ordered;
    if (ordered==n) return;
    for (size_t i=n/2;i>0;--i) sift(w,v,i-1,n,mode);
    for (size_t i=n;i>1;--i) {
        PGWT_WAITS_WORK(1);
        size_t t=v[0];v[0]=v[i-1];v[i-1]=t;sift(w,v,0,i-1,mode);
    }
}
static uint64_t endpoint(const entry *e)
{ return e->fragment ? e->boundary : e->r.end; }
/* Interval access transports index positions and maximum endpoints only. */
typedef struct {
    wait_access entries;
    intervals *resident;
    wait_index index;
} interval_access;
static inline interval_access resident_interval(work *w, intervals *v)
{ return (interval_access){.entries=resident_access(w),.resident=v}; }
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
static inline interval_access external_interval(x_work *x, wait_index index)
{ return (interval_access){.entries=external_access(x),.index=index}; }
#endif
static inline size_t interval_id(interval_access v, size_t position)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (v.entries.backend==WAIT_EXTERNAL) return ordered_id(v.entries,v.index,position);
#endif
    return v.resident->items[position];
}
static inline uint64_t interval_maximum(interval_access v, size_t position)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (v.entries.backend==WAIT_EXTERNAL) return external_maximum_read(v.entries.external,v.index,position);
#endif
    return v.resident->maximum[position];
}
static inline void interval_maximum_write(interval_access v, size_t position, uint64_t maximum)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (v.entries.backend==WAIT_EXTERNAL) {
        external_maximum_write(v.entries.external,v.index,position,maximum);return;
    }
#endif
    v.resident->maximum[position]=maximum;
}
static uint64_t index_maximum(interval_access v, size_t lo, size_t hi)
{
    if (lo==hi || !access_ok(v.entries)) return 0;
    if (v.entries.backend==WAIT_RESIDENT) { PGWT_WAITS_WORK(1); }
    size_t mid=lo+(hi-lo)/2;
    uint64_t a=index_maximum(v,lo,mid),b=index_maximum(v,mid+1,hi);
    entry stored=entry_read(v.entries,interval_id(v,mid));
    const entry *e=&stored;
    uint64_t end=endpoint(e);
    /* Empty supports cannot match an overlap/eligibility query. Keep their
     * entries for stamp matching, but do not let them defeat subtree pruning.
     * Inclusive anchor barriers are checked separately, including empty ones. */
    if (e->r.ts>=end) end=0;
    if (a>end) end=a;
    if (b>end) end=b;
    interval_maximum_write(v,mid,end);
    return end;
}
/* Relation callbacks keep the later slices' resident/external state updates.
 * Their dispatch transports IDs; eligibility is the shared predicate below. */
typedef bool (*relation_fn)(work *, size_t, size_t);
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
typedef bool (*x_relation)(x_work *, size_t, size_t);
#endif
typedef struct {
    relation_fn resident;
    bool (*shared)(wait_access, size_t, size_t);
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    x_relation external;
#endif
} relation_callback;
static inline bool relation_visit(wait_access a, relation_callback fn, size_t context, size_t id)
{
    if (fn.shared) return fn.shared(a,context,id);
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (a.backend==WAIT_EXTERNAL) return fn.external(a.external,context,id);
#endif
    return fn.resident(a.resident,context,id);
}
typedef enum { VISIT_ALL, STOP_ON_FIRST_MATCH } traversal_policy;
/* Point queries implement ts<=stamp<end; interval queries implement strict
 * nonempty intersection. The policy controls early termination, never the
 * predicate. Recursion is bounded by size_t bits, charged in FIXED_WORKSPACE. */
static bool query(interval_access v, size_t lo, size_t hi,
                  uint64_t a, uint64_t b, bool point, size_t context,
                  relation_callback fn, traversal_policy policy)
{
    if (lo==hi || !access_ok(v.entries) || (!point && a>=b)) return false;
    if (v.entries.backend==WAIT_RESIDENT) { PGWT_WAITS_WORK(1); }
    size_t mid=lo+(hi-lo)/2;
    if (interval_maximum(v,mid)<=a) return false;
    if (query(v,lo,mid,a,b,point,context,fn,policy)) return true;
    size_t i=interval_id(v,mid);entry stored=entry_read(v.entries,i);const entry *e=&stored;
    if (point ? e->r.ts>b : e->r.ts>=b) return false;
    if ((point ? e->r.ts<=a && a<endpoint(e) : overlap(a,b,e->r.ts,endpoint(e))) &&
        relation_visit(v.entries,fn,context,i) && policy==STOP_ON_FIRST_MATCH) return true;
    return query(v,mid+1,hi,a,b,point,context,fn,policy);
}
static bool ineligible(wait_access a, size_t flags, size_t i)
{
    entry stored=entry_read(a,i);
    const pgwt_stream_record *e=&stored.r;
    return e->kind==61 || !(flags&64);
}
static bool eligible(wait_access a, const pgwt_stream_record *r)
{
    interval_access v={.entries=a,.index=WAIT_EXTENTS};
    if (a.backend==WAIT_RESIDENT) v.resident=&a.resident->extents;
    return !query(v,0,ordered_count(a,WAIT_EXTENTS),r->ts,r->ts,true,r->flags,
                  (relation_callback){.shared=ineligible},STOP_ON_FIRST_MATCH);
}
static void build_interval(work *w, intervals *v)
{
    PGWT_REBUILD_SORT(v == &w->supports ? "W.supports" : v == &w->extents ? "W.extents" : "W.fragments",
                      v->count, sizeof(*v->items), v->count ? 1 : 0, 0);
    sort(w,v->items,v->count,2);
    index_maximum(resident_interval(w,v),0,v->count);
}
static int allocate_interval(work *w, intervals *v)
{
    int rc=allocate(w,v->count,sizeof(*v->items),(void **)&v->items);
    if (!rc) rc=allocate(w,v->count,sizeof(*v->maximum),(void **)&v->maximum);
    return rc;
}
static void release_interval(work *w, intervals *v)
{
    release(w,v->maximum,v->count*sizeof(*v->maximum));
    release(w,v->items,v->count*sizeof(*v->items));
}
/* The same predicate/update serves both traversals. Ordinary queries visit
 * every match; external ownership may stop at the first distinct identity. */
static bool conflict(wait_access access, size_t i, size_t j)
{
    if (i!=j) {
        entry e=entry_read(access,i);e.conflict=true;entry_write(access,i,&e);
    }
    return i!=j;
}
static inline interval_access access_interval(wait_access access, wait_index index)
{
    interval_access v={.entries=access,.index=index};
    if (access.backend==WAIT_RESIDENT) {
        work *w=access.resident;
        v.resident=index==WAIT_SUPPORTS ? &w->supports:
                   index==WAIT_FRAGMENTS ? &w->fragments:&w->extents;
    }
    return v;
}
static void relations(wait_access access, size_t i,
                      bool (*fn)(wait_access, size_t, size_t))
{
    entry stored=entry_read(access,i);uint64_t start=stored.r.ts,end=endpoint(&stored);
    bool is_call=call(&stored.r);
    traversal_policy policy=access.backend==WAIT_EXTERNAL ? STOP_ON_FIRST_MATCH:VISIT_ALL;
    if (query(access_interval(access,WAIT_SUPPORTS),0,ordered_count(access,WAIT_SUPPORTS),
              start,end,false,i,(relation_callback){.shared=fn},policy)) return;
    if (is_call) {
        if (query(access_interval(access,WAIT_FRAGMENTS),0,ordered_count(access,WAIT_FRAGMENTS),
                  start,end,false,i,(relation_callback){.shared=fn},policy)) return;
        query(access_interval(access,WAIT_EXTENTS),0,ordered_count(access,WAIT_EXTENTS),
              start,end,false,i,(relation_callback){.shared=fn},policy);
    }
}
/* R15: successful memory reads, with the actual read stamp. */
static bool read_stamp(const pgwt_stream_record *r, uint64_t *stamp)
{
    if (r->kind==2 || r->kind==32 || (r->kind==1 && !(r->flags&64))) *stamp=r->ts;
    else if ((r->kind==20 || r->kind==22) && !(r->flags&256))
        *stamp=(r->flags&128) ? r->end : r->ts;
    else if ((r->kind==53 || r->kind==54 || r->kind==66) && !(r->flags&256)) *stamp=r->ts;
    else if (r->kind==62 || r->kind==63) *stamp=r->end;
    else return false;
    return true;
}
static bool anchor(wait_access access, size_t index, uint64_t *stamp)
{
    entry opening=entry_read(access,index);
    const pgwt_stream_record *s=&opening.r;
    bool found=false,agree=true; uint32_t word=0;
    for (size_t i=0;access_ok(access) && i<entry_count(access);++i) {
        if (access.backend==WAIT_RESIDENT) { PGWT_WAITS_WORK(1); }
        entry stored=entry_read(access,i);
        const pgwt_stream_record *r=&stored.r; uint64_t t;
        if (!read_stamp(r,&t) || t>=s->ts || (r->seq && r->seq>=s->seq)) continue;
        if (!found || t>*stamp) { found=true;*stamp=t;word=r->val;agree=true; }
        else if (t==*stamp && r->val!=word) agree=false;
    }
    if (!found || !agree || word==s->val || !s->val) return false;
    for (size_t i=0;access_ok(access) && i<entry_count(access);++i) {
        if (access.backend==WAIT_RESIDENT) { PGWT_WAITS_WORK(1); }
        entry stored=entry_read(access,i);
        const pgwt_stream_record *r=&stored.r;
        if (extent(r) && r->ts<=s->ts && r->end>=*stamp) return false;
        if (r->ts<*stamp || r->ts>s->ts) continue;
        if ((r->kind==60 && hook(r)>=1 && hook(r)<=5) ||
            (call(r) && (r->flags&(128|256|512))) || r->kind==67 || r->kind==65) return false;
    }
    return access_ok(access);
}
/* Resident anchor storage needs an exact allocation; external indexes append
 * bounded links to their existing tape. Neither adapter selects the reads. */
static inline int anchor_reserve(wait_access access, size_t count)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (access.backend==WAIT_EXTERNAL) return 0;
#endif
    work *w=access.resident;
    w->anchor_count=count;
    return allocate(w,count,sizeof(*w->anchor_sources),(void **)&w->anchor_sources);
}
/* Only the first store can be anchored. Cache that read set once: a long
 * fragment may overlap many disjoint calls, each needing its base sources. */
static int anchor_sources(wait_access access)
{
    size_t first=NONE;
    for (size_t i=0;access_ok(access) && i<entry_count(access);++i) {
        if (access.backend==WAIT_RESIDENT) { PGWT_WAITS_WORK(1); }
        entry stored=entry_read(access,i);
        if (stored.anchored) { first=i;break; }
    }
    if (first==NONE) return 0;
    entry opening=entry_read(access,first);const entry *f=&opening;
    size_t count=0;
    for (size_t i=0;access_ok(access) && i<entry_count(access);++i) {
        if (access.backend==WAIT_RESIDENT) { PGWT_WAITS_WORK(1); }
        entry stored=entry_read(access,i);
        const pgwt_stream_record *r=&stored.r;uint64_t t;
        if (read_stamp(r,&t) && t==f->anchor && r->seq && r->seq<f->r.seq) ++count;
    }
    int rc=anchor_reserve(access,count);
    if (rc) return rc;
    size_t n=0;
    for (size_t i=0;access_ok(access) && i<entry_count(access);++i) {
        if (access.backend==WAIT_RESIDENT) { PGWT_WAITS_WORK(1); }
        entry stored=entry_read(access,i);
        const pgwt_stream_record *r=&stored.r;uint64_t t;
        if (read_stamp(r,&t) && t==f->anchor && r->seq && r->seq<f->r.seq)
            anchor_write(access,n++,i);
    }
    return 0;
}
/* R15-R18: only event metadata is retained, not output objects/source arrays. */
static void stores(wait_access access, const pgwt_waits_input *in)
{
    size_t active=NONE,first=NONE; bool zero=false;
    for (size_t k=0;access_ok(access) && k<ordered_count(access,WAIT_EVENTS);++k) {
        if (access.backend==WAIT_RESIDENT) { PGWT_WAITS_WORK(1); }
        size_t i=ordered_id(access,WAIT_EVENTS,k);
        entry stored=entry_read(access,i);entry *e=&stored;pgwt_stream_record *r=&e->r;
        if (barrier(r)) {
            if (active!=NONE) {
                entry previous=entry_read(access,active);entry *a=&previous;
                a->fragment=FR_LOSS;a->boundary=r->ts;a->closing=i;
                entry_write(access,active,a);
            }
            active=NONE;zero=false;continue;
        }
        if (first==NONE) first=i; /* First kind 1 BEFORE eligibility filtering. */
        if (!eligible(access,r)) continue;
        e->store_eligible=true;
        entry_write(access,i,e);
        if (active!=NONE) {
            entry previous=entry_read(access,active);entry *a=&previous;
            if (a->r.val==r->val) continue; /* same-word provenance, no restart */
            a->fragment=FR_CLOSED;a->boundary=r->ts;a->closing=i;
            entry_write(access,active,a);
            active=NONE;zero=true;
        }
        if (!r->val) { zero=true;continue; }
        e->start_known=zero;
        if (i==first && anchor(access,i,&e->anchor)) { e->anchored=true;e->start_known=true; }
        entry_write(access,i,e);
        active=i;zero=false;
    }
    if (active!=NONE && access_ok(access)) {
        entry previous=entry_read(access,active);entry *a=&previous;
        if (in->exit_stamp.present) {
            a->fragment=FR_EXIT;a->boundary=in->exit_stamp.value;
            for (size_t i=0;access_ok(access) && i<entry_count(access);++i) {
                if (access.backend==WAIT_RESIDENT) { PGWT_WAITS_WORK(1); }
                entry stored=entry_read(access,i);
                if (stored.r.kind==50) a->closing=i;
            }
        } else {
            a->fragment=in->stop>=a->r.ts ? FR_STOP : FR_BEFORE;
            a->boundary=in->stop;
        }
        entry_write(access,active,a);
    }
}
/* Provenance queries must not revisit ineligible stores for every conflicting
 * call. After the store state machine, compact its event index once, keeping
 * exactly eligible stores and barriers. Openings/closures always survive. */
static void source_events(wait_access access)
{
    size_t n=0;
    for (size_t k=0;access_ok(access) && k<ordered_count(access,WAIT_EVENTS);++k) {
        if (access.backend==WAIT_RESIDENT) { PGWT_WAITS_WORK(1); }
        size_t i=ordered_id(access,WAIT_EVENTS,k);entry stored=entry_read(access,i);entry *e=&stored;
        if (barrier(&e->r) || e->store_eligible) {
            e->event_position=n;entry_write(access,i,e);event_write(access,n++,i);
        }
    }
    event_resize(access,n);
}
/* R19/R20: classify ownership before the retry/episode scan. */
static void support_conflicts(wait_access access)
{
    /* With starts sorted, a nonempty support intersects another iff an
     * earlier nonempty support ends after its start, or the next nonempty
     * support starts before its end. Both cursors advance only once. Raw-only
     * outcomes contribute endpoints but never acquire call observations. */
    uint64_t previous_end=0;size_t next=0;
    for (size_t k=0;access_ok(access) && k<ordered_count(access,WAIT_SUPPORTS);++k) {
        PGWT_WAITS_WORK(1);
        size_t id=ordered_id(access,WAIT_SUPPORTS,k);
        entry stored=entry_read(access,id);entry *e=&stored;
        if (e->r.ts>=e->r.end) continue;
        while (next<=k) { PGWT_WAITS_WORK(1);++next; }
        while (access_ok(access) && next<ordered_count(access,WAIT_SUPPORTS)) {
            PGWT_WAITS_WORK(1);
            entry following=entry_read(access,ordered_id(access,WAIT_SUPPORTS,next));
            const pgwt_stream_record *r=&following.r;
            if (r->ts<r->end) break;
            ++next;
        }
        if (call(&e->r) && (previous_end>e->r.ts ||
            (next<ordered_count(access,WAIT_SUPPORTS) && entry_read(access,ordered_id(access,WAIT_SUPPORTS,next)).r.ts<e->r.end)))
            e->conflict=true;
        if (e->r.end>previous_end) previous_end=e->r.end;
        entry_write(access,id,e);
    }
}
static void ownership(wait_access access)
{
    support_conflicts(access);
    for (size_t i=0;access_ok(access) && i<entry_count(access);++i) {
        PGWT_WAITS_WORK(1);
        entry stored=entry_read(access,i);entry *e=&stored;const pgwt_stream_record *r=&e->r;
        if (!call(r) && !e->fragment) continue;
        if (call(r) && (r->flags&512)) e->conflict=true;
        /* Publish before callbacks; they can update this same entry. Never
         * write this descriptor after a nested relation traversal. */
        entry_write(access,i,e);
        uint64_t start=r->ts,end=r->end;
        if (call(r)) {
            traversal_policy policy=access.backend==WAIT_EXTERNAL ? STOP_ON_FIRST_MATCH:VISIT_ALL;
            bool found=query(access_interval(access,WAIT_FRAGMENTS),0,ordered_count(access,WAIT_FRAGMENTS),
                             start,end,false,i,(relation_callback){.shared=conflict},policy);
            if (!found) query(access_interval(access,WAIT_EXTENTS),0,ordered_count(access,WAIT_EXTENTS),
                              start,end,false,i,(relation_callback){.shared=conflict},policy);
        } else relations(access,i,conflict);
        ownership_event(access);
    }
}
static bool transparent(const pgwt_stream_record *r)
{ return r->kind==60 && (hook(r)==1 || hook(r)==2 || hook(r)==5 || hook(r)==6); }
static bool triple(wait_access access, size_t k)
{
    if (ordered_count(access,WAIT_SEQUENCE)-k<3) return false;
    entry rd=entry_read(access,ordered_id(access,WAIT_SEQUENCE,k));
    entry td=entry_read(access,ordered_id(access,WAIT_SEQUENCE,k+1));
    entry ld=entry_read(access,ordered_id(access,WAIT_SEQUENCE,k+2));
    const pgwt_stream_record *r=&rd.r,*t=&td.r,*l=&ld.r;
    unsigned cls=r->val>>24;
    return r->kind==66 && (cls==5 || cls==6 || cls==8 || cls==9) &&
        (r->flags&32) && !(r->flags&~(8|16|32)) &&
        (uint64_t)t->seq==(uint64_t)r->seq+1 && (uint64_t)l->seq==(uint64_t)r->seq+2 &&
        t->kind==30 && t->flags==16 && t->ts==t->end && t->ts==r->end &&
        l->kind==32 && l->flags==16 && l->val==r->val && l->ts==l->end && l->ts>=t->ts;
}
/* R11-R14/R21/R23: positive sequence only; ownership and word are independent. */
static void episodes(wait_access access)
{
    size_t pending=NONE,previous=NONE; bool armed=false;
    for (size_t k=0;access_ok(access) && k<ordered_count(access,WAIT_SEQUENCE);++k) {
        PGWT_WAITS_WORK(1);
        size_t i=ordered_id(access,WAIT_SEQUENCE,k);
        entry current=entry_read(access,i);entry *e=&current;
        const pgwt_stream_record *r=&e->r;
        if (e->consumed) { previous=i;continue; }
        if (transparent(r)) continue;
        if (r->kind==20 || r->kind==53) {
            if (pending!=NONE && armed) {
                entry prior=entry_read(access,pending);entry *p=&prior;
                if (!(p->r.flags&256) && !(r->flags&256) && p->r.val==r->val &&
                    !p->conflict && !e->conflict) e->episode=p->episode;
            }
            pending=r->kind==20 ? i : NONE;armed=false;
        } else if (r->kind==30) {
            if (pending!=NONE) { e->owner=pending;armed=true; }
        } else if (r->kind==31) {
            e->owner=pending;pending=NONE;armed=false;
        } else if (r->kind==32) {
            if (previous!=NONE) {
                entry prior=entry_read(access,previous);
                if (prior.r.kind==30) { e->predecessor=previous;e->owner=prior.owner; }
            }
            e->point=e->owner==NONE && r->val!=0;
            pending=NONE;armed=false;
        } else if (r->kind==66) {
            pending=NONE;armed=false;
            if (triple(access,k)) {
                size_t ti=ordered_id(access,WAIT_SEQUENCE,k+1),li=ordered_id(access,WAIT_SEQUENCE,k+2);
                entry t=entry_read(access,ti),l=entry_read(access,li);
                t.owner=i;l.owner=i;t.consumed=true;l.consumed=true;
                entry_write(access,ti,&t);entry_write(access,li,&l);
            }
        } else { pending=NONE;armed=false; }
        entry_write(access,i,e);previous=i;
    }
    /* Reverse per-owner chains use original cursor order on either backend. */
    for (size_t i=0;access_ok(access) && i<entry_count(access);++i) {
        PGWT_WAITS_WORK(1);
        entry current=entry_read(access,i);entry *e=&current;
        if (e->owner!=NONE) {
            size_t owner_id=e->owner;
            entry owner=entry_read(access,owner_id);
            e->next_owned=owner.first_owned;entry_write(access,i,e);
            owner=entry_read(access,owner_id);
            owner.first_owned=i;entry_write(access,owner_id,&owner);
        }
    }
}
static void select_source(wait_access access, size_t i)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (access.backend==WAIT_EXTERNAL) { x_select(access.external,i);return; }
#endif
    work *w=access.resident;
    if (!w->selected[i]) { w->selected[i]=1;w->touched[w->touched_count++]=i; }
}
static inline void source_insert(wait_access access, size_t id)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (access.backend==WAIT_EXTERNAL) { external_source_insert(access.external,id);return; }
#endif
    select_source(access,id);
}
/* Source positions refer to the current ordered callback view. Writes update
 * the backend collection itself, without borrowing a page or building a copy. */
static inline void source_erase(wait_access access, size_t position, size_t end)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (access.backend==WAIT_EXTERNAL) { external_source_erase(access.external,position,end);return; }
#endif
    work *w=access.resident;
    if (end<w->source_count)
        memmove(w->sources+position,w->sources+end,(w->source_count-end)*sizeof(*w->sources));
    w->source_count-=end-position;
}
/* Fragment base sources are defined solely by its events/anchors/closure.
 * Call conflict additions never enter this function (R19, no recursion). */
static void base_sources(wait_access access, size_t opening)
{
    entry stored=entry_read(access,opening);const entry *f=&stored;
    for (size_t k=f->event_position;access_ok(access) && k<ordered_count(access,WAIT_EVENTS);++k) {
        PGWT_WAITS_WORK(1);
        size_t i=ordered_id(access,WAIT_EVENTS,k);entry event=entry_read(access,i);const pgwt_stream_record *r=&event.r;
        if (barrier(r)) break;
        if (r->kind==1) select_source(access,i);
        if (i==f->closing) break;
    }
    if (f->anchored) for (size_t k=0;access_ok(access) && k<anchor_count(access);++k) {
        PGWT_WAITS_WORK(1);
        select_source(access,anchor_id(access,k));
    }
    if (f->fragment==FR_LOSS) {
        size_t k=lower_stamp(access,WAIT_EVENTS,f->boundary);
        for (;access_ok(access) && k<ordered_count(access,WAIT_EVENTS);++k) {
            PGWT_WAITS_WORK(1);
            size_t i=ordered_id(access,WAIT_EVENTS,k);entry event=entry_read(access,i);
            if (event.r.ts!=f->boundary || !barrier(&event.r)) break;
            select_source(access,i);
        }
    } else if (f->closing!=NONE) select_source(access,f->closing);
}
static void note(work *w, const char *s)
{
    size_t i=0;
    while (i<w->note_count && strcmp(w->notes[i],s)<0) ++i;
    if (i<w->note_count && !strcmp(w->notes[i],s)) return;
    for (size_t j=w->note_count;j>i;--j) w->notes[j]=w->notes[j-1];
    w->notes[i]=s;++w->note_count;
}
static int source_read(void *ctx, uint64_t index, uint32_t *out, size_t capacity, size_t *count)
{
    work *w=ctx;
    if (!count || index>w->source_count || (!out && capacity) ||
        (!capacity && index<w->source_count)) return -4;
    *count=0;
    if (index==w->source_count) return 0;
    size_t n=w->source_count-(size_t)index;if (n>capacity) n=capacity;
    memcpy(out,w->sources+(size_t)index,n*sizeof(*out));*count=n;return 0;
}
/* R02/R05/R06-R10: all closed-schema defaults are explicit. */
static pgwt_waits_observation initial(const entry *e)
{
    pgwt_waits_observation o={0};
    o.id=e->r.seq;o.episode=e->episode;o.observed_at=e->r.ts;o.word=e->r.val;
    o.start=some(e->r.ts);o.start_status="observed";o.call_family="none";o.ownership="none";
    return o;
}
static bool call_sources(wait_access access, size_t i, size_t j)
{
    work *w=notes_work(access);
    entry related=entry_read(access,j);const entry *other=&related;const pgwt_stream_record *s=&other->r;
    if (other->fragment) {
        note(w,"store_call_overlap");base_sources(access,j);
    }
    if (extent(s)) {
        note(w,s->kind==61 ? "store_coverage_lost" : "address_coverage_lost");select_source(access,j);
    }
    if (support(s) && j!=i) { note(w,"call_overlap");select_source(access,j); }
    return false;
}
static bool store_sources(wait_access access, size_t i, size_t j)
{ (void)i;select_source(access,j);return false; }
static void call_observation(wait_access access, size_t i, pgwt_waits_observation *o)
{
    work *w=notes_work(access);
    entry stored=entry_read(access,i);const entry *e=&stored;const pgwt_stream_record *r=&e->r;
    o->timing_source="kernel_call";o->call_seq=some(r->seq);
    o->ownership=e->conflict ? "unknown" : "kernel";
    o->word_unknown=(r->flags&256)!=0;
    o->word_status=o->word_unknown ? "unknown" : (r->flags&128) ? "exit" : "entry";
    if (r->flags&256) note(w,"word_unknown");
    if (r->flags&128) note(w,"word_read_at_exit");
    if (r->kind==53 || r->kind==54) {
        o->kind="open_at_stop";o->end_status="unknown_at_stop";note(w,"may_still_be_open");
    } else if (r->kind==66) {
        o->kind="end_not_observed";o->end_status="unobserved_bounded";o->end_upper=some(r->end);
        if (r->flags&1024) note(w,"terminated");
    } else {
        o->kind=(r->flags&256) ? "unclassified_call" : "completed_kernel_call";
        o->end=some(r->end);o->end_status="observed";o->duration_ns=some(r->end-r->ts);
    }
    size_t degree=e->candidate_count,m=e->failure;
    if (m!=NONE) {
        entry failure=entry_read(access,m);const pgwt_stream_record *f=&failure.r;
        o->call_family=hook(f)==1 ? "epoll" : "file";
        o->syscall=some((f->slp0>>8)&4095);select_source(access,m);
    } else {
        if (exceptional(r)) note(w,degree ? "ambiguous_entry_failure" : "missing_entry_failure");
        if (r->kind==20 || r->kind==53) { o->call_family="epoll";o->syscall=some(232); }
        else if (r->kind==22 || r->kind==54 || (r->flags&4)) o->call_family="file";
        else if (!(r->flags&256) && r->val>>24!=10) { o->call_family="epoll";o->syscall=some(232); }
        else o->call_family="unknown";
    }
    if (r->flags&512) note(w,"ownership_unknown");
    if (e->conflict) relations(access,i,call_sources);
    for (size_t j=e->first_owned;access_ok(access) && j!=NONE;j=entry_read(access,j).next_owned) {
        PGWT_WAITS_WORK(1);
        entry related=entry_read(access,j);const entry *other=&related;const pgwt_stream_record *s=&other->r;
        if (other->owner==i) {
            select_source(access,j);
            if (s->kind==30) note(w,"retry");
            if (s->kind==31) note(w,"timeout_completion");
            if (s->kind==32) note(w,"latch_completion");
        }
    }
}
static void store_observation(wait_access access, size_t i, pgwt_waits_observation *o)
{
    work *w=notes_work(access);
    entry stored=entry_read(access,i);const entry *e=&stored;
    o->word_status="store";o->timing_source="store_probe";
    o->start.present=e->start_known;o->start_status=e->start_known ? "observed" : "unobserved";
    if (!e->start_known) note(w,"first_store_start_unknown");
    base_sources(access,i);
    if (e->conflict) {
        note(w,"store_call_overlap");
        relations(access,i,store_sources);
    }
    switch (e->fragment) {
    case FR_CLOSED:
        o->kind="store_wait";o->end=some(e->boundary);o->end_status="observed";
        o->ownership=e->start_known && !e->conflict ? "store" : "unknown";
        if (e->start_known && !e->conflict) o->duration_ns=some(e->boundary-e->r.ts);
        break;
    case FR_EXIT:
        o->kind="diagnostic";o->end_status="unobserved_bounded";o->end_upper=some(e->boundary);
        o->ownership=e->conflict ? "unknown" : "none";
        note(w,"terminated");note(w,"trailing_store_at_exit");break;
    case FR_STOP:
        o->kind="open_at_stop";o->end_status="unknown_at_stop";o->ownership="unknown";
        note(w,"may_still_be_open");break;
    case FR_LOSS:
        o->kind="diagnostic";o->end_status="unobserved";o->ownership="unknown";
        for (size_t k=lower_stamp(access,WAIT_EVENTS,e->boundary);access_ok(access) && k<ordered_count(access,WAIT_EVENTS);++k) {
            PGWT_WAITS_WORK(1);
            entry event=entry_read(access,ordered_id(access,WAIT_EVENTS,k));
            const pgwt_stream_record *r=&event.r;
            if (r->ts!=e->boundary || !barrier(r)) break;
            note(w,r->kind==68 ? "address_coverage_lost" : "store_coverage_lost");
        }
        break;
    default:
        o->kind="diagnostic";o->end_status="unobserved";o->ownership=e->conflict ? "unknown" : "none";
        note(w,"stop_precedes_observation");break;
    }
}
/* Private retained descriptors use the same call reducer as batch. Relation
 * ownership has already been qualified by the append frontier. */
bool pgwt_waits_retained_candidate(const pgwt_stream_record *f, const pgwt_stream_record *o)
{ return candidate(f,o); }
int pgwt_waits_retained_call(const pgwt_stream_record *r, const pgwt_stream_record *failure,
                             uint64_t degree, pgwt_waits_observation *out,
                             const char **notes, size_t capacity)
{
    if (!r || !out || !notes || capacity<20 || !call(r) || degree>SIZE_MAX) return -4;
    work w={0};entry entries[2];unsigned char selected[2]={0};size_t touched[2]={0};
    memset(entries,0,sizeof(entries));
    w.entries=entries;w.count=failure ? 2:1;w.selected=selected;w.touched=touched;
    entries[0].r=*r;entries[0].episode=r->seq;entries[0].failure=failure ? 1:NONE;
    entries[0].candidate_count=(size_t)degree;entries[0].first_owned=NONE;
    /* flags 512 is a word/ownership qualifier, not a relation traversal. */
    entries[0].conflict=(r->flags&512)!=0;
    if (failure) entries[1].r=*failure;
    *out=initial(&entries[0]);call_observation(resident_access(&w),0,out);
    memcpy(notes,w.notes,w.note_count*sizeof(*notes));out->notes=notes;out->note_count=w.note_count;
    return 0;
}
/* Materialize only the resident provenance array. External membership already
 * supplies an ordered, paged source view for the duration of the sink call. */
static inline pgwt_waits_sources finish_sources(wait_access access, bool include_zero)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (access.backend==WAIT_EXTERNAL) return external_sources(access.external,include_zero);
#endif
    work *w=access.resident;
    source_erase(access,0,w->source_count);
    PGWT_REBUILD_SORT("W.touched", w->touched_count, sizeof(*w->touched), w->touched_count ? 1 : 0, 0);sort(w,w->touched,w->touched_count,0);
    for (size_t j=0;j<w->touched_count;++j) {
        PGWT_WAITS_WORK(1);
        size_t p=w->touched[j];w->selected[p]=0;
        if (include_zero || w->entries[p].r.seq) w->sources[w->source_count++]=w->entries[p].r.seq;
    }
    w->touched_count=0;
    return (pgwt_waits_sources){w->source_count,w,source_read};
}
static inline int access_error(wait_access access)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (access.backend==WAIT_EXTERNAL) return external_error(access.external);
#else
    (void)access;
#endif
    return 0;
}
static inline void clear_sources(wait_access access)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (access.backend==WAIT_EXTERNAL) external_sources_clear(access.external);
#else
    (void)access;
#endif
}
static inline void emission_event(wait_access access, const pgwt_waits_observation *o)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (access.backend==WAIT_EXTERNAL) external_emission_event(access.external,o);
#else
    (void)access;(void)o;
#endif
}
static int emit(wait_access access, const pgwt_waits_sink *sink, bool *store_zero)
{
    work *w=notes_work(access);
    /* R04/R05/R24: numeric IDs, no equal-stamp deduplication. */
    for (size_t k=0;access_ok(access) && k<ordered_count(access,WAIT_SEQUENCE);++k) {
        PGWT_WAITS_WORK(1);
        size_t i=ordered_id(access,WAIT_SEQUENCE,k);entry current=entry_read(access,i);entry *e=&current;
        if (!call(&e->r) && !e->fragment && !e->point) continue;
        w->note_count=0;source_insert(access,i);
        pgwt_waits_observation o=initial(e);
        if (call(&e->r)) call_observation(access,i,&o);
        else if (e->fragment) store_observation(access,i,&o);
        else {
            o.kind="point";o.word_status="latch";o.timing_source="point";
            o.end=some(e->r.ts);o.end_status="observed";
            o.no_kernel_wait=e->predecessor==NONE;
            if (e->predecessor!=NONE) { select_source(access,e->predecessor);note(w,"retry_without_observed_call"); }
        }
        o.source_seqs=finish_sources(access,false);
        o.notes=w->notes;o.note_count=w->note_count;
        emission_event(access,&o);
        if (!access_ok(access)) return access_error(access);
        int rc=sink->emit(sink->ctx,PGWT_WAITS_UPSERT,&o);
        if (rc) return access_error(access) ? access_error(access):rc;
        clear_sources(access);
    }
    if (access_ok(access) && store_zero && ordered_count(access,WAIT_EVENTS)) {
        entry last=entry_read(access,ordered_id(access,WAIT_EVENTS,ordered_count(access,WAIT_EVENTS)-1));
        *store_zero=last.r.kind==1 && last.r.val==0;
    }
    return access_error(access);
}
/* Publish only after the backend has completed cleanup successfully. */
static void publish(const pgwt_waits_input *in, pgwt_waits_result *out,
                    bool *store_zero, bool zero, int rc)
{
    if (!rc) *out=(pgwt_waits_result){PGWT_STREAM_VALID,in->source_token};
    if (!rc && store_zero) *store_zero=zero;
}
static int admit(const pgwt_waits_input *in, pgwt_waits_result *out, bool *store_zero,
                 bool *proceed)
{
    *proceed=false;
    if (store_zero) *store_zero=false;
    if (!out) return -4;
    *out=(pgwt_waits_result){PGWT_STREAM_INTERNAL_ERROR,NULL};
    if (!in || in->upstream<PGWT_STREAM_VALID || in->upstream>=PGWT_STREAM_INTERNAL_ERROR) return -4;
    /* R01/R03: refuse before touching cursor, allocator or sink. */
    if (in->upstream!=PGWT_STREAM_VALID || !in->has_lifetime) {
        *out=(pgwt_waits_result){in->upstream,in->source_token};return 0;
    }
    *proceed=true;
    return 0;
}
static int evaluate_control(const pgwt_waits_input *in, pgwt_waits_cursor *cursor,
                       const pgwt_waits_memory *memory, const pgwt_waits_sink *sink,
                       pgwt_waits_result *out, bool *store_zero)
{
    bool proceed;
    int admission=admit(in,out,store_zero,&proceed);
    if (admission || !proceed) return admission;
    if (!cursor || !cursor->rewind || !cursor->next || !memory || !memory->alloc ||
        !memory->release || !sink || !sink->emit) return -4;
    work *w=NULL;bool zero=false;
    int rc=memory->alloc(memory->ctx,sizeof(*w)+FIXED_WORKSPACE,(void **)&w);
    if (rc) return rc;
    if (!w) return -2;
    memset(w,0,sizeof(*w));w->memory=memory;
    rc=cursor->rewind(cursor->ctx);
    while (!rc) {
        PGWT_WAITS_WORK(1);
        pgwt_stream_record r;uint64_t ordinal;bool eof=false;
        rc=cursor->next(cursor->ctx,&r,&ordinal,&eof);
        if (rc || eof) break;
        if (r.pid!=in->pid) { rc=-4;break; }
        rc=append(w,r,ordinal);
    }
    if (!rc) rc=allocate(w,w->count,sizeof(*w->sequence),(void **)&w->sequence);
    if (!rc) rc=allocate(w,w->count,sizeof(*w->events),(void **)&w->events);
    if (!rc) rc=allocate(w,w->count,sizeof(*w->selected),(void **)&w->selected);
    if (!rc) rc=allocate(w,w->count,sizeof(*w->sources),(void **)&w->sources);
    if (!rc) rc=allocate(w,w->count,sizeof(*w->touched),(void **)&w->touched);
    if (!rc) {
        if (w->count) memset(w->selected,0,w->count);
        for (size_t i=0;i<w->count;++i) {
            PGWT_WAITS_WORK(1);
            if (index_member(WAIT_SUPPORTS,&w->entries[i])) ++w->supports.count;
            if (index_member(WAIT_EXTENTS,&w->entries[i])) ++w->extents.count;
            if (index_member(WAIT_FAILURES,&w->entries[i])) ++w->failure_count;
        }
        rc=allocate_interval(w,&w->supports);
        if (!rc) rc=allocate_interval(w,&w->extents);
        if (!rc) rc=allocate(w,w->failure_count,sizeof(*w->failures),(void **)&w->failures);
    }
    if (!rc) {
        size_t ns=0,ne=0,nf=0;
        for (size_t i=0;i<w->count;++i) {
            PGWT_WAITS_WORK(1);
            if (index_member(WAIT_SEQUENCE,&w->entries[i])) w->sequence[w->sequence_count++]=i;
            if (index_member(WAIT_EVENTS,&w->entries[i])) w->events[w->event_count++]=i;
            if (index_member(WAIT_SUPPORTS,&w->entries[i])) w->supports.items[ns++]=i;
            if (index_member(WAIT_EXTENTS,&w->entries[i])) w->extents.items[ne++]=i;
            if (index_member(WAIT_FAILURES,&w->entries[i])) w->failures[nf++]=i;
        }
        PGWT_REBUILD_SORT("W.sequence", w->sequence_count, sizeof(*w->sequence), w->sequence_count ? 1 : 0, 0);sort(w,w->sequence,w->sequence_count,false);PGWT_REBUILD_SORT("W.events", w->event_count, sizeof(*w->events), w->event_count ? 1 : 0, 0);sort(w,w->events,w->event_count,true);
        PGWT_REBUILD_SORT("W.failures", w->failure_count, sizeof(*w->failures), w->failure_count ? 1 : 0, 0);sort(w,w->failures,w->failure_count,2);
        build_interval(w,&w->supports);build_interval(w,&w->extents);
        for (size_t k=0;k<w->event_count;++k) w->entries[w->events[k]].event_position=k;
        identify_calls(resident_access(w));stores(resident_access(w),in);
        source_events(resident_access(w));rc=anchor_sources(resident_access(w));
        for (size_t i=0;i<w->count;++i) if (index_member(WAIT_FRAGMENTS,&w->entries[i])) ++w->fragments.count;
        if (!rc) rc=allocate_interval(w,&w->fragments);
    }
    if (!rc) {
        size_t nf=0;
        for (size_t i=0;i<w->count;++i) if (index_member(WAIT_FRAGMENTS,&w->entries[i])) w->fragments.items[nf++]=i;
        build_interval(w,&w->fragments);
        ownership(resident_access(w));episodes(resident_access(w));
        rc=emit(resident_access(w),sink,store_zero ? &zero:NULL);
    }
    release_interval(w,&w->fragments);release_interval(w,&w->extents);release_interval(w,&w->supports);
    release(w,w->failures,w->failure_count*sizeof(*w->failures));
    release(w,w->anchor_sources,w->anchor_count*sizeof(*w->anchor_sources));
    release(w,w->touched,w->count*sizeof(*w->touched));
    release(w,w->sources,w->count*sizeof(*w->sources));
    release(w,w->selected,w->count*sizeof(*w->selected));
    release(w,w->events,w->count*sizeof(*w->events));
    release(w,w->sequence,w->count*sizeof(*w->sequence));
    release(w,w->entries,w->capacity*sizeof(*w->entries));
    memory->release(memory->ctx,w,sizeof(*w)+FIXED_WORKSPACE);
    publish(in,out,store_zero,zero,rc);
    return rc;
}
int pgwt_waits_evaluate(const pgwt_waits_input *in, pgwt_waits_cursor *cursor,
                       const pgwt_waits_memory *memory, const pgwt_waits_sink *sink,
                       pgwt_waits_result *out)
{
    return evaluate_control(in,cursor,memory,sink,out,NULL);
}
/* Private P6 boundary: same batch result plus the final eligible store state.
 * No source/work arrays survive the call. Not part of the public interface. */
int pgwt_waits_evaluate_retained(const pgwt_waits_input *in, pgwt_waits_cursor *cursor,
                               const pgwt_waits_memory *memory, const pgwt_waits_sink *sink,
                               pgwt_waits_result *out, bool *store_zero)
{
    return evaluate_control(in,cursor,memory,sink,out,store_zero);
}

#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
#include "pure_waits_external.h"
#include "pure_sort.h"
#include <errno.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/types.h>
#include <unistd.h>

#ifndef PGWT_REBUILD_PHASE
#define PGWT_REBUILD_PHASE(name, detail, begin) ((void)0)
#endif
#ifndef PGWT_P6_W_FAMILY
#define PGWT_P6_W_FAMILY(name, count) ((void)0)
#endif
/* The boundary check uses a frozen pure_life_build.h without this macro.
 * Every real build uses the header's definition instead of this fallback. */
#ifndef PGWT_LB_FITS
#define PGWT_LB_FITS(type) (2 * (sizeof(type) + 8) <= 512u)
#endif
/* Disk descriptors retain the batch reducer's identities. Only a fixed page
 * cache and scalar traversal state are resident. Sequence and interval indexes
 * are external sorts; source membership is a disk order-statistic tree, so a
 * long provenance chain needs neither an array nor an extra sort per emit.
 * U5 owns consolidation of the opt-in store/episode orchestration. */
enum { X_RAW, X_SEQUENCE, X_EVENTS, X_FAILURES, X_SUPPORTS, X_EXTENTS,
       X_FRAGMENTS, X_MEMBERSHIP, X_ANCHORS, X_FILES, X_PAGES=32, X_PAGE=4096 };
typedef struct {
    entry e;
    size_t rank, zero_next;
    bool zero_selected;
} x_entry;
typedef struct { size_t id; uint64_t maximum; } x_link;
typedef struct { uint64_t total; bool selected; } x_member;
typedef struct {
    uint64_t page, age;
    size_t bytes;
    bool valid, dirty;
    unsigned char data[X_PAGE];
} x_page;
typedef struct {
    FILE *file;
    char *path;
    size_t path_bytes, width, count;
    bool owned;
    uint64_t clock;
    x_page pages[X_PAGES];
} x_file;
struct x_work {
    const pgwt_b_env *env;
    const pgwt_waits_memory *memory;
    x_file files[X_FILES];
    pgwt_sort *sorter;
    size_t count, selected, single_rank, zero_sources, first_zero, visible_zero_sources;
    bool source_tree_active;
    int rc;
    work reducer;
    unsigned sort_mode;
};
typedef struct { pgwt_stream_record r; uint64_t ordinal; size_t id; } x_key;

static void x_error(x_work *x, int rc)
{ if (!x->rc) x->rc=rc; }
static void x_io(x_work *x, const char *operation, int error)
{
    if (x->env->disk_error)
        x->env->disk_error(x->env->diagnostic_ctx,operation,error);
    x_error(x,-3);
}
static int x_alloc(x_work *x, size_t n, void **out)
{
    *out=NULL;
    int rc=x->memory->alloc(x->memory->ctx,n,out);
    if (!rc && !*out) rc=-2;
    x_error(x,rc);return rc;
}
static bool x_offset(x_work *x, uint64_t row, size_t width, off_t *out)
{
    if (width && row>(uint64_t)INT64_MAX/width) { x_error(x,-4);return false; }
    uint64_t value=row*width;
    *out=(off_t)value;
    if (*out<0 || (uint64_t)*out!=value) { x_error(x,-4);return false; }
    return true;
}
static void x_flush_page(x_work *x, x_file *f, x_page *p)
{
    if (x->rc || !p->dirty) return;
    off_t offset;
    if (!x_offset(x,p->page,X_PAGE/f->width*f->width,&offset)) return;
    if (fseeko(f->file,offset,SEEK_SET)) { x_io(x,"P6.fseeko",errno);return; }
    if (fwrite(p->data,1,p->bytes,f->file)!=p->bytes) { x_io(x,"P6.fwrite",errno);return; }
    p->dirty=false;
}
static x_page *x_page_get(x_work *x, x_file *f, size_t row)
{
    if (x->rc) return NULL;
    size_t per=X_PAGE/f->width;
    uint64_t page=row/per;
    x_page *old=&f->pages[0];
    for (unsigned i=0;i<X_PAGES;++i) {
        x_page *p=&f->pages[i];
        if (p->valid && p->page==page) { p->age=++f->clock;return p; }
        if (!p->valid || (old->valid && p->age<old->age)) old=p;
    }
    x_flush_page(x,f,old);
    if (x->rc) return NULL;
    memset(old,0,sizeof(*old));
    old->page=page;old->valid=true;old->age=++f->clock;
    size_t first=(size_t)page*per;
    if (first<f->count) {
        size_t rows=f->count-first;if (rows>per) rows=per;
        old->bytes=rows*f->width;
        off_t offset;
        if (!x_offset(x,first,f->width,&offset)) return NULL;
        if (fseeko(f->file,offset,SEEK_SET)) { x_io(x,"P6.fseeko",errno);return NULL; }
        if (fread(old->data,1,old->bytes,f->file)!=old->bytes) {
            x_io(x,"P6.fread",ferror(f->file) ? errno:EIO);return NULL;
        }
    }
    return old;
}
static void x_get(x_work *x, unsigned which, size_t row, void *out)
{
    x_file *f=&x->files[which];memset(out,0,f->width);
    if (x->rc) return;
    if (row>=f->count) { x_error(x,-4);return; }
    x_page *p=x_page_get(x,f,row);
    if (p) memcpy(out,p->data+(row%(X_PAGE/f->width))*f->width,f->width);
}
static void x_put(x_work *x, unsigned which, size_t row, const void *value)
{
    x_file *f=&x->files[which];
    if (x->rc) return;
    off_t ignored;
    if (row>f->count || row==SIZE_MAX || !x_offset(x,row+1,f->width,&ignored)) {
        x_error(x,-4);return;
    }
    x_page *p=x_page_get(x,f,row);
    if (!p) return;
    size_t pos=(row%(X_PAGE/f->width))*f->width;
    memcpy(p->data+pos,value,f->width);p->dirty=true;
    if (pos+f->width>p->bytes) p->bytes=pos+f->width;
    if (row==f->count) ++f->count;
}
static x_entry x_record(x_work *x, size_t id)
{ x_entry e;memset(&e,0,sizeof(e));x_get(x,X_RAW,id,&e);return e; }
static x_link x_index(x_work *x, unsigned which, size_t rank)
{ x_link link={0};x_get(x,which,rank,&link);return link; }
static size_t x_id(x_work *x, unsigned which, size_t rank)
{ return x_index(x,which,rank).id; }
static entry external_entry_read(x_work *x, size_t id)
{ return x_record(x,id).e; }
static void external_entry_write(x_work *x, size_t id, const entry *e)
{
    x_entry stored=x_record(x,id);
    stored.e=*e;
    if (!x->rc) x_put(x,X_RAW,id,&stored);
}
static size_t external_count(x_work *x) { return x->count; }
static unsigned external_file(wait_index index)
{
    static const unsigned files[]={X_SEQUENCE,X_EVENTS,X_FAILURES,X_SUPPORTS,X_EXTENTS,X_FRAGMENTS};
    return files[index];
}
static size_t external_index_count(x_work *x, wait_index index)
{ return x->files[external_file(index)].count; }
static size_t external_index_id(x_work *x, wait_index index, size_t position)
{ return x_id(x,external_file(index),position); }
static void external_event_write(x_work *x, size_t position, size_t id)
{
    x_link link=x_index(x,X_EVENTS,position);link.id=id;
    x_put(x,X_EVENTS,position,&link);
}
static void external_event_resize(x_work *x, size_t count)
{ if (!x->rc) x->files[X_EVENTS].count=count; }
static void external_anchor_write(x_work *x, size_t position, size_t id)
{
    x_link link={id,0};x_put(x,X_ANCHORS,position,&link);
}
static uint64_t external_maximum_read(x_work *x, wait_index index, size_t position)
{ return x_index(x,external_file(index),position).maximum; }
static void external_maximum_write(x_work *x, wait_index index, size_t position, uint64_t maximum)
{
    x_link link=x_index(x,external_file(index),position);
    link.maximum=maximum;x_put(x,external_file(index),position,&link);
}
static bool external_ok(x_work *x) { return !x->rc; }
static work *external_notes(x_work *x) { return &x->reducer; }
static size_t external_anchor_count(x_work *x) { return x->files[X_ANCHORS].count; }
static size_t external_anchor_id(x_work *x, size_t position) { return x_id(x,X_ANCHORS,position); }
static void external_ownership_event(x_work *x)
{ (void)x;PGWT_P6_W_FAMILY("ownership",1); }
static void external_matching_event(x_work *x)
{ (void)x;PGWT_P6_W_FAMILY("matching",1); }
static void x_open(x_work *x, unsigned which, size_t width)
{
    x_file *f=&x->files[which];f->width=width;
    const char *dir=x->env->config->scratch_dir;
    size_t n=strlen(dir);
    if (n>SIZE_MAX-40) { x_error(x,-4);return; }
    f->path_bytes=n+40;
    if (x_alloc(x,f->path_bytes,(void **)&f->path)) return;
    f->path[0]=0;
    int length=snprintf(f->path,f->path_bytes,"%s/pgwt-W-%u-XXXXXX",dir,which);
    if (length<0 || (size_t)length>=f->path_bytes) { x_error(x,-4);return; }
    int fd=mkstemp(f->path);
    if (fd<0) { x_io(x,"P6.mkstemp",errno);f->path[0]=0;return; }
    f->owned=true;f->file=fdopen(fd,"w+b");
    if (!f->file) { int error=errno;x_io(x,"P6.fdopen",error);if (close(fd)) x_io(x,"P6.close",errno);return; }
    if (setvbuf(f->file,NULL,_IONBF,0)) x_io(x,"P6.setvbuf",errno);
}
static void x_cleanup(x_work *x)
{
    if (x->sorter) { x_error(x,pgwt_sort_close(x->sorter));x->sorter=NULL; }
    for (unsigned i=0;i<X_FILES;++i) {
        x_file *f=&x->files[i];
        if (f->file) {
            for (unsigned j=0;j<X_PAGES;++j) x_flush_page(x,f,&f->pages[j]);
            if (fflush(f->file)) x_io(x,"P6.fflush",errno);
            if (fclose(f->file)) x_io(x,"P6.fclose",errno);
        }
        if (f->owned) {
            if (remove(f->path)) {
                int error=errno;x_io(x,"P6.remove",error);
                /* Retry cleanup once. Persistent failure stays an error;
                 * the observable remove seam identifies the residual path. */
                if (remove(f->path)) x_io(x,"P6.remove",errno);
            }
        }
        if (f->path) x->memory->release(x->memory->ctx,f->path,f->path_bytes);
    }
}
static int x_compare(const void *a, const void *b, void *ctx)
{
    x_key u,v;memcpy(&u,a,sizeof(u));memcpy(&v,b,sizeof(v));
    unsigned which=*(unsigned *)ctx;
    unsigned mode=which==X_SEQUENCE ? 0:which==X_EVENTS ? 1:2;
    entry x=initialize_entry(u.r,u.ordinal),y=initialize_entry(v.r,v.ordinal);
    return less(&x,&y,mode,u.id,v.id) ? -1:less(&y,&x,mode,v.id,u.id);
}
static void x_build_index(x_work *x, unsigned which)
{
    const pgwt_life_config *c=x->env->config;
    x->sort_mode=which;
    pgwt_sort_config config={sizeof(x_key),c->buffer_bytes,c->fan_in,c->scratch_dir,
        {c->memory.ctx,c->memory.alloc,c->memory.release},x_compare,&x->sort_mode};
    if (x->rc) return;
    _Static_assert(PGWT_LB_FITS(x_key), "external buffer must fit x_key");
    x_error(x,pgwt_sort_open(&config,&x->sorter));
    for (size_t i=0;!x->rc && i<x->count;++i) {
        x_entry e=x_record(x,i);const pgwt_stream_record *r=&e.e.r;
        wait_index index=which==X_SEQUENCE ? WAIT_SEQUENCE:which==X_EVENTS ? WAIT_EVENTS:
            which==X_FAILURES ? WAIT_FAILURES:which==X_SUPPORTS ? WAIT_SUPPORTS:
            which==X_EXTENTS ? WAIT_EXTENTS:WAIT_FRAGMENTS;
        bool keep=index_member(index,&e.e);
        if (keep && !x->rc) {
            x_key key={*r,e.e.ordinal,i};x_error(x,pgwt_sort_push(x->sorter,&key));
        }
    }
    if (!x->rc) x_error(x,pgwt_sort_finish(x->sorter));
    uint64_t matched_stamp=0;bool have_matched=false;
    for (;;) {
        if (x->rc) break;
        x_key key;bool eof=false;x_error(x,pgwt_sort_next(x->sorter,&key,&eof));
        if (x->rc || eof) break;
        size_t rank=x->files[which].count;
        if (which==X_FAILURES && ((key.r.val>>8)&255)==2 &&
            (hook(&key.r)==1 || hook(&key.r)==2) && (!have_matched || matched_stamp!=key.r.ts)) {
            matched_stamp=key.r.ts;have_matched=true;PGWT_P6_W_FAMILY("matching-group",1);
        }
        x_link link={key.id,0};x_put(x,which,rank,&link);
        if (which==X_SEQUENCE || which==X_EVENTS) {
            x_entry e=x_record(x,key.id);
            if (which==X_SEQUENCE) e.rank=rank;else e.e.event_position=rank;
            x_put(x,X_RAW,key.id,&e);
        }
    }
    /* The final index keeps its fixed sorter workspace until the last emit;
     * this also gives every streaming-family retention control a measured
     * peak while the same fixed production workspace is live. */
    if (which!=X_FRAGMENTS && x->sorter) {
        x_error(x,pgwt_sort_close(x->sorter));x->sorter=NULL;
    }
}
/* Update one membership leaf and its balanced-tree ancestors. No n-sized
 * active set exists; totals permit ranked callback paging and sparse reset. */
static void x_mark(x_work *x, size_t rank, bool selected)
{
    size_t lo=0,hi=x->files[X_SEQUENCE].count;
    while (lo<hi && !x->rc) {
        size_t mid=lo+(hi-lo)/2;x_member m={0};x_get(x,X_MEMBERSHIP,mid,&m);
        if (selected) ++m.total;else --m.total;
        if (mid==rank) m.selected=selected;
        x_put(x,X_MEMBERSHIP,mid,&m);
        if (rank==mid) break;
        if (rank<mid) hi=mid;else lo=mid+1;
    }
}
static void x_select(x_work *x, size_t id)
{
    x_entry e=x_record(x,id);
    if (x->rc || !e.e.r.seq) return;
    if (!x->selected) {
        x->single_rank=e.rank;x->selected=1;
        PGWT_P6_W_FAMILY("source-membership",1);return;
    }
    if (!x->source_tree_active) {
        if (e.rank==x->single_rank) return;
        x_mark(x,x->single_rank,true);x->source_tree_active=true;
    }
    x_member m={0};x_get(x,X_MEMBERSHIP,e.rank,&m);
    if (m.selected) return;
    x_mark(x,e.rank,true);++x->selected;PGWT_P6_W_FAMILY("source-membership",1);
}
static size_t x_selected_rank(x_work *x, uint64_t rank)
{
    size_t lo=0,hi=x->files[X_SEQUENCE].count;
    while (lo<hi && !x->rc) {
        size_t mid=lo+(hi-lo)/2;x_member m={0},left={0};x_get(x,X_MEMBERSHIP,mid,&m);
        if (lo<mid) x_get(x,X_MEMBERSHIP,lo+(mid-lo)/2,&left);
        if (rank<left.total) hi=mid;
        else {
            rank-=left.total;
            if (m.selected && rank==0) return mid;
            if (m.selected) --rank;
            lo=mid+1;
        }
    }
    x_error(x,-4);return 0;
}
static int x_sources_read(void *ctx, uint64_t index, uint32_t *out, size_t capacity, size_t *count)
{
    x_work *x=ctx;
    if (!count || index>x->selected || (!out && capacity) || (!capacity && index<x->selected)) return -4;
    *count=0;
    while (!x->rc && index<x->selected && *count<capacity) {
        size_t rank=x->source_tree_active ? x_selected_rank(x,index):x->single_rank;
        ++index;
        x_entry e=x_record(x,x_id(x,X_SEQUENCE,rank));
        if (!x->rc) out[(*count)++]=e.e.r.seq;
    }
    return x->rc;
}
static void x_clear_sources(x_work *x)
{
    if (!x->source_tree_active) { x->selected=0;return; }
    while (x->selected && !x->rc) {
        size_t rank=x_selected_rank(x,0);x_mark(x,rank,false);--x->selected;
    }
    x->source_tree_active=false;
}
static int external_error(x_work *x) { return x->rc; }
static void external_source_insert(x_work *x, size_t id)
{
    x_entry e=x_record(x,id);
    if (x->rc) return;
    if (e.e.r.seq) { x_select(x,id);return; }
    /* Unsequenced members precede positive sequence values in the source
     * view. Their sparse disk chain preserves membership without a RAM set. */
    if (e.zero_selected) return;
    e.zero_selected=true;e.zero_next=x->zero_sources ? x->first_zero:NONE;
    x_put(x,X_RAW,id,&e);
    if (!x->rc) { x->first_zero=id;++x->zero_sources; }
}
static void external_zero_erase(x_work *x)
{
    x_entry e=x_record(x,x->first_zero);
    if (x->rc) return;
    size_t next=e.zero_next;e.zero_selected=false;x_put(x,X_RAW,x->first_zero,&e);
    if (!x->rc) { x->first_zero=next;--x->zero_sources; }
}
static void external_source_erase(x_work *x, size_t position, size_t end)
{
    for (size_t remaining=end-position;remaining && !x->rc;--remaining) {
        size_t rank=position;
        if (rank<x->visible_zero_sources) {
            external_zero_erase(x);
            if (!x->rc) --x->visible_zero_sources;
            continue;
        }
        rank-=x->visible_zero_sources;
        if (x->source_tree_active) x_mark(x,x_selected_rank(x,rank),false);
        --x->selected;
    }
}
static void external_sources_clear(x_work *x)
{
    x_clear_sources(x);
    while (x->zero_sources && !x->rc) external_zero_erase(x);
    x->visible_zero_sources=0;
}
static int external_source_read(void *ctx, uint64_t index, uint32_t *out,
                                size_t capacity, size_t *count)
{
    x_work *x=ctx;
    size_t total=x->selected+x->visible_zero_sources;
    if (!count || index>total || (!out && capacity) || (!capacity && index<total)) return -4;
    *count=0;
    while (index<x->visible_zero_sources && *count<capacity) {
        out[(*count)++]=0;++index;
    }
    if (*count==capacity) return x->rc;
    size_t n=0;
    int rc=x_sources_read(x,index-x->visible_zero_sources,out+*count,capacity-*count,&n);
    *count+=n;return rc;
}
static pgwt_waits_sources external_sources(x_work *x, bool include_zero)
{
    x->visible_zero_sources=include_zero ? x->zero_sources:0;
    return (pgwt_waits_sources){x->selected+x->visible_zero_sources,x,external_source_read};
}
static void external_emission_event(x_work *x, const pgwt_waits_observation *o)
{
    (void)x;(void)o;
    PGWT_P6_W_FAMILY("observation",1);PGWT_P6_W_FAMILY("note",o->note_count);
    PGWT_P6_W_FAMILY("provenance",x->selected);
}
int pgwt_waits_evaluate_external(const pgwt_b_env *env, const pgwt_waits_input *in,
    pgwt_waits_cursor *cursor, const pgwt_waits_sink *sink, pgwt_waits_result *out, bool *store_zero)
{
    bool proceed;
    int admission=admit(in,out,store_zero,&proceed);
    if (admission || !proceed) return admission;
    if (!env || !env->config || !env->config->scratch_dir || !env->config->memory.alloc ||
        !env->config->memory.release || !cursor || !cursor->rewind || !cursor->next || !sink || !sink->emit) return -4;
    PGWT_REBUILD_PHASE("W_evaluate",0,1);
    const pgwt_waits_memory *memory=&env->config->memory;
    x_work *x=NULL;size_t charge=sizeof(*x)+FIXED_WORKSPACE;
    int rc=memory->alloc(memory->ctx,charge,(void **)&x);
    if (!rc && !x) rc=-2;
    if (rc) { PGWT_REBUILD_PHASE("W_evaluate",0,0);return rc; }
    memset(x,0,sizeof(*x));x->env=env;x->memory=memory;
    void *previous=NULL;pgwt_b_disk_report reporter=NULL;
    if (env->disk_error) pgwt_sort_build_disk_scope(env->diagnostic_ctx,env->disk_error,&previous,&reporter);
    for (unsigned i=0;!x->rc && i<X_FILES;++i) x_open(x,i,i==X_RAW ? sizeof(x_entry):i==X_MEMBERSHIP ? sizeof(x_member):sizeof(x_link));
    if (!x->rc) x_error(x,cursor->rewind(cursor->ctx));
    while (!x->rc) {
        pgwt_stream_record r;uint64_t ordinal;bool eof=false;
        x_error(x,cursor->next(cursor->ctx,&r,&ordinal,&eof));
        if (x->rc || eof) break;
        if (r.pid!=in->pid) { x_error(x,-4);break; }
        x_entry e={0};e.e=initialize_entry(r,ordinal);
        x_put(x,X_RAW,x->count,&e);
        if (!x->rc) { ++x->count;PGWT_P6_W_FAMILY("raw",1); }
    }
    for (unsigned i=X_SEQUENCE;!x->rc && i<=X_EXTENTS;++i) x_build_index(x,i);
    for (unsigned i=X_SUPPORTS;!x->rc && i<=X_EXTENTS;++i) index_maximum(external_interval(x,(wait_index)(WAIT_SUPPORTS+i-X_SUPPORTS)),0,x->files[i].count);
    if (!x->rc) { identify_calls(external_access(x));stores(external_access(x),in);source_events(external_access(x)); }
    x_build_index(x,X_FRAGMENTS);
    if (!x->rc) index_maximum(external_interval(x,WAIT_FRAGMENTS),0,x->files[X_FRAGMENTS].count);
    if (!x->rc) { ownership(external_access(x));episodes(external_access(x)); }
    if (!x->rc) x_error(x,anchor_sources(external_access(x)));
    for (size_t i=0;!x->rc && i<x->files[X_SEQUENCE].count;++i) {
        x_member m={0};x_put(x,X_MEMBERSHIP,i,&m);
    }
    const char *const families[]={"raw","sequence","event","failure","support","extent","fragment","source-tree","anchor"};
    for (unsigned i=1;i<X_FILES;++i) { (void)families;PGWT_P6_W_FAMILY(families[i],x->files[i].count); }
    bool zero=false;
    if (!x->rc) x_error(x,emit(external_access(x),sink,&zero));
    x_cleanup(x);rc=x->rc;
    if (env->disk_error) { void *ignored;pgwt_b_disk_report ignored_report;
        pgwt_sort_build_disk_scope(previous,reporter,&ignored,&ignored_report); }
    memory->release(memory->ctx,x,charge);
    PGWT_REBUILD_PHASE("W_evaluate",0,0);
    publish(in,out,store_zero,zero,rc);
    return rc;
}
#endif
