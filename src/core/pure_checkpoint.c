#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#include "pure_checkpoint.h"
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <unistd.h>

/* R01-R06: private append-only byte spool and immutable ledger entries.
 * All dynamic memory uses the caller's accountant. STACK_BYTES reserves the
 * bounded automatic workspace (including descriptor/checkpoint cursors).
 * No stdio file buffers, mappings, hidden allocator, or decoded stream copy. */
#define STACK_BYTES 8192u
#define BLOCK_BYTES 65536u
#ifdef PGWT_CHECKPOINT_TEST
extern int pgwt_checkpoint_test_mkstemp(char *);
extern ssize_t pgwt_checkpoint_test_pread(int,void *,size_t,off_t);
extern ssize_t pgwt_checkpoint_test_pwrite(int,const void *,size_t,off_t);
extern int pgwt_checkpoint_test_close(int);
extern int pgwt_checkpoint_test_unlink(const char *);
extern int pgwt_checkpoint_test_truncate(int,off_t);
extern void pgwt_checkpoint_test_count(unsigned,uint64_t);
#define io_mkstemp pgwt_checkpoint_test_mkstemp
#define io_pread pgwt_checkpoint_test_pread
#define io_pwrite pgwt_checkpoint_test_pwrite
#define io_close pgwt_checkpoint_test_close
#define io_unlink pgwt_checkpoint_test_unlink
#define io_truncate pgwt_checkpoint_test_truncate
#define COUNT(k,n) pgwt_checkpoint_test_count(k,n)
#else
#define io_mkstemp mkstemp
#define io_pread pread
#define io_pwrite pwrite
#define io_close close
#define io_unlink unlink
#define io_truncate ftruncate
#define COUNT(k,n) ((void)0)
#endif
#define TRY(x) do { int rc_=(x);if (rc_) return rc_; } while (0)
typedef pgwt_waits_optional opt;
typedef struct { uint64_t lo,hi;bool known; } wide;
typedef struct { uint64_t position,stamp,ts;uint16_t kind;bool process,run,trusted; } record;
typedef struct { pgwt_checkpoint_attempt a;uint64_t records;bool eligible,split; } attempt;
typedef struct { uint64_t stamp,ordinal; } gap;
typedef struct { uint64_t attempt,ordinal;unsigned rank,sub;const char *reason; } fault;
typedef struct { opt initial,last; } sample_history;
typedef struct source source;
struct pgwt_checkpoint_view {
    pgwt_checkpoint *owner;
    pgwt_checkpoint_info info;
    fault bad;
    uint64_t failure,streak;
    opt since;
    unsigned streak_reason;
    source *sources;
};
struct source {
    source *next;pgwt_checkpoint *owner;
    uint64_t count,*indices;size_t bytes;
};
struct pgwt_checkpoint {
    pgwt_checkpoint_config config;
    size_t charge,path_bytes;
    char *path,*directory;int fd,failed;uint64_t total,leases;
    unsigned char *readcache;uint64_t cache_offset;size_t cache_size;
    unsigned char *pending;size_t capacity,have,target,crc_through;
    uint32_t crc,stream_crc,previous_crc,crc_table[256];
    uint64_t previous,previous_checkpoint,max_w;
    bool header,final,permanent,qualified,initialization,tracing,baseline_bad;
    bool writer_failed,reader_failed,split_open;
    uint32_t nc,nr,np;
    wide base_loss[6],last_loss[6];
    opt settings[3],writer_base,missing[256];
    sample_history *skips,*rings;
    size_t history_bytes;
    record *records;size_t records_cap;uint64_t nrecords;
    attempt *attempts;size_t attempts_cap;uint64_t nattempts;
    uint64_t *candidates;size_t candidates_cap;uint64_t ncandidates;
    gap *gaps;size_t gaps_cap;uint64_t ngaps;
    fault bad;
    pgwt_checkpoint_info info;
    uint64_t failure,streak;opt since;unsigned streak_reason;
    opt writer_max;
    bool whole_cached,prefix_cached;
    uint64_t whole_records,prefix_records,lower,upper;
    bool lower_set,upper_set;
    pgwt_stream_writer whole_writer;
    pgwt_stream_reason whole_verdict,prefix_verdict;
};
static opt some(uint64_t n) { return (opt){true,n}; }
static opt none(void) { return (opt){false,0}; }
static uint64_t little(const unsigned char *p,unsigned n)
{ uint64_t v=0;for (unsigned i=0;i<n;++i) v|=(uint64_t)p[i]<<(8*i);return v; }
static wide zero(void) { return (wide){0,0,true}; }
static int wide_cmp(wide a,wide b)
{ return a.hi!=b.hi ? (a.hi>b.hi ? 1:-1) : a.lo!=b.lo ? (a.lo>b.lo ? 1:-1) : 0; }
static void wide_add(wide *a,opt b)
{ uint64_t old=a->lo;a->lo+=b.value;a->hi+=a->lo<old;a->known &= b.present; }
static bool equal(opt a,opt b) { return a.present && b.present && a.value==b.value; }
static bool safe(unsigned i,opt v) { return v.present && (i==1 ? v.value<=1 : v.value==1); }
static uint32_t crc_bytes(pgwt_checkpoint *s,uint32_t crc,const unsigned char *p,size_t n)
{ COUNT(0,n);for (size_t i=0;i<n;++i) crc=s->crc_table[(crc^p[i])&255]^(crc>>8);return crc; }
static int grow(pgwt_checkpoint *s,void **p,size_t *capacity,size_t need,size_t width)
{
    if (need<=*capacity) return 0;
    size_t cap=*capacity ? *capacity : 16;
    while (cap<need) { if (cap>SIZE_MAX/2) return -4;cap*=2; }
    if (cap>SIZE_MAX/width) return -4;
    void *next=NULL;TRY(s->config.memory.alloc(s->config.memory.ctx,cap*width,&next));
    if (*p) { memcpy(next,*p,*capacity*width);s->config.memory.release(s->config.memory.ctx,*p,*capacity*width); }
    *p=next;*capacity=cap;return 0;
}
static int read_at(pgwt_checkpoint *s,uint64_t offset,unsigned char *p,size_t n)
{
    if (offset>INT64_MAX || n>(uint64_t)INT64_MAX-offset) return -4;
    while (n) {
        ssize_t got=io_pread(s->fd,p,n,(off_t)offset);
        if (got<0 && errno==EINTR) continue;
        if (got<=0 || (size_t)got>n) return -3;
        offset+=(uint64_t)got;p+=got;n-=(size_t)got;
    }
    return 0;
}
static int write_at(pgwt_checkpoint *s,uint64_t offset,const unsigned char *p,size_t n)
{
    if (offset>INT64_MAX || n>(uint64_t)INT64_MAX-offset) return -4;
    while (n) {
        size_t take=n>BLOCK_BYTES ? BLOCK_BYTES:n;
        ssize_t got=io_pwrite(s->fd,p,take,(off_t)offset);
        if (got<0 && errno==EINTR) continue;
        if (got<=0 || (size_t)got>take) return -3;
        offset+=(uint64_t)got;p+=got;n-=(size_t)got;
    }
    return 0;
}
/* R02/R03: bounds checked before indexing, counts checked before allocation. */
typedef struct { const unsigned char *p;size_t n,at;bool ok; } cursor;
static uint64_t take(cursor *c,unsigned n)
{
    if (!c->ok || n>c->n-c->at) { c->ok=false;return 0; }
    uint64_t v=little(c->p+c->at,n);c->at+=n;return v;
}
static bool nonzero(cursor *c,size_t n)
{
    if (!c->ok || n>c->n-c->at) { c->ok=false;return false; }
    bool v=false;for (size_t i=0;i<n;++i) v |= c->p[c->at+i]!=0;
    c->at+=n;return v;
}
static wide sample(cursor *c,bool wide_value)
{
    unsigned available=(unsigned)take(c,1);wide v={take(c,8),0,available==1};
    if (wide_value) v.hi=take(c,8);
    if (available>1 || (!available && (v.lo || v.hi))) c->ok=false;
    return v;
}
static opt narrow(cursor *c) { wide v=sample(c,false);return (opt){v.known,v.lo}; }
static bool receipt(cursor *c,uint64_t previous,unsigned *status)
{
    uint64_t at=take(c,8);*status=(unsigned)take(c,1);opt duration=narrow(c);
    return c->ok && at==previous && (previous ? (*status==1 || *status==2) && duration.present : !*status && !duration.present);
}
static int descriptor(pgwt_checkpoint *s,const unsigned char *p,size_t n,bool *valid)
{
    *valid=false;cursor c={p,n,0,true};
    bool identity=nonzero(&c,16);identity &= nonzero(&c,16);
    bool hashes[6];for (unsigned i=0;i<6;++i) hashes[i]=nonzero(&c,32);
    uint64_t clock=take(&c,4);(void)take(&c,8);(void)take(&c,8);
    unsigned qualified=(unsigned)take(&c,1),mechanism=(unsigned)take(&c,1);
    unsigned tracing=(unsigned)take(&c,1),init=(unsigned)take(&c,1);
    uint64_t reader_base=take(&c,8);opt writer_base=narrow(&c),settings[3];
    for (unsigned i=0;i<3;++i) settings[i]=narrow(&c);
    uint64_t nc=take(&c,4),nr=take(&c,4),np=take(&c,4);
    if (!c.ok || !identity || clock!=1 || qualified>1 || tracing>1 || init>1 ||
        !hashes[0] || !hashes[1] || !hashes[2] || !hashes[3] ||
        (qualified ? mechanism!=1 || !hashes[4] || !hashes[5] : mechanism || hashes[4] || hashes[5]) ||
        (settings[1].present && settings[1].value>3) || (!tracing && settings[2].present) ||
        nc<1 || nc>256 || nr!=nc || np<1 || np>4096 || n!=304+86*nc+32*nr+45*np) return 0;
    size_t bytes=(size_t)(np+2*nr)*sizeof(sample_history);
    void *mem=NULL;TRY(s->config.memory.alloc(s->config.memory.ctx,bytes,&mem));
    memset(mem,0,bytes);s->skips=mem;s->rings=s->skips+np;s->history_bytes=bytes;
    bool ids[256]={false};uint64_t prior=0;
    wide losses[6];for (unsigned i=0;i<6;++i) losses[i]=zero();
    const unsigned families[]={0,1,3,4,7,8};bool split=true;
    for (uint64_t i=0;i<nc;++i) {
        uint64_t id=take(&c,4),online=take(&c,1);
        if (id>255 || (i && id<=prior) || online>1) c.ok=false;
        if (id<=255) ids[id]=true;
        prior=id;
        for (unsigned j=0;j<9;++j) {
            opt v=narrow(&c);COUNT(3,1);
            for (unsigned k=0;k<6;++k) if (j==families[k]) wide_add(&losses[k],v);
            if (j==2) { s->missing[i]=v;split &= v.present; }
        }
    }
    prior=0;
    for (uint64_t i=0;i<nr;++i) {
        uint64_t id=take(&c,4),cpu=take(&c,4),cap=take(&c,8),producer=take(&c,8),consumer=take(&c,8);
        if (!id || (i && id<=prior) || cpu>255 || (cpu<=255 && !ids[cpu]) || id!=cpu+1 || cap<4096 ||
            (cap&(cap-1)) || producer!=consumer || producer%8) c.ok=false;
        prior=id;s->rings[2*i]=(sample_history){some(producer),some(producer)};
        s->rings[2*i+1]=(sample_history){some(consumer),some(consumer)};
    }
    prior=0;
    for (uint64_t i=0;i<np;++i) {
        uint64_t id=take(&c,4);(void)nonzero(&c,32);opt skip=narrow(&c);
        if (!id || (i && id<=prior)) c.ok=false;
        prior=id;s->skips[i]=(sample_history){skip,skip};
    }
    if (!c.ok || c.at!=n) return 0;
    s->nc=(uint32_t)nc;s->nr=(uint32_t)nr;s->np=(uint32_t)np;
    s->qualified=qualified!=0;s->tracing=tracing!=0;s->initialization=init!=0;s->writer_base=writer_base;
    memcpy(s->settings,settings,sizeof(settings));s->split_open=split;
    s->baseline_bad=!init || reader_base || !writer_base.present || writer_base.value;
    for (unsigned i=0;i<6;++i) { s->base_loss[i]=s->last_loss[i]=losses[i];s->baseline_bad |= !losses[i].known || losses[i].lo || losses[i].hi; }
    for (unsigned i=0;i<np;++i) s->baseline_bad |= !s->skips[i].initial.present;
    for (unsigned i=0;i<(tracing ? 3u:2u);++i) s->baseline_bad |= !safe(i,settings[i]);
    *valid=true;return 0;
}
static void set_fault(pgwt_checkpoint *s,uint64_t at,unsigned rank,uint64_t ordinal,unsigned sub,const char *reason)
{
    fault f={at,ordinal,rank,sub,reason},old=s->bad;
    if (!old.attempt || at<old.attempt || (at==old.attempt && (rank<old.rank ||
        (rank==old.rank && (ordinal<old.ordinal || (ordinal==old.ordinal && sub<old.sub)))))) s->bad=f;
}
/* R12: monotonically increasing candidate W, binary search rather than a
 * candidate x record scan. A descending prefix-minimum gap index answers the
 * minimum global ordinal among all trusted earlier gaps with ts<W. */
static uint64_t first_candidate(pgwt_checkpoint *s,uint64_t stamp)
{
    uint64_t lo=0,hi=s->ncandidates;
    while (lo<hi) { COUNT(2,1);uint64_t mid=lo+(hi-lo)/2;
        if (s->attempts[s->candidates[mid]].a.W.value<=stamp) lo=mid+1;else hi=mid; }
    return lo;
}
static void contradiction(pgwt_checkpoint *s,uint64_t stamp,uint64_t ordinal,unsigned sub,const char *reason)
{
    uint64_t i=first_candidate(s,stamp);
    if (i<s->ncandidates) set_fault(s,s->attempts[s->candidates[i]].a.checkpoint,2,ordinal,sub,reason);
}
static int accept_data(pgwt_checkpoint *s,const unsigned char *p,size_t n,uint64_t b)
{
    if (n/64>SIZE_MAX-s->nrecords) return -4;
    TRY(grow(s,(void **)&s->records,&s->records_cap,(size_t)s->nrecords+n/64,sizeof(record)));
    s->stream_crc=crc_bytes(s,s->stream_crc,p,n);
    for (size_t i=0;i<n;i+=64) {
        pgwt_stream_record raw;record r={0};uint32_t local=0;COUNT(1,1);
        TRY(pgwt_normalize_record(p+i,&raw,&r.process,&r.run,&r.stamp,&local));
        r.position=b+40+i;r.ts=raw.ts;r.kind=raw.kind;r.trusted=!local;
        uint64_t ordinal=s->nrecords;
        s->records[s->nrecords++]=r;
        if (!local && r.kind==73 && raw.end>0) s->split_open=false;
        if (!local && r.kind==78 && (!s->writer_max.present || raw.pre0>s->writer_max.value)) s->writer_max=some(raw.pre0);
        if (!r.process || !r.trusted) continue;
        contradiction(s,r.stamp,ordinal,0,"LATE_RECORD");
        if (r.kind==68) {
            contradiction(s,r.ts,ordinal,1,"ADDRESS_GAP");
            if (!s->ngaps || r.ts<s->gaps[s->ngaps-1].stamp) {
                TRY(grow(s,(void **)&s->gaps,&s->gaps_cap,(size_t)s->ngaps+1,sizeof(gap)));
                s->gaps[s->ngaps++]=(gap){r.ts,ordinal};
            }
        }
    }
    return 0;
}
static bool member(const record *r,uint64_t W) { return r->run || (r->process && r->stamp<W); }
static int cached_read(pgwt_checkpoint *s,uint64_t pos,unsigned char *out,size_t n)
{
    while (n) {
        if (!s->cache_size || pos<s->cache_offset || pos>=s->cache_offset+s->cache_size) {
            s->cache_offset=pos-pos%BLOCK_BYTES;
            uint64_t available=s->total-s->cache_offset;
            s->cache_size=available>BLOCK_BYTES ? BLOCK_BYTES:(size_t)available;
            int rc=read_at(s,s->cache_offset,s->readcache,s->cache_size);
            if (rc) { s->cache_size=0;return rc; }
        }
        size_t delta=(size_t)(pos-s->cache_offset),take_=s->cache_size-delta;
        if (take_>n) take_=n;
        memcpy(out,s->readcache+delta,take_);pos+=take_;out+=take_;n-=take_;
    }
    return 0;
}
static int source_read(void *ctx,uint64_t off,unsigned char *out,size_t cap,size_t *count)
{
    if (!ctx || !count || (!out && cap)) return -4;
    source *v=ctx;*count=0;COUNT(5,1);
    if (off>v->count*64) return -4;
    uint64_t remaining=v->count*64-off;
    if (remaining<cap) cap=(size_t)remaining;
    while (*count<cap) {
        uint64_t index=off/64,ordinal=v->indices ? v->indices[index]:index;
        uint64_t pos=v->owner->records[ordinal].position+off%64;
        size_t n=64-(size_t)(off%64);if (n>cap-*count) n=cap-*count;
        /* Coalesce physically adjacent records across the requested range. */
        if (!(off%64) && n==64) {
            while (n+64<=cap-*count && index+n/64<v->count) {
                uint64_t next=v->indices ? v->indices[index+n/64]:index+n/64;
                if (v->owner->records[next].position!=pos+n) break;
                n+=64;
            }
        }
        TRY(cached_read(v->owner,pos,out+*count,n));off+=n;*count+=n;
    }
    return 0;
}
static int source_origin(void *ctx,uint64_t index,uint64_t *ordinal,uint64_t *position)
{
    source *v=ctx;COUNT(5,1);if (index>=v->count || !ordinal || !position) return -4;
    *ordinal=v->indices ? v->indices[index]:index;*position=v->owner->records[*ordinal].position;return 0;
}
static int normalize(pgwt_checkpoint *s,uint64_t n,bool prefix,uint64_t W,pgwt_stream_reason *verdict)
{
    pgwt_stream_writer writer=s->info.writer;
    if (prefix && s->prefix_cached && s->prefix_records==n && (!s->lower_set || W>s->lower) && (!s->upper_set || W<=s->upper)) {
        *verdict=s->prefix_verdict;return 0;
    }
    if (!prefix && s->whole_cached && s->whole_records==n &&
        writer.close_status==s->whole_writer.close_status && writer.errors_known==s->whole_writer.errors_known &&
        (!writer.errors_known || writer.write_errors==s->whole_writer.write_errors)) { *verdict=s->whole_verdict;return 0; }
    source ctx={NULL,s,n,NULL,0};pgwt_normalize_source src={&ctx,n*64,source_read,source_origin};
    pgwt_normalize_config config={s->config.memory,s->directory,s->config.buffer_bytes,s->config.fan_in};
    pgwt_normalize_input input={s->config.source_token,writer,prefix ? PGWT_NORMALIZE_K_PREFIX:PGWT_NORMALIZE_WHOLE,W};
    pgwt_normalize *session=NULL;pgwt_normalize_result result;COUNT(4,1);
    int rc=pgwt_normalize_build(&config,&input,&src,&session,&result);
    if (session) { int close=pgwt_normalize_close(session);if (!rc) rc=close; }
    if (rc) return rc;
    *verdict=result.verdict;
    if (prefix) {
        s->prefix_cached=true;s->prefix_records=n;s->prefix_verdict=*verdict;s->lower_set=s->upper_set=false;
        for (uint64_t i=0;i<n;++i) { COUNT(5,1);record *r=&s->records[i];if (!r->process) continue;
            if (r->stamp<W) { if (!s->lower_set || r->stamp>s->lower) s->lower=r->stamp;s->lower_set=true; }
            else { if (!s->upper_set || r->stamp<s->upper) s->upper=r->stamp;s->upper_set=true; }
        }
    } else { s->whole_cached=true;s->whole_records=n;s->whole_writer=writer;s->whole_verdict=*verdict; }
    return 0;
}
static const char *const reasons[]={NULL,"BASELINE_INVALID","BARRIER_UNQUALIFIED","BARRIER_FAILED",
 "INVENTORY_UNAVAILABLE","INVENTORY_CHANGED","COUNTER_UNAVAILABLE","COUNTER_DISCONTINUITY","RECORD_LOSS",
 "ADMISSION_REFUSED","STORE_SITE_MISSING","POINTER_COVERAGE_UNKNOWN","POINTER_ZERO_GUARD","POINTER_TRACKING_FAILED",
 "PROGRAM_SKIPPED","SETTINGS_UNAVAILABLE","SETTINGS_CHANGED","SETTING_UNSAFE","READER_ERROR","WRITE_ERROR",
 "DRAIN_INCOMPLETE","SYNC_FAILED","STREAM_PREFIX_INVALID","ADDRESS_GAP","MISSING_WAKE","PREVIOUS_FAILURE",
 "BARRIER_AUDIT_FAILED","READER_EVIDENCE_UNAVAILABLE","WRITER_EVIDENCE_UNAVAILABLE"};
#define BIT(n) (UINT32_C(1)<<((n)-1))
static const uint32_t persistent=BIT(1)|BIT(2)|BIT(5)|BIT(7)|BIT(8)|BIT(9)|BIT(10)|BIT(11)|BIT(12)|BIT(13)|BIT(14)|BIT(16)|BIT(17)|BIT(18)|BIT(19)|BIT(21)|BIT(25)|BIT(26);
/* R06/R09: the frame buffer itself is the checkpoint's bounded sample store;
 * schema inspection precedes derivation and all history updates. */
static int checkpoint_body(pgwt_checkpoint *s,const unsigned char *p,size_t n,unsigned kind,uint64_t b,uint64_t e,uint64_t block)
{
    TRY(grow(s,(void **)&s->attempts,&s->attempts_cap,(size_t)s->nattempts+1,sizeof(attempt)));
    attempt *a=&s->attempts[s->nattempts];memset(a,0,sizeof(*a));
    a->a.checkpoint=++s->nattempts;a->a.block=block;a->a.B=b;a->a.E=e;a->a.clean_claim=kind==2;a->records=s->nrecords;
    cursor c={p,n,0,true};
    uint64_t ordinal=take(&c,8),W=take(&c,8),B=take(&c,8),previous=take(&c,8),time=W;
    bool schema=ordinal==s->nattempts && B==b && previous==s->previous_checkpoint && W>s->max_w;
    for (unsigned i=0;i<7;++i) { uint64_t next=take(&c,8);schema &= next>=time;time=next; }
    unsigned barrier=(unsigned)take(&c,1),update=(unsigned)take(&c,1),audit=(unsigned)take(&c,1);
    unsigned inventory=(unsigned)take(&c,1),class_=(unsigned)take(&c,1);
    schema &= barrier<=2 && update<=2 && audit<=2 && inventory<=2 && class_<=2;
    opt reader=narrow(&c),writer=narrow(&c),settings[3];
    for (unsigned i=0;i<3;++i) settings[i]=narrow(&c);
    opt before=narrow(&c),after=narrow(&c);wide losses[6];
    wide max={(UINT64_MAX-(uint64_t)s->nc+1),(uint64_t)s->nc-1,true};
    for (unsigned i=0;i<6;++i) { losses[i]=sample(&c,true);schema &= !losses[i].known || wide_cmp(losses[i],max)<=0; }
    unsigned sync=0;schema &= receipt(&c,s->previous_checkpoint,&sync);
    uint64_t count=take(&c,4),base=280+9*(uint64_t)s->nc+9*(uint64_t)s->np+18*(uint64_t)s->nr;
    schema &= count<=28 && n==base+2*count && (kind==2 ? !count:count>0);
    schema &= (!settings[1].present || settings[1].value<=3) && (s->tracing || !settings[2].present);
    size_t array_start=c.at;
    bool split_ok=true;uint32_t derived=0,supplied=0;
    if (s->baseline_bad) derived |= BIT(1);
    if (!s->qualified) derived |= BIT(2);
    if (barrier==1 || barrier==2) derived |= BIT(3);
    if (inventory==1) derived |= BIT(4);
    if (inventory==2) derived |= BIT(5);
    for (unsigned i=0;i<6;++i) {
        wide v=losses[i],baseline=s->base_loss[i],last=s->last_loss[i];COUNT(3,1);
        if (!v.known) derived |= BIT(6);
        if (v.known && ((baseline.known && wide_cmp(v,baseline)<0) || (last.known && wide_cmp(v,last)<0))) derived |= BIT(7);
        if (v.known && baseline.known && wide_cmp(v,baseline)>0) derived |= BIT(8+i);
    }
    for (unsigned i=0;i<s->nc;++i) { opt v=narrow(&c);COUNT(3,1);split_ok &= equal(v,s->missing[i]); }
    for (unsigned i=0;i<s->np;++i) {
        opt v=narrow(&c),baseline=s->skips[i].initial,last=s->skips[i].last;COUNT(3,1);
        if (!v.present) derived |= BIT(6);
        if (v.present && ((baseline.present && v.value<baseline.value) || (last.present && v.value<last.value))) derived |= BIT(7);
        if (v.present && baseline.present && v.value>baseline.value) derived |= BIT(14);
    }
    for (unsigned i=0;i<s->nr;++i) {
        opt target=narrow(&c),reached=narrow(&c);COUNT(3,1);
        if (!target.present || !reached.present || target.value%8 || reached.value%8 || reached.value<target.value) derived |= BIT(20);
        opt values[]={target,reached};
        for (unsigned j=0;j<2;++j) { sample_history *h=&s->rings[2*i+j];opt v=values[j];
            if (v.present && (v.value<h->initial.value || (h->last.present && v.value<h->last.value))) derived |= BIT(7);
        }
    }
    unsigned prior=0;
    for (uint64_t i=0;i<count && i<29;++i) {
        unsigned code=(unsigned)take(&c,2);schema &= code>=1 && code<=28 && code>prior;prior=code;
        if (code>=1 && code<=28) supplied |= BIT(code);
    }
    schema &= c.ok && c.at==n;
    s->previous_checkpoint=b;
    a->a.schema_valid=schema;
    if (schema) { s->max_w=W;a->a.W=some(W); }
    for (unsigned i=0;i<(s->tracing ? 3u:2u);++i) {
        opt v=settings[i],baseline=s->settings[i];
        if (!v.present) derived |= BIT(15);
        else { if (baseline.present && v.value!=baseline.value) derived |= BIT(16);if (!safe(i,v)) derived |= BIT(17); }
    }
    if (reader.present && reader.value>0) derived |= BIT(18);
    if (writer.present && s->writer_base.present && writer.value!=s->writer_base.value) derived |= BIT(19);
    if (sync==2) derived |= BIT(21);
    if (s->writer_failed) derived |= BIT(25);
    if (audit==1) derived |= BIT(26);
    if (!reader.present) derived |= BIT(27);
    if (!writer.present) derived |= BIT(28);
    unsigned derived_class=(derived&persistent) ? 2 : derived ? 1:0;
    bool barrier_ok=(barrier==0 && update==0 && audit==0 && before.present && after.present && after.value>before.value) ||
        (barrier==1 && update==1 && audit==2 && before.present && !after.present) ||
        (barrier==1 && update==2 && audit==1 && !before.present && !after.present) ||
        (barrier==1 && update==0 && audit==1 && before.present && (!after.present || after.value<=before.value)) ||
        (barrier==2 && update==2 && audit==2 && !before.present && !after.present);
    bool evidence=schema && barrier_ok && class_==derived_class && (kind==2 ? !derived : supplied==derived);
    a->a.evidence_valid=evidence;a->a.writer_reasons=schema ? supplied:0;
    a->a.class_name=schema ? (class_==0 ? "CLEAN":class_==1 ? "NOT_COMPLETED":"PERSISTENT"):NULL;
    if (!schema || !evidence) {
        a->a.reader_reason=schema ? "CHECKPOINT_EVIDENCE":"CHECKPOINT_SCHEMA";
        set_fault(s,s->nattempts,schema ? 1:0,0,0,a->a.reader_reason);s->reader_failed=true;
        if (!s->failure) s->failure=s->nattempts;
        s->streak=0;s->since=none();s->streak_reason=0;return 0;
    }
    /* R09-R11/R14: only semantically valid samples affect any history. */
    for (unsigned i=0;i<6;++i) if (losses[i].known) s->last_loss[i]=losses[i];
    c=(cursor){p,n,array_start+9*(size_t)s->nc,true};
    for (unsigned i=0;i<s->np;++i) { opt v=narrow(&c);COUNT(3,1);if (v.present) s->skips[i].last=v; }
    for (unsigned i=0;i<2*s->nr;++i) { opt v=narrow(&c);COUNT(3,1);if (v.present) s->rings[i].last=v; }
    if (writer.present && (!s->writer_max.present || writer.value>s->writer_max.value)) s->writer_max=writer;
    if (!split_ok) s->split_open=false;
    if (class_==1) {
        if (!s->streak) s->since=some(W);
        ++s->streak;for (unsigned code=1;code<=28;++code) if (derived&BIT(code)) { s->streak_reason=code;break; }
    } else { s->streak=0;s->since=none();s->streak_reason=0; }
    if (class_==2) { s->writer_failed=true;if (!s->failure) s->failure=s->nattempts; }
    else if (kind==2) {
        a->eligible=!s->writer_failed && !s->reader_failed;a->split=s->split_open;
        TRY(grow(s,(void **)&s->candidates,&s->candidates_cap,(size_t)s->ncandidates+1,sizeof(uint64_t)));
        s->candidates[s->ncandidates++]=s->nattempts-1;
        pgwt_stream_reason verdict;TRY(normalize(s,s->nrecords,true,W,&verdict));
        if (verdict!=PGWT_STREAM_VALID) set_fault(s,s->nattempts,3,0,0,"STREAM_PREFIX_INVALID");
        uint64_t lo=0,hi=s->ngaps;
        while (lo<hi) { COUNT(2,1);uint64_t mid=lo+(hi-lo)/2;if (s->gaps[mid].stamp<W) hi=mid;else lo=mid+1; }
        if (lo<s->ngaps) set_fault(s,s->nattempts,2,s->gaps[lo].ordinal,1,"ADDRESS_GAP");
    }
    return 0;
}
/* R14: FINAL is independently rejected before frame acceptance. */
static bool final_body(pgwt_checkpoint *s,const unsigned char *p,size_t n,uint64_t b)
{
    if (n!=48) return false;
    cursor c={p,n,0,true};unsigned close=(unsigned)take(&c,1);opt errors=narrow(&c);
    uint64_t end=take(&c,8),records=take(&c,8),crc=take(&c,4);unsigned status=0;
    if (!receipt(&c,s->previous_checkpoint,&status) || !c.ok || close>2 || end!=b || records!=s->nrecords ||
        crc!=(s->stream_crc^UINT32_MAX) || (errors.present && s->writer_max.present && errors.value<s->writer_max.value)) return false;
    s->info.writer=(pgwt_stream_writer){close==1 ? PGWT_STREAM_CLOSE_OK:close==2 ? PGWT_STREAM_CLOSE_ERROR:PGWT_STREAM_CLOSE_UNKNOWN,errors.present,errors.value};
    s->final=true;return true;
}
static void stop(pgwt_checkpoint *s,const char *reason,bool permanent)
{ s->info.stop=reason;s->info.error_offset=some(s->info.accepted_end);s->permanent=permanent; }
static int inspect(pgwt_checkpoint *s)
{
    unsigned char *p=s->pending;
    if (!s->header) {
        if (s->have==24 && s->target==24) {
            if (memcmp(p,"PGWTCP1\n",8)) { stop(s,"HEADER_MAGIC",true);return 0; }
            if (little(p+8,2)!=1 || little(p+10,2)!=1) { stop(s,"HEADER_VERSION",true);return 0; }
            uint64_t H=little(p+12,4),D=little(p+16,4);
            if (H<28 || H>1048576 || H!=28+D || little(p+20,4)) { stop(s,"HEADER_SCHEMA",true);return 0; }
            s->target=(size_t)H;TRY(grow(s,(void **)&s->pending,&s->capacity,s->target,1));
            s->crc=crc_bytes(s,UINT32_MAX,s->pending,s->have);s->crc_through=s->have;return 0;
        }
        if ((s->crc^UINT32_MAX)!=little(p+s->target-4,4)) { stop(s,"HEADER_CRC",true);return 0; }
        bool valid=false;TRY(descriptor(s,p+24,s->target-28,&valid));
        if (!valid) { stop(s,"HEADER_SCHEMA",true);return 0; }
        s->header=true;s->previous_crc=(uint32_t)little(p+s->target-4,4);s->info.accepted_end=s->target;
    } else {
        if (s->have==40 && s->target==40) {
            uint64_t L=little(p,4);
            if (L<44 || L>16777216) { stop(s,"BLOCK_LENGTH",true);return 0; }
            s->target=(size_t)L;TRY(grow(s,(void **)&s->pending,&s->capacity,s->target,1));
            s->crc=crc_bytes(s,UINT32_MAX,s->pending,s->have);s->crc_through=s->have;return 0;
        }
        uint64_t b=s->info.accepted_end,e=b+s->target;
        uint32_t crc=(uint32_t)little(p+s->target-4,4);
        if ((s->crc^UINT32_MAX)!=crc) { stop(s,"BLOCK_CRC",true);return 0; }
        unsigned kind=(unsigned)little(p+4,2),version=(unsigned)little(p+6,2);size_t n=s->target-44;
        if (kind<1 || kind>4 || version!=((kind==2 || kind==3) ? 2u:1u) || little(p+36,4) ||
            (kind==1 && (!n || n%64 || n/64>65536))) { stop(s,"BLOCK_SCHEMA",true);return 0; }
        if (little(p+8,8)!=s->info.blocks+1) { stop(s,"BLOCK_SEQUENCE",true);return 0; }
        if (little(p+16,8)!=b || little(p+24,8)!=s->previous || little(p+32,4)!=s->previous_crc) { stop(s,"BLOCK_LINK",true);return 0; }
        if (kind==4 && !final_body(s,p+40,n,b)) { stop(s,"FINAL_SCHEMA",true);return 0; }
        ++s->info.blocks;s->info.accepted_end=e;s->previous=b;s->previous_crc=crc;
        if (kind==1) TRY(accept_data(s,p+40,n,b));
        else if (kind==2 || kind==3) TRY(checkpoint_body(s,p+40,n,kind,b,e,s->info.blocks));
    }
    s->have=0;s->target=40;s->crc_through=0;
    s->info.stop="EOF";s->info.error_offset=none();return 0;
}
int pgwt_checkpoint_feed(pgwt_checkpoint *s,const unsigned char *p,size_t n)
{
    if (!s || s->failed || (!p && n)) return -4;
    if (n>(uint64_t)INT64_MAX-s->total) return s->failed=-4;
    int rc=write_at(s,s->total,p,n);if (rc) return s->failed=rc;
    s->total+=n;
    while (n && !s->permanent) {
        if (s->final) { stop(s,"TRAILING_BYTES",true);break; }
        size_t take_=s->target-s->have;if (take_>n) take_=n;
        memcpy(s->pending+s->have,p,take_);s->have+=take_;p+=take_;n-=take_;
        if (s->crc_through && s->have>s->crc_through) {
            size_t end=s->have<s->target-4 ? s->have:s->target-4;
            if (end>s->crc_through) { s->crc=crc_bytes(s,s->crc,s->pending+s->crc_through,end-s->crc_through);s->crc_through=end; }
        }
        stop(s,s->header ? "BLOCK_TRUNCATED":"HEADER_TRUNCATED",false);
        if (s->have==s->target) { rc=inspect(s);if (rc) return s->failed=rc; }
    }
    return 0;
}
int pgwt_checkpoint_open(const pgwt_checkpoint_config *config,pgwt_checkpoint **out)
{
    if (!out) return -4;
    *out=NULL;
    if (!config || !config->memory.alloc || !config->memory.release || !config->scratch_dir || !config->source_token ||
        config->fan_in<2 || config->fan_in>64 || config->buffer_bytes<224) return -4;
    size_t path=strlen(config->scratch_dir);
    if (path>(SIZE_MAX-sizeof(pgwt_checkpoint)-STACK_BYTES-BLOCK_BYTES-64)/2) return -4;
    size_t charge=sizeof(pgwt_checkpoint)+STACK_BYTES+BLOCK_BYTES+2*path+64;
    void *mem=NULL;TRY(config->memory.alloc(config->memory.ctx,charge,&mem));
    pgwt_checkpoint *s=mem;memset(s,0,sizeof(*s));s->config=*config;s->charge=charge;s->fd=-1;
    s->readcache=(unsigned char *)(s+1)+STACK_BYTES;
    s->directory=(char *)s->readcache+BLOCK_BYTES;memcpy(s->directory,config->scratch_dir,path+1);
    s->path=s->directory+path+1;s->path_bytes=path+32;
    (void)snprintf(s->path,s->path_bytes,"%s/pgwt-checkpoint-XXXXXX",config->scratch_dir);
    s->info.stop="HEADER_TRUNCATED";s->info.error_offset=some(0);s->target=24;s->stream_crc=UINT32_MAX;
    s->info.writer=(pgwt_stream_writer){PGWT_STREAM_CLOSE_UNKNOWN,false,0};s->info.stream_verdict=PGWT_STREAM_INTERNAL_ERROR;
    for (unsigned i=0;i<256;++i) { uint32_t v=i;for (unsigned j=0;j<8;++j) v=(v>>1)^((v&1) ? UINT32_C(0xedb88320):0);s->crc_table[i]=v; }
    int rc=grow(s,(void **)&s->pending,&s->capacity,40,1);
    if (!rc) { s->fd=io_mkstemp(s->path);if (s->fd<0) rc=-3; }
    if (!rc && io_truncate(s->fd,0)) rc=-3;
    if (rc) { (void)pgwt_checkpoint_close(s);return rc; }
    *out=s;return 0;
}
static uint64_t surviving(pgwt_checkpoint *s,fault bad,uint64_t count,bool split)
{
    uint64_t lo=0,hi=s->ncandidates;
    while (lo<hi) { COUNT(2,1);uint64_t mid=lo+(hi-lo)/2;uint64_t ordinal=s->candidates[mid]+1;
        if (ordinal<=count && (!bad.attempt || ordinal<bad.attempt)) lo=mid+1;else hi=mid; }
    /* Eligible candidates form a prefix; the split latch can close only once. */
    hi=lo;lo=0;
    while (lo<hi) { COUNT(2,1);uint64_t mid=lo+(hi-lo)/2;attempt *a=&s->attempts[s->candidates[mid]];
        if (a->eligible && (!split || a->split)) lo=mid+1;else hi=mid; }
    return lo ? s->candidates[lo-1]+1:0;
}
int pgwt_checkpoint_snapshot(pgwt_checkpoint *s,pgwt_checkpoint_view **out)
{
    if (!out) return -4;
    *out=NULL;if (!s || s->failed) return -4;
    pgwt_stream_reason verdict=PGWT_STREAM_INTERNAL_ERROR;
    if (s->header) TRY(normalize(s,s->nrecords,false,0,&verdict));
    void *mem=NULL;TRY(s->config.memory.alloc(s->config.memory.ctx,sizeof(pgwt_checkpoint_view),&mem));
    pgwt_checkpoint_view *v=mem;memset(v,0,sizeof(*v));v->owner=s;v->bad=s->bad;v->info=s->info;
    v->info.header_accepted=s->header;v->info.final_present=s->final;v->info.records=s->nrecords;v->info.attempts=s->nattempts;
    v->info.stream_verdict=verdict;
    uint64_t last=surviving(s,s->bad,s->nattempts,false),split=surviving(s,s->bad,s->nattempts,true);
    v->info.last_clean=last ? some(last):none();v->info.split_checked_through=split ? s->attempts[split-1].a.W:none();
    v->info.first_invalid=s->bad.attempt ? some(s->bad.attempt):none();v->info.certificate_reason=s->bad.reason;
    v->info.witness_record=s->bad.attempt && s->bad.rank==2 ? some(s->bad.ordinal):none();
    v->failure=s->failure;v->streak=s->streak;v->since=s->since;v->streak_reason=s->streak_reason;
    ++s->leases;*out=v;return 0;
}
int pgwt_checkpoint_info_get(const pgwt_checkpoint_view *v,pgwt_checkpoint_info *out)
{ if (!v || !out) return -4;*out=v->info;return 0; }
int pgwt_checkpoint_attempt_get(const pgwt_checkpoint_view *v,uint64_t ordinal,pgwt_checkpoint_attempt *out)
{
    if (!v || !out || !ordinal || ordinal>v->info.attempts) return -4;
    COUNT(6,1);attempt *a=&v->owner->attempts[ordinal-1];*out=a->a;
    out->usable=a->a.clean_claim && a->a.evidence_valid && a->eligible && (!v->bad.attempt || ordinal<v->bad.attempt);
    out->split_eligible=out->usable && a->split;
    if (v->bad.attempt && ordinal>=v->bad.attempt && out->clean_claim) {
        out->reader_reason=v->bad.reason;out->witness_record=v->info.witness_record;
    }
    return 0;
}
int pgwt_checkpoint_source(const pgwt_checkpoint_view *v,pgwt_checkpoint_selection selection,uint64_t ordinal,pgwt_normalize_source *out)
{
    if (!v || !out || selection<PGWT_CHECKPOINT_ACTUAL || selection>PGWT_CHECKPOINT_CUT) return -4;
    memset(out,0,sizeof(*out));pgwt_checkpoint *s=v->owner;uint64_t count=v->info.records;attempt *a=NULL;
    if (selection!=PGWT_CHECKPOINT_ACTUAL) {
        pgwt_checkpoint_attempt info;TRY(pgwt_checkpoint_attempt_get(v,ordinal,&info));
        if (selection==PGWT_CHECKPOINT_CUT && !info.usable) return -4;
        a=&s->attempts[ordinal-1];count=a->records;
    }
    if (count>SIZE_MAX/sizeof(uint64_t)) return -4;
    size_t indices=selection==PGWT_CHECKPOINT_CUT ? (size_t)count*sizeof(uint64_t):0;
    if (indices>SIZE_MAX-sizeof(source)) return -4;
    void *mem=NULL;TRY(s->config.memory.alloc(s->config.memory.ctx,sizeof(source)+indices,&mem));
    source *src=mem;*src=(source){v->sources,s,count,indices ? (uint64_t *)(src+1):NULL,sizeof(source)+indices};
    if (selection==PGWT_CHECKPOINT_CUT) {
        src->count=0;
        for (uint64_t i=0;i<count;++i) { COUNT(6,1);if (member(&s->records[i],a->a.W.value)) src->indices[src->count++]=i; }
    }
    ((pgwt_checkpoint_view *)v)->sources=src;
    *out=(pgwt_normalize_source){src,src->count*64,source_read,source_origin};return 0;
}
/* R16: bounded callback chunks, exact decimal integers, mandatory nulls. */
static int text(const pgwt_checkpoint_json *out,const char *p)
{ return out->write(out->ctx,(const unsigned char *)p,strlen(p)); }
static int fmt(const pgwt_checkpoint_json *out,const char *format,...)
{
    char buffer[512];va_list ap;va_start(ap,format);int n=vsnprintf(buffer,sizeof(buffer),format,ap);va_end(ap);
    if (n<0 || (size_t)n>=sizeof(buffer)) return -4;
    return out->write(out->ctx,(const unsigned char *)buffer,(size_t)n);
}
static int number(const pgwt_checkpoint_json *out,opt n)
{ return n.present ? fmt(out,"%" PRIu64,n.value):text(out,"null"); }
static int reason_json(const pgwt_checkpoint_json *out,const char *p)
{ return p ? fmt(out,"\"%s\"",p):text(out,"null"); }
int pgwt_checkpoint_render(const pgwt_checkpoint_view *v,const pgwt_checkpoint_json *out)
{
    if (!v || !out || !out->write) return -4;
    const pgwt_checkpoint_info *i=&v->info;pgwt_checkpoint *s=v->owner;
    TRY(fmt(out,"{\"prefix\":{\"end\":%" PRIu64 ",\"blocks\":%" PRIu64 ",\"stop\":\"%s\",\"error_offset\":",i->accepted_end,i->blocks,i->stop));
    TRY(number(out,i->error_offset));TRY(text(out,"},\"last_clean\":"));
    attempt *last=i->last_clean.present ? &s->attempts[i->last_clean.value-1]:NULL;
    if (last) TRY(fmt(out,"{\"checkpoint\":%" PRIu64 ",\"block\":%" PRIu64 ",\"offset\":%" PRIu64 ",\"end\":%" PRIu64 ",\"W\":%" PRIu64 "}",last->a.checkpoint,last->a.block,last->a.B,last->a.E,last->a.W.value));
    else TRY(text(out,"null"));
    TRY(text(out,",\"split_checked_through\":"));TRY(number(out,i->split_checked_through));
    TRY(fmt(out,",\"certificate\":{\"status\":\"%s\",\"reason\":",i->first_invalid.present ? "CERTIFICATE_INVALID":last ? "CHECKED":"NOT_CHECKED"));
    TRY(reason_json(out,i->certificate_reason));TRY(text(out,",\"witness_record\":"));TRY(number(out,i->witness_record));
    TRY(text(out,",\"invalidated_checkpoints\":["));bool comma=false;
    if (i->first_invalid.present) for (uint64_t a=i->first_invalid.value;a<=i->attempts;++a) {
        COUNT(6,1);if (s->attempts[a-1].a.clean_claim) { TRY(fmt(out,"%s%" PRIu64,comma ? ",":"",a));comma=true; }
    }
    TRY(text(out,"]},\"failure\":"));
    if (v->failure) {
        attempt *f=&s->attempts[v->failure-1];
        TRY(fmt(out,"{\"checkpoint\":%" PRIu64 ",\"W_attempt\":",v->failure));TRY(number(out,f->a.W));
        TRY(text(out,",\"class\":\"PERSISTENT\",\"reasons\":["));
        if (f->a.reader_reason) TRY(reason_json(out,f->a.reader_reason));
        else { comma=false;for (unsigned code=1;code<=28;++code) if (f->a.writer_reasons&BIT(code)) {
            TRY(fmt(out,"%s\"%s\"",comma ? ",":"",reasons[code]));comma=true;
        } }
        TRY(text(out,"]}"));
    } else TRY(text(out,"null"));
    TRY(fmt(out,",\"not_completed\":{\"count\":%" PRIu64 ",\"since\":",v->streak));TRY(number(out,v->since));
    TRY(text(out,",\"reason\":"));TRY(reason_json(out,reasons[v->streak_reason]));
    TRY(text(out,"},\"cut\":{\"checkpoint\":"));TRY(number(out,i->last_clean));TRY(text(out,",\"process_records\":["));
    for (unsigned run=0;run<2;++run) {
        comma=false;
        if (last) for (uint64_t r=0;r<last->records;++r) {
            COUNT(6,1);record *raw=&s->records[r];
            if (run ? raw->run : raw->process && raw->stamp<last->a.W.value) {
                TRY(fmt(out,"%s%" PRIu64,comma ? ",":"",r));comma=true;
            }
        }
        TRY(text(out,run ? "]}":"],\"run_records\":["));
    }
    TRY(fmt(out,",\"disposition\":\"%s\",\"activity\":\"UNKNOWN\",\"durability\":\"UNOBSERVABLE\",\"stream\":",i->final_present ? "FINAL_EVIDENCE_PRESENT":"NO_FINAL_EVIDENCE"));
    if (!i->header_accepted) TRY(text(out,"null"));
    else { TRY(fmt(out,"{\"status\":\"%s\",\"reason\":",i->stream_verdict==PGWT_STREAM_VALID ? "VALID":"INVALID"));
        TRY(reason_json(out,i->stream_verdict==PGWT_STREAM_VALID ? NULL:pgwt_stream_reason_name(i->stream_verdict)));TRY(text(out,"}")); }
    return text(out,"}");
}
int pgwt_checkpoint_view_close(pgwt_checkpoint_view *v)
{
    if (!v) return 0;
    pgwt_checkpoint *s=v->owner;
    while (v->sources) { source *p=v->sources;v->sources=p->next;s->config.memory.release(s->config.memory.ctx,p,p->bytes); }
    --s->leases;s->config.memory.release(s->config.memory.ctx,v,sizeof(*v));return 0;
}
int pgwt_checkpoint_close(pgwt_checkpoint *s)
{
    if (!s) return 0;
    if (s->leases) return -4;
    int rc=0;
    if (s->fd>=0) {
        if (io_close(s->fd)) rc=-3;
        if (io_unlink(s->path)) { rc=-3;(void)io_unlink(s->path); }
    }
#define RELEASE(p,n) do { if (s->p) s->config.memory.release(s->config.memory.ctx,s->p,(n)); } while (0)
    RELEASE(pending,s->capacity);RELEASE(skips,s->history_bytes);
    RELEASE(records,s->records_cap*sizeof(record));RELEASE(attempts,s->attempts_cap*sizeof(attempt));
    RELEASE(candidates,s->candidates_cap*sizeof(uint64_t));RELEASE(gaps,s->gaps_cap*sizeof(gap));
#undef RELEASE
    pgwt_checkpoint_memory memory=s->config.memory;size_t charge=s->charge;memory.release(memory.ctx,s,charge);return rc;
}
