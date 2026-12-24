#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#include "pure_waits_external.h"
#include "pure_normalize.h"
#include "rebuild_memory_runtime.h"
#include <assert.h>
#include <dirent.h>
#include <errno.h>
#include <inttypes.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

/* The oracle object is extracted and namespaced by external_waits.py. */
int oracle_pgwt_waits_evaluate_retained(const pgwt_waits_input *,pgwt_waits_cursor *,
    const pgwt_waits_memory *,const pgwt_waits_sink *,pgwt_waits_result *,bool *);
typedef struct {
    unsigned char old_sha256[32],new_sha256[32];
    uint64_t old_items,new_items,differences,token_differences;
    bool old_zero,new_zero;
    int old_verdict,new_verdict;
    int old_execution,new_execution;
} p6_external_identity;
static void require(bool test,const char *label)
{ if (!test) { fprintf(stderr,"ASSERTION %s\n",label);exit(1); } }

/* Canonical bytes are compared independently of the digest, through bounded
 * disk staging. This small SHA-256 implementation hashes those same bytes. */
typedef struct { uint32_t h[8];uint64_t bytes;unsigned char block[64];size_t n; } sha;
static uint32_t rotate(uint32_t x,unsigned n) { return x>>n | x<<(32-n); }
static void sha_block(sha *s,const unsigned char *p)
{
    static const uint32_t k[64]={
        0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
        0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
        0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
        0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
        0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
        0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
        0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
        0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
    uint32_t w[64];
    for (unsigned i=0;i<16;++i) w[i]=(uint32_t)p[4*i]<<24 | (uint32_t)p[4*i+1]<<16 | (uint32_t)p[4*i+2]<<8 | p[4*i+3];
    for (unsigned i=16;i<64;++i) {
        uint32_t a=w[i-15],b=w[i-2];
        w[i]=w[i-16]+(rotate(a,7)^rotate(a,18)^(a>>3))+w[i-7]+(rotate(b,17)^rotate(b,19)^(b>>10));
    }
    uint32_t a=s->h[0],b=s->h[1],c=s->h[2],d=s->h[3],e=s->h[4],f=s->h[5],g=s->h[6],h=s->h[7];
    for (unsigned i=0;i<64;++i) {
        uint32_t t=h+(rotate(e,6)^rotate(e,11)^rotate(e,25))+((e&f)^(~e&g))+k[i]+w[i];
        uint32_t u=(rotate(a,2)^rotate(a,13)^rotate(a,22))+((a&b)^(a&c)^(b&c));
        h=g;g=f;f=e;e=d+t;d=c;c=b;b=a;a=t+u;
    }
    s->h[0]+=a;s->h[1]+=b;s->h[2]+=c;s->h[3]+=d;s->h[4]+=e;s->h[5]+=f;s->h[6]+=g;s->h[7]+=h;
}
static void sha_init(sha *s)
{ *s=(sha){{0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19},0,{0},0}; }
static void sha_bytes(sha *s,const void *bytes,size_t n)
{
    const unsigned char *p=bytes;s->bytes+=n;
    while (n--) { s->block[s->n++]=*p++;if (s->n==64) { sha_block(s,s->block);s->n=0; } }
}
static void sha_finish(sha *s,unsigned char out[32])
{
    uint64_t bits=s->bytes*8;unsigned char byte=128;sha_bytes(s,&byte,1);byte=0;
    while (s->n!=56) sha_bytes(s,&byte,1);
    unsigned char tail[8];for (unsigned i=0;i<8;++i) tail[i]=(unsigned char)(bits>>(56-8*i));
    sha_bytes(s,tail,8);
    for (unsigned i=0;i<32;++i) out[i]=(unsigned char)(s->h[i/4]>>(24-8*(i%4)));
}
static void hash_file(FILE *file,unsigned char out[32])
{
    rewind(file);sha s;sha_init(&s);unsigned char block[8192];size_t n;
    while ((n=fread(block,1,sizeof(block),file))) sha_bytes(&s,block,n);
    require(!ferror(file),"canonical hash read");sha_finish(&s,out);
}
static void hex(const unsigned char bytes[32])
{ for (unsigned i=0;i<32;++i) printf("%02x",bytes[i]); }

enum { F_ALLOC,F_REWIND,F_NEXT,F_EMIT,F_MKSTEMP,F_FDOPEN,F_SETVBUF,F_SEEK,F_READ,F_WRITE,F_FLUSH,F_CLOSE,
       F_REMOVE,F_FD_CLOSE,F_SORT_CREATE,F_SORT_READ,F_SORT_WRITE,F_SORT_SEEK,F_SORT_CLOSE,F_SORT_REMOVE,F_COUNT };
static const char *const operations[F_COUNT]={"alloc","rewind","next","emit","mkstemp","fdopen","setvbuf","fseeko","fread","fwrite","fflush","fclose",
    "remove","close","sort_create","sort_read","sort_write","sort_seek","sort_close","sort_remove"};
int p6_disk_mkstemp(char *);
size_t p6_disk_fwrite(const void *,size_t,size_t,FILE *);
int p6_disk_remove(const char *);
static uint64_t calls[F_COUNT], waits_work;
void u3_waits_work(uint64_t n)
{ require(n<=UINT64_MAX-waits_work,"wait work overflow");waits_work+=n; }
static int fail_op=-1,secondary_op=-1,fail_code=-5;
static uint64_t fail_at=0,emits_at_failure=0;
static bool active,persistent,hit,emit_failed,late_emit,reading_source,provenance_fault;
static unsigned char observation_hash[32];
static unsigned reports;
static char residual[32][4096];
static unsigned residual_count;
static char first_operation[80];
static bool fault(unsigned op)
{
    if (!active) return false;
    ++calls[op];
    bool fail=((int)op==fail_op && (calls[op]==fail_at || (persistent && calls[op]>=fail_at))) ||
        ((int)op==secondary_op && calls[op]==1);
    if (fail) {
        if (!hit) emits_at_failure=calls[F_EMIT];
        hit=true;errno=EIO;
    }
    return fail;
}
int u3_mkstemp(char *p) { return fault(F_MKSTEMP) ? -1:p6_disk_mkstemp(p); }
FILE *u3_fdopen(int fd,const char *mode) { return fault(F_FDOPEN) ? NULL:fdopen(fd,mode); }
int u3_setvbuf(FILE *f,char *p,int mode,size_t n) { return fault(F_SETVBUF) ? -1:setvbuf(f,p,mode,n); }
int u3_seek(FILE *f,off_t offset,int whence) { return fault(F_SEEK) ? -1:fseeko(f,offset,whence); }
size_t u3_read(void *p,size_t width,size_t n,FILE *f)
{
    if (fault(F_READ)) {
        if (reading_source) provenance_fault=true;
        return 0;
    }
    return fread(p,width,n,f);
}
size_t u3_write(const void *p,size_t width,size_t n,FILE *f) { return fault(F_WRITE) ? 0:p6_disk_fwrite(p,width,n,f); }
int u3_flush(FILE *f) { return fault(F_FLUSH) ? EOF:fflush(f); }
int u3_fclose(FILE *f) { bool fail=fault(F_CLOSE);int rc=fclose(f);return fail ? EOF:rc; }
static void remember_residual(const char *p)
{
    require(residual_count<32 && strlen(p)<sizeof(residual[0]),"residual path length");
    strcpy(residual[residual_count++],p);
}
int u3_remove(const char *p)
{
    if (fault(F_REMOVE)) {
        if (persistent) remember_residual(p);
        return -1;
    }
    return p6_disk_remove(p);
}
int u3_close(int fd) { bool fail=fault(F_FD_CLOSE);int rc=close(fd);return fail ? -1:rc; }
int u3_sort_create(char *p) { return fault(F_SORT_CREATE) ? -1:p6_disk_mkstemp(p); }
ssize_t pgwt_sort_test_read(int,void *,size_t);
ssize_t pgwt_sort_test_write(int,const void *,size_t);
int pgwt_sort_test_close(int);
int pgwt_sort_test_unlink(const char *);
off_t pgwt_sort_test_seek(int,off_t,int);
ssize_t u3_sort_read(int fd,void *p,size_t n) { return fault(F_SORT_READ) ? -1:pgwt_sort_test_read(fd,p,n); }
ssize_t u3_sort_write(int fd,const void *p,size_t n) { return fault(F_SORT_WRITE) ? -1:pgwt_sort_test_write(fd,p,n); }
off_t u3_sort_seek(int fd,off_t n,int w) { return fault(F_SORT_SEEK) ? -1:pgwt_sort_test_seek(fd,n,w); }
int u3_sort_close(int fd) { bool fail=fault(F_SORT_CLOSE);int rc=pgwt_sort_test_close(fd);return fail ? -1:rc; }
int u3_sort_remove(const char *p)
{
    if (fault(F_SORT_REMOVE)) {
        if (persistent) remember_residual(p);
        return -1;
    }
    return pgwt_sort_test_unlink(p);
}
static void report(void *ctx,const char *op,int error)
{
    require(ctx==(void *)calls,"report owner");require(error!=0,"saved errno");++reports;
    if (reports==1) { require(strlen(op)<sizeof(first_operation),"operation name");strcpy(first_operation,op); }
    require(!strncmp(op,"P6.",3) || !strncmp(op,"P1.",3),"named disk operation");
}
static int charged_alloc(void *ctx,size_t n,void **out)
{
    *out=NULL;if (fault(F_ALLOC)) return fail_code;
    p6_account *a=ctx;
    if (n>a->limit-a->used) fprintf(stderr,"RESOURCE_LIMIT limit=%" PRIu64 " used=%" PRIu64 " requested=%zu\n",a->limit,a->used,n);
    return p6_memory_alloc(ctx,n,out);
}
static const char *const families[]={"raw","sequence","event","failure","support","extent","fragment","source-tree","anchor",
    "matching","ownership","observation","note","source-membership","provenance","matching-group"};
static uint64_t counts[sizeof(families)/sizeof(*families)];
static const char *control;
static p6_account *control_account;
typedef struct retained { struct retained *next;size_t used;unsigned char bytes[4096]; } retained;
static retained *retention;
void u3_family(const char *family,uint64_t n)
{
    if (!active) return;
    unsigned i=0;while (i<sizeof(counts)/sizeof(*counts) && strcmp(families[i],family)) ++i;
    require(i<sizeof(counts)/sizeof(*counts),"complete family inventory");counts[i]+=n;
    if (!control || strcmp(control,family)) return;
    while (n) {
        if (!retention || retention->used==sizeof(retention->bytes)) {
            retained *p=NULL;require(!p6_memory_alloc(control_account,sizeof(*p),(void **)&p),"retention control allocation");
            p->next=retention;p->used=0;retention=p;
        }
        size_t take=sizeof(retention->bytes)-retention->used;if (take>n) take=(size_t)n;
        memset(retention->bytes+retention->used,1,take);retention->used+=take;n-=take;
    }
}
static void release_retention(void)
{
    while (retention) { retained *p=retention;retention=p->next;p6_memory_release(control_account,p,sizeof(*p)); }
}

typedef struct { FILE *file;uint64_t n,at; } tape;
static int tape_rewind(void *ctx)
{
    if (fault(F_REWIND)) return fail_code;
    tape *t=ctx;t->at=0;return fseeko(t->file,0,SEEK_SET) ? -3:0;
}
static int tape_next(void *ctx,pgwt_stream_record *r,uint64_t *ordinal,bool *eof)
{
    if (fault(F_NEXT)) return fail_code;
    tape *t=ctx;*eof=t->at==t->n;
    if (*eof) return 0;
    if (fread(r,sizeof(*r),1,t->file)!=1 || fread(ordinal,sizeof(*ordinal),1,t->file)!=1) return -3;
    ++t->at;return 0;
}
typedef struct { FILE *file;uint64_t items; } staging;
static void number(FILE *f,uint64_t n)
{
    unsigned char bytes[8];for (unsigned i=0;i<8;++i) bytes[i]=(unsigned char)(n>>(8*i));
    require(fwrite(bytes,1,8,f)==8,"canonical write");
}
static void word(FILE *f,const char *s)
{ size_t n=s ? strlen(s):0;number(f,s ? n+1:0);if (s) require(fwrite(s,1,n,f)==n,"canonical string"); }
static int stage_emit(void *ctx,pgwt_waits_action action,const pgwt_waits_observation *o)
{
    if (emit_failed) late_emit=true;
    if (fault(F_EMIT)) { emit_failed=true;return fail_code; }
    staging *s=ctx;FILE *f=s->file;++s->items;
    number(f,action);number(f,o->id);number(f,o->observed_at);number(f,o->episode);number(f,o->word);
    number(f,o->word_unknown);number(f,o->no_kernel_wait);
    word(f,o->kind);word(f,o->word_status);word(f,o->timing_source);word(f,o->call_family);
    word(f,o->start_status);word(f,o->end_status);word(f,o->ownership);
    const pgwt_waits_optional optional[]={o->syscall,o->start,o->end,o->end_upper,o->duration_ns,o->call_seq};
    for (unsigned i=0;i<6;++i) { number(f,optional[i].present);if (optional[i].present) number(f,optional[i].value); }
    number(f,o->note_count);for (size_t i=0;i<o->note_count;++i) word(f,o->notes[i]);
    number(f,o->source_seqs.count);
    /* Unequal and reverse pages exercise ranked source readers, rather than
     * assuming that provenance is a single resident array. */
    uint32_t sources[17];size_t got;
    for (uint64_t i=0;i<o->source_seqs.count;) {
        reading_source=true;int rc=o->source_seqs.read(o->source_seqs.ctx,i,sources,17,&got);reading_source=false;if (rc) { emit_failed=true;return rc; }
        require(got && got<=17 && got<=o->source_seqs.count-i,"source pager progress");
        for (size_t j=0;j<got;++j) number(f,sources[j]);
        i+=got;
    }
    if (o->source_seqs.count) {
        reading_source=true;int rc=o->source_seqs.read(o->source_seqs.ctx,o->source_seqs.count-1,sources,1,&got);reading_source=false;if (rc) { emit_failed=true;return rc; }
        require(got==1,"reverse source page");
    }
    reading_source=true;int rc=o->source_seqs.read(o->source_seqs.ctx,o->source_seqs.count,NULL,0,&got);reading_source=false;
    require(!rc && !got,"source EOF");return 0;
}
static void outcome(FILE *file,int execution,const pgwt_waits_result *result,bool zero)
{ number(file,(uint64_t)(int64_t)execution);number(file,result->verdict);number(file,zero); }
int p6_external_waits_identity(const pgwt_b_env *env,const pgwt_waits_input *in,
    pgwt_waits_cursor *cursor,p6_external_identity *identity)
{
    memset(identity,0,sizeof(*identity));staging a={tmpfile(),0},b={tmpfile(),0};
    require(a.file && b.file,"bounded canonical staging");
    pgwt_waits_sink old_sink={&a,stage_emit},new_sink={&b,stage_emit};
    pgwt_waits_result old_result,new_result;bool old_zero=true,new_zero=true;
    p6_account old_account={0,0,UINT64_MAX};
    pgwt_waits_memory old_memory={&old_account,p6_memory_alloc,p6_memory_release};
    identity->old_execution=oracle_pgwt_waits_evaluate_retained(in,cursor,&old_memory,&old_sink,&old_result,&old_zero);
    active=true;
    identity->new_execution=pgwt_waits_evaluate_external(env,in,cursor,&new_sink,&new_result,&new_zero);
    active=false;
    require(!old_account.used,"oracle charge balance");
    identity->old_items=a.items;identity->new_items=b.items;
    if (old_result.source_token!=new_result.source_token ||
        (!identity->new_execution && new_result.source_token!=in->source_token)) ++identity->token_differences;
    identity->differences+=identity->token_differences;
    identity->old_zero=old_zero;identity->new_zero=new_zero;
    identity->old_verdict=old_result.verdict;identity->new_verdict=new_result.verdict;
    hash_file(b.file,observation_hash);
    outcome(a.file,identity->old_execution,&old_result,old_zero);
    outcome(b.file,identity->new_execution,&new_result,new_zero);
    hash_file(a.file,identity->old_sha256);hash_file(b.file,identity->new_sha256);
    rewind(a.file);rewind(b.file);
    for (;;) {
        unsigned char left[4096],right[4096];size_t na=fread(left,1,sizeof(left),a.file),nb=fread(right,1,sizeof(right),b.file);
        if (na!=nb || memcmp(left,right,na)) { ++identity->differences;break; }
        if (!na) break;
    }
    require(!fclose(a.file) && !fclose(b.file),"canonical close");return 0;
}
static void identity_line(const p6_external_identity *id,uint64_t history)
{
    printf("p6_external_waits_identity history=%" PRIu64 " old_sha256=",history);hex(id->old_sha256);
    printf(" new_sha256=");hex(id->new_sha256);
    printf(" observation_sha256=");hex(observation_hash);
    printf(" old_items=%" PRIu64 " new_items=%" PRIu64 " old_execution=%d new_execution=%d differences=%" PRIu64 "\n",
        id->old_items,id->new_items,id->old_execution,id->new_execution,id->differences);
    printf("W_PUBLICATION token_differences=%" PRIu64 " old_verdict=%d new_verdict=%d old_zero=%d new_zero=%d\n",
        id->token_differences,(int)id->old_verdict,(int)id->new_verdict,id->old_zero,id->new_zero);
}
static pgwt_stream_record record(unsigned kind,uint32_t seq,uint64_t ts,uint64_t end,uint32_t val,unsigned flags)
{ return (pgwt_stream_record){ts,end,0,0,0,0,7,val,seq,(uint16_t)kind,(uint16_t)flags}; }
/* Seven bounded episode shapes plus the one genuinely long provenance chain.
 * Catalog words stay fixed; timestamps, IDs and ordinals grow. */
static pgwt_stream_record generated(uint64_t i,uint64_t n,unsigned shape)
{
    uint32_t seq=(uint32_t)(i+1),W=UINT32_C(0x05000001);uint64_t base=100*(i/16)+10;
    unsigned k=(unsigned)(i%16);pgwt_stream_record r=record(2,seq,base+k,base+k,0,16);
    if (shape==0) r=record(i%2 ? 32:20,seq,3*i+2,3*i+2+(i%2 ? 0:1),W,16);
    else if (shape==1) {
        if (k==0 || k==2) r=record(20,seq,base+k*3,base+k*3+2,W,16);
        if (k==1) r=record(30,seq,base+3,base+3,0,16);
        if (k==3) r=record(31,seq,base+9,base+9,0,16);
        if (k==4) r=record(66,seq,base+12,base+14,W,48);
        if (k==5) r=record(30,seq,base+14,base+14,0,16);
        if (k==6) r=record(32,seq,base+15,base+15,W,16);
    } else if (shape==2) {
        unsigned pos=k%4;uint64_t t=base+10*(k/4);
        unsigned group=k/4;
        if (pos<2) {
            unsigned h=group==1 ? 1:group==2 ? 2:pos ? 2:1;
            r=record(60,seq,t,t,h|(2<<8),16);r.slp0=(h==1 ? 232:17)<<8;
        } else r=record(group==1 ? 20:group==2 ? 22:pos==2 ? 20:22,seq,t,t+3,0,272);
    } else if (shape==3) {
        static const unsigned kinds[16]={2,1,1,1,1,1,60,1,1,61,1,1,68,1,1,2};
        unsigned kind=kinds[k];uint32_t val=kind==60 ? 4:kind==61 || kind==68 ? 1:k==1 || k==3 || k==5 || k==7 || k==10 || k==13 ? W:0;
        r=record(kind,seq,base+3*k,base+3*k+(kind==61 || kind==68 ? 1:0),val,16|(kind==1 ? 64:0));
    } else if (shape==4) {
        if (k==0) r=record(1,seq,base,base,0,64);
        if (k==1) r=record(1,seq,base+1,base+1,W,64);
        if (k==2 || k==3) r=record(k==2 ? 62:63,seq,base+2,base+6,k==2 ? 0:W,16);
        if (k==4) r=record(20,seq,base+3,base+6,W,16);
        if (k==5) r=record(1,seq,base+6,base+6,0,64);
    } else if (shape==5) {
        /* Only the first store anchors; tied reads have distinct identities. */
        if (i<n/2) r=record(i%2 ? 62:63,seq,2,2,0,16);
        else if (i==n/2) r=record(1,seq,3,3,W,80);
        else if (i==n/2+1) r=record(1,seq,4,4,0,80);
        else r=record(i%2 ? 20:32,seq,3*i+2,3*i+2+(i%2 ? 1:0),W,16);
    } else {
        r=record(1,seq,i+1,i+1,i==0 || i==n-1 ? 0:W,80);
    }
    if (r.kind==1) { r.flags|=16;r.end=4096; }
    if (r.kind==2) { r.seq=0;r.flags=0;r.end=4096; }
    if (r.kind==60) {
        unsigned h=r.val&255;r.val=h|((h<=3 ? 2:4)<<8);
        r.pre0=UINT64_MAX-13;r.pre1=1;r.end=r.slp1=4096;
        if (h==4) r.slp0=0;
    }
    return r;
}
static tape generate_tape(uint64_t n,unsigned shape)
{
    tape t={tmpfile(),n,0};require(t.file!=NULL,"input tape");
    require(n<=SIZE_MAX/64-2,"input size");
    pgwt_stream_record *admitted=calloc((size_t)n+2,sizeof(*admitted));require(admitted!=NULL,"admission buffer");
    uint32_t seq=0;
    for (uint64_t i=0;i<n;++i) {
        pgwt_stream_record r=generated(i,n,shape);
        if (r.kind!=2) { r.seq=++seq;if (seq==1) r.flags|=8; }
        admitted[i]=r;
        uint64_t ordinal=UINT64_C(0x100000000)+n-i;
        require(fwrite(&r,sizeof(r),1,t.file)==1 && fwrite(&ordinal,sizeof(ordinal),1,t.file)==1,"pinned input tape");
    }
    admitted[n]=record(73,0,0,0,0,16);admitted[n].pid=0;
    admitted[n+1]=record(78,0,100*n+100,100*n+100,0,16);admitted[n+1].pid=0;admitted[n+1].pre1=100*n+100;
    pgwt_stream_result result;
    require(!pgwt_stream_validate((unsigned char *)admitted,((size_t)n+2)*64,
        (pgwt_stream_writer){PGWT_STREAM_CLOSE_OK,true,0},&result),"S admission execution");
    if (result.reason!=PGWT_STREAM_VALID) fprintf(stderr,"ADMISSION shape=%u reason=%s\n",shape,pgwt_stream_reason_name(result.reason));
    require(result.reason==PGWT_STREAM_VALID,"S admitted raw records");
    pgwt_stream_result_free(&result);free(admitted);
    require(!fflush(t.file),"input tape flush");return t;
}
static void reset_faults(void)
{ waits_work=0;memset(calls,0,sizeof(calls));memset(counts,0,sizeof(counts));hit=false;reading_source=false;provenance_fault=false;emits_at_failure=0;emit_failed=false;late_emit=false;reports=0;residual_count=0;first_operation[0]=0; }
static void inventory(void)
{ for (unsigned i=0;i<sizeof(counts)/sizeof(*counts);++i) printf("W_FAMILY name=%s records=%" PRIu64 "\n",families[i],counts[i]); }
static void cleanup_residuals(const char *scratch)
{
    DIR *d=opendir(scratch);require(d!=NULL,"scratch directory");struct dirent *e;
    while ((e=readdir(d))) {
        if (e->d_name[0]=='.') continue;
        char path[4096];require(snprintf(path,sizeof(path),"%s/%s",scratch,e->d_name)>0,"scratch path");
        bool identified=false;for (unsigned i=0;i<residual_count;++i) if (!strcmp(path,residual[i])) identified=true;
        printf("RESIDUAL path=%s reported=%d\n",path,identified);
        require(identified,"exact residual path reported");
        require(persistent && hit,"unexpected residual scratch");require(!p6_disk_remove(path),"test residual cleanup");
    }
    require(!closedir(d),"directory close");
}
static int measure(const char *scratch,uint64_t n,unsigned shape,size_t buffer,unsigned fan,bool identity)
{
    tape t=generate_tape(n,shape);pgwt_waits_cursor cursor={&t,tape_rewind,tape_next};
    pgwt_waits_input input={PGWT_STREAM_VALID,(void *)calls,true,7,0,100*n+100,{false,0}};
    p6_account account={0,0,UINT64_C(1)<<30};control_account=&account;
    pgwt_life_config config={{&account,charged_alloc,p6_memory_release},scratch,buffer,fan};
    pgwt_b_env env={&config,calls,report};reset_faults();
    if (identity) {
        p6_external_identity id;p6_external_waits_identity(&env,&input,&cursor,&id);identity_line(&id,shape);
        require(!id.differences && !memcmp(id.old_sha256,id.new_sha256,32) && id.old_items==id.new_items,"W_IDENTITY");
    } else {
        void *adapter=NULL;require(!p6_memory_alloc(&account,8192,&adapter),"charged measurement sink");
        staging s={tmpfile(),0};require(s.file!=NULL,"private sink");pgwt_waits_sink sink={&s,stage_emit};
        pgwt_waits_result result;bool zero=true;p6_memory_begin(&account);active=true;
        int rc=pgwt_waits_evaluate_external(&env,&input,&cursor,&sink,&result,&zero);
        release_retention();active=false;
        int observed=p6_memory_end("W_external",n,7,rc);require(!observed,"measurement validity");
        require(!rc && result.verdict==PGWT_STREAM_VALID && result.source_token==input.source_token,"W execution");
        outcome(s.file,rc,&result,zero);unsigned char digest[32];hash_file(s.file,digest);
        printf("W_MEASURE_OUTPUT count=%" PRIu64 " sha256=",s.items);hex(digest);putchar('\n');
        p6_memory_release(&account,adapter,8192);require(!fclose(s.file),"sink close");
    }
    inventory();printf("W_WORK records=%" PRIu64 " work=%" PRIu64 "\n",n,waits_work);
    require(!account.used && !late_emit,"stage cleanup");
    cleanup_residuals(scratch);require(!p6_disk_current() && !p6_disk_verify(scratch),"scratch accountant");
    require(!fclose(t.file),"input close");printf("W_DONE execution=0 residual_charged=0 residual_scratch=0\n");return 0;
}
static void batch(const char *scratch,size_t buffer,unsigned fan)
{
    uint64_t serial=0;
    for (;;) {
        uint64_t header[6];size_t got=fread(header,8,6,stdin);if (!got) break;
        require(got==6,"batch header");
        tape t={tmpfile(),header[0],0};require(t.file!=NULL,"batch tape");
        unsigned char row[72];for (uint64_t i=0;i<t.n;++i) require(fread(row,1,72,stdin)==72 && fwrite(row,1,72,t.file)==72,"batch row");
        pgwt_waits_input in={(pgwt_stream_reason)header[3],(void *)calls,header[4]!=0,(uint32_t)header[5],0,header[1],{header[2]!=UINT64_MAX,header[2]}};
        pgwt_waits_cursor cursor={&t,tape_rewind,tape_next};p6_account account={0,0,UINT64_C(1)<<30};
        pgwt_life_config config={{&account,charged_alloc,p6_memory_release},scratch,buffer,fan};pgwt_b_env env={&config,calls,report};
        reset_faults();p6_external_identity id;p6_external_waits_identity(&env,&in,&cursor,&id);identity_line(&id,serial++);
        printf("W_WORK records=%" PRIu64 " work=%" PRIu64 "\n",t.n,waits_work);
        printf("W_IO records=%" PRIu64 " seek=%" PRIu64 " read=%" PRIu64 " write=%" PRIu64 "\n",
            t.n,calls[F_SEEK],calls[F_READ],calls[F_WRITE]);
        require(!id.differences && !memcmp(id.old_sha256,id.new_sha256,32) && id.old_items==id.new_items,"W_IDENTITY");
        require(!account.used,"batch charge balance");require(!p6_disk_current() && !p6_disk_verify(scratch),"batch scratch");require(!fclose(t.file),"batch close");
    }
    require(!ferror(stdin),"batch input");
}
static int phase_depth;
void u3_phase(const char *name,unsigned detail,int begin)
{
    require(!strcmp(name,"W_evaluate"),"phase name");require(detail==0,"phase detail");
    phase_depth+=begin ? 1:-1;require(phase_depth>=0 && phase_depth<=1,"phase nesting");
    p6_memory_phase(name,detail,begin);
}
void u3_mutant_reached(void) { puts("W_MUTANT_REACHED"); }
int u3_boundaries(void);
static unsigned outer_reports;
static void outer_report(void *ctx,const char *op,int error)
{ require(ctx==&outer_reports && error && !strncmp(op,"P1.",3),"outer reporter scope");++outer_reports; }
static int evaluate_test(tape *t,const char *scratch,size_t buffer,unsigned fan,uint64_t limit,
                         bool null_reporter,uint64_t *peak)
{
    p6_account a={0,0,limit};pgwt_life_config config={{&a,charged_alloc,p6_memory_release},scratch,buffer,fan};
    void *adapter=NULL;require(!p6_memory_alloc(&a,8192,&adapter),"charged sink workspace");
    pgwt_b_env env={&config,calls,null_reporter ? NULL:report};
    pgwt_waits_input in={PGWT_STREAM_VALID,(const void *)(uintptr_t)1,true,7,0,100*t->n+100,{false,0}};
    pgwt_waits_cursor cursor={t,tape_rewind,tape_next};staging s={tmpfile(),0};require(s.file!=NULL,"fault sink");
    pgwt_waits_sink sink={&s,stage_emit};pgwt_waits_result result={PGWT_STREAM_VALID,in.source_token};bool zero=true;
    active=true;int rc=pgwt_waits_evaluate_external(&env,&in,&cursor,&sink,&result,&zero);active=false;
    require(!phase_depth,"balanced failure phase");require(a.used==8192,"error charge balance");require(!late_emit,"no sink after failed callback");
    if (hit) require(calls[F_EMIT]==emits_at_failure,"no sink after first failure");
    if (rc) require(result.verdict==PGWT_STREAM_INTERNAL_ERROR && !result.source_token && !zero,"error output reset");
    else require(result.verdict==PGWT_STREAM_VALID && result.source_token==in.source_token,"success identity");
    if (!persistent) require(!p6_disk_current() && !p6_disk_verify(scratch),"nonpersistent scratch cleanup");
    *peak=a.peak;p6_memory_release(&a,adapter,8192);require(!fclose(s.file),"fault sink close");return rc;
}
static void refusal_tests(void)
{
    const pgwt_b_env *env=(const pgwt_b_env *)(uintptr_t)1;
    pgwt_waits_cursor *cursor=(pgwt_waits_cursor *)(uintptr_t)1;
    const pgwt_waits_sink *sink=(const pgwt_waits_sink *)(uintptr_t)1;
    for (unsigned reason=PGWT_STREAM_VALID;reason<PGWT_STREAM_INTERNAL_ERROR;++reason) {
        for (unsigned has=0;has<2;++has) {
            if (reason==PGWT_STREAM_VALID && has) continue;
            pgwt_waits_input in={(pgwt_stream_reason)reason,(void *)(uintptr_t)3,has!=0,7,0,0,{false,0}};
            pgwt_waits_result out;bool zero=true;
            require(!pgwt_waits_evaluate_external(env,&in,cursor,sink,&out,&zero) && !zero &&
                    out.verdict==in.upstream && out.source_token==in.source_token,"refusal before borrowed access");
        }
    }
    pgwt_waits_result result;bool zero=true;
    require(pgwt_waits_evaluate_external(env,NULL,cursor,sink,&result,&zero)==-4 &&
        result.verdict==PGWT_STREAM_INTERNAL_ERROR && !result.source_token && !zero,"argument reset");
    require(!u3_boundaries(),"offset overflow and high boundary");
    puts("W_SHORT_CIRCUIT PASS refusal=no_access no_lifetime=no_access token=opaque overflow=reached offsets_gt_2^32=equal");
}
void pgwt_sort_test_origin(bool);
static void fault_tests(const char *scratch,size_t buffer,unsigned fan)
{
    refusal_tests();
    tape high=generate_tape(128,3);uint64_t high_peak;
    pgwt_sort_test_origin(true);reset_faults();
    require(!evaluate_test(&high,scratch,buffer,fan,UINT64_MAX,false,&high_peak),"actual sorter offsets above 2^32");
    pgwt_sort_test_origin(false);reset_faults();
    require(evaluate_test(&high,scratch,SIZE_MAX,64,UINT64_MAX,false,&high_peak)==-1,"overflowing shared memory request");
    require(evaluate_test(&high,scratch,0,64,UINT64_MAX,false,&high_peak)==-4,"invalid sort buffer");
    require(!fclose(high.file),"high-offset tape close");
    puts("W_BOUNDARY PASS ordinals_gt_2^32=admitted sparse_sort_offsets_gt_2^32=executed offset_overflow=-4 memory_overflow=-1 buffer_argument=-4");
    /* Every reached call ordinal, including cleanup, is failed separately.
     * Each shape is admitted before measurement or injection starts. */
    bool provenance_reached=false;
    for (unsigned shape=0;shape<7;++shape) {
        tape t=generate_tape(shape==6 ? 1024:128,shape);uint64_t peak=0;
        reset_faults();require(!evaluate_test(&t,scratch,buffer,fan,UINT64_MAX,false,&peak),"fault baseline");
        uint64_t baseline[F_COUNT];memcpy(baseline,calls,sizeof(calls));
        for (unsigned op=0;op<F_COUNT;++op) {
            for (uint64_t at=1;at<=baseline[op];++at) {
                reset_faults();fail_op=(int)op;fail_at=at;fail_code=-5;
                int rc=evaluate_test(&t,scratch,buffer,fan,UINT64_MAX,false,&peak);
                provenance_reached=provenance_reached || provenance_fault;
                require(hit,"fault target reached");require(rc==(op<=F_EMIT ? -5:-3),"first injected error");
                require(!p6_disk_current() && !p6_disk_verify(scratch),"fault scratch accounting");
                if (op>=F_MKSTEMP) require(reports>0,"disk reporter reached");
            }
            if (baseline[op]) printf("W_INJECTION PASS shape=%u operation=%s sites=%" PRIu64 " charge_balance=1 reset=1 sink_terminated=1 cleanup=1\n",shape,operations[op],baseline[op]);
        }
        for (unsigned op=F_REWIND;op<=F_EMIT;++op) for (int code=-1;code>=-5;--code) {
            reset_faults();fail_op=(int)op;fail_at=1;fail_code=code;
            require(evaluate_test(&t,scratch,buffer,fan,UINT64_MAX,false,&peak)==code && hit,"callback code propagation");
        }
        /* Different allocator failures and callback codes propagate unchanged. */
        for (int code=-1;code>=-5;--code) {
            if (code==-3 || code==-4) continue;
            for (uint64_t at=1;at<=baseline[F_ALLOC];++at) {
                reset_faults();fail_op=F_ALLOC;fail_at=at;fail_code=code;
                require(evaluate_test(&t,scratch,buffer,fan,UINT64_MAX,false,&peak)==code && hit,"allocator code propagation");
            }
        }
        fail_op=-1;reset_faults();require(!evaluate_test(&t,scratch,buffer,fan,UINT64_MAX,false,&peak),"fit reference");
        uint64_t fit=peak;reset_faults();require(!evaluate_test(&t,scratch,buffer,fan,fit,false,&peak),"exact memory fit");
        reset_faults();require(evaluate_test(&t,scratch,buffer,fan,fit-1,false,&peak)==-1,"one byte under memory");
        printf("W_LIMIT PASS shape=%u exact_fit=%" PRIu64 " one_byte_under=-1\n",shape,fit);
        fail_op=-1;require(!fclose(t.file),"fault tape close");
    }
    require(provenance_reached,"provenance read injection reached during sink");
    puts("W_PROVENANCE_INJECTION PASS reached=during_sink return=-3 reset=1 sink_terminated=1");
    tape prior=generate_tape(128,3);uint64_t prior_peak;fail_code=-5;
    reset_faults();fail_op=F_NEXT;fail_at=2;secondary_op=F_REMOVE;
    require(evaluate_test(&prior,scratch,buffer,fan,UINT64_MAX,false,&prior_peak)==-5 && hit,"cleanup preserves earlier callback error");
    require(reports>0 && !p6_disk_current() && !p6_disk_verify(scratch),"cleanup after earlier error");
    reset_faults();fail_op=F_FDOPEN;fail_at=1;secondary_op=F_FD_CLOSE;
    require(evaluate_test(&prior,scratch,buffer,fan,UINT64_MAX,false,&prior_peak)==-3 && calls[F_FD_CLOSE]==1 &&
        !strcmp(first_operation,"P6.fdopen"),"failed open descriptor cleanup and first reporter");
    secondary_op=-1;fail_op=-1;require(!fclose(prior.file),"compound tape close");
    puts("W_FIRST_ERROR PASS earlier=-5 cleanup=-3 result=-5 fdopen_cleanup_close=reached first_report=preserved");
    /* Persistent remove failures identify the exact paths through the same
     * observable operations that the frozen measurement runtime interposes. */
    tape t=generate_tape(128,3);uint64_t peak;
    for (unsigned kind=0;kind<2;++kind) {
        reset_faults();fail_op=kind ? F_SORT_REMOVE:F_REMOVE;fail_at=1;persistent=true;
        require(evaluate_test(&t,scratch,buffer,fan,UINT64_MAX,false,&peak)==-3 && hit && residual_count,"persistent removal fails loudly");
        active=false;cleanup_residuals(scratch);persistent=false;fail_op=-1;
        require(!p6_disk_current() && !p6_disk_verify(scratch),"residual observer balance");
        printf("W_REMOVE PASS operation=%s persistent=-3 residual_paths=identified charges=restored adapter_cleanup=complete\n",kind ? "P1.unlink":"P6.remove");
    }
    /* A null reporter preserves an outer scope, and an inner reporter restores
     * it even on a sorter error. Keep cleanup inside the installed scope. */
    void *owner;pgwt_b_disk_report reporter;
    pgwt_sort_build_disk_scope(&outer_reports,outer_report,&owner,&reporter);
    for (unsigned inner=0;inner<2;++inner) {
        reset_faults();fail_op=F_SORT_CREATE;fail_at=1;
        unsigned before=outer_reports;
        require(evaluate_test(&t,scratch,buffer,fan,UINT64_MAX,inner==0,&peak)==-3 && hit,"scoped sorter failure");
        require(inner ? outer_reports==before && reports>0:outer_reports>before && reports==0,"nested/null reporter");
        reset_faults();require(evaluate_test(&t,scratch,buffer,fan,UINT64_MAX,true,&peak)==-3 && hit && outer_reports>before,"outer scope restored");
    }
    void *ignored;pgwt_b_disk_report ignored_report;
    pgwt_sort_build_disk_scope(owner,reporter,&ignored,&ignored_report);
    fail_op=-1;require(!fclose(t.file),"scoped tape close");
    puts("W_SCOPE PASS nested=restored null=untouched cleanup=in_scope");
    puts("W_INJECTIONS GREEN owned_allocations=all cursor=all spill_operations=all callback_cancellation=-5 provenance_reads=disk_injected");
}
typedef struct { FILE *file;uint64_t n; } normalize_source;
static int normalized_read(void *ctx,uint64_t offset,unsigned char *out,size_t cap,size_t *got)
{
    normalize_source *s=ctx;*got=0;
    if (offset>=s->n*64) return 0;
    size_t n=64-(size_t)(offset%64);if (n>cap) n=cap;
    if (fseeko(s->file,(off_t)(offset/64*80+offset%64),SEEK_SET)) return -3;
    *got=fread(out,1,n,s->file);return *got==n ? 0:-3;
}
static int normalized_origin(void *ctx,uint64_t rank,uint64_t *ordinal,uint64_t *physical)
{
    normalize_source *s=ctx;
    if (rank>=s->n || fseeko(s->file,(off_t)(rank*80+64),SEEK_SET)) return -3;
    return fread(ordinal,8,1,s->file)==1 && fread(physical,8,1,s->file)==1 ? 0:-3;
}
typedef struct { pgwt_waits_cursor cursor;uint64_t at,maximum; } counted_cursor;
static int counted_rewind(void *ctx)
{ counted_cursor *c=ctx;c->at=0;return c->cursor.rewind(c->cursor.ctx); }
static int counted_next(void *ctx,pgwt_stream_record *r,uint64_t *ordinal,bool *eof)
{
    counted_cursor *c=ctx;int rc=c->cursor.next(c->cursor.ctx,r,ordinal,eof);
    if (!rc && !*eof && ++c->at>c->maximum) c->maximum=c->at;
    return rc;
}
static void recording(const char *scratch,size_t buffer,unsigned fan)
{
    uint64_t header[3];require(fread(header,8,3,stdin)==3,"recording header");
    normalize_source source={tmpfile(),header[0]};require(source.file!=NULL,"recording source");
    unsigned char row[80];for (uint64_t i=0;i<source.n;++i)
        require(fread(row,1,sizeof(row),stdin)==sizeof(row) && fwrite(row,1,sizeof(row),source.file)==sizeof(row),"recording input");
    p6_account a={0,0,UINT64_C(1)<<30};
    pgwt_life_config config={{&a,charged_alloc,p6_memory_release},scratch,buffer,fan};
    pgwt_b_env env={&config,calls,report};
    pgwt_normalize_config nc={config.memory,scratch,buffer,fan};
    pgwt_normalize_source ns={&source,source.n*64,normalized_read,normalized_origin};
    pgwt_normalize_input ni={(void *)calls,{(pgwt_stream_close)header[1],true,header[2]},PGWT_NORMALIZE_WHOLE,0};
    pgwt_normalize *session=NULL;pgwt_normalize_result nr;
    require(!pgwt_normalize_build(&nc,&ni,&ns,&session,&nr) && nr.verdict==PGWT_STREAM_VALID,"recording S admission");
    for (uint64_t i=0;i<nr.lifetime_count;++i) {
        pgwt_waits_input in;pgwt_normalize_cursor *lease=NULL;counted_cursor c={0};
        require(!pgwt_normalize_lifetime(session,i,&in) && !pgwt_normalize_cursor_open(session,false,i,&lease,&c.cursor),"recording lifetime");
        pgwt_waits_cursor cursor={&c,counted_rewind,counted_next};
        p6_external_identity id;reset_faults();p6_external_waits_identity(&env,&in,&cursor,&id);identity_line(&id,i);
        require(!id.differences && !memcmp(id.old_sha256,id.new_sha256,32),"recording pinned identity");
        staging s={tmpfile(),0};require(s.file!=NULL,"recording sink");pgwt_waits_sink sink={&s,stage_emit};
        pgwt_waits_result result;bool zero;
        void *adapter=NULL;require(!p6_memory_alloc(&a,8192,&adapter),"charged recording sink");
        reset_faults();p6_memory_begin(&a);active=true;
        int rc=pgwt_waits_evaluate_external(&env,&in,&cursor,&sink,&result,&zero);
        active=false;char label[64];snprintf(label,sizeof(label),"W_recording_%" PRIu64,i);
        int measured=p6_memory_end(label,c.maximum,in.pid,rc);
        require(!rc && !measured && !phase_depth,"recording stage");inventory();
        p6_memory_release(&a,adapter,8192);
        require(!fclose(s.file) && !pgwt_normalize_cursor_close(lease),"recording lease cleanup");
    }
    require(!pgwt_normalize_close(session) && !a.used && !p6_disk_current() && !p6_disk_verify(scratch),"recording cleanup");
    require(!fclose(source.file),"recording source close");
    printf("W_RECORDING_DONE lifetimes=%" PRIu64 " residual_charged=0 residual_scratch=0\n",nr.lifetime_count);
}
int main(int argc,char **argv)
{
    /* Known SHA-256 empty-message digest guards the hash implementation. */
    sha hash;unsigned char digest[32];sha_init(&hash);sha_finish(&hash,digest);
    static const unsigned char empty[32]={0xe3,0xb0,0xc4,0x42,0x98,0xfc,0x1c,0x14,0x9a,0xfb,0xf4,0xc8,0x99,0x6f,0xb9,0x24,
        0x27,0xae,0x41,0xe4,0x64,0x9b,0x93,0x4c,0xa4,0x95,0x99,0x1b,0x78,0x52,0xb8,0x55};
    require(!memcmp(digest,empty,32),"SHA256 known answer");
    (void)operations;
    require(argc>=5,"arguments");const char *scratch=argv[2];size_t buffer=(size_t)strtoull(argv[3],NULL,10);unsigned fan=(unsigned)strtoul(argv[4],NULL,10);
    if (!strcmp(argv[1],"--recording")) { recording(scratch,buffer,fan);return 0; }
    if (!strcmp(argv[1],"--faults")) { fault_tests(scratch,buffer,fan);return 0; }
    if (!strcmp(argv[1],"--batch")) { batch(scratch,buffer,fan);return 0; }
    require(argc>=7,"shape arguments");uint64_t n=strtoull(argv[5],NULL,10);unsigned shape=(unsigned)strtoul(argv[6],NULL,10);
    if (argc>7 && strcmp(argv[7],"-")) control=argv[7];
    return measure(scratch,n,shape,buffer,fan,!strcmp(argv[1],"--identity"));
}
