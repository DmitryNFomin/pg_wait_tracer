#define _POSIX_C_SOURCE 200809L
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <sys/types.h>
#include <time.h>
#include <unistd.h>
#include "adapter.c"

/* Temporary binary transport below the S JSONL adapter. Header: 24 uint64le
 * values; only raw 64-byte records enter production. Oracle and immutable
 * caller input are outside the engine allowance; staged output is charged. */
static uint64_t visits,comparisons,sorted_records,sort_calls,calls[24];
static unsigned fault_kind,fault_mode,stage,live_fds;
static uint64_t fault_index;
static bool triggered,mutant_reached;
static unsigned sort_phase;static uint64_t phase_opens[5],exceptional_lifetimes;
void pgwt_normalize_test_phase(unsigned p) { sort_phase=p;if (p==4) ++exceptional_lifetimes; }
extern int pgwt_normalize_test_physical(pgwt_normalize_cursor *, uint64_t *);
void pgwt_p4_mutant_reached(void) { mutant_reached=true; }
void pgwt_normalize_test_visit(void) { ++visits; }
void pgwt_normalize_test_compare(void) { ++comparisons; }
void pgwt_normalize_test_sorted(void) { ++sorted_records; }
static bool trigger(unsigned kind)
{
    ++calls[kind];
    if ((kind==fault_kind || (fault_kind==20 && kind==2 && stage==1) ||
         (fault_kind==21 && (kind==4 || kind==5))) &&
        calls[kind]==fault_index) { triggered=true;return true; }
    return false;
}
static bool error_now(unsigned kind)
{ if (trigger(kind)) { errno=EIO;return true; }return false; }
int pgwt_normalize_test_mkstemp(char *p)
{
    if (error_now(1)) return -1;
    int fd=mkstemp(p);if (fd>=0) ++live_fds;return fd;
}
ssize_t pgwt_normalize_test_pread(int fd, void *p, size_t n, off_t off)
{
    if (trigger(2)) {
        if (fault_mode==1) n=1;
        else if (fault_mode==2) { errno=EINTR;return -1; }
        else if (fault_mode==3) return 0;
        else { errno=EIO;return -1; }
    }
    return pread(fd,p,n,off);
}
ssize_t pgwt_normalize_test_pwrite(int fd, const void *p, size_t n, off_t off)
{
    if (trigger(3)) {
        if (fault_mode==1) n=1;
        else if (fault_mode==2) { errno=EINTR;return -1; }
        else if (fault_mode==3) return 0;
        else { errno=EIO;return -1; }
    }
    return pwrite(fd,p,n,off);
}
int pgwt_normalize_test_close(int fd)
{
    bool hit=error_now(4);int rc=close(fd);if (!rc) --live_fds;
    return hit ? -1 : rc;
}
int pgwt_normalize_test_unlink(const char *p)
{ return error_now(5) ? -1 : unlink(p); }
int pgwt_normalize_test_truncate(int fd, off_t n)
{ return error_now(6) ? -1 : ftruncate(fd,n); }
int pgwt_sort_test_mkstemp(char *p)
{
    ++sort_calls;++phase_opens[sort_phase];if (error_now(7)) return -1;
    int fd=mkstemp(p);if (fd>=0) ++live_fds;return fd;
}
ssize_t pgwt_sort_test_read(int fd, void *p, size_t n)
{
    ++sort_calls;
    if (trigger(8)) {
        if (fault_mode==1) n=1;
        else if (fault_mode==2) { errno=EINTR;return -1; }
        else if (fault_mode==3) return 0;
        else { errno=EIO;return -1; }
    }
    return read(fd,p,n);
}
ssize_t pgwt_sort_test_write(int fd, const void *p, size_t n)
{
    ++sort_calls;
    if (trigger(9)) {
        if (fault_mode==1) n=1;
        else if (fault_mode==2) { errno=EINTR;return -1; }
        else if (fault_mode==3) return 0;
        else { errno=EIO;return -1; }
    }
    return write(fd,p,n);
}
int pgwt_sort_test_close(int fd)
{
    ++sort_calls;bool hit=error_now(10);int rc=close(fd);if (!rc) --live_fds;
    return hit ? -1 : rc;
}
int pgwt_sort_test_unlink(const char *p)
{ ++sort_calls;return error_now(11) ? -1 : unlink(p); }
off_t pgwt_sort_test_seek(int fd, off_t offset, int whence)
{ ++sort_calls;return error_now(12) ? -1 : lseek(fd,offset,whence); }
static uint64_t get64(const unsigned char *p)
{ uint64_t n=0;for (unsigned i=0;i<8;++i) n|=(uint64_t)p[i]<<(8*i);return n; }
static void put(unsigned char *p, uint64_t n, unsigned width)
{ for (unsigned i=0;i<width;++i) p[i]=(unsigned char)(n>>(8*i)); }
static void encode(unsigned char *p, const pgwt_stream_record *r)
{
    put(p,r->ts,8);put(p+8,r->end,8);put(p+16,r->pre0,8);put(p+24,r->pre1,8);
    put(p+32,r->slp0,8);put(p+40,r->slp1,8);put(p+48,r->pid,4);put(p+52,r->val,4);
    put(p+56,r->seq,4);put(p+60,r->kind,2);put(p+62,r->flags,2);
}
typedef struct {
    unsigned char *bytes;
    uint64_t size,origin_base,offset_base;
    size_t short_size;
} source_context;
static int source_read(void *ctx, uint64_t offset, unsigned char *out, size_t capacity, size_t *count)
{
    source_context *s=ctx;
    if (trigger(13)) { if (fault_mode==3) { *count=0;return 0; }return -5; }
    if (offset>s->size) return -4;
    size_t n=s->size-offset>capacity ? capacity : (size_t)(s->size-offset);
    if (s->short_size && n>s->short_size) n=s->short_size;
    memcpy(out,s->bytes+offset,n);*count=n;return 0;
}
static int source_origin(void *ctx, uint64_t index, uint64_t *ordinal, uint64_t *offset)
{
    source_context *s=ctx;if (error_now(14)) return -3;
    if (index>UINT64_MAX-s->origin_base || index>(UINT64_MAX-s->offset_base)/64) return -4;
    *ordinal=s->origin_base+index;*offset=s->offset_base+index*64;return 0;
}
static uint64_t hash_bytes(uint64_t h, const void *ptr, size_t n)
{ const unsigned char *p=ptr;for (size_t i=0;i<n;++i) h=(h^p[i])*UINT64_C(1099511628211);return h; }
static const char *exec_name(int rc)
{
    switch (rc) { case 0:return "OK";case -1:return "LIMIT";case -2:return "OOM";case -3:return "IO";
    case -4:return "ARGUMENT";case -5:return "CANCELLED";default:return NULL; }
}
static size_t files(const char *path)
{
    DIR *d=opendir(path);if (!d) return SIZE_MAX;
    size_t n=0;struct dirent *e;
    while ((e=readdir(d))) if (strcmp(e->d_name,".") && strcmp(e->d_name,"..")) ++n;
    if (closedir(d)) return SIZE_MAX;
    return n;
}
/* Verify exact ordinal and raw payload preservation against immutable input,
 * and independent rewind/interleaved leases. This is separate from semantic
 * comparisons: an ordinal can exceed 2^32 without changing S's JSON object. */
static int identity_replay(pgwt_normalize *session, const pgwt_normalize_result *result,
                           source_context *source, bool *identity)
{
    for (uint64_t i=0;i<=result->lifetime_count;++i) {
        pgwt_normalize_cursor *a=NULL,*b=NULL;pgwt_waits_cursor x,y;
        bool run=i==result->lifetime_count;
        int rc=pgwt_normalize_cursor_open(session,run,run ? UINT64_MAX : i,&a,&x);
        if (!rc) rc=pgwt_normalize_cursor_open(session,run,run ? UINT64_MAX : i,&b,&y);
        for (unsigned pass=0;!rc && pass<2;++pass) {
            rc=x.rewind(x.ctx);if (!rc) rc=y.rewind(y.ctx);
            while (!rc) {
                pgwt_stream_record p,q;uint64_t po=0,qo=0;bool pe=false,qe=false;
                rc=x.next(x.ctx,&p,&po,&pe);if (!rc) rc=y.next(y.ctx,&q,&qo,&qe);
                if (rc) break;
                *identity &= pe==qe;
                if (pe || qe) break;
                *identity &= po==qo && !memcmp(&p,&q,sizeof(p));
                if (po<source->origin_base || po-source->origin_base>=source->size/64) *identity=false;
                else {
                    unsigned char raw[64];encode(raw,&p);
                    *identity &= !memcmp(raw,source->bytes+(po-source->origin_base)*64,64);
                    uint64_t physical=0;
                    if (pgwt_normalize_test_physical(a,&physical) ||
                        physical!=source->offset_base+(po-source->origin_base)*64) *identity=false;
                }
            }
        }
        if (b) { int cleanup=pgwt_normalize_cursor_close(b);if (!rc) rc=cleanup; }
        if (a) { int cleanup=pgwt_normalize_cursor_close(a);if (!rc) rc=cleanup; }
        if (rc) return rc;
    }
    return 0;
}
static void reset_hooks(const uint64_t *h)
{
    visits=comparisons=sorted_records=sort_calls=0;memset(calls,0,sizeof(calls));
    fault_kind=(unsigned)h[16];fault_index=h[17];fault_mode=(unsigned)h[18];stage=0;
    triggered=mutant_reached=false;exceptional_lifetimes=0;memset(phase_opens,0,sizeof(phase_opens));sort_phase=0;
}
static int request(const uint64_t *h, unsigned char *bytes, const char *directory)
{
    reset_hooks(h);
    source_context source={bytes,h[3],h[14],h[15],(size_t)h[13]};
    uint64_t saved=hash_bytes(1,bytes,(size_t)h[3]);
    accountant account={.limit=(size_t)h[4],.fail_at=(size_t)h[5],.fail_code=-(int)h[6]};
    pgwt_normalize_config config={{&account,allocate,release},directory,(size_t)h[7],(unsigned)h[8]};
    pgwt_normalize_input in={&source,{(pgwt_stream_close)h[0],h[1]!=0,h[2]},(pgwt_normalize_mode)h[9],h[10]};
    pgwt_normalize_source src={&source,h[3],source_read,source_origin};
    pgwt_normalize_input original_in=in;pgwt_normalize_source original_src=src;
    pgwt_normalize *session=NULL;pgwt_normalize_result result;
    size_t before=files(directory);unsigned before_fds=live_fds;
    int rc=pgwt_normalize_build(&config,&in,&src,&session,&result);
    uint64_t build_calls[24];memcpy(build_calls,calls,sizeof(calls));
    bool identity=true,refusal=true;
    if (rc) identity &= !session && result.verdict==PGWT_STREAM_INTERNAL_ERROR && !result.source_token;
    else {
        identity &= result.source_token==in.source_token;
        refusal &= result.verdict==PGWT_STREAM_VALID || (!session && !result.lifetime_count && !result.stop.present);
    }
    source_context verification=source;
    /* The source is borrowed only during build. Replay must use owned files. */
    source.bytes=NULL;
    adapter *a=NULL,*secondary=NULL;
    if (!rc) rc=allocate(&account,sizeof(*a),(void **)&a);
    if (!rc) {
        memset(a,0,sizeof(*a));a->memory=config.memory;a->identity=true;
        stage=1;
        if (fault_kind==20) fault_index+=calls[2];
        rc=session_json(a,session,&result);
        if (!rc && session) rc=identity_replay(session,&result,&verification,&identity);
        identity &= a->identity;
    }
    /* A1 is a secondary comparator only for bounded whole-mode fixtures. */
    if (!rc && !h[9] && !h[19]) {
        pgwt_stream_result whole;
        if (pgwt_stream_validate(bytes,(size_t)h[3],in.writer,&whole)) rc=-2;
        else {
            rc=allocate(&account,sizeof(*secondary),(void **)&secondary);
            if (!rc) {
                memset(secondary,0,sizeof(*secondary));secondary->memory=config.memory;
                rc=secondary_json(secondary,&whole);
            }
            pgwt_stream_result_free(&whole);
        }
    }
    if (session) { int cleanup=pgwt_normalize_close(session);if (!rc) rc=cleanup; }
    identity &= !memcmp(&in,&original_in,sizeof(in)) && !memcmp(&src,&original_src,sizeof(src));
    bool unchanged=saved==hash_bytes(1,bytes,(size_t)h[3]);
    size_t peak=account.peak,allocations=account.calls;
    char *text=a ? a->text : NULL,*second=secondary ? secondary->text : NULL;
    /* Preserve staged caller output until after all engine cleanup succeeds. */
    const char *name=exec_name(rc);if (!name) return 2;
    printf("{\"exec\":\"%s\",\"result\":",name);
    if (!rc) fputs(text,stdout);else fputs("null",stdout);
    fputs(",\"secondary\":",stdout);
    if (!rc && second) fputs(second,stdout);else fputs("null",stdout);
    if (secondary) {
        if (secondary->text) release(&account,secondary->text,secondary->capacity);
        release(&account,secondary,sizeof(*secondary));
    }
    if (a) { if (a->text) release(&account,a->text,a->capacity);release(&account,a,sizeof(*a)); }
    if (rc==-1) fprintf(stderr,"RESOURCE_LIMIT limit=%zu used=%zu requested=%zu\n",
                        account.limit,account.refused_used,account.requested);
    bool cleanup=account.used==0 && !account.bad_release && files(directory)==before && live_fds==before_fds;
    printf(",\"checks\":{\"input_unchanged\":%s,\"source_identity_preserved\":%s,\"refusal_has_no_payload\":%s},"
        "\"used\":%zu,\"peak\":%zu,\"allocations\":%zu,\"cleanup\":%s,\"triggered\":%s,\"mutant_reached\":%s,"
        "\"visits\":%" PRIu64 ",\"comparisons\":%" PRIu64 ",\"sorted\":%" PRIu64 ",\"sort_calls\":%" PRIu64 ",\"calls\":[",
        unchanged ? "true" : "false",identity ? "true" : "false",refusal ? "true" : "false",
        account.used,peak,allocations,cleanup ? "true" : "false",triggered ? "true" : "false",
        mutant_reached ? "true" : "false",visits,comparisons,sorted_records,sort_calls);
    for (unsigned i=0;i<24;++i) printf("%s%" PRIu64,i ? "," : "",build_calls[i]);
    fputs("],\"final_calls\":[",stdout);
    for (unsigned i=0;i<24;++i) printf("%s%" PRIu64,i ? "," : "",calls[i]);
    fputs("],\"phase_opens\":[",stdout);
    for (unsigned i=0;i<5;++i) printf("%s%" PRIu64,i ? "," : "",phase_opens[i]);
    puts("]}");return 0;
}
static int api_test(void)
{
    pgwt_normalize_result result={0};pgwt_normalize *s=(void *)1;
    if (pgwt_normalize_build(NULL,NULL,NULL,&s,&result)!=-4 || s ||
        result.verdict!=PGWT_STREAM_INTERNAL_ERROR || result.source_token) return 1;
    if (pgwt_normalize_close(NULL)!=-4 || pgwt_normalize_cursor_close(NULL)!=-4 ||
        pgwt_normalize_lifetime(NULL,0,NULL)!=-4 || pgwt_normalize_record(NULL,NULL,NULL,NULL,NULL,NULL)!=-4) return 1;
    unsigned char raw[64]={0};pgwt_stream_record r={0},decoded;
    r.kind=32;r.pid=1;r.seq=1;r.flags=16;r.ts=r.end=7;
    bool process=false,run=false;uint64_t stamp=0;uint32_t faults=UINT32_MAX;
    encode(raw,&r);
    if (pgwt_normalize_record(raw,&decoded,&process,&run,&stamp,&faults) ||
        faults!=(UINT32_C(1)<<PGWT_STREAM_FIRST_FLAG) || !process || run || stamp!=7 || memcmp(&r,&decoded,sizeof(r))) return 1;
    r.seq=2;r.flags=24;encode(raw,&r);
    if (pgwt_normalize_record(raw,&decoded,&process,&run,&stamp,&faults) ||
        faults!=(UINT32_C(1)<<PGWT_STREAM_FIRST_FLAG)) return 1;
    r=(pgwt_stream_record){.kind=20,.pid=1,.seq=99,.flags=16,.ts=1,.end=100,.val=1};encode(raw,&r);
    if (pgwt_normalize_record(raw,&decoded,&process,&run,&stamp,&faults) || faults || stamp!=100) return 1;
    r=(pgwt_stream_record){.kind=65535,.flags=65535};encode(raw,&r);
    if (pgwt_normalize_record(raw,&decoded,&process,&run,&stamp,&faults) ||
        faults!=(UINT32_C(1)<<PGWT_STREAM_UNKNOWN_KIND) || process || run) return 1;
    r=(pgwt_stream_record){.kind=2,.pid=1,.flags=8};encode(raw,&r);
    if (pgwt_normalize_record(raw,&decoded,&process,&run,&stamp,&faults) ||
        faults!=((UINT32_C(1)<<PGWT_STREAM_RESERVED_FLAG)|(UINT32_C(1)<<PGWT_STREAM_FIELD_COMBINATION))) return 1;
    r=(pgwt_stream_record){.kind=78,.flags=16};encode(raw,&r);
    if (pgwt_normalize_record(raw,&decoded,&process,&run,&stamp,&faults) || faults || process || !run) return 1;
    puts("API PASS");return 0;
}
/* Direct per-record masks: no batch selection or lifetime checks. */
static int local_masks(void)
{
    for (;;) {
        unsigned char raw[64];size_t n=fread(raw,1,sizeof(raw),stdin);
        if (!n && feof(stdin)) return ferror(stdout) ? 2 : 0;
        if (n!=sizeof(raw)) return 2;
        pgwt_stream_record r;bool process,run;uint64_t stamp;uint32_t faults;
        if (pgwt_normalize_record(raw,&r,&process,&run,&stamp,&faults)) return 2;
        printf("%" PRIu32 "\n",faults);
    }
}
static uint64_t own_calls(void)
{
    uint64_t total=0;
    for (unsigned i=1;i<=6;++i) total+=calls[i];
    return total;
}
static int scale_test(const char *shape, const char *number, const char *directory);
int main(int argc, char **argv)
{
    if (argc==2 && !strcmp(argv[1],"--local-masks")) return local_masks();
    if (argc==2 && !strcmp(argv[1],"--api-test")) return api_test();
    if (argc==5 && !strcmp(argv[1],"--scale")) return scale_test(argv[2],argv[3],argv[4]);
    if (argc!=2) return 2;
    setvbuf(stdin,NULL,_IONBF,0);setvbuf(stdout,NULL,_IONBF,0);
    for (;;) {
        unsigned char header[24*8];size_t n=fread(header,1,sizeof(header),stdin);
        if (!n && feof(stdin)) return ferror(stdout) ? 2 : 0;
        if (n!=sizeof(header)) return 2;
        uint64_t h[24];for (unsigned i=0;i<24;++i) h[i]=get64(header+8*i);
        if (h[3]>SIZE_MAX || h[3]>UINT64_C(1073741824)) return 2;
        unsigned char *bytes=malloc((size_t)h[3]+1);if (!bytes) return 2;
        if (fread(bytes,1,(size_t)h[3],stdin)!=h[3]) { free(bytes);return 2; }
        int rc=request(h,bytes,argv[1]);free(bytes);if (rc) return rc;
    }
}
typedef struct { uint64_t n;unsigned shape; } scale_source;
static pgwt_stream_record scale_record(const scale_source *s, uint64_t index)
{
    uint64_t n=s->n;pgwt_stream_record r={0};
    if (s->shape>=5 && index<n) {
        uint64_t width=s->shape==5 ? 3 : 10,seq=index%width+1;
        return (pgwt_stream_record){.pid=(uint32_t)(index/width+1),.seq=(uint32_t)seq,
            .flags=(uint16_t)(seq==1 ? 24 : 16),.kind=32,.ts=width+1-seq,.end=width+1-seq};
    }
    if (index==n) { r.kind=78;r.flags=16;r.ts=r.end=r.pre1=n+10;return r; }
    r.pid=7;
    uint64_t seq=s->shape==0 || s->shape==2 ? n-index : index+1;
    r.seq=(uint32_t)seq;r.flags=16|(seq==1 ? 8 : 0);r.kind=32;r.ts=r.end=seq;
    r.pre0=r.pre1=UINT64_C(0xfedcba9800000000)+seq;
    r.slp0=r.slp1=seq*3;r.val=(uint32_t)(seq*1234567);
    if (s->shape==1) {
        r=(pgwt_stream_record){0};r.pid=7;r.kind=2;r.ts=1;
        /* Adjacent identical records remain distinct physical observations. */
        r.end=index/2;r.val=(uint32_t)(index/2);
    }
    if (s->shape==2) r.ts=r.end=1;
    if (s->shape==3 && index==n-1) { r.kind=50;r.val=2; }
    if (s->shape==4 && index==n-1) { r.seq=1;r.flags=24;r.ts=r.end=n+1; }
    return r;
}
static int scale_read(void *ctx, uint64_t offset, unsigned char *out, size_t capacity, size_t *count)
{
    scale_source *s=ctx;uint64_t size=(s->n+1)*64;
    if (offset>size) return -4;
    if (offset==size) { *count=0;return 0; }
    unsigned char raw[64];pgwt_stream_record r=scale_record(s,offset/64);encode(raw,&r);
    size_t n=64-(size_t)(offset%64);if (n>capacity) n=capacity;
    memcpy(out,raw+offset%64,n);*count=n;return 0;
}
static int scale_origin(void *ctx, uint64_t index, uint64_t *ordinal, uint64_t *offset)
{ (void)ctx;*ordinal=index;*offset=index*64;return 0; }
static int scale_test(const char *shape, const char *number, const char *directory)
{
    char *tail=NULL;uint64_t n=strtoull(number,&tail,10);unsigned which=7;
    const char *names[]={"reverse","diagnostics","dense","late_exit","duplicate_regression","regressing_lifetimes_3","regressing_lifetimes_10"};
    for (unsigned i=0;i<7;++i) if (!strcmp(shape,names[i])) which=i;
    if (!tail || *tail || n<4 || n>UINT32_MAX || which==7 || (which==5 && n%3) || (which==6 && n%10)) return 2;
    uint64_t h[24]={0};reset_hooks(h);
    accountant account={.limit=UINT64_C(1073741824),.fail_at=SIZE_MAX,.fail_code=-2};
    pgwt_normalize_config config={{&account,allocate,release},directory,8388608,16};
    scale_source source={n,which};pgwt_normalize_source src={&source,(n+1)*64,scale_read,scale_origin};
    pgwt_normalize_input in={&source,{PGWT_STREAM_CLOSE_OK,true,0},PGWT_NORMALIZE_WHOLE,0};
    pgwt_normalize *session=NULL;pgwt_normalize_result result;size_t before=files(directory);
    struct timespec begin,end;clock_gettime(CLOCK_MONOTONIC,&begin);
    int rc=pgwt_normalize_build(&config,&in,&src,&session,&result);
    uint64_t count=0;
    if (!rc && (which>=4)) {
        if (result.verdict!=(which==4 ? PGWT_STREAM_SEQUENCE_DUPLICATE : PGWT_STREAM_SEQUENCE_REGRESSION) || session || result.source_token!=&source) rc=-4;
    } else if (!rc) {
        pgwt_waits_input life;
        if (result.verdict!=PGWT_STREAM_VALID || result.lifetime_count!=1 || result.source_token!=&source) rc=-4;
        if (!rc) rc=pgwt_normalize_lifetime(session,0,&life);
        if (!rc && (life.pid!=7 || life.lifetime_index || life.source_token!=&source ||
            life.exit_stamp.present!=(which==3) || (which==3 && life.exit_stamp.value!=n))) rc=-4;
        pgwt_normalize_cursor *lease=NULL;pgwt_waits_cursor cursor;
        if (!rc) rc=pgwt_normalize_cursor_open(session,false,0,&lease,&cursor);
        for (unsigned pass=0;!rc && pass<2;++pass) {
            rc=cursor.rewind(cursor.ctx);count=0;
            while (!rc) {
                pgwt_stream_record actual,expected;uint64_t ordinal=UINT64_MAX;bool eof;
                rc=cursor.next(cursor.ctx,&actual,&ordinal,&eof);if (rc || eof) break;
                uint64_t physical=which==0 || which==2 ? n-1-count : count;
                expected=scale_record(&source,physical);
                if (count>=n || ordinal!=physical || memcmp(&actual,&expected,sizeof(actual))) { rc=-4;break; }
                ++count;
            }
            if (!rc && count!=n) rc=-4;
        }
        if (lease) { int cleanup=pgwt_normalize_cursor_close(lease);if (!rc) rc=cleanup; }
        if (!rc) {
            rc=pgwt_normalize_cursor_open(session,true,0,&lease,&cursor);
            if (!rc) {
                pgwt_stream_record actual,expected=scale_record(&source,n);uint64_t ordinal;bool eof;
                rc=cursor.next(cursor.ctx,&actual,&ordinal,&eof);
                if (!rc && (eof || ordinal!=n || memcmp(&actual,&expected,sizeof(actual)))) rc=-4;
                if (!rc) { rc=cursor.next(cursor.ctx,&actual,&ordinal,&eof);if (!rc && !eof) rc=-4; }
                int cleanup=pgwt_normalize_cursor_close(lease);if (!rc) rc=cleanup;
            }
        }
    }
    if (session) { int cleanup=pgwt_normalize_close(session);if (!rc) rc=cleanup; }
    clock_gettime(CLOCK_MONOTONIC,&end);
    double seconds=end.tv_sec-begin.tv_sec+(end.tv_nsec-begin.tv_nsec)/1e9;
    if (rc || account.used || account.bad_release || files(directory)!=before || live_fds) return 1;
    printf("{\"records\":%" PRIu64 ",\"payloads\":%" PRIu64 ",\"visits\":%" PRIu64
           ",\"comparisons\":%" PRIu64 ",\"sorted\":%" PRIu64 ",\"sort_calls\":%" PRIu64
           ",\"own_calls\":%" PRIu64 ",\"descriptor_calls\":%" PRIu64
           ",\"exceptional_lifetimes\":%" PRIu64 ",\"peak\":%zu,\"seconds\":%.6f}\n",n+1,count,visits,comparisons,sorted_records,sort_calls,
           own_calls(),own_calls()+sort_calls,exceptional_lifetimes,account.peak,seconds);
    return 0;
}
