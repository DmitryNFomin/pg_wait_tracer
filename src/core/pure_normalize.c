#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#include "pure_normalize.h"
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <unistd.h>
/* Optional historical-build diagnostics. Standalone callers have no scope.
 * Kept in this unit so isolated P1/P4/P6 builds need no extra dependency. */
typedef void (*pgwt_build_disk_report)(void *,const char *,int);
static _Thread_local void *build_disk_owner;
static _Thread_local pgwt_build_disk_report build_disk_reporter;
void pgwt_normalize_build_disk_scope(void *owner,pgwt_build_disk_report report,
                           void **previous_owner,pgwt_build_disk_report *previous_report)
{
    *previous_owner=build_disk_owner;*previous_report=build_disk_reporter;
    build_disk_owner=owner;build_disk_reporter=report;
}
static int build_disk_error(const char *operation,int error)
{
    if (build_disk_reporter) build_disk_reporter(build_disk_owner,operation,error);
    return -3;
}

/* Private host-format files, never reusable indexes. No stdio, mappings,
 * uncharged allocations or input-sized arrays. Every file/replay buffer is
 * charged; the session also reserves 4096 bytes for fixed scalar stack work.
 * Accountants add their alignment/bookkeeping overhead to requested sizes.
 * Source storage and OS file cache belong to the caller/environment. */
#define BLOCK_BYTES 65536u
#define STACK_BYTES 4096u
#ifdef PGWT_NORMALIZE_TEST
extern int pgwt_normalize_test_mkstemp(char *);
extern ssize_t pgwt_normalize_test_pread(int, void *, size_t, off_t);
extern ssize_t pgwt_normalize_test_pwrite(int, const void *, size_t, off_t);
extern int pgwt_normalize_test_close(int);
extern int pgwt_normalize_test_unlink(const char *);
extern int pgwt_normalize_test_truncate(int, off_t);
extern void pgwt_normalize_test_visit(void);
extern void pgwt_normalize_test_compare(void);
extern void pgwt_normalize_test_sorted(void);
extern void pgwt_normalize_test_phase(unsigned);
#define io_mkstemp pgwt_normalize_test_mkstemp
#define io_pread pgwt_normalize_test_pread
#define io_pwrite pgwt_normalize_test_pwrite
#define io_close pgwt_normalize_test_close
#define io_unlink pgwt_normalize_test_unlink
#define io_truncate pgwt_normalize_test_truncate
#define VISIT() pgwt_normalize_test_visit()
#define COMPARE() pgwt_normalize_test_compare()
#define SORTED() pgwt_normalize_test_sorted()
#else
#define io_mkstemp mkstemp
#define io_pread pread
#define io_pwrite pwrite
#define io_close close
#define io_unlink unlink
#define io_truncate ftruncate
#define VISIT() ((void)0)
#define COMPARE() ((void)0)
#define SORTED() ((void)0)
#endif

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
            REQUIRE(((f&8)!=0)==(r->seq==1), FIRST_FLAG);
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
    case 71: FIELD(!t && v>=1 && v<=4);
        if (v==4) FIELD(e==0 && f==17 && payload_literal(r,"nice=-10;optin=1"));
        break;
    case 72: FIELD(!t && !v);break;
    case 73: FIELD(!t && !v && no_accounting(r));break;
    case 77: FIELD(v<=15 && (v<13 || !e));FIELD(no_accounting(r));break;
    case 78: FIELD(t==e && r->pre1>=t && v<=2);FIELD(!r->slp0 && !r->slp1);break;
    case 79: FIELD(t==e && !v && no_accounting(r));break;
    default: break;
    }
}

int pgwt_normalize_record(const unsigned char raw[64], pgwt_stream_record *out,
                         bool *is_process, bool *is_run, uint64_t *at, uint32_t *faults)
{
    if (!raw || !out || !is_process || !is_run || !at || !faults) return -4;
    *out=decode(raw);*is_process=process(out->kind);*is_run=run_kind(out->kind);
    *at=stamp(out);*faults=0;local(out,faults);return 0;
}

typedef struct {
    pgwt_stream_record raw;
    uint64_t ordinal, physical_offset, lifetime, exit_stamp;
    bool has_exit;
} entry;
typedef struct {
    uint32_t pid;
    uint64_t index, exit_stamp, begin, count;
    bool has_exit, regression;
} catalog;
typedef struct {
    int fd;
    bool owned;
    char *path;
    uint64_t size, read_at;
    size_t written, position, loaded;
    unsigned char *block;
} tape;
enum { SPOOL, EXITS, RECORDS, CATALOG, RUN, TEXT, TAPES };
/* Layout-derived admission workspace: four record tapes, a catalog and text
 * tape, and two sort tapes including ordinal and worst one-record run header.
 * This is a build-stage floor, not a bound on later numerical/index growth. */
size_t pgwt_normalize_build_stage_record_bytes(void)
{ return 4*sizeof(entry)+sizeof(catalog)+32+2*(sizeof(entry)+16); }
struct pgwt_normalize {
    pgwt_normalize_config config;
    pgwt_normalize_input input;
    size_t charge, leases, exceptional_buffer;
    uint64_t lifetime_count;
    pgwt_waits_optional stop;
    tape files[TAPES];
    char *directory;
    pgwt_sort *sort;
    int phase;
    bool ready;
};
struct pgwt_normalize_cursor {
    pgwt_normalize *session;
    uint64_t begin, count, position, block_index;
    size_t loaded;
    bool run, failed;
    unsigned char block[BLOCK_BYTES];
};

/* Checked positional transfers let independent cursor leases share immutable
 * descriptors without sharing offsets. Short transfers and EINTR are retried;
 * zero inside a declared range is IO, never a successful truncated stream. */
static int transfer(int fd, void *data, size_t size, uint64_t offset, bool writing)
{
    unsigned char *p=data;
    while (size) {
        off_t o=(off_t)offset;
        if (o<0 || (uint64_t)o!=offset) return -4;
        size_t n=size>32768 ? 32768 : size;
        ssize_t got=writing ? io_pwrite(fd,p,n,o) : io_pread(fd,p,n,o);
        if (got<0) { if (errno==EINTR) continue;return build_disk_error(writing ? "P4.pwrite":"P4.pread",errno); }
        if (!got || (size_t)got>n) return -3;
        if ((uint64_t)got>UINT64_MAX-offset) return -4;
        offset+=(uint64_t)got;p+=got;size-=(size_t)got;
    }
    return 0;
}
static int flush(tape *t)
{
    if (!t->written) return 0;
    int rc=transfer(t->fd,t->block,t->written,t->size-t->written,true);
    if (!rc) t->written=0;
    return rc;
}
static int append(tape *t, const void *data, size_t size)
{
    if (size>UINT64_MAX-t->size) return -4;
    const unsigned char *p=data;
    while (size) {
        size_t n=BLOCK_BYTES-t->written;
        if (n>size) n=size;
        memcpy(t->block+t->written,p,n);t->written+=n;t->size+=n;
        p+=n;size-=n;
        if (t->written==BLOCK_BYTES) { int rc=flush(t);if (rc) return rc; }
    }
    return 0;
}
static int tape_reset(tape *t, bool truncate)
{
    int rc=flush(t);if (rc) return rc;
    if (truncate) {
        if (io_truncate(t->fd,0)) return build_disk_error("P4.ftruncate",errno);
        t->size=0;
    }
    t->read_at=0;t->position=t->loaded=0;return 0;
}
static int take(tape *t, void *out, size_t size, bool *eof)
{
    if (t->written) return -4;
    if (t->read_at==t->size) { *eof=true;return 0; }
    if (size>t->size-t->read_at) return -3;
    *eof=false;
    unsigned char *p=out;
    while (size) {
        if (t->position==t->loaded) {
            size_t n=t->size-t->read_at>BLOCK_BYTES ? BLOCK_BYTES : (size_t)(t->size-t->read_at);
            int rc=transfer(t->fd,t->block,n,t->read_at,false);if (rc) return rc;
            t->position=0;t->loaded=n;
        }
        size_t n=t->loaded-t->position;if (n>size) n=size;
        memcpy(p,t->block+t->position,n);t->position+=n;t->read_at+=n;p+=n;size-=n;
    }
    return 0;
}
static int make_files(pgwt_normalize *s)
{
    size_t n=strlen(s->directory);
    for (unsigned i=0;i<TAPES;++i) {
        tape *t=&s->files[i];
        memcpy(t->path,s->directory,n);memcpy(t->path+n,"/pgwt-normalize-XXXXXX",sizeof("/pgwt-normalize-XXXXXX"));
        t->fd=io_mkstemp(t->path);if (t->fd<0) return build_disk_error("P4.mkstemp",errno);
        t->owned=true;
    }
    return 0;
}
static int cmp64(uint64_t a, uint64_t b) { return (a>b)-(a<b); }
static int compare_entry(const void *a, const void *b, void *ctx)
{
    /* P1 promises only byte alignment for opaque payloads. */
    entry x,y;memcpy(&x,a,sizeof(x));memcpy(&y,b,sizeof(y));
    pgwt_normalize *s=ctx;int c=0;COMPARE();
    if (s->phase==1) {
        c=cmp64(x.raw.kind!=50,y.raw.kind!=50);
        if (!c && x.raw.kind==50) {
            c=cmp64(x.raw.pid,y.raw.pid);
            if (!c) c=cmp64(x.raw.ts,y.raw.ts);
        } else if (!c) {
            c=cmp64(x.raw.kind,y.raw.kind);
            if (!c) c=cmp64(x.raw.val,y.raw.val);
            if (!c) c=cmp64(x.raw.flags&3,y.raw.flags&3);
        }
    } else {
        c=cmp64(x.raw.pid,y.raw.pid);
        if (!c && s->phase==2) c=cmp64(x.raw.ts,y.raw.ts);
        if (!c && s->phase!=2) c=cmp64(x.lifetime,y.lifetime);
        if (!c && s->phase==4) c=cmp64(x.raw.seq,y.raw.seq);
        if (!c && s->phase>=3) c=cmp64(stamp(&x.raw),stamp(&y.raw));
        if (!c && s->phase==3) c=cmp64(!sequenced(x.raw.kind),!sequenced(y.raw.kind));
        if (!c && s->phase==3) c=cmp64(x.raw.seq,y.raw.seq);
    }
    return c ? c : cmp64(x.ordinal,y.ordinal);
}
static int open_sort(pgwt_normalize *s, int phase)
{
    s->phase=phase;
#ifdef PGWT_NORMALIZE_TEST
    pgwt_normalize_test_phase((unsigned)phase);
#endif
    pgwt_sort_config c={sizeof(entry),phase==4 ? s->exceptional_buffer : s->config.buffer_bytes,s->config.fan_in,s->directory,
        {s->config.memory.ctx,s->config.memory.alloc,s->config.memory.release},compare_entry,s};
    return pgwt_sort_open(&c,&s->sort);
}
static int push(pgwt_normalize *s, const entry *e)
{ SORTED();return pgwt_sort_push(s->sort,e); }
static int close_sort(pgwt_normalize *s)
{
    if (!s->sort) return 0;
    int rc=pgwt_sort_close(s->sort);s->sort=NULL;return rc;
}
#define TRY(x) do { int rc_=(x);if (rc_) return rc_; } while (0)

/* Pass 1's tagged sort streams entire text keys in physical order. The first
 * complete setting message of each category is retained on disk; all later
 * messages compare blockwise to those exact bytes, within and across phases.
 * Decimal grammar and safety need only fixed-size state, even for long text. */
static int extract_facts(pgwt_normalize *s, uint32_t *faults)
{
    TRY(pgwt_sort_finish(s->sort));
    entry e={0},previous={0};bool eof,have=false,active=false,have_reference=false;
    uint64_t used=0,reference_start=0,reference_size=0;
    bool decimal=true;unsigned char first[9]={0};
    for (;;) {
        TRY(pgwt_sort_next(s->sort,&e,&eof));if (eof) break;VISIT();
        if (e.raw.kind==50) {
            if (have && previous.raw.kind==50 && previous.raw.pid==e.raw.pid)
                REQUIRE(previous.raw.ts!=e.raw.ts, LIFETIME_AMBIGUOUS);
            TRY(append(&s->files[EXITS],&e,sizeof(e)));previous=e;have=true;continue;
        }
        bool category_change=!have || previous.raw.kind!=e.raw.kind || previous.raw.val!=e.raw.val;
        bool key_change=category_change || (previous.raw.flags&3)!=(e.raw.flags&3);
        if (key_change) {
            FIELD(!active);active=false;used=0;decimal=true;memset(first,0,sizeof(first));
        }
        if (category_change) { have_reference=false;reference_start=s->files[TEXT].size; }
        const pgwt_stream_record *r=&e.raw;
        FIELD(r->end==used);
        unsigned char b[32],reference[32];payload(r,b);
        size_t length=0;while (length<32 && b[length]) ++length;
        if (length>UINT64_MAX-used) return -4;
        bool setting=r->kind==71 && (r->val==1 || r->val==3);
        if (setting) {
            if (!have_reference) TRY(append(&s->files[TEXT],b,length));
            else if (used<=reference_size && length<=reference_size-used) {
                tape *text=&s->files[TEXT];
                if (!used) { text->read_at=reference_start;text->position=text->loaded=0; }
                bool text_eof=false;TRY(take(text,reference,length,&text_eof));
                if (text_eof && length) return -3;
                REQUIRE(!memcmp(reference,b,length), SETTINGS_CHANGED);
            } else fault(faults,PGWT_STREAM_SETTINGS_CHANGED);
            for (size_t j=0;j<length;++j) {
                uint64_t pos=used+j;
                if (pos<sizeof(first)) first[pos]=b[j];
                if (!(pos==0 && (b[j]=='+' || b[j]=='-')) && !(b[j]>='0' && b[j]<='9')) decimal=false;
            }
        }
        used+=length;
        if (length==32) { active=true;previous=e;have=true;continue; }
        for (size_t j=length;j<32;++j) FIELD(b[j]==0);
        if (setting) {
            if (r->val==1) {
                FIELD(decimal);
                FIELD(used>(uint64_t)(first[0]=='+' || first[0]=='-'));
            }
            if (have_reference) REQUIRE(reference_size==used, SETTINGS_CHANGED);
            else {
                TRY(flush(&s->files[TEXT]));reference_size=used;have_reference=true;
            }
            bool safe=r->val==1 ? used==1 && first[0]=='1' :
                (used==4 && !memcmp(first,"none",4)) || (used==9 && !memcmp(first,"voluntary",9));
            REQUIRE(safe, SETTING_UNSAFE);
        }
        active=false;used=0;decimal=true;memset(first,0,sizeof(first));previous=e;have=true;
        if (!have_reference) reference_start=s->files[TEXT].size;
    }
    FIELD(!active);
    TRY(flush(&s->files[EXITS]));return close_sort(s);
}

static int source_record(const pgwt_normalize_source *source, uint64_t offset, unsigned char raw[64])
{
    size_t used=0;
    while (used<64) {
        size_t got=0;TRY(source->read(source->ctx,offset+used,raw+used,64-used,&got));
        if (!got || got>64-used) return -3;
        used+=got;
    }
    return 0;
}
static int scan(pgwt_normalize *s, const pgwt_normalize_source *source, uint32_t *faults,
                bool *nice, bool *test_only)
{
    TRY(open_sort(s,1));
    uint64_t terminals=0,terminal_pos=0,selected=0,opt_ins=0;
    bool seen_process=false;pgwt_stream_record terminal={0};
    for (uint64_t i=0;i<source->size/64;++i) {
        unsigned char raw[64];entry e={0};bool p,r;uint64_t at;uint32_t local_bits;
        TRY(source_record(source,i*64,raw));VISIT();
        TRY(pgwt_normalize_record(raw,&e.raw,&p,&r,&at,&local_bits));*faults|=local_bits;
        TRY(source->origin(source->ctx,i,&e.ordinal,&e.physical_offset));
        if (e.raw.kind==71 || e.raw.kind==72) TRY(push(s,&e));
        if (e.raw.kind==71 && e.raw.val==4) {
            ++opt_ins;FIELD(!seen_process);
        }
        if (p || e.raw.kind==79) seen_process=true;
        if (p && s->input.mode==PGWT_NORMALIZE_K_PREFIX && at>=s->input.W) continue;
        if (e.raw.kind==50) TRY(push(s,&e));
        if (r || p) TRY(append(&s->files[SPOOL],&e,sizeof(e)));
        if (r) TRY(append(&s->files[RUN],&e,sizeof(e)));
        if (e.raw.kind==78) {
            ++terminals;terminal=e.raw;terminal_pos=selected;
            REQUIRE(!e.raw.pre0, WRITE_ERROR);REQUIRE(!e.raw.val, TERMINAL_FAILED);
        }
        if (diagnostic(e.raw.kind)) *test_only=true;
        if (e.raw.kind==72) fault(faults,PGWT_STREAM_RUN_INVALID_RECORD);
        if (e.raw.kind==65) fault(faults,PGWT_STREAM_ADMISSION_REFUSED);
        if (e.raw.kind==69) fault(faults,PGWT_STREAM_PROGRAM_SKIPPED);
        ++selected;
    }
    FIELD(opt_ins<=1);*nice=opt_ins!=0;
    if (s->input.mode==PGWT_NORMALIZE_WHOLE) REQUIRE(terminals>0, UNFINISHED);
    REQUIRE(terminals<=1, TERMINAL_DUPLICATE);
    if (terminals==1) {
        REQUIRE(terminal_pos==selected-1, TERMINAL_NOT_LAST);
        s->stop=(pgwt_waits_optional){true,terminal.ts};
    }
    pgwt_stream_writer writer=s->input.writer;
    if (s->input.mode==PGWT_NORMALIZE_WHOLE) {
        REQUIRE(writer.close_status!=PGWT_STREAM_CLOSE_UNKNOWN && writer.errors_known, WRITER_STATUS_UNKNOWN);
        REQUIRE(writer.close_status!=PGWT_STREAM_CLOSE_ERROR, WRITER_CLOSE_FAILED);
        REQUIRE(!writer.write_errors || !writer.errors_known, WRITE_ERROR);
    }
    TRY(flush(&s->files[SPOOL]));TRY(flush(&s->files[RUN]));
    return extract_facts(s,faults);
}

/* Pass 2: one merge walk over raw-start order and the sorted exit tape. All
 * equal raw starts see the same lower-bound exit; exits advance only at a
 * strict raw-start increase beyond them. No per-record exit search occurs. */
static int assign(pgwt_normalize *s, uint32_t *faults)
{
    TRY(open_sort(s,2));
    entry e,boundary={0};bool eof,exit_eof;
    TRY(tape_reset(&s->files[SPOOL],false));
    for (;;) {
        TRY(take(&s->files[SPOOL],&e,sizeof(e),&eof));if (eof) break;VISIT();
        const pgwt_stream_record *r=&e.raw;
        if (s->stop.present) {
            if (r->kind==53 || r->kind==54 || ((r->kind==61 || r->kind==68) && r->val==3))
                FIELD(r->end==s->stop.value);
            if (r->kind==77 || r->kind==79) FIELD(r->ts==s->stop.value);
        }
        if (process(r->kind)) TRY(push(s,&e));
    }
    /* The sorter owns every entry now; release the spool before its merge
     * creates a second full tape. A truncation failure still owns cleanup. */
    TRY(tape_reset(&s->files[SPOOL],true));TRY(pgwt_sort_finish(s->sort));
    TRY(tape_reset(&s->files[EXITS],false));
    TRY(take(&s->files[EXITS],&boundary,sizeof(boundary),&exit_eof));
    uint32_t pid=0;bool have_pid=false;uint64_t index=0;
    for (;;) {
        TRY(pgwt_sort_next(s->sort,&e,&eof));if (eof) break;VISIT();
        if (!have_pid || pid!=e.raw.pid) { pid=e.raw.pid;index=0;have_pid=true; }
        while (!exit_eof && (boundary.raw.pid<pid ||
               (boundary.raw.pid==pid && boundary.raw.ts<e.raw.ts))) {
            if (boundary.raw.pid==pid) { if (index==UINT64_MAX) return -4;++index; }
            TRY(take(&s->files[EXITS],&boundary,sizeof(boundary),&exit_eof));VISIT();
        }
        e.lifetime=index;e.has_exit=!exit_eof && boundary.raw.pid==pid;
        e.exit_stamp=e.has_exit ? boundary.raw.ts : 0;
        if (sequenced(e.raw.kind) && e.raw.kind!=50 && e.raw.seq==1 && e.has_exit)
            REQUIRE(e.raw.ts!=boundary.raw.ts, LIFETIME_AMBIGUOUS);
        if (e.has_exit && sequenced(e.raw.kind)) {
            if (span(e.raw.kind)) REQUIRE(e.raw.end<=e.exit_stamp, LIFETIME_STRUCTURE);
            if ((e.raw.kind==66 && (e.raw.flags&1024)) ||
                ((e.raw.kind==61 || e.raw.kind==68) && e.raw.val==2))
                REQUIRE(e.raw.end==e.exit_stamp, LIFETIME_STRUCTURE);
        }
        TRY(append(&s->files[SPOOL],&e,sizeof(e)));
    }
    TRY(flush(&s->files[SPOOL]));return close_sort(s);
}

typedef struct {
    uint32_t maximum, previous, exit_seq, past_max, group_max;
    uint64_t distinct, last_stamp;
    bool have_positive, has_exit;
} sequence_state;
static void finish_life(catalog *c, sequence_state *q, uint32_t *faults)
{
    if (q->has_exit) REQUIRE(q->exit_seq==q->maximum, LIFETIME_STRUCTURE);
    /* With at most two records every duplicate is adjacent, even when the
     * sequences decrease. All sequence facts are already exact in that case. */
    if (!c->regression || c->count<=2) REQUIRE(q->distinct==q->maximum, SEQUENCE_GAP);
}
static int exceptional(pgwt_normalize *s, const catalog *c, uint32_t *faults)
{
    /* Two records cannot hide a nonadjacent duplicate: canonicalize already
     * checked duplicate, regression and gap. No allocation or reread is needed. */
    if (c->count<=2) return 0;
    size_t stride=sizeof(entry)+8;
    s->exceptional_buffer=s->config.buffer_bytes;
    if (c->count<s->exceptional_buffer/stride)
        s->exceptional_buffer=(size_t)c->count*stride;
    TRY(open_sort(s,4));
    /* Catalog ranges advance monotonically. Keep prefetched bytes across
     * consecutive exceptional lifetimes; skip ordinary ranges without
     * rereading a block already loaded by the preceding exceptional pass. */
    tape *records=&s->files[RECORDS];
    uint64_t begin=c->begin*sizeof(entry);
    if (begin<records->read_at) return -4;
    uint64_t skip=begin-records->read_at;
    if (skip<=records->loaded-records->position) records->position+=(size_t)skip;
    else records->position=records->loaded=0;
    records->read_at=begin;
    entry e;bool eof;
    for (uint64_t i=0;i<c->count;++i) {
        TRY(take(records,&e,sizeof(e),&eof));if (eof) return -3;VISIT();
        if (sequenced(e.raw.kind) && e.raw.seq) TRY(push(s,&e));
    }
    TRY(pgwt_sort_finish(s->sort));
    uint64_t distinct=0;uint32_t previous=0,maximum=0;
    uint64_t max_stamp=0,earlier_max=0;bool have_stamp=false,have_earlier=false;
    for (;;) {
        TRY(pgwt_sort_next(s->sort,&e,&eof));if (eof) break;VISIT();
        if (e.raw.seq==previous) fault(faults,PGWT_STREAM_SEQUENCE_DUPLICATE);
        else { ++distinct;previous=e.raw.seq;earlier_max=max_stamp;have_earlier=have_stamp; }
        uint64_t at=stamp(&e.raw);
        REQUIRE(!have_earlier || earlier_max<=at, SEQUENCE_REGRESSION);
        if (!have_stamp || at>max_stamp) max_stamp=at;
        have_stamp=true;maximum=e.raw.seq;
    }
    REQUIRE(distinct==maximum, SEQUENCE_GAP);
    return close_sort(s);
}

/* Pass 3 writes canonical records and a disk catalog. Stamp-group extrema
 * detect strict-stamp regressions without buffering a tie group; the sorter
 * already orders every complete tie by sequence then physical ordinal. */
static int canonicalize(pgwt_normalize *s, uint32_t *faults)
{
    TRY(open_sort(s,3));TRY(tape_reset(&s->files[SPOOL],false));
    entry e;bool eof;
    for (;;) {
        TRY(take(&s->files[SPOOL],&e,sizeof(e),&eof));if (eof) break;VISIT();TRY(push(s,&e));
    }
    /* Last spool read: neither the merge nor result cursors need it. */
    TRY(tape_reset(&s->files[SPOOL],true));TRY(pgwt_sort_finish(s->sort));
    catalog c={0};sequence_state q={0};bool have=false;uint64_t position=0;
    for (;;) {
        TRY(pgwt_sort_next(s->sort,&e,&eof));if (eof) break;VISIT();
        if (!have || c.pid!=e.raw.pid || c.index!=e.lifetime) {
            if (have) { finish_life(&c,&q,faults);TRY(append(&s->files[CATALOG],&c,sizeof(c))); }
            if (s->lifetime_count==UINT64_MAX) return -4;
            ++s->lifetime_count;
            c=(catalog){.pid=e.raw.pid,.index=e.lifetime,.begin=position,
                .exit_stamp=e.exit_stamp,.has_exit=e.has_exit};
            q=(sequence_state){0};have=true;
        }
        ++c.count;++position;
        const pgwt_stream_record *r=&e.raw;
        if (sequenced(r->kind)) {
            REQUIRE((r->seq!=1 || (r->flags&8)), FIRST_FLAG);
            REQUIRE((r->seq==1 || !(r->flags&8)), FIRST_FLAG);
            if (r->kind==50) { q.has_exit=true;q.exit_seq=r->seq; }
            if (r->seq>q.maximum) q.maximum=r->seq;
            if (r->seq) {
                uint64_t at=stamp(r);
                if (q.have_positive && at!=q.last_stamp) q.past_max=q.group_max;
                if (q.have_positive && r->seq<q.previous) c.regression=true;
                if (q.have_positive && r->seq==q.previous) fault(faults,PGWT_STREAM_SEQUENCE_DUPLICATE);
                else ++q.distinct;
                if (r->seq<q.past_max) fault(faults,PGWT_STREAM_SEQUENCE_REGRESSION);
                if (r->seq>q.group_max) q.group_max=r->seq;
                q.previous=r->seq;q.last_stamp=at;q.have_positive=true;
            }
        }
        TRY(append(&s->files[RECORDS],&e,sizeof(e)));
    }
    if (have) { finish_life(&c,&q,faults);TRY(append(&s->files[CATALOG],&c,sizeof(c))); }
    TRY(flush(&s->files[RECORDS]));TRY(flush(&s->files[CATALOG]));TRY(close_sort(s));
    TRY(tape_reset(&s->files[CATALOG],false));
    TRY(tape_reset(&s->files[RECORDS],false));
    for (;;) {
        TRY(take(&s->files[CATALOG],&c,sizeof(c),&eof));if (eof) break;VISIT();
        if (c.regression) TRY(exceptional(s,&c,faults));
    }
    return 0;
}
#undef FIELD
#undef REQUIRE
#undef TRY

int pgwt_normalize_close(pgwt_normalize *s)
{
    if (!s || s->leases) return -4;
    int rc=close_sort(s);
    for (unsigned i=0;i<TAPES;++i) {
        tape *t=&s->files[i];
        if (t->fd>=0) { if (io_close(t->fd)) { int closed=build_disk_error("P4.close",errno);if (!rc) rc=closed; }t->fd=-1; }
        if (t->owned && io_unlink(t->path)) {
            int removed=build_disk_error("P4.unlink",errno);if (!rc) rc=removed;
            /* Retry transient removal, retaining the original IO result. */
            (void)io_unlink(t->path);
        }
    }
    pgwt_normalize_memory memory=s->config.memory;size_t charge=s->charge;
    memory.release(memory.ctx,s,charge);return rc;
}
int pgwt_normalize_build(const pgwt_normalize_config *config, const pgwt_normalize_input *in,
                        const pgwt_normalize_source *source, pgwt_normalize **out,
                        pgwt_normalize_result *result)
{
    if (out) *out=NULL;
    if (result) *result=(pgwt_normalize_result){.verdict=PGWT_STREAM_INTERNAL_ERROR};
    if (!out || !result || !config || !in || !source || !source->read || !source->origin ||
        !config->memory.alloc || !config->memory.release || !config->scratch_dir || !*config->scratch_dir ||
        config->fan_in<2 || config->fan_in>64 || config->buffer_bytes<2*(sizeof(entry)+8) ||
        (in->mode!=PGWT_NORMALIZE_WHOLE && in->mode!=PGWT_NORMALIZE_K_PREFIX)) return -4;
    if (source->size%64 || (in->mode==PGWT_NORMALIZE_WHOLE &&
        (in->writer.close_status<PGWT_STREAM_CLOSE_OK || in->writer.close_status>PGWT_STREAM_CLOSE_UNKNOWN))) {
        *result=(pgwt_normalize_result){.verdict=PGWT_STREAM_MALFORMED_INPUT,.source_token=in->source_token};return 0;
    }
    size_t directory=strlen(config->scratch_dir);
    if (directory>SIZE_MAX-33) return -4;
    ++directory;
    size_t path=directory+32;
    size_t fixed=sizeof(pgwt_normalize)+STACK_BYTES+TAPES*BLOCK_BYTES;
    if (directory>SIZE_MAX-fixed) return -4;
    fixed+=directory;
    if (path>(SIZE_MAX-fixed)/TAPES) return -4;
    size_t charge=fixed+TAPES*path;
    void *block=NULL;int rc=config->memory.alloc(config->memory.ctx,charge,&block);
    if (rc) return rc;
    if (!block) return -2;
    pgwt_normalize *s=block;memset(s,0,sizeof(*s));s->config=*config;s->input=*in;s->charge=charge;
    s->directory=(char *)(s+1);memcpy(s->directory,config->scratch_dir,directory);
    s->config.scratch_dir=s->directory;
    unsigned char *p=(unsigned char *)s->directory+directory;
    for (unsigned i=0;i<TAPES;++i) {
        s->files[i].fd=-1;s->files[i].path=(char *)p;p+=path;s->files[i].block=p;p+=BLOCK_BYTES;
    }
    uint32_t bits=0;bool nice=false,test_only=false;
    rc=make_files(s);
    if (!rc) rc=scan(s,source,&bits,&nice,&test_only);
    if (!rc) rc=assign(s,&bits);
    if (!rc) rc=canonicalize(s,&bits);
    pgwt_stream_reason verdict=PGWT_STREAM_VALID;
    for (unsigned r=PGWT_STREAM_MALFORMED_INPUT;r<=PGWT_STREAM_FIRST_FLAG;++r)
        if (bits&(UINT32_C(1)<<r)) { verdict=(pgwt_stream_reason)r;break; }
    if (rc || verdict!=PGWT_STREAM_VALID) {
        int cleanup=pgwt_normalize_close(s);if (!rc) rc=cleanup;
        if (!rc) *result=(pgwt_normalize_result){.verdict=verdict,.source_token=in->source_token};
        return rc;
    }
    s->ready=true;
    *result=(pgwt_normalize_result){verdict,in->source_token,in->writer,nice,test_only,s->lifetime_count,s->stop};
    *out=s;return 0;
}
static int read_catalog(pgwt_normalize *s, uint64_t index, catalog *c)
{
    if (!s || !s->ready || index>=s->lifetime_count || index>UINT64_MAX/sizeof(*c)) return -4;
    return transfer(s->files[CATALOG].fd,c,sizeof(*c),index*sizeof(*c),false);
}
int pgwt_normalize_lifetime(pgwt_normalize *s, uint64_t index, pgwt_waits_input *out)
{
    if (!out) return -4;
    catalog c;int rc=read_catalog(s,index,&c);if (rc) return rc;
    *out=(pgwt_waits_input){PGWT_STREAM_VALID,s->input.source_token,true,c.pid,c.index,
        s->stop.present ? s->stop.value : 0,{c.has_exit,c.exit_stamp}};
    return 0;
}
static int cursor_rewind(void *ctx)
{
    pgwt_normalize_cursor *c=ctx;if (!c || c->failed) return -4;
    c->position=0;c->loaded=0;return 0;
}
static int cursor_next(void *ctx, pgwt_stream_record *out, uint64_t *ordinal, bool *eof)
{
    pgwt_normalize_cursor *c=ctx;
    if (!c || c->failed || !out || !ordinal || !eof) return -4;
    if (c->position==c->count) { *eof=true;return 0; }
    size_t capacity=BLOCK_BYTES/sizeof(entry);
    if (!c->loaded || c->position-c->block_index==c->loaded) {
        uint64_t remaining=c->count-c->position;
        size_t n=remaining<capacity ? (size_t)remaining : capacity;
        if (c->begin>UINT64_MAX-c->position || c->begin+c->position>UINT64_MAX/sizeof(entry)) {
            c->failed=true;return -4;
        }
        int rc=transfer(c->session->files[c->run ? RUN : RECORDS].fd,c->block,n*sizeof(entry),
                        (c->begin+c->position)*sizeof(entry),false);
        if (rc) { c->failed=true;return rc; }
        c->block_index=c->position;c->loaded=n;
    }
    entry e;memcpy(&e,c->block+(c->position-c->block_index)*sizeof(e),sizeof(e));
    *out=e.raw;*ordinal=e.ordinal;*eof=false;++c->position;return 0;
}
int pgwt_normalize_cursor_open(pgwt_normalize *s, bool run, uint64_t index,
                              pgwt_normalize_cursor **out, pgwt_waits_cursor *cursor)
{
    if (out) *out=NULL;
    if (cursor) *cursor=(pgwt_waits_cursor){0};
    if (!s || !s->ready || !out || !cursor || s->leases==SIZE_MAX) return -4;
    catalog life={0};
    if (!run) { int rc=read_catalog(s,index,&life);if (rc) return rc; }
    void *block=NULL;size_t charge=sizeof(pgwt_normalize_cursor)+128;
    int rc=s->config.memory.alloc(s->config.memory.ctx,charge,&block);if (rc) return rc;
    if (!block) return -2;
    pgwt_normalize_cursor *c=block;memset(c,0,sizeof(*c));c->session=s;c->run=run;
    c->begin=run ? 0 : life.begin;c->count=run ? s->files[RUN].size/sizeof(entry) : life.count;
    ++s->leases;*out=c;*cursor=(pgwt_waits_cursor){c,cursor_rewind,cursor_next};return 0;
}
int pgwt_normalize_cursor_close(pgwt_normalize_cursor *c)
{
    if (!c) return -4;
    pgwt_normalize *s=c->session;--s->leases;
    s->config.memory.release(s->config.memory.ctx,c,sizeof(*c)+128);return 0;
}

#ifdef PGWT_NORMALIZE_TEST
/* Test inspection only: the production replay path has already loaded this
 * entry. It proves preservation of physical offsets that H2 does not expose. */
int pgwt_normalize_test_physical(pgwt_normalize_cursor *c, uint64_t *offset)
{
    if (!c || !offset || !c->position || !c->loaded) return -4;
    entry e;memcpy(&e,c->block+(c->position-1-c->block_index)*sizeof(e),sizeof(e));
    *offset=e.physical_offset;return 0;
}
#endif
