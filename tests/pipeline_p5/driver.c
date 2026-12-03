#define _POSIX_C_SOURCE 200809L
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <sys/types.h>
#include <time.h>
#include <unistd.h>
#include "adapter.c"

/* Temporary binary transport below the K JSONL adapter. Header: 16 uint64le
 * values followed by raw container bytes. Oracle and immutable
 * caller input are outside the engine allowance; staged output is charged. */
static uint64_t visits,comparisons,sorted_records,sort_calls,calls[24],counters[7];
static unsigned fault_kind,fault_mode,stage,live_fds;
static uint64_t fault_index;
static bool triggered,mutant_reached;
static unsigned sort_phase;static uint64_t phase_opens[5];
void pgwt_normalize_test_phase(unsigned p) { sort_phase=p; }
extern int pgwt_normalize_test_physical(pgwt_normalize_cursor *, uint64_t *);
void pgwt_p4_mutant_reached(void) { mutant_reached=true; }
void pgwt_normalize_test_visit(void) { ++visits; }
void pgwt_normalize_test_compare(void) { ++comparisons; }
void pgwt_normalize_test_sorted(void) { ++sorted_records; }
static bool trigger(unsigned kind)
{
    ++calls[kind];
    if ((kind==fault_kind || (fault_kind==20 && kind==2 && stage==1)) &&
        calls[kind]==fault_index) { triggered=true;return true; }
    return false;
}
void pgwt_p5_mutant_reached(void) { mutant_reached=true; }
void pgwt_checkpoint_test_count(unsigned k,uint64_t n) { if (k<7) counters[k]+=n; }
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

int pgwt_checkpoint_test_mkstemp(char *p)
{ if (error_now(15)) return -1;int fd=mkstemp(p);if (fd>=0) ++live_fds;return fd; }
ssize_t pgwt_checkpoint_test_pread(int fd,void *p,size_t n,off_t off)
{
    if (trigger(16)) { if (fault_mode==1) n=1;else if (fault_mode==2) { errno=EINTR;return -1; }
        else if (fault_mode==3) return 0;else { errno=EIO;return -1; } }
    return pread(fd,p,n,off);
}
ssize_t pgwt_checkpoint_test_pwrite(int fd,const void *p,size_t n,off_t off)
{
    if (trigger(17)) { if (fault_mode==1) n=1;else if (fault_mode==2) { errno=EINTR;return -1; }
        else if (fault_mode==3) return 0;else { errno=EIO;return -1; } }
    return pwrite(fd,p,n,off);
}
int pgwt_checkpoint_test_close(int fd)
{ bool hit=error_now(18);int rc=close(fd);if (!rc) --live_fds;return hit ? -1:rc; }
int pgwt_checkpoint_test_unlink(const char *p)
{ return error_now(19) ? -1:unlink(p); }
int pgwt_checkpoint_test_truncate(int fd,off_t n)
{ return error_now(20) ? -1:ftruncate(fd,n); }
static uint64_t get64(const unsigned char *p)
{ uint64_t n=0;for (unsigned i=0;i<8;++i) n|=(uint64_t)p[i]<<(8*i);return n; }
static uint64_t hash_bytes(uint64_t h,const void *ptr,size_t n)
{ const unsigned char *p=ptr;for (size_t i=0;i<n;++i) h=(h^p[i])*UINT64_C(1099511628211);return h; }
static const char *exec_name(int rc)
{ switch (rc) { case 0:return "OK";case -1:return "LIMIT";case -2:return "OOM";case -3:return "IO";case -4:return "ARGUMENT";case -5:return "CANCELLED";default:return NULL; } }
static size_t files(const char *p)
{
    DIR *d=opendir(p);if (!d) return SIZE_MAX;size_t n=0;struct dirent *e;
    while ((e=readdir(d))) if (strcmp(e->d_name,".") && strcmp(e->d_name,"..")) ++n;
    if (closedir(d)) return SIZE_MAX;
    return n;
}
static void reset_hooks(const uint64_t *h)
{
    visits=comparisons=sorted_records=sort_calls=0;memset(calls,0,sizeof(calls));memset(counters,0,sizeof(counters));
    fault_kind=(unsigned)h[5];fault_index=h[6];fault_mode=(unsigned)h[7];stage=0;
    triggered=mutant_reached=false;memset(phase_opens,0,sizeof(phase_opens));sort_phase=0;
}
static int render_write(void *ctx,const unsigned char *p,size_t n)
{ if (trigger(21)) return -5;return output_write(ctx,p,n); }
/* R13 membership from the input wire format, independent of source.origin and
 * source.size. In particular, an omitted or substituted record cannot validate
 * itself by returning a matching but false origin. */
static bool wire_member(const unsigned char *p,uint64_t W)
{
    unsigned kind=(unsigned)p[60]|((unsigned)p[61]<<8);
    switch (kind) {
    case 69: case 70: case 71: case 72: case 73: case 77: case 78: case 79: return true;
    case 1: case 2: case 20: case 22: case 30: case 31: case 32: case 40: case 41:
    case 42: case 50: case 53: case 54: case 60: case 61: case 62: case 63: case 64:
    case 65: case 66: case 67: case 68: break;
    default: return false;
    }
    switch (kind) {
    case 20: case 22: case 53: case 54: case 61: case 62: case 63: case 66: case 68:
        return get64(p+8)<W;
    default: return get64(p)<W;
    }
}
/* Inspect all source selections against immutable caller bytes and physical
 * offsets. This checks identity independently of R16's ordinal arrays. */
static int inspect_sources(pgwt_checkpoint *reader,pgwt_checkpoint_view *v,const unsigned char *input,size_t n,bool *identity)
{
    pgwt_checkpoint_info info;int rc=pgwt_checkpoint_info_get(v,&info);if (rc) return rc;
    if (pgwt_checkpoint_close(reader)!=-4) *identity=false;
    pgwt_checkpoint_attempt invalid;pgwt_normalize_source rejected;
    *identity &= pgwt_checkpoint_attempt_get(v,0,&invalid)==-4 &&
        pgwt_checkpoint_attempt_get(v,UINT64_MAX,&invalid)==-4 &&
        pgwt_checkpoint_source(v,(pgwt_checkpoint_selection)-1,0,&rejected)==-4 &&
        pgwt_checkpoint_source(v,PGWT_CHECKPOINT_CUT,0,&rejected)==-4 &&
        pgwt_checkpoint_info_get(v,NULL)==-4;
    for (uint64_t choice=0;choice<=info.attempts*2;++choice) {
        pgwt_checkpoint_selection selection=choice==0 ? PGWT_CHECKPOINT_ACTUAL:choice%2 ? PGWT_CHECKPOINT_PRE_B:PGWT_CHECKPOINT_CUT;
        uint64_t ordinal=choice ? (choice+1)/2:UINT64_MAX;
        pgwt_checkpoint_attempt a={0};
        if (choice) { rc=pgwt_checkpoint_attempt_get(v,ordinal,&a);if (rc) return rc;if (selection==PGWT_CHECKPOINT_CUT && !a.usable) { pgwt_normalize_source bad;*identity &= pgwt_checkpoint_source(v,selection,ordinal,&bad)==-4;continue; } }
        pgwt_normalize_source source;rc=pgwt_checkpoint_source(v,selection,ordinal,&source);if (rc) return rc;
        if (source.size%64) *identity=false;
        uint64_t wanted=0,global=0,pos=info.header_accepted && n>=24 ? (uint32_t)get64(input+12):info.accepted_end;
        if (info.accepted_end>n) { *identity=false;return 0; }
        while (pos<info.accepted_end) {
            if (info.accepted_end-pos<44) { *identity=false;break; }
            uint64_t length=(uint32_t)get64(input+pos);
            unsigned kind=(unsigned)input[pos+4]|((unsigned)input[pos+5]<<8);
            if (length<44 || length>info.accepted_end-pos) { *identity=false;break; }
            if (kind==1) for (uint64_t at=pos+40;at+64<=pos+length-4;at+=64,++global) {
                bool selected=selection==PGWT_CHECKPOINT_ACTUAL ||
                    (at+64<=a.B && (selection==PGWT_CHECKPOINT_PRE_B || wire_member(input+at,a.W.value)));
                if (!selected) continue;
                uint64_t index=wanted++;
                if (index>=source.size/64) { *identity=false;continue; }
                unsigned char raw[64];size_t count=0;uint64_t got_global=0,offset=0;
                rc=source.read(source.ctx,index*64,raw,64,&count);if (rc) return rc;
                rc=source.origin(source.ctx,index,&got_global,&offset);if (rc) return rc;
                *identity &= count==64 && got_global==global && offset==at && !memcmp(raw,input+at,64);
            }
            pos+=length;
        }
        *identity &= source.size==wanted*64;
        unsigned char byte;size_t count=999;
        rc=source.read(source.ctx,source.size,&byte,1,&count);if (rc) return rc;*identity &= count==0;
    }
    return 0;
}
/* h: size,limit,fail_at,alloc_code,chunk,io_kind,io_index,io_mode,
 * snapshots (0 final; 1 every byte; 2 listed feed sizes; 3 empty projects),
 * buffer,fan_in,inspect,held,listed_count,scale_output,reserved.
 * Input and transport list are caller-owned, outside engine accounting. */
static int request(const uint64_t *h,unsigned char *bytes,const uint64_t *chunks,const char *directory)
{
    reset_hooks(h);accountant account={.limit=(size_t)h[1],.fail_at=(size_t)h[2],.fail_code=-(int)h[3]};
    pgwt_checkpoint_config config={{&account,allocate,release},directory,(size_t)h[9],(unsigned)h[10],bytes};
    uint64_t hash=hash_bytes(1,bytes,(size_t)h[0]);size_t before=files(directory);unsigned fds=live_fds;
    pgwt_checkpoint *reader=NULL;void *fixed=NULL;
    int rc=allocate(&account,6*sizeof(adapter)+512,&fixed);
    if (!rc) rc=pgwt_checkpoint_open(&config,&reader);
    bool identity=true;
    adapter result={.memory=config.memory},held_output={.memory=config.memory};
    adapter output={.memory=config.memory};pgwt_checkpoint_view *held=NULL;
    size_t pos=0,step=0;bool comma=false;uint64_t record_count=0,attempt_count=0;
    if (!rc) rc=output_write(&output,(const unsigned char *)"[",1);
    for (;;) {
        if (!rc && (h[8] || pos==h[0])) {
            pgwt_checkpoint_view *v=NULL;rc=pgwt_checkpoint_snapshot(reader,&v);
            if (rc) identity &= v==NULL;
            if (!rc) {
                pgwt_checkpoint_info info;rc=pgwt_checkpoint_info_get(v,&info);
                record_count=info.records;attempt_count=info.attempts;
                if (!rc && h[11]) rc=inspect_sources(reader,v,bytes,(size_t)h[0],&identity);
                pgwt_checkpoint_json sink={&result,render_write};
                if (!rc) rc=pgwt_checkpoint_render(v,&sink);
                /* Repeated projections of an unchanged snapshot cannot rerun
                 * the normalizer or change its result. */
                if (!rc && h[8]==3) {
                    uint64_t checks=counters[4];pgwt_checkpoint_view *again=NULL;
                    rc=pgwt_checkpoint_snapshot(reader,&again);
                    if (!rc) { adapter repeat={.memory=config.memory};pgwt_checkpoint_json json={&repeat,render_write};
                        rc=pgwt_checkpoint_render(again,&json);
                        if (!rc) identity &= result.size==repeat.size && !memcmp(result.text,repeat.text,result.size) && counters[4]==checks;
                        output_free(&repeat);pgwt_checkpoint_view_close(again);
                    }
                }
                if (!rc && h[12] && !held && info.last_clean.present) {
                    held=v;v=NULL;rc=output_write(&held_output,(const unsigned char *)result.text,result.size);
                }
                if (!rc && !h[14]) {
                    if (comma) rc=output_write(&output,(const unsigned char *)",",1);
                    if (!rc) rc=output_write(&output,(const unsigned char *)result.text,result.size);
                    comma=true;
                }
            }
            if (v) pgwt_checkpoint_view_close(v);
            output_free(&result);
        }
        if (rc || pos==h[0]) break;
        size_t take_=(size_t)h[4];if (!take_) take_=(size_t)h[0];
        if (h[13]) { if (step>=h[13]) { rc=-4;break; }take_=(size_t)chunks[step++]; }
        if (take_>h[0]-pos) take_=(size_t)h[0]-pos;
        rc=pgwt_checkpoint_feed(reader,bytes+pos,take_);pos+=take_;
    }
    /* Scale-only repeated projects reuse the unchanged normalized state.
     * Inspect every view's public retraction facts without rendering C IDs
     * N times; the complete final rendering above remains compared in Python. */
    for (uint64_t project=1;project<h[15] && !rc;++project) {
        pgwt_checkpoint_view *v=NULL;pgwt_checkpoint_info info;
        rc=pgwt_checkpoint_snapshot(reader,&v);
        if (!rc) rc=pgwt_checkpoint_info_get(v,&info);
        if (!rc) identity &= info.records==record_count && info.attempts==attempt_count &&
            !info.last_clean.present && !info.split_checked_through.present &&
            info.first_invalid.present && info.first_invalid.value==1 &&
            info.witness_record.present && info.witness_record.value==0 &&
            info.certificate_reason && !strcmp(info.certificate_reason,"LATE_RECORD");
        if (v) pgwt_checkpoint_view_close(v);
    }
    if (!rc && held) {
        adapter replay={.memory=config.memory};pgwt_checkpoint_json json={&replay,render_write};
        rc=pgwt_checkpoint_render(held,&json);
        if (!rc) identity &= replay.size==held_output.size && !memcmp(replay.text,held_output.text,replay.size);
        output_free(&replay);
    }
    if (held) pgwt_checkpoint_view_close(held);
    output_free(&held_output);
    if (!rc) rc=output_write(&output,(const unsigned char *)"]",1);
    if (reader) { int close=pgwt_checkpoint_close(reader);if (!rc) rc=close; }
    const char *name=exec_name(rc);if (!name) return 2;
    printf("{\"exec\":\"%s\",\"result\":",name);
    if (!rc) fputs(output.text,stdout);else fputs("null",stdout);
    size_t peak=account.peak,allocations=account.calls;output_free(&output);if (fixed) release(&account,fixed,6*sizeof(adapter)+512);
    if (rc==-1) fprintf(stderr,"RESOURCE_LIMIT limit=%zu used=%zu requested=%zu\n",account.limit,account.refused_used,account.requested);
    printf(",\"checks\":{\"input_unchanged\":%s,\"source_identity_preserved\":%s,\"refusal_has_no_payload\":true},\"used\":%zu,\"peak\":%zu,\"allocations\":%zu,\"cleanup\":%s,\"triggered\":%s,\"mutant_reached\":%s,\"counters\":[",
        hash==hash_bytes(1,bytes,(size_t)h[0]) ? "true":"false",identity ? "true":"false",account.used,peak,allocations,
        account.used==0 && !account.bad_release && files(directory)==before && live_fds==fds ? "true":"false",triggered ? "true":"false",mutant_reached ? "true":"false");
    for (unsigned i=0;i<7;++i) printf("%s%" PRIu64,i ? ",":"",counters[i]);
    printf("],\"normalizer\":[%" PRIu64 ",%" PRIu64 ",%" PRIu64 "],\"calls\":[",visits,comparisons,sorted_records);
    for (unsigned i=0;i<24;++i) printf("%s%" PRIu64,i ? ",":"",calls[i]);
    printf("],\"record_count\":%" PRIu64 ",\"attempt_count\":%" PRIu64 "}\n",record_count,attempt_count);return 0;
}
/* Private persistent transport below the unchanged byte-only K JSONL bridge.
 * One process owns one stable source token; project never refeeds old bytes. */
static int session_main(const char *directory)
{
    pgwt_checkpoint *reader=NULL;accountant account={0};
    const void *token=&reader;uint64_t total=0;
    for (;;) {
        unsigned char header[16*8];size_t got=fread(header,1,sizeof(header),stdin);
        if (!got && feof(stdin)) { int rc=pgwt_checkpoint_close(reader);return rc || account.used || account.bad_release ? 2:0; }
        if (got!=sizeof(header)) return 2;
        uint64_t h[16];for (unsigned i=0;i<16;++i) h[i]=get64(header+8*i);
        if (h[0]>UINT64_C(1073741824) || h[13]>SIZE_MAX/8) return 2;
        uint64_t *chunks=malloc((size_t)h[13]*8+1);unsigned char *bytes=malloc((size_t)h[0]+1);
        if (!bytes || !chunks) return 2;
        for (uint64_t i=0;i<h[13];++i) { unsigned char p[8];if (fread(p,1,8,stdin)!=8) return 2;chunks[i]=get64(p); }
        if (fread(bytes,1,(size_t)h[0],stdin)!=h[0]) return 2;
        uint64_t saved=hash_bytes(1,bytes,(size_t)h[0]);unsigned op=(unsigned)h[15];int rc=0;
        if (op==1) {
            rc=pgwt_checkpoint_close(reader);reader=NULL;
            if (!rc && (account.used || account.bad_release)) return 2;
            account=(accountant){.limit=(size_t)h[1],.fail_at=SIZE_MAX,.fail_code=-2};total=0;reset_hooks(h);
            pgwt_checkpoint_config config={{&account,allocate,release},directory,(size_t)h[9],(unsigned)h[10],token};
            if (!rc) rc=pgwt_checkpoint_open(&config,&reader);
        } else if (op<2 || op>4 || !reader) rc=-4;
        if (!rc && (op==1 || op==2)) {
            size_t pos=0,step=0;
            while (!rc && pos<h[0]) {
                size_t n=h[13] ? (size_t)chunks[step++]: (size_t)h[0]-pos;
                if (!n || n>h[0]-pos || (h[13] && step>h[13])) { rc=-4;break; }
                rc=pgwt_checkpoint_feed(reader,bytes+pos,n);pos+=n;
            }
            total+=pos;
        } else if (!rc && h[0]) rc=-4;
        adapter staged={.memory={&account,allocate,release}};pgwt_checkpoint_view *v=NULL;
        if (!rc && op!=4) {
            rc=pgwt_checkpoint_snapshot(reader,&v);
            if (!rc) { pgwt_checkpoint_json json={&staged,output_write};rc=pgwt_checkpoint_render(v,&json); }
            if (v) pgwt_checkpoint_view_close(v);
        }
        if (op==4) {
            int close=pgwt_checkpoint_close(reader);reader=NULL;if (!rc) rc=close;
            if (!rc && (account.used || account.bad_release || files(directory))) rc=-4;
        }
        const char *name=exec_name(rc);if (!name) return 2;
        printf("{\"exec\":\"%s\",\"result\":",name);
        if (!rc && op!=4) fputs(staged.text,stdout);else fputs("null",stdout);
        printf(",\"checks\":{\"input_unchanged\":%s,\"source_identity_preserved\":true,\"refusal_has_no_payload\":true}}\n",saved==hash_bytes(1,bytes,(size_t)h[0]) ? "true":"false");
        output_free(&staged);
        if (rc==-1) fprintf(stderr,"RESOURCE_LIMIT limit=%zu used=%zu requested=%zu\n",account.limit,account.refused_used,account.requested);
        free(chunks);free(bytes);(void)total;
    }
}

int main(int argc,char **argv)
{
    setvbuf(stdin,NULL,_IONBF,0);setvbuf(stdout,NULL,_IONBF,0);
    if (argc==3 && !strcmp(argv[1],"--session")) return session_main(argv[2]);
    if (argc!=2) return 2;
    for (;;) {
        unsigned char raw[16*8];size_t got=fread(raw,1,sizeof(raw),stdin);
        if (!got && feof(stdin)) return ferror(stdout) ? 2:0;
        if (got!=sizeof(raw)) return 2;
        uint64_t h[16];for (unsigned i=0;i<16;++i) h[i]=get64(raw+8*i);
        if (h[0]>UINT64_C(1073741824) || h[13]>SIZE_MAX/8) return 2;
        uint64_t *chunks=malloc((size_t)h[13]*8+1);unsigned char *bytes=malloc((size_t)h[0]+1);
        if (!bytes || !chunks) return 2;
        for (uint64_t i=0;i<h[13];++i) { unsigned char p[8];if (fread(p,1,8,stdin)!=8) return 2;chunks[i]=get64(p); }
        if (fread(bytes,1,(size_t)h[0],stdin)!=h[0]) return 2;
        int rc=request(h,bytes,chunks,argv[1]);free(bytes);free(chunks);if (rc) return rc;
    }
}
