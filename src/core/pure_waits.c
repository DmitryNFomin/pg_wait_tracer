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

static size_t lower_stamp(work *w, const size_t *v, size_t n, uint64_t stamp)
{
    size_t lo=0,hi=n;
    while (lo<hi) {
        PGWT_WAITS_WORK(1);
        size_t mid=lo+(hi-lo)/2;
        if (w->entries[v[mid]].r.ts<stamp) lo=mid+1; else hi=mid;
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
static size_t match(work *w, size_t index, size_t *degree)
{
    size_t found=NONE;
    *degree=0;
    if (!exceptional(&w->entries[index].r)) return NONE;
    uint64_t stamp=w->entries[index].r.ts;
    size_t begin=lower_stamp(w,w->failures,w->failure_count,stamp);
    for (size_t k=begin;k<w->failure_count;++k) {
        PGWT_WAITS_WORK(1);
        size_t j=w->failures[k];
        if (w->entries[j].r.ts>stamp) break;
        if (candidate(&w->entries[j].r,&w->entries[index].r)) { found=j; ++*degree; }
    }
    if (*degree!=1) return NONE;
    size_t users=0;
    begin=lower_stamp(w,w->supports.items,w->supports.count,stamp);
    for (size_t k=begin;k<w->supports.count;++k) {
        PGWT_WAITS_WORK(1);
        size_t j=w->supports.items[k];
        if (w->entries[j].r.ts>stamp) break;
        if (candidate(&w->entries[found].r,&w->entries[j].r)) ++users;
    }
    return users==1 ? found : NONE;
}
static void identify_calls(work *w)
{
    /* R03: resolve call identity/provenance before constructing stores and
     * qualifying ownership. Raw call stamps/flags are the call descriptors;
     * closed-schema objects are materialized only for their sink callback. */
    for (size_t i=0;i<w->count;++i) {
        PGWT_WAITS_WORK(1);
        entry *e=&w->entries[i];
        if (call(&e->r)) e->failure=match(w,i,&e->candidate_count);
    }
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
    entry e={0}; e.r=r; e.ordinal=ordinal; e.episode=r.seq;
    e.owner=e.predecessor=e.closing=e.failure=NONE;
    e.event_position=e.first_owned=e.next_owned=NONE;
    w->entries[w->count++]=e;
    return 0;
}
/* In-place heapsort, with constant workspace; no library sorting allocation. */
static bool less(work *w, size_t a, size_t b, unsigned mode)
{
    PGWT_WAITS_WORK(1);
    const pgwt_stream_record *x=&w->entries[a].r,*y=&w->entries[b].r;
    if (mode) {
        if (x->ts!=y->ts) return x->ts<y->ts;
        if (mode==1 && barrier(x)!=barrier(y)) return barrier(x);
    }
    if (x->seq!=y->seq) return x->seq<y->seq;
    return w->entries[a].ordinal<w->entries[b].ordinal;
}
static void sift(work *w, size_t *v, size_t root, size_t n, unsigned mode)
{
    while (root<n/2) {
        PGWT_WAITS_WORK(1);
        size_t child=root*2+1;
        if (child+1<n && less(w,v[child],v[child+1],mode)) ++child;
        if (!less(w,v[root],v[child],mode)) break;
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
    while (ordered<n && !less(w,v[ordered],v[ordered-1],mode)) ++ordered;
    if (ordered==n) return;
    for (size_t i=n/2;i>0;--i) sift(w,v,i-1,n,mode);
    for (size_t i=n;i>1;--i) {
        PGWT_WAITS_WORK(1);
        size_t t=v[0];v[0]=v[i-1];v[i-1]=t;sift(w,v,0,i-1,mode);
    }
}
static uint64_t endpoint(const entry *e)
{ return e->fragment ? e->boundary : e->r.end; }
static uint64_t index_maximum(work *w, intervals *v, size_t lo, size_t hi)
{
    if (lo==hi) return 0;
    PGWT_WAITS_WORK(1);
    size_t mid=lo+(hi-lo)/2;
    uint64_t a=index_maximum(w,v,lo,mid),b=index_maximum(w,v,mid+1,hi);
    const entry *e=&w->entries[v->items[mid]];
    uint64_t end=endpoint(e);
    /* Empty supports cannot match an overlap/eligibility query. Keep their
     * entries for stamp matching, but do not let them defeat subtree pruning.
     * Inclusive anchor barriers are checked separately, including empty ones. */
    if (e->r.ts>=end) end=0;
    if (a>end) end=a;
    if (b>end) end=b;
    return v->maximum[mid]=end;
}
/* A callback returning true ends a query early. Point queries implement
 * ts<=stamp<end; interval queries implement strict nonempty intersection.
 * Recursion is bounded by size_t bits, charged in FIXED_WORKSPACE. */
typedef bool (*relation_fn)(work *, size_t, size_t);
static bool query(work *w, const intervals *v, size_t lo, size_t hi,
                  uint64_t a, uint64_t b, bool point, size_t context, relation_fn fn)
{
    if (lo==hi || (!point && a>=b)) return false;
    PGWT_WAITS_WORK(1);
    size_t mid=lo+(hi-lo)/2;
    if (v->maximum[mid]<=a) return false;
    if (query(w,v,lo,mid,a,b,point,context,fn)) return true;
    size_t i=v->items[mid];entry *e=&w->entries[i];
    if (point ? e->r.ts>b : e->r.ts>=b) return false;
    if ((point ? e->r.ts<=a && a<endpoint(e) : overlap(a,b,e->r.ts,endpoint(e))) &&
        fn(w,context,i)) return true;
    return query(w,v,mid+1,hi,a,b,point,context,fn);
}
static bool ineligible(work *w, size_t flags, size_t i)
{
    const pgwt_stream_record *e=&w->entries[i].r;
    return e->kind==61 || !(flags&64);
}
static bool eligible(work *w, const pgwt_stream_record *r)
{
    return !query(w,&w->extents,0,w->extents.count,r->ts,r->ts,true,r->flags,ineligible);
}
static void build_interval(work *w, intervals *v)
{
    PGWT_REBUILD_SORT(v == &w->supports ? "W.supports" : v == &w->extents ? "W.extents" : "W.fragments",
                      v->count, sizeof(*v->items), v->count ? 1 : 0, 0);
    sort(w,v->items,v->count,2);
    index_maximum(w,v,0,v->count);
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
static bool conflict(work *w, size_t i, size_t j)
{
    if (i!=j) w->entries[i].conflict=true;
    return false;
}
static void relations(work *w, size_t i, relation_fn fn)
{
    entry *e=&w->entries[i];uint64_t end=endpoint(e);
    query(w,&w->supports,0,w->supports.count,e->r.ts,end,false,i,fn);
    if (call(&e->r)) {
        query(w,&w->fragments,0,w->fragments.count,e->r.ts,end,false,i,fn);
        query(w,&w->extents,0,w->extents.count,e->r.ts,end,false,i,fn);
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
static bool anchor(work *w, size_t index, uint64_t *stamp)
{
    const pgwt_stream_record *s=&w->entries[index].r;
    bool found=false,agree=true; uint32_t word=0;
    for (size_t i=0;i<w->count;++i) {
        PGWT_WAITS_WORK(1);
        const pgwt_stream_record *r=&w->entries[i].r; uint64_t t;
        if (!read_stamp(r,&t) || t>=s->ts || (r->seq && r->seq>=s->seq)) continue;
        if (!found || t>*stamp) { found=true;*stamp=t;word=r->val;agree=true; }
        else if (t==*stamp && r->val!=word) agree=false;
    }
    if (!found || !agree || word==s->val || !s->val) return false;
    for (size_t i=0;i<w->count;++i) {
        PGWT_WAITS_WORK(1);
        const pgwt_stream_record *r=&w->entries[i].r;
        if (extent(r) && r->ts<=s->ts && r->end>=*stamp) return false;
        if (r->ts<*stamp || r->ts>s->ts) continue;
        if ((r->kind==60 && hook(r)>=1 && hook(r)<=5) ||
            (call(r) && (r->flags&(128|256|512))) || r->kind==67 || r->kind==65) return false;
    }
    return true;
}
/* Only the first store can be anchored. Cache that read set once: a long
 * fragment may overlap many disjoint calls, each needing its base sources. */
static int anchor_sources(work *w)
{
    size_t first=NONE;
    for (size_t i=0;i<w->count;++i) {
        PGWT_WAITS_WORK(1);
        if (w->entries[i].anchored) { first=i;break; }
    }
    if (first==NONE) return 0;
    const entry *f=&w->entries[first];
    for (size_t i=0;i<w->count;++i) {
        PGWT_WAITS_WORK(1);
        const pgwt_stream_record *r=&w->entries[i].r;uint64_t t;
        if (read_stamp(r,&t) && t==f->anchor && r->seq && r->seq<f->r.seq) ++w->anchor_count;
    }
    int rc=allocate(w,w->anchor_count,sizeof(*w->anchor_sources),(void **)&w->anchor_sources);
    if (rc) return rc;
    size_t n=0;
    for (size_t i=0;i<w->count;++i) {
        PGWT_WAITS_WORK(1);
        const pgwt_stream_record *r=&w->entries[i].r;uint64_t t;
        if (read_stamp(r,&t) && t==f->anchor && r->seq && r->seq<f->r.seq) w->anchor_sources[n++]=i;
    }
    return 0;
}
/* R15-R18: only event metadata is retained, not output objects/source arrays. */
static void stores(work *w, const pgwt_waits_input *in)
{
    size_t active=NONE,first=NONE; bool zero=false;
    for (size_t k=0;k<w->event_count;++k) {
        PGWT_WAITS_WORK(1);
        size_t i=w->events[k]; entry *e=&w->entries[i]; pgwt_stream_record *r=&e->r;
        if (barrier(r)) {
            if (active!=NONE) {
                entry *a=&w->entries[active];a->fragment=FR_LOSS;a->boundary=r->ts;a->closing=i;
            }
            active=NONE;zero=false;continue;
        }
        if (first==NONE) first=i; /* First kind 1 BEFORE eligibility filtering. */
        if (!eligible(w,r)) continue;
        e->store_eligible=true;
        if (active!=NONE) {
            entry *a=&w->entries[active];
            if (a->r.val==r->val) continue; /* same-word provenance, no restart */
            a->fragment=FR_CLOSED;a->boundary=r->ts;a->closing=i;
            active=NONE;zero=true;
        }
        if (!r->val) { zero=true;continue; }
        e->start_known=zero;
        if (i==first && anchor(w,i,&e->anchor)) { e->anchored=true;e->start_known=true; }
        active=i;zero=false;
    }
    if (active!=NONE) {
        entry *a=&w->entries[active];
        if (in->exit_stamp.present) {
            a->fragment=FR_EXIT;a->boundary=in->exit_stamp.value;
            for (size_t i=0;i<w->count;++i) {
                PGWT_WAITS_WORK(1);
                if (w->entries[i].r.kind==50) a->closing=i;
            }
        } else {
            a->fragment=in->stop>=a->r.ts ? FR_STOP : FR_BEFORE;
            a->boundary=in->stop;
        }
    }
}
/* Provenance queries must not revisit ineligible stores for every conflicting
 * call. After the store state machine, compact its event index once, keeping
 * exactly eligible stores and barriers. Openings/closures always survive. */
static void source_events(work *w)
{
    size_t n=0;
    for (size_t k=0;k<w->event_count;++k) {
        PGWT_WAITS_WORK(1);
        size_t i=w->events[k];entry *e=&w->entries[i];
        if (barrier(&e->r) || e->store_eligible) {
            e->event_position=n;w->events[n++]=i;
        }
    }
    w->event_count=n;
}
/* R19/R20: classify ownership before the retry/episode scan. */
static void support_conflicts(work *w)
{
    /* With starts sorted, a nonempty support intersects another iff an
     * earlier nonempty support ends after its start, or the next nonempty
     * support starts before its end. Both cursors advance only once. Raw-only
     * outcomes contribute endpoints but never acquire call observations. */
    uint64_t previous_end=0;size_t next=0;
    for (size_t k=0;k<w->supports.count;++k) {
        PGWT_WAITS_WORK(1);
        entry *e=&w->entries[w->supports.items[k]];
        if (e->r.ts>=e->r.end) continue;
        while (next<=k) { PGWT_WAITS_WORK(1);++next; }
        while (next<w->supports.count) {
            PGWT_WAITS_WORK(1);
            const pgwt_stream_record *r=&w->entries[w->supports.items[next]].r;
            if (r->ts<r->end) break;
            ++next;
        }
        if (call(&e->r) && (previous_end>e->r.ts ||
            (next<w->supports.count && w->entries[w->supports.items[next]].r.ts<e->r.end)))
            e->conflict=true;
        if (e->r.end>previous_end) previous_end=e->r.end;
    }
}
static void ownership(work *w)
{
    support_conflicts(w);
    for (size_t i=0;i<w->count;++i) {
        PGWT_WAITS_WORK(1);
        entry *e=&w->entries[i]; const pgwt_stream_record *r=&e->r;
        if (!call(r) && !e->fragment) continue;
        if (call(r) && (r->flags&512)) e->conflict=true;
        if (call(r)) {
            query(w,&w->fragments,0,w->fragments.count,r->ts,r->end,false,i,conflict);
            query(w,&w->extents,0,w->extents.count,r->ts,r->end,false,i,conflict);
        } else relations(w,i,conflict);
    }
}
static bool transparent(const pgwt_stream_record *r)
{ return r->kind==60 && (hook(r)==1 || hook(r)==2 || hook(r)==5 || hook(r)==6); }
static bool triple(work *w, size_t k)
{
    if (w->sequence_count-k<3) return false;
    const pgwt_stream_record *r=&w->entries[w->sequence[k]].r;
    const pgwt_stream_record *t=&w->entries[w->sequence[k+1]].r;
    const pgwt_stream_record *l=&w->entries[w->sequence[k+2]].r;
    unsigned cls=r->val>>24;
    return r->kind==66 && (cls==5 || cls==6 || cls==8 || cls==9) &&
        (r->flags&32) && !(r->flags&~(8|16|32)) &&
        (uint64_t)t->seq==(uint64_t)r->seq+1 && (uint64_t)l->seq==(uint64_t)r->seq+2 &&
        t->kind==30 && t->flags==16 && t->ts==t->end && t->ts==r->end &&
        l->kind==32 && l->flags==16 && l->val==r->val && l->ts==l->end && l->ts>=t->ts;
}
/* R11-R14/R21/R23: positive sequence only; ownership and word are independent. */
static void episodes(work *w)
{
    size_t pending=NONE,previous=NONE; bool armed=false;
    for (size_t k=0;k<w->sequence_count;++k) {
        PGWT_WAITS_WORK(1);
        size_t i=w->sequence[k]; entry *e=&w->entries[i]; const pgwt_stream_record *r=&e->r;
        if (e->consumed) { previous=i;continue; }
        if (transparent(r)) continue;
        if (r->kind==20 || r->kind==53) {
            if (pending!=NONE && armed) {
                entry *p=&w->entries[pending];
                if (!(p->r.flags&256) && !(r->flags&256) && p->r.val==r->val &&
                    !p->conflict && !e->conflict) e->episode=p->episode;
            }
            pending=r->kind==20 ? i : NONE;armed=false;
        } else if (r->kind==30) {
            if (pending!=NONE) { e->owner=pending;armed=true; }
        } else if (r->kind==31) {
            e->owner=pending;pending=NONE;armed=false;
        } else if (r->kind==32) {
            if (previous!=NONE && w->entries[previous].r.kind==30) {
                e->predecessor=previous;e->owner=w->entries[previous].owner;
            }
            e->point=e->owner==NONE && r->val!=0;
            pending=NONE;armed=false;
        } else if (r->kind==66) {
            pending=NONE;armed=false;
            if (triple(w,k)) {
                entry *t=&w->entries[w->sequence[k+1]],*l=&w->entries[w->sequence[k+2]];
                t->owner=i;l->owner=i;t->consumed=true;l->consumed=true;
            }
        } else { pending=NONE;armed=false; }
        previous=i;
    }
}
static void select_source(work *w, size_t i)
{
    if (!w->selected[i]) { w->selected[i]=1;w->touched[w->touched_count++]=i; }
}
/* Fragment base sources are defined solely by its events/anchors/closure.
 * Call conflict additions never enter this function (R19, no recursion). */
static void base_sources(work *w, size_t opening)
{
    entry *f=&w->entries[opening];
    for (size_t k=f->event_position;k<w->event_count;++k) {
        PGWT_WAITS_WORK(1);
        size_t i=w->events[k];const pgwt_stream_record *r=&w->entries[i].r;
        if (barrier(r)) break;
        if (r->kind==1) select_source(w,i);
        if (i==f->closing) break;
    }
    if (f->anchored) for (size_t k=0;k<w->anchor_count;++k) {
        PGWT_WAITS_WORK(1);
        select_source(w,w->anchor_sources[k]);
    }
    if (f->fragment==FR_LOSS) {
        size_t k=lower_stamp(w,w->events,w->event_count,f->boundary);
        for (;k<w->event_count;++k) {
            PGWT_WAITS_WORK(1);
            size_t i=w->events[k];
            if (w->entries[i].r.ts!=f->boundary || !barrier(&w->entries[i].r)) break;
            select_source(w,i);
        }
    } else if (f->closing!=NONE) select_source(w,f->closing);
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
static bool call_sources(work *w, size_t i, size_t j)
{
    entry *other=&w->entries[j];const pgwt_stream_record *s=&other->r;
    if (other->fragment) {
        note(w,"store_call_overlap");base_sources(w,j);
    }
    if (extent(s)) {
        note(w,s->kind==61 ? "store_coverage_lost" : "address_coverage_lost");select_source(w,j);
    }
    if (support(s) && j!=i) { note(w,"call_overlap");select_source(w,j); }
    return false;
}
static bool store_sources(work *w, size_t i, size_t j)
{ (void)i;select_source(w,j);return false; }
static void call_observation(work *w, size_t i, pgwt_waits_observation *o)
{
    entry *e=&w->entries[i];const pgwt_stream_record *r=&e->r;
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
        const pgwt_stream_record *f=&w->entries[m].r;
        o->call_family=hook(f)==1 ? "epoll" : "file";
        o->syscall=some((f->slp0>>8)&4095);select_source(w,m);
    } else {
        if (exceptional(r)) note(w,degree ? "ambiguous_entry_failure" : "missing_entry_failure");
        if (r->kind==20 || r->kind==53) { o->call_family="epoll";o->syscall=some(232); }
        else if (r->kind==22 || r->kind==54 || (r->flags&4)) o->call_family="file";
        else if (!(r->flags&256) && r->val>>24!=10) { o->call_family="epoll";o->syscall=some(232); }
        else o->call_family="unknown";
    }
    if (r->flags&512) note(w,"ownership_unknown");
    if (e->conflict) relations(w,i,call_sources);
    for (size_t j=e->first_owned;j!=NONE;j=w->entries[j].next_owned) {
        PGWT_WAITS_WORK(1);
        entry *other=&w->entries[j];const pgwt_stream_record *s=&other->r;
        if (other->owner==i) {
            select_source(w,j);
            if (s->kind==30) note(w,"retry");
            if (s->kind==31) note(w,"timeout_completion");
            if (s->kind==32) note(w,"latch_completion");
        }
    }
}
static void store_observation(work *w, size_t i, pgwt_waits_observation *o)
{
    entry *e=&w->entries[i];
    o->word_status="store";o->timing_source="store_probe";
    o->start.present=e->start_known;o->start_status=e->start_known ? "observed" : "unobserved";
    if (!e->start_known) note(w,"first_store_start_unknown");
    base_sources(w,i);
    if (e->conflict) {
        note(w,"store_call_overlap");
        relations(w,i,store_sources);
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
        for (size_t k=lower_stamp(w,w->events,w->event_count,e->boundary);k<w->event_count;++k) {
            PGWT_WAITS_WORK(1);
            const pgwt_stream_record *r=&w->entries[w->events[k]].r;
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
    *out=initial(&entries[0]);call_observation(&w,0,out);
    memcpy(notes,w.notes,w.note_count*sizeof(*notes));out->notes=notes;out->note_count=w.note_count;
    return 0;
}
static int emit(work *w, const pgwt_waits_sink *sink)
{
    /* R04/R05/R24: numeric IDs, no equal-stamp deduplication. */
    for (size_t k=0;k<w->sequence_count;++k) {
        PGWT_WAITS_WORK(1);
        size_t i=w->sequence[k];entry *e=&w->entries[i];
        if (!call(&e->r) && !e->fragment && !e->point) continue;
        w->note_count=0;select_source(w,i);
        pgwt_waits_observation o=initial(e);
        if (call(&e->r)) call_observation(w,i,&o);
        else if (e->fragment) store_observation(w,i,&o);
        else {
            o.kind="point";o.word_status="latch";o.timing_source="point";
            o.end=some(e->r.ts);o.end_status="observed";
            o.no_kernel_wait=e->predecessor==NONE;
            if (e->predecessor!=NONE) { select_source(w,e->predecessor);note(w,"retry_without_observed_call"); }
        }
        w->source_count=0;
        PGWT_REBUILD_SORT("W.touched", w->touched_count, sizeof(*w->touched), w->touched_count ? 1 : 0, 0);sort(w,w->touched,w->touched_count,0);
        for (size_t j=0;j<w->touched_count;++j) {
            PGWT_WAITS_WORK(1);
            size_t p=w->touched[j];w->selected[p]=0;
            if (w->entries[p].r.seq) w->sources[w->source_count++]=w->entries[p].r.seq;
        }
        w->touched_count=0;
        o.source_seqs=(pgwt_waits_sources){w->source_count,w,source_read};
        o.notes=w->notes;o.note_count=w->note_count;
        int rc=sink->emit(sink->ctx,PGWT_WAITS_UPSERT,&o);
        if (rc) return rc;
    }
    return 0;
}
static int evaluate_control(const pgwt_waits_input *in, pgwt_waits_cursor *cursor,
                       const pgwt_waits_memory *memory, const pgwt_waits_sink *sink,
                       pgwt_waits_result *out, bool *store_zero)
{
    if (store_zero) *store_zero=false;
    if (!out) return -4;
    *out=(pgwt_waits_result){PGWT_STREAM_INTERNAL_ERROR,NULL};
    if (!in || in->upstream<PGWT_STREAM_VALID || in->upstream>=PGWT_STREAM_INTERNAL_ERROR) return -4;
    /* R01/R03: refuse before touching cursor, allocator or sink. */
    if (in->upstream!=PGWT_STREAM_VALID || !in->has_lifetime) {
        *out=(pgwt_waits_result){in->upstream,in->source_token};return 0;
    }
    if (!cursor || !cursor->rewind || !cursor->next || !memory || !memory->alloc ||
        !memory->release || !sink || !sink->emit) return -4;
    work *w=NULL;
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
            const pgwt_stream_record *r=&w->entries[i].r;
            if (support(r)) ++w->supports.count;
            if (extent(r)) ++w->extents.count;
            if (r->kind==60) ++w->failure_count;
        }
        rc=allocate_interval(w,&w->supports);
        if (!rc) rc=allocate_interval(w,&w->extents);
        if (!rc) rc=allocate(w,w->failure_count,sizeof(*w->failures),(void **)&w->failures);
    }
    if (!rc) {
        size_t ns=0,ne=0,nf=0;
        for (size_t i=0;i<w->count;++i) {
            PGWT_WAITS_WORK(1);
            pgwt_stream_record *r=&w->entries[i].r;
            if (r->seq) w->sequence[w->sequence_count++]=i;
            if (r->kind==1 || barrier(r)) w->events[w->event_count++]=i;
            if (support(r)) w->supports.items[ns++]=i;
            if (extent(r)) w->extents.items[ne++]=i;
            if (r->kind==60) w->failures[nf++]=i;
        }
        PGWT_REBUILD_SORT("W.sequence", w->sequence_count, sizeof(*w->sequence), w->sequence_count ? 1 : 0, 0);sort(w,w->sequence,w->sequence_count,false);PGWT_REBUILD_SORT("W.events", w->event_count, sizeof(*w->events), w->event_count ? 1 : 0, 0);sort(w,w->events,w->event_count,true);
        PGWT_REBUILD_SORT("W.failures", w->failure_count, sizeof(*w->failures), w->failure_count ? 1 : 0, 0);sort(w,w->failures,w->failure_count,2);
        build_interval(w,&w->supports);build_interval(w,&w->extents);
        for (size_t k=0;k<w->event_count;++k) w->entries[w->events[k]].event_position=k;
        identify_calls(w);stores(w,in);source_events(w);rc=anchor_sources(w);
        for (size_t i=0;i<w->count;++i) if (w->entries[i].fragment) ++w->fragments.count;
        if (!rc) rc=allocate_interval(w,&w->fragments);
    }
    if (!rc) {
        size_t nf=0;
        for (size_t i=0;i<w->count;++i) if (w->entries[i].fragment) w->fragments.items[nf++]=i;
        build_interval(w,&w->fragments);
        ownership(w);episodes(w);
        for (size_t i=0;i<w->count;++i) {
            PGWT_WAITS_WORK(1);
            entry *e=&w->entries[i];
            if (e->owner!=NONE) {
                e->next_owned=w->entries[e->owner].first_owned;
                w->entries[e->owner].first_owned=i;
            }
        }
        rc=emit(w,sink);
        if (!rc && store_zero && w->event_count) {
            const pgwt_stream_record *last=&w->entries[w->events[w->event_count-1]].r;
            *store_zero=last->kind==1 && last->val==0;
        }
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
    if (!rc) *out=(pgwt_waits_result){PGWT_STREAM_VALID,in->source_token};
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
