/* O_W migration comparison. Canonical encoding and SHA-256 are shared with
 * the reviewed U3 external_waits.c format; pointers never enter the digest. */
#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#include "pure_waits_external.h"
#include "pure_normalize.h"
#include "pure_accounting.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
#include <sys/types.h>

_Static_assert(sizeof(pgwt_stream_record)==64,"wire record layout");

static void require(bool test, const char *label)
{
    if (!test) {
        fprintf(stderr, "ASSERTION %s\n", label);
        exit(2);
    }
}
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

int pgwt_waits_evaluate_retained(const pgwt_waits_input *, pgwt_waits_cursor *,
    const pgwt_waits_memory *, const pgwt_waits_sink *, pgwt_waits_result *, bool *);
bool pgwt_waits_retained_candidate(const pgwt_stream_record *, const pgwt_stream_record *);
int pgwt_waits_retained_call(const pgwt_stream_record *, const pgwt_stream_record *,
    uint64_t, pgwt_waits_observation *, const char **, size_t);
int oracle_pgwt_waits_evaluate(const pgwt_waits_input *, pgwt_waits_cursor *,
    const pgwt_waits_memory *, const pgwt_waits_sink *, pgwt_waits_result *);
int oracle_pgwt_waits_evaluate_retained(const pgwt_waits_input *, pgwt_waits_cursor *,
    const pgwt_waits_memory *, const pgwt_waits_sink *, pgwt_waits_result *, bool *);
bool oracle_pgwt_waits_retained_candidate(const pgwt_stream_record *, const pgwt_stream_record *);
int oracle_pgwt_waits_retained_call(const pgwt_stream_record *, const pgwt_stream_record *,
    uint64_t, pgwt_waits_observation *, const char **, size_t);
int oracle_pgwt_accounting_prepare(const pgwt_waits_input *, pgwt_waits_cursor *,
    const pgwt_a_waits *, const pgwt_accounting_memory *, const pgwt_a_sink *, pgwt_waits_result *);
int oracle_pgwt_accounting_query(pgwt_stream_reason, const pgwt_a_wake *, pgwt_a_cursor *,
    pgwt_a_window, const char *, uint64_t, const pgwt_accounting_memory *, const pgwt_a_json *);

static uint64_t mutant_hits;
void pgwt_p2_mutant_reached(void) { ++mutant_hits; }
void pgwt_a_mutant_reached(void) { ++mutant_hits; }
static int allocate(void *ctx, size_t n, void **out)
{
    uint64_t *used=ctx;
    *out=malloc(n ? n:1);
    if (!*out) return -2;
    *used+=n;
    return 0;
}
static void release(void *ctx, void *p, size_t n)
{
    uint64_t *used=ctx;
    require(*used>=n,"allocation balance");
    *used-=n;
    free(p);
}
typedef struct { FILE *file; uint64_t n,at; } tape;
static int tape_rewind(void *ctx)
{
    tape *t=ctx;
    t->at=0;
    return fseeko(t->file,0,SEEK_SET) ? -3:0;
}
static int tape_next(void *ctx, pgwt_stream_record *r, uint64_t *ordinal, bool *eof)
{
    tape *t=ctx;
    *eof=t->at==t->n;
    if (*eof) return 0;
    if (fread(r,sizeof(*r),1,t->file)!=1 || fread(ordinal,8,1,t->file)!=1) return -3;
    ++t->at;
    return 0;
}
enum { F_ID,F_OBSERVED,F_EPISODE,F_WORD,F_WORD_UNKNOWN,F_NO_KERNEL,
    F_KIND,F_WORD_STATUS,F_TIMING,F_CALL_FAMILY,F_START_STATUS,F_END_STATUS,F_OWNERSHIP,
    F_SYSCALL,F_START,F_END,F_END_UPPER,F_DURATION,F_CALL_SEQ,F_SOURCES,F_NOTES,F_COUNT };
static const char *const field_names[F_COUNT]={"id","observed_at","episode","word","word_unknown","no_kernel_wait",
    "kind","word_status","timing_source","call_family","start_status","end_status","ownership",
    "syscall","start","end","end_upper","duration_ns","call_seq","source_seqs","notes"};
typedef struct { FILE *file; uint64_t items; const pgwt_waits_sink *forward; sha fields[F_COUNT]; } staging;
static void hash_number(sha *s, uint64_t n)
{
    unsigned char b[8];
    for (unsigned i=0;i<8;++i) b[i]=(unsigned char)(n>>(8*i));
    sha_bytes(s,b,8);
}
static void hash_word(sha *s, const char *word_value)
{
    size_t n=word_value ? strlen(word_value):0;
    hash_number(s,word_value ? n+1:0);
    if (word_value) sha_bytes(s,word_value,n);
}
static void number(FILE *f, uint64_t n)
{
    unsigned char b[8];
    for (unsigned i=0;i<8;++i) b[i]=(unsigned char)(n>>(8*i));
    require(fwrite(b,1,8,f)==8,"canonical write");
}
static void word(FILE *f, const char *s)
{
    size_t n=s ? strlen(s):0;
    number(f,s ? n+1:0);
    if (s) require(fwrite(s,1,n,f)==n,"canonical string");
}
static int stage_emit(void *ctx, pgwt_waits_action action, const pgwt_waits_observation *o)
{
    staging *s=ctx;
    FILE *f=s->file;
    ++s->items;
    for (unsigned i=0;i<F_COUNT;++i) {
        hash_number(&s->fields[i],action);
        hash_number(&s->fields[i],o->id);
    }
    const uint64_t values[]={o->id,o->observed_at,o->episode,o->word,o->word_unknown,o->no_kernel_wait};
    for (unsigned i=0;i<6;++i) hash_number(&s->fields[i],values[i]);
    hash_number(&s->fields[F_WORD],o->word_unknown);
    const char *strings[]={o->kind,o->word_status,o->timing_source,o->call_family,o->start_status,o->end_status,o->ownership};
    for (unsigned i=0;i<7;++i) hash_word(&s->fields[F_KIND+i],strings[i]);
    number(f,action);
    number(f,o->id); number(f,o->observed_at); number(f,o->episode);
    number(f,o->word); number(f,o->word_unknown); number(f,o->no_kernel_wait);
    word(f,o->kind); word(f,o->word_status); word(f,o->timing_source); word(f,o->call_family);
    word(f,o->start_status); word(f,o->end_status); word(f,o->ownership);
    const pgwt_waits_optional optional[]={o->syscall,o->start,o->end,o->end_upper,o->duration_ns,o->call_seq};
    for (unsigned i=0;i<6;++i) {
        number(f,optional[i].present);
        if (optional[i].present) number(f,optional[i].value);
        hash_number(&s->fields[F_SYSCALL+i],optional[i].present);
        if (optional[i].present) hash_number(&s->fields[F_SYSCALL+i],optional[i].value);
    }
    number(f,o->note_count);
    hash_number(&s->fields[F_NOTES],o->note_count);
    for (size_t i=0;i<o->note_count;++i) {
        word(f,o->notes[i]);
        hash_word(&s->fields[F_NOTES],o->notes[i]);
    }
    number(f,o->source_seqs.count);
    hash_number(&s->fields[F_SOURCES],o->source_seqs.count);
    uint32_t chunk[17];
    size_t got=0;
    for (uint64_t at=0;at<o->source_seqs.count;) {
        require(o->source_seqs.read!=NULL,"source reader");
        int rc=o->source_seqs.read(o->source_seqs.ctx,at,chunk,17,&got);
        if (rc) return rc;
        require(got && got<=17 && got<=o->source_seqs.count-at,"source progress");
        for (size_t j=0;j<got;++j) {
            number(f,chunk[j]);
            hash_number(&s->fields[F_SOURCES],chunk[j]);
        }
        at+=got;
    }
    if (o->source_seqs.read) {
        if (o->source_seqs.count) {
            int rc=o->source_seqs.read(o->source_seqs.ctx,o->source_seqs.count-1,chunk,1,&got);
            if (rc) return rc;
            require(got==1,"reverse source read");
        }
        int rc=o->source_seqs.read(o->source_seqs.ctx,o->source_seqs.count,NULL,0,&got);
        if (rc) return rc;
        require(!got,"source EOF");
    }
    return s->forward ? s->forward->emit(s->forward->ctx,action,o):0;
}
static bool same_files(FILE *a, FILE *b)
{
    rewind(a); rewind(b);
    for (;;) {
        unsigned char x[8192],y[8192];
        size_t nx=fread(x,1,sizeof(x),a),ny=fread(y,1,sizeof(y),b);
        if (nx!=ny || memcmp(x,y,nx)) return false;
        if (!nx) break;
    }
    require(!ferror(a) && !ferror(b),"canonical read");
    return true;
}
static bool is_call(const pgwt_stream_record *r)
{ return r->kind==20 || r->kind==22 || r->kind==53 || r->kind==54 || r->kind==66; }

/* Descriptors deliberately have no provenance reader: their caller constructs
 * the live source tree. We compare every field they actually return. Candidate
 * pairs include mismatches and both sides of each same-start failure group. */
static int descriptors(bool old, unsigned route, pgwt_waits_cursor *cursor, staging *s)
{
    pgwt_stream_record first[2]={{0},{0}};
    bool present[2]={false,false};
    uint64_t degree[2]={0,0},stamp=0;
    int rc=cursor->rewind(cursor->ctx);
    if (rc) return rc;
    for (;;) {
        pgwt_stream_record r;
        uint64_t ordinal;
        bool eof;
        rc=cursor->next(cursor->ctx,&r,&ordinal,&eof);
        if (rc || eof) return rc;
        if (r.ts!=stamp) {
            stamp=r.ts;
            memset(present,0,sizeof(present));
            memset(degree,0,sizeof(degree));
        }
        unsigned h=r.val&255;
        if (r.kind==60 && h>=1 && h<=2 && ((r.val>>8)&255)==2) {
            if (!present[h-1]) first[h-1]=r;
            present[h-1]=true;
            ++degree[h-1];
        }
        if (route==2) {
            for (unsigned i=0;i<2;++i) {
                pgwt_stream_record f=present[i] ? first[i]:r;
                bool result=old ? oracle_pgwt_waits_retained_candidate(&f,&r):pgwt_waits_retained_candidate(&f,&r);
                number(s->file,ordinal); number(s->file,i); number(s->file,result);
                ++s->items;
            }
        } else if (is_call(&r)) {
            const pgwt_stream_record *f=NULL;
            uint64_t d=0;
            for (unsigned i=0;i<2;++i) {
                if (present[i] && oracle_pgwt_waits_retained_candidate(&first[i],&r)) {
                    d+=degree[i];
                    f=&first[i];
                }
            }
            /* NULL/degree=1 is the live invalidation call at pure_life.c:5376;
             * it differs from both unmatched and ambiguous append calls. */
            for (unsigned variant=0;variant<4;++variant) {
                pgwt_waits_observation o={0};
                const char *notes[25];
                const pgwt_stream_record *failure=variant==1 && d==1 ? f:NULL;
                uint64_t count=variant==0 ? 0:variant==1 ? d:variant==2 ? 2:1;
                rc=old ? oracle_pgwt_waits_retained_call(&r,failure,count,&o,notes,25):
                    pgwt_waits_retained_call(&r,failure,count,&o,notes,25);
                number(s->file,(uint64_t)(int64_t)rc);
                if (rc) return rc;
                rc=stage_emit(s,PGWT_WAITS_UPSERT,&o);
                if (rc) return rc;
            }
        }
    }
}
static int execute(bool old, unsigned route, const char *scratch, const pgwt_waits_input *in,
    pgwt_waits_cursor *cursor, const pgwt_waits_memory *memory, staging *s,
    pgwt_waits_result *result, bool *zero)
{
    pgwt_waits_sink sink={s,stage_emit};
    *result=(pgwt_waits_result){in->upstream,in->source_token};
    *zero=false;
    if (route>=2 && route<=3) {
        if (in->upstream!=PGWT_STREAM_VALID || !in->has_lifetime) return 0;
        return descriptors(old,route,cursor,s);
    }
    if (route==0) return old ? oracle_pgwt_waits_evaluate(in,cursor,memory,&sink,result):
        pgwt_waits_evaluate(in,cursor,memory,&sink,result);
    if (old) return oracle_pgwt_waits_evaluate_retained(in,cursor,memory,&sink,result,zero);
    if (route==1) return pgwt_waits_evaluate_retained(in,cursor,memory,&sink,result,zero);
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD && defined(P6_W_REACH)
    pgwt_life_config config={*memory,scratch,4096,2};
    pgwt_b_env env={&config,NULL,NULL};
    return pgwt_waits_evaluate_external(&env,in,cursor,&sink,result,zero);
#else
    (void)scratch;
    return -4;
#endif
}
static const char *const routes[]={"batch","retained_evaluate","retained_candidate","retained_call","external"};
typedef struct { pgwt_a_item *items; size_t n,cap,at; } a_items;
static int a_emit(void *ctx, const pgwt_a_item *item)
{
    a_items *a=ctx;
    if (item->tag!=PGWT_A_LIFE && item->tag!=PGWT_A_SEGMENT && item->tag!=PGWT_A_COUNT &&
        item->tag!=PGWT_A_ROW && item->tag!=PGWT_A_QUALIFICATION) return 0;
    if (a->n==a->cap) {
        size_t cap=a->cap ? 2*a->cap:32;
        void *p=realloc(a->items,cap*sizeof(*a->items));
        if (!p) return -2;
        a->items=p; a->cap=cap;
    }
    a->items[a->n++]=*item;
    return 0;
}
typedef struct {
    bool old; unsigned route; const char *scratch; const pgwt_waits_input *in;
    pgwt_waits_cursor *cursor; const pgwt_waits_memory *memory;
    staging *stage; bool zero;
} feed;
static int feed_replay(void *ctx, const pgwt_waits_sink *sink, pgwt_waits_result *result)
{
    feed *f=ctx;
    f->stage->forward=sink;
    int rc=execute(f->old,f->route,f->scratch,f->in,f->cursor,f->memory,f->stage,result,&f->zero);
    f->stage->forward=NULL;
    return rc;
}
static void compare(unsigned route, const char *scratch, const pgwt_waits_input *in,
    pgwt_waits_cursor *cursor, uint64_t serial, a_items *accounting)
{
    staging s[2]={{.file=tmpfile()},{.file=tmpfile()}};
    require(s[0].file && s[1].file,"canonical staging");
    for (unsigned side=0;side<2;++side) {
        for (unsigned field=0;field<F_COUNT;++field) sha_init(&s[side].fields[field]);
    }
    pgwt_waits_result result[2];
    int rc[2]; bool zero[2]={false,false};
    unsigned char observations[2][32];
    uint64_t hits=0,token_differences=0;
    for (unsigned side=0;side<2;++side) {
        uint64_t used=0;
        pgwt_waits_memory memory={&used,allocate,release};
        mutant_hits=0;
        if (accounting) {
            feed f={side==0,route,scratch,in,cursor,&memory,&s[side],false};
            pgwt_a_waits waits={&f,feed_replay};
            pgwt_a_sink sink={&accounting[side],a_emit};
            rc[side]=oracle_pgwt_accounting_prepare(in,cursor,&waits,&memory,&sink,&result[side]);
            zero[side]=f.zero;
        } else rc[side]=execute(side==0,route,scratch,in,cursor,&memory,&s[side],&result[side],&zero[side]);
        require(!used,"workspace released");
        if (side) hits=mutant_hits;
        if (result[side].source_token!=(rc[side] ? NULL:in->source_token)) ++token_differences;
        hash_file(s[side].file,observations[side]);
        number(s[side].file,(uint64_t)(int64_t)rc[side]);
        number(s[side].file,result[side].verdict);
        number(s[side].file,zero[side]); number(s[side].file,s[side].items);
    }
    bool equal=same_files(s[0].file,s[1].file);
    unsigned char digest[2][32];
    hash_file(s[0].file,digest[0]); hash_file(s[1].file,digest[1]);
    printf("W_COMPARE {\"route\":\"%s\",\"history\":%" PRIu64 ",\"old_sha256\":\"",routes[route],serial);
    hex(digest[0]); printf("\",\"new_sha256\":\""); hex(digest[1]);
    printf("\",\"old_observation_sha256\":\""); hex(observations[0]);
    printf("\",\"new_observation_sha256\":\""); hex(observations[1]);
    printf("\",\"differences\":%u,\"token_differences\":%" PRIu64
        ",\"old_items\":%" PRIu64 ",\"new_items\":%" PRIu64
        ",\"old_execution\":%d,\"new_execution\":%d,\"hits\":%" PRIu64 ",\"changed_fields\":[",
        equal ? 0:1,token_differences,s[0].items,s[1].items,rc[0],rc[1],hits);
    unsigned changed=0;
    for (unsigned field=0;field<F_COUNT;++field) {
        unsigned char a[32],b[32];
        sha_finish(&s[0].fields[field],a); sha_finish(&s[1].fields[field],b);
        if (!memcmp(a,b,32)) continue;
        printf("%s\"%s\"",changed ? ",":"",field_names[field]);
        ++changed;
    }
    puts("]}");
    require(!fclose(s[0].file) && !fclose(s[1].file),"canonical close");
}
static int a_rewind(void *ctx) { ((a_items *)ctx)->at=0; return 0; }
static int a_next(void *ctx, pgwt_a_item *item, bool *eof)
{
    a_items *a=ctx;
    *eof=a->at==a->n;
    if (!*eof) *item=a->items[a->at++];
    return 0;
}
static int json_write(void *ctx, const unsigned char *p, size_t n)
{ return fwrite(p,1,n,ctx)==n ? 0:-3; }
static void accounting_query(a_items a[2], pgwt_a_window window, uint64_t serial, const pgwt_a_wake *wake)
{
    printf("W_ACCOUNTING {\"window\":%" PRIu64 ",\"answers\":[",serial);
    for (unsigned side=0;side<2;++side) {
        uint64_t used=0;
        pgwt_waits_memory memory={&used,allocate,release};
        pgwt_a_cursor cursor={&a[side],a_rewind,a_next};
        pgwt_a_json json={stdout,json_write};
        if (side) putchar(',');
        require(!oracle_pgwt_accounting_query(PGWT_STREAM_VALID,wake,&cursor,window,"W0",serial,&memory,&json),"S accounting query");
        require(!used,"S accounting query release");
    }
    puts("]}");
}
/* Request group: lifetime count, window count, S wake state/value/bias;
 * then seven uint64 fields per
 * lifetime and 72-byte (record, ordinal) rows; finally three words per window. */
static void batch(const char *scratch, int selected, bool accounting)
{
    uint64_t serial=0;
    for (;;) {
        uint64_t group[5];
        size_t got=fread(group,8,5,stdin);
        if (!got) break;
        require(got==5 && group[2]<4,"group header");
        static const char *const states[]={"absent","multiple","zero","positive"};
        pgwt_a_wake wake={states[group[2]],{group[2]>=2,group[3]},group[4]!=0};
        a_items a[2]={{0},{0}};
        for (uint64_t life=0;life<group[0];++life) {
            uint64_t h[7];
            require(fread(h,8,7,stdin)==7,"lifetime header");
            tape t={tmpfile(),h[0],0};
            require(t.file!=NULL,"input tape");
            unsigned char row[72];
            for (uint64_t i=0;i<t.n;++i) require(fread(row,1,72,stdin)==72 && fwrite(row,1,72,t.file)==72,"input row");
            pgwt_waits_input in={(pgwt_stream_reason)h[3],&serial,h[4]!=0,(uint32_t)h[5],h[6],h[1],{h[2]!=UINT64_MAX,h[2]}};
            pgwt_waits_cursor cursor={&t,tape_rewind,tape_next};
            for (unsigned route=0;route<5;++route) {
                if (selected<0 && route==4) continue;
                if (selected>=0 && route!=(unsigned)selected) continue;
                compare(route,scratch,&in,&cursor,serial,accounting ? a:NULL);
            }
            ++serial;
            require(!fclose(t.file),"input close");
        }
        for (uint64_t i=0;i<group[1];++i) {
            uint64_t w[3];
            require(fread(w,8,3,stdin)==3,"window");
            if (accounting) accounting_query(a,(pgwt_a_window){w[0]!=0,w[1],w[2]},i,&wake);
        }
        free(a[0].items); free(a[1].items);
    }
    require(!ferror(stdin),"request read");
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

static void shapes(const char *scratch)
{
    for (unsigned shape=0;shape<7;++shape) {
        tape t=generate_tape(128,shape);
        pgwt_waits_input in={PGWT_STREAM_VALID,&t,true,7,0,12900,{false,0}};
        pgwt_waits_cursor cursor={&t,tape_rewind,tape_next};
        for (unsigned route=0;route<4;++route) compare(route,scratch,&in,&cursor,shape,NULL);
        require(!fclose(t.file),"shape close");
    }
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

static void recording(const char *scratch)
{
    uint64_t header[3];
    require(fread(header,8,3,stdin)==3,"recording header");
    normalize_source source={tmpfile(),header[0]};
    require(source.file!=NULL,"recording source");
    unsigned char row[80];
    for (uint64_t i=0;i<source.n;++i)
        require(fread(row,1,80,stdin)==80 && fwrite(row,1,80,source.file)==80,"recording rows");
    uint64_t used=0;
    pgwt_waits_memory memory={&used,allocate,release};
    pgwt_normalize_config config={memory,scratch,4096,2};
    pgwt_normalize_source ns={&source,source.n*64,normalized_read,normalized_origin};
    pgwt_normalize_input ni={&source,{(pgwt_stream_close)header[1],true,header[2]},PGWT_NORMALIZE_WHOLE,0};
    pgwt_normalize *session=NULL;
    pgwt_normalize_result result;
    require(!pgwt_normalize_build(&config,&ni,&ns,&session,&result) && result.verdict==PGWT_STREAM_VALID,"recording S admission");
    for (uint64_t i=0;i<result.lifetime_count;++i) {
        pgwt_waits_input in;
        pgwt_normalize_cursor *lease=NULL;
        pgwt_waits_cursor cursor;
        require(!pgwt_normalize_lifetime(session,i,&in) && !pgwt_normalize_cursor_open(session,false,i,&lease,&cursor),"recording cursor");
        for (unsigned route=0;route<4;++route) compare(route,scratch,&in,&cursor,i,NULL);
        require(!pgwt_normalize_cursor_close(lease),"recording cursor close");
    }
    require(!pgwt_normalize_close(session) && !used,"recording cleanup");
    require(!fclose(source.file),"recording source close");
    printf("W_RECORDING_DONE lifetimes=%" PRIu64 "\n",result.lifetime_count);
}
int main(int argc, char **argv)
{
    sha hash;
    unsigned char digest[32];
    sha_init(&hash); sha_finish(&hash,digest);
    static const unsigned char empty[32]={0xe3,0xb0,0xc4,0x42,0x98,0xfc,0x1c,0x14,0x9a,0xfb,0xf4,0xc8,0x99,0x6f,0xb9,0x24,
        0x27,0xae,0x41,0xe4,0x64,0x9b,0x93,0x4c,0xa4,0x95,0x99,0x1b,0x78,0x52,0xb8,0x55};
    require(!memcmp(digest,empty,32),"SHA256 known answer");
    require(argc>=3,"arguments: mode scratch [route] [accounting]");
    if (!strcmp(argv[1],"--shapes")) shapes(argv[2]);
    else if (!strcmp(argv[1],"--recording")) recording(argv[2]);
    else {
        require(!strcmp(argv[1],"--batch"),"mode");
        int selected=-1;
        if (argc>=4) {
            for (unsigned i=0;i<5;++i) if (!strcmp(argv[3],routes[i])) selected=(int)i;
            require(selected>=0 || !strcmp(argv[3],"all"),"route");
        }
        batch(argv[2],selected,argc>=5 && !strcmp(argv[4],"accounting"));
    }
    return 0;
}
