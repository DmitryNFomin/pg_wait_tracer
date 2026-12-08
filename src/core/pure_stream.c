#include "pure_stream.h"
#include <stdlib.h>
#include <string.h>

/* The driver alone enables allocation fault injection. */
#ifdef PGWT_STREAM_TEST_ALLOCATOR
void *pgwt_stream_test_malloc(size_t size);
void *pgwt_stream_test_calloc(size_t count, size_t size);
#define malloc pgwt_stream_test_malloc
#define calloc pgwt_stream_test_calloc
#endif

typedef struct {
    pgwt_stream_record raw;
    size_t position, lifetime;
    bool has_exit;
    uint64_t exit_stamp;
} observation;
typedef struct { uint32_t pid; uint64_t stamp; } exit_record;
typedef struct {
    unsigned kind, category, phase;
    const observation *record;
} text_chunk;

static uint64_t little(const unsigned char *p, unsigned width)
{
    uint64_t v=0;
    for (unsigned i=0;i<width;++i) v|=(uint64_t)p[i]<<(8*i);
    return v;
}
static pgwt_stream_record decode(const unsigned char *p)
{
    pgwt_stream_record r;
    r.ts=little(p,8);r.end=little(p+8,8);
    r.pre0=little(p+16,8);r.pre1=little(p+24,8);
    r.slp0=little(p+32,8);r.slp1=little(p+40,8);
    r.pid=(uint32_t)little(p+48,4);
    r.val=(uint32_t)little(p+52,4);r.seq=(uint32_t)little(p+56,4);
    r.kind=(uint16_t)little(p+60,2);r.flags=(uint16_t)little(p+62,2);
    return r;
}
static bool diagnostic(unsigned k)
{ return k==2 || k==40 || k==41 || k==42 || k==64; }
static bool span(unsigned k)
{
    return k==20 || k==22 || k==53 || k==54 || k==61 || k==62 ||
           k==63 || k==66 || k==68;
}
static bool sequenced(unsigned k)
{
    switch (k) {
    case 1: case 20: case 22: case 30: case 31: case 32: case 50:
    case 53: case 54: case 60: case 61: case 62: case 63: case 65:
    case 66: case 67: case 68: return true;
    default: return false;
    }
}
static bool process(unsigned k) { return sequenced(k) || diagnostic(k); }
static bool run_kind(unsigned k)
{ return k==69 || k==70 || k==71 || k==72 || k==73 || k==77 || k==78 || k==79; }
static unsigned mask(unsigned k)
{
    switch (k) {
    case 1: return 24|64;
    case 20: return 24|128|256|512;
    case 22: return 24|4|128|256|512;
    case 53: case 54: return 24|32|2048|256|512;
    case 66: return 24|32|4|256|512|1024;
    case 2: case 41: case 42: return 0;
    case 40: return 1;
    case 64: case 69: case 70: case 73: case 77: case 79: return 16;
    case 71: case 72: return 19;
    case 78: return 48;
    default: return 24;
    }
}
static bool syscall_number(uint32_t v)
{ return v==17 || v==18 || v==232 || v==295 || v==296 || v==426; }
static bool point(const pgwt_stream_record *r)
{ return r->pre0==r->pre1 && r->slp0==r->slp1; }
static bool no_accounting(const pgwt_stream_record *r)
{ return !(r->pre0 || r->pre1 || r->slp0 || r->slp1); }
static void payload(const pgwt_stream_record *r, unsigned char b[32])
{
    uint64_t words[]={r->pre0,r->pre1,r->slp0,r->slp1};
    for (unsigned i=0;i<32;++i) b[i]=(unsigned char)(words[i/8]>>(8*(i%8)));
}
static bool payload_literal(const pgwt_stream_record *r, const char *s)
{
    unsigned char b[32];payload(r,b);
    size_t n=strlen(s);
    if (n>=32 || memcmp(b,s,n)) return false;
    for (size_t i=n;i<32;++i) if (b[i]) return false;
    return true;
}
static uint64_t stamp(const pgwt_stream_record *r)
{ return span(r->kind) ? r->end : r->ts; }
static void fault(uint32_t *faults, pgwt_stream_reason reason)
{ *faults|=UINT32_C(1)<<reason; }
#define REQUIRE(c, reason) do { if (!(c)) fault(faults, PGWT_STREAM_##reason); } while (0)
#define FIELD(c) REQUIRE(c, FIELD_COMBINATION)

/* Local grammar is separate from all dependency-sensitive rules. Collecting
 * faults preserves priority even when a later record has an earlier fault. */
static void local(const pgwt_stream_record *r, uint32_t *faults)
{
    unsigned k=r->kind, f=r->flags;
    uint32_t v=r->val;
    uint64_t t=r->ts, e=r->end;
    if (!process(k) && !run_kind(k)) { fault(faults,PGWT_STREAM_UNKNOWN_KIND);return; }
    REQUIRE(!(f & ~mask(k)), RESERVED_FLAG);
    if (process(k)) {
        FIELD(r->pid>0);
        if (sequenced(k)) {
            FIELD(r->seq>0);FIELD(f&16);
            REQUIRE((r->seq!=1 || (f&8)), FIRST_FLAG);
            REQUIRE((r->seq==1 || !(f&8)), FIRST_FLAG);
        } else {
            FIELD(r->seq==0);
            FIELD(k==40 ? f<=1 : k==64 ? f==16 : f==0);
        }
    } else {
        FIELD(!r->pid && !r->seq);
        FIELD(k==71 || k==72 ? f==17 || f==18 : k==78 ? f==(v ? 48u : 16u) : f==16);
    }
    if (span(k)) FIELD(t>0 && t<=e);
    if (f&256) FIELD(v==0);
    switch (k) {
    case 1: FIELD(point(r));break;
    case 20: case 22:
        FIELD(!((f&128) && (f&256)));
        if (!(f&256)) FIELD(k==20 ? v!=0 : v>>24==10);
        break;
    case 30: case 31: case 32: case 50: case 67:
        FIELD(point(r));FIELD(t==e);
        if (k==30 || k==31) FIELD(v==0);
        if (k==50) FIELD(v<=2);
        if (k==67) FIELD(syscall_number(v));
        break;
    case 53: case 54:
        FIELD((f&(32|2048))==(32|2048));
        if (!(f&256)) FIELD(k==53 ? v!=0 : v>>24==10);
        break;
    case 60: {
        unsigned hook=v&255, stage=(v>>8)&255;
        unsigned call=(unsigned)((r->slp0>>8)&4095);
        bool injected=(v&UINT32_C(0x20000))!=0, birth=(v&UINT32_C(0x80000))!=0;
        FIELD(hook>=1 && hook<=6 && stage==(hook<=3 ? 2u : hook<=5 ? 4u : 6u));
        FIELD(!(v&UINT32_C(0xfff10000)));
        FIELD(r->pre0>=(UINT64_C(1)<<63));FIELD((r->slp0&255)<=2);
        FIELD(!call || syscall_number(call));
        if (hook==1) FIELD(call==232);
        if (hook==2 || hook==6) FIELD(call!=232 && syscall_number(call));
        if (hook!=1 && hook!=2) FIELD((r->slp0>>20)==0);
        if (hook>=1 && hook<=5) FIELD(e && e==r->slp1);
        if (!birth) FIELD(r->pre1>0);
        if (v&UINT32_C(0x40000)) FIELD(injected && hook==4 && stage==4);
        if (injected) { FIELD(r->pre0==UINT64_C(18446744073709551602));FIELD(!birth && r->pre1>0); }
        break;
    }
    case 61: FIELD(v>=1 && v<=3);FIELD(!r->slp1);break;
    case 62: FIELD(v==0);break;
    case 63: FIELD(v>>24!=10);break;
    case 65: FIELD(r->seq==1 && v>=1 && v<=2);FIELD(!e && no_accounting(r));break;
    case 66:
        FIELD(f&32);
        if (!(f&256)) FIELD(v!=0);
        if ((f&4) && !(f&256)) FIELD(v>>24==10);
        break;
    case 68:
        FIELD(v>=1 && v<=3);
        if (v==1 || v==2) FIELD(point(r));
        if (v==3) FIELD(no_accounting(r));
        break;
    case 2: FIELD(no_accounting(r));break;
    case 40: case 41: case 42: FIELD(no_accounting(r));FIELD(t==e && !v);break;
    case 64: FIELD(v<=2 && !r->slp0 && !r->slp1);break;
    case 69: {
        unsigned char b[32];payload(r,b);
        FIELD(!t && !v && e>0 && e==r->pre1-r->pre0);
        FIELD(memchr(b+16,0,16)!=NULL);break;
    }
    case 70: FIELD(!t && !e && !v);FIELD(payload_literal(r,"skip counter unavailable"));break;
    case 71: FIELD(!t && v>=1 && v<=4);break;
    case 72: FIELD(!t && !v);break;
    case 73: FIELD(!t && !v && no_accounting(r));break;
    case 77: FIELD(v<=15 && (v<13 || !e));FIELD(no_accounting(r));break;
    case 78: FIELD(t==e && r->pre1>=t && v<=2);FIELD(!r->slp0 && !r->slp1);break;
    case 79: FIELD(t==e && !v && no_accounting(r));break;
    default: break;
    }
}

static int compare_u64(uint64_t a, uint64_t b) { return (a>b)-(a<b); }
static int exit_cmp(const void *a, const void *b)
{
    const exit_record *x=a,*y=b;
    int c=compare_u64(x->pid,y->pid);
    return c ? c : compare_u64(x->stamp,y->stamp);
}
static int text_cmp(const void *a, const void *b)
{
    const text_chunk *x=a,*y=b;
    int c=compare_u64(x->kind,y->kind);
    if (!c) c=compare_u64(x->category,y->category);
    if (!c) c=compare_u64(x->phase,y->phase);
    return c ? c : compare_u64(x->record->position,y->record->position);
}
static bool same_key(const text_chunk *a, const text_chunk *b)
{ return a->kind==b->kind && a->category==b->category && a->phase==b->phase; }

/* Sort chunk references, not records. A single reusable buffer bounds text
 * storage by input size and preserves physical interleaving and repetitions. */
static int texts(text_chunk *chunks, size_t n, uint32_t *faults)
{
    if (!n) return 0;
    if (n>SIZE_MAX/32) return -1;
    unsigned char *message=malloc(n*32), *previous=malloc(n*32);
    if (!message || !previous) { free(message);free(previous);return -1; }
    qsort(chunks,n,sizeof(*chunks),text_cmp);
    size_t used=0, previous_size=0;
    bool active=false, have_previous=false;
    for (size_t i=0;i<n;++i) {
        if (!i || !same_key(&chunks[i-1],&chunks[i])) { FIELD(!active);active=false;used=0; }
        /* Settings comparison spans both phases but never categories. */
        if (!i || chunks[i-1].kind!=chunks[i].kind || chunks[i-1].category!=chunks[i].category)
            have_previous=false;
        const pgwt_stream_record *r=&chunks[i].record->raw;
        FIELD(r->end==used);
        unsigned char b[32];payload(r,b);
        size_t length=0;
        while (length<32 && b[length]) ++length;
        memcpy(message+used,b,length);used+=length;
        if (length==32) { active=true;continue; }
        for (size_t j=length;j<32;++j) FIELD(b[j]==0);
        if (chunks[i].kind==71 && (chunks[i].category==1 || chunks[i].category==3)) {
            if (chunks[i].category==1) {
                size_t d=used && (message[0]=='+' || message[0]=='-') ? 1 : 0;
                FIELD(d<used);
                for (;d<used;++d) FIELD(message[d]>='0' && message[d]<='9');
            }
            if (have_previous)
                REQUIRE(previous_size==used && !memcmp(previous,message,used), SETTINGS_CHANGED);
            memcpy(previous,message,used);previous_size=used;have_previous=true;
            bool safe=chunks[i].category==1 ? used==1 && message[0]=='1' :
                (used==4 && !memcmp(message,"none",4)) || (used==9 && !memcmp(message,"voluntary",9));
            REQUIRE(safe, SETTING_UNSAFE);
        }
        active=false;used=0;
    }
    FIELD(!active);
    free(message);free(previous);return 0;
}

/* Exit stamps are indexed before any lifetime assignment. Lower-bound searches
 * make physical arrival irrelevant and keep identity resolution O(n log n). */
static size_t exit_lower(const exit_record *exits, size_t n, uint32_t pid, uint64_t ts)
{
    size_t lo=0,hi=n;
    exit_record key={pid,ts};
    while (lo<hi) { size_t mid=lo+(hi-lo)/2;if (exit_cmp(&exits[mid],&key)<0) lo=mid+1;else hi=mid; }
    return lo;
}
static int group_cmp(const observation *a, const observation *b)
{
    int c=compare_u64(a->raw.pid,b->raw.pid);
    return c ? c : compare_u64(a->lifetime,b->lifetime);
}
static int sequence_cmp(const void *a, const void *b)
{
    const observation *x=a,*y=b;
    int c=group_cmp(x,y);
    if (!c) c=compare_u64(x->raw.seq,y->raw.seq);
    return c ? c : compare_u64(x->position,y->position);
}
static int output_cmp(const void *a, const void *b)
{
    const observation *x=a,*y=b;
    int c=group_cmp(x,y);
    if (!c) c=compare_u64(stamp(&x->raw),stamp(&y->raw));
    if (!c) c=compare_u64(!sequenced(x->raw.kind),!sequenced(y->raw.kind));
    if (!c) c=compare_u64(x->raw.seq,y->raw.seq);
    return c ? c : compare_u64(x->position,y->position);
}
static void sequences(observation *obs, size_t n, uint32_t *faults)
{
    if (n) qsort(obs,n,sizeof(*obs),sequence_cmp);
    for (size_t begin=0;begin<n;) {
        size_t end=begin+1;
        while (end<n && !group_cmp(&obs[begin],&obs[end])) ++end;
        uint32_t max_seq=0,previous_seq=0;
        size_t distinct=0;
        bool have_stamp=false, have_earlier=false;
        uint64_t max_stamp=0,earlier_max=0;
        for (size_t i=begin;i<end;++i) {
            pgwt_stream_record *r=&obs[i].raw;
            if (!sequenced(r->kind)) continue;
            if (r->seq>max_seq) max_seq=r->seq;
            if (!r->seq) continue;
            if (r->seq==previous_seq) fault(faults,PGWT_STREAM_SEQUENCE_DUPLICATE);
            else {
                ++distinct;previous_seq=r->seq;
                earlier_max=max_stamp;have_earlier=have_stamp;
            }
            uint64_t s=stamp(r);
            REQUIRE(!have_earlier || earlier_max<=s, SEQUENCE_REGRESSION);
            if (!have_stamp || s>max_stamp) max_stamp=s;
            have_stamp=true;
        }
        REQUIRE(distinct==max_seq, SEQUENCE_GAP);
        for (size_t i=begin;i<end;++i) {
            const pgwt_stream_record *r=&obs[i].raw;
            if (r->kind==50) REQUIRE(r->seq==max_seq, LIFETIME_STRUCTURE);
            if (!obs[i].has_exit || !sequenced(r->kind)) continue;
            if (span(r->kind)) REQUIRE(r->end<=obs[i].exit_stamp, LIFETIME_STRUCTURE);
            if ((r->kind==66 && (r->flags&1024)) || ((r->kind==61 || r->kind==68) && r->val==2))
                REQUIRE(r->end==obs[i].exit_stamp, LIFETIME_STRUCTURE);
        }
        begin=end;
    }
}

void pgwt_stream_result_free(pgwt_stream_result *out)
{
    if (!out) return;
    for (size_t i=0;i<out->lifetime_count;++i) free(out->lifetimes[i].observations);
    free(out->lifetimes);free(out->run_records);memset(out,0,sizeof(*out));
}
int pgwt_stream_validate(const unsigned char *bytes, size_t size,
                         pgwt_stream_writer writer, pgwt_stream_result *out)
{
    if (!out) return -1;
    memset(out,0,sizeof(*out));
    out->reason=PGWT_STREAM_INTERNAL_ERROR;
    if ((!bytes && size) || size%64 || writer.close_status<PGWT_STREAM_CLOSE_OK ||
        writer.close_status>PGWT_STREAM_CLOSE_UNKNOWN) {
        out->reason=PGWT_STREAM_MALFORMED_INPUT;return 0;
    }
    size_t n=size/64;
    if (n>SIZE_MAX/sizeof(observation) || n>SIZE_MAX/sizeof(text_chunk) || n>SIZE_MAX/sizeof(exit_record)) return -1;
    observation *all=n ? calloc(n,sizeof(*all)) : NULL;
    observation *obs=n ? calloc(n,sizeof(*obs)) : NULL;
    exit_record *exits=n ? malloc(n*sizeof(*exits)) : NULL;
    text_chunk *chunks=n ? malloc(n*sizeof(*chunks)) : NULL;
    if (n && (!all || !obs || !exits || !chunks)) { free(all);free(obs);free(exits);free(chunks);return -1; }
    uint32_t bits=0,*faults=&bits;
    size_t terminals=0, terminal_pos=0, exit_count=0, chunk_count=0, opt_ins=0;
    bool seen_process=false, test_only=false;
    pgwt_stream_record terminal={0};
    for (size_t i=0;i<n;++i) {
        all[i].raw=decode(bytes+64*i);all[i].position=i;
        const pgwt_stream_record *r=&all[i].raw;
        local(r,faults);
        if (r->kind==78) {
            ++terminals;terminal=*r;terminal_pos=i;
            REQUIRE(!r->pre0, WRITE_ERROR);REQUIRE(!r->val, TERMINAL_FAILED);
        }
        if (r->kind==50) exits[exit_count++]=(exit_record){r->pid,r->ts};
        if (r->kind==71 || r->kind==72)
            chunks[chunk_count++]=(text_chunk){r->kind,r->val,r->flags&3,&all[i]};
        if (r->kind==71 && r->val==4) {
            ++opt_ins;
            FIELD(!seen_process && r->end==0 && r->flags==17 && payload_literal(r,"nice=-10;optin=1"));
        }
        if (process(r->kind) || r->kind==79) seen_process=true;
        if (diagnostic(r->kind)) test_only=true;
        if (r->kind==72) fault(faults,PGWT_STREAM_RUN_INVALID_RECORD);
        if (r->kind==65) fault(faults,PGWT_STREAM_ADMISSION_REFUSED);
        if (r->kind==69) fault(faults,PGWT_STREAM_PROGRAM_SKIPPED);
    }
    FIELD(opt_ins<=1);
    REQUIRE(terminals>0, UNFINISHED);
    REQUIRE(terminals<=1, TERMINAL_DUPLICATE);
    if (terminals==1) {
        REQUIRE(terminal_pos==n-1, TERMINAL_NOT_LAST);
        for (size_t i=0;i<n;++i) {
            const pgwt_stream_record *r=&all[i].raw;
            if (r->kind==53 || r->kind==54 || ((r->kind==61 || r->kind==68) && r->val==3))
                FIELD(r->end==terminal.ts);
            if (r->kind==77 || r->kind==79) FIELD(r->ts==terminal.ts);
        }
    }
    REQUIRE(writer.close_status!=PGWT_STREAM_CLOSE_UNKNOWN && writer.errors_known, WRITER_STATUS_UNKNOWN);
    REQUIRE(writer.close_status!=PGWT_STREAM_CLOSE_ERROR, WRITER_CLOSE_FAILED);
    REQUIRE(!writer.write_errors || !writer.errors_known, WRITE_ERROR);
    int rc=texts(chunks,chunk_count,faults);
    if (rc) goto finish;
    if (exit_count) qsort(exits,exit_count,sizeof(*exits),exit_cmp);
    for (size_t i=1;i<exit_count;++i)
        REQUIRE(exit_cmp(&exits[i-1],&exits[i])!=0, LIFETIME_AMBIGUOUS);
    size_t obs_count=0;
    for (size_t i=0;i<n;++i) {
        const pgwt_stream_record *r=&all[i].raw;
        if (!process(r->kind)) continue;
        size_t first=exit_lower(exits,exit_count,r->pid,0);
        size_t boundary=exit_lower(exits,exit_count,r->pid,r->ts);
        bool has_exit=boundary<exit_count && exits[boundary].pid==r->pid;
        if (sequenced(r->kind) && r->kind!=50 && r->seq==1 && has_exit)
            REQUIRE(r->ts!=exits[boundary].stamp, LIFETIME_AMBIGUOUS);
        all[i].lifetime=boundary-first;
        all[i].has_exit=has_exit;all[i].exit_stamp=has_exit ? exits[boundary].stamp : 0;
        obs[obs_count++]=all[i];
    }
    sequences(obs,obs_count,faults);
    out->reason=PGWT_STREAM_VALID;
    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)
        if (bits&(UINT32_C(1)<<reason)) { out->reason=(pgwt_stream_reason)reason;goto finish; }
    /* Only valid runs allocate the public projection. */
    out->writer=writer;out->nice_opt_in=opt_ins!=0;out->test_only_kinds_present=test_only;
    if (obs_count) qsort(obs,obs_count,sizeof(*obs),output_cmp);
    size_t groups=0;
    for (size_t i=0;i<obs_count;++i) if (!i || group_cmp(&obs[i-1],&obs[i])) ++groups;
    out->lifetimes=groups ? calloc(groups,sizeof(*out->lifetimes)) : NULL;
    out->run_records=n ? malloc(n*sizeof(*out->run_records)) : NULL;
    if ((groups && !out->lifetimes) || (n && !out->run_records)) { rc=-1;goto finish; }
    for (size_t begin=0;begin<obs_count;) {
        size_t end=begin+1;
        while (end<obs_count && !group_cmp(&obs[begin],&obs[end])) ++end;
        pgwt_stream_lifetime *life=&out->lifetimes[out->lifetime_count++];
        life->pid=obs[begin].raw.pid;life->lifetime_index=obs[begin].lifetime;
        life->has_exit=obs[begin].has_exit;life->exit_stamp=obs[begin].exit_stamp;
        life->observation_count=end-begin;
        life->observations=malloc((end-begin)*sizeof(*life->observations));
        if (!life->observations) { rc=-1;goto finish; }
        for (size_t i=begin;i<end;++i) life->observations[i-begin]=obs[i].raw;
        begin=end;
    }
    for (size_t i=0;i<n;++i) if (run_kind(all[i].raw.kind))
        out->run_records[out->run_record_count++]=all[i].raw;
finish:
    free(all);free(obs);free(exits);free(chunks);
    if (rc) { pgwt_stream_result_free(out);out->reason=PGWT_STREAM_INTERNAL_ERROR; }
    return rc;
}
const char *pgwt_stream_reason_name(pgwt_stream_reason reason)
{
    static const char *const names[]={"VALID","MALFORMED_INPUT","UNKNOWN_KIND","RESERVED_FLAG",
        "FIELD_COMBINATION","UNFINISHED","TERMINAL_DUPLICATE","TERMINAL_NOT_LAST",
        "WRITER_STATUS_UNKNOWN","WRITER_CLOSE_FAILED","WRITE_ERROR","RUN_INVALID_RECORD",
        "ADMISSION_REFUSED","PROGRAM_SKIPPED","SETTINGS_CHANGED","SETTING_UNSAFE",
        "TERMINAL_FAILED","LIFETIME_AMBIGUOUS","LIFETIME_STRUCTURE","SEQUENCE_DUPLICATE",
        "SEQUENCE_REGRESSION","SEQUENCE_GAP","FIRST_FLAG","INTERNAL_ERROR"};
    return (unsigned)reason<sizeof(names)/sizeof(*names) ? names[reason] : NULL;
}
