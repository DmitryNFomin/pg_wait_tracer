/* Test-only output adapter. The normalizer owns no JSON buffer; this caller
 * stages a complete response under the same accountant before publication. */
#include "pure_normalize.h"
#include <inttypes.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    size_t limit,used,peak,requested,refused_used,calls,fail_at;
    int fail_code;
    bool bad_release;
    void *pointers[32];size_t sizes[32];
} accountant;
static int allocate(void *ctx, size_t size, void **out)
{
    accountant *a=ctx;*out=NULL;
    if (size>SIZE_MAX-sizeof(max_align_t)) return -4;
    size_t charge=size+sizeof(max_align_t);a->requested=charge;
    size_t call=a->calls++;
    if (a->used>a->limit || charge>a->limit-a->used || call==a->fail_at) {
        a->refused_used=a->used;return call==a->fail_at ? a->fail_code : -1;
    }
    void *p=malloc(size);if (!p) return -2;
    for (unsigned i=0;i<32;++i) if (!a->pointers[i]) {
        a->pointers[i]=p;a->sizes[i]=size;a->used+=charge;
        if (a->used>a->peak) a->peak=a->used;
        *out=p;return 0;
    }
    free(p);return -2;
}
static void release(void *ctx, void *p, size_t size)
{
    accountant *a=ctx;
    for (unsigned i=0;i<32;++i) if (a->pointers[i]==p && p) {
        if (a->sizes[i]!=size) a->bad_release=true;
        a->used-=a->sizes[i]+sizeof(max_align_t);a->pointers[i]=NULL;free(p);return;
    }
    a->bad_release=true;free(p);
}
typedef struct {
    pgwt_normalize_memory memory;
    char *text;
    size_t size,capacity;
    char format[512];
    bool identity,ordinals,offsets;
    uint64_t origin_base,offset_base;
} adapter;
static int write_text(adapter *a, const char *text)
{
    size_t n=strlen(text);
    if (n>SIZE_MAX-a->size-1) return -4;
    size_t need=a->size+n+1;
    if (need>a->capacity) {
        size_t cap=a->capacity ? a->capacity : 256;
        while (cap<need) { if (cap>SIZE_MAX/2) return -4;cap*=2; }
        void *p=NULL;int rc=a->memory.alloc(a->memory.ctx,cap,&p);if (rc) return rc;
        if (a->size) memcpy(p,a->text,a->size);
        if (a->text) a->memory.release(a->memory.ctx,a->text,a->capacity);
        a->text=p;a->capacity=cap;
    }
    memcpy(a->text+a->size,text,n+1);a->size+=n;return 0;
}
static int formatted(adapter *a, const char *fmt, ...)
{
    va_list ap;va_start(ap,fmt);int n=vsnprintf(a->format,sizeof(a->format),fmt,ap);va_end(ap);
    if (n<0 || (size_t)n>=sizeof(a->format)) return -4;
    return write_text(a,a->format);
}
#define TRY(x) do { int rc_=(x);if (rc_) return rc_; } while (0)
static int optional(adapter *a, pgwt_waits_optional n)
{ return n.present ? formatted(a,"%" PRIu64,n.value) : write_text(a,"null"); }
static int raw_json(adapter *a, const pgwt_stream_record *r)
{
    return formatted(a,"{\"ts\":%" PRIu64 ",\"end\":%" PRIu64 ",\"pre0\":%" PRIu64
        ",\"pre1\":%" PRIu64 ",\"slp0\":%" PRIu64 ",\"slp1\":%" PRIu64
        ",\"pid\":%" PRIu32 ",\"val\":%" PRIu32 ",\"seq\":%" PRIu32 ",\"kind\":%u,\"flags\":%u}",
        r->ts,r->end,r->pre0,r->pre1,r->slp0,r->slp1,r->pid,r->val,r->seq,r->kind,r->flags);
}
static int invalid_json(adapter *a, pgwt_stream_reason reason)
{ return formatted(a,"{\"status\":\"INVALID\",\"reason\":\"%s\"}",pgwt_stream_reason_name(reason)); }
static int run_start(adapter *a, pgwt_stream_writer writer, bool nice, bool test_only)
{
    const char *close=writer.close_status==PGWT_STREAM_CLOSE_OK ? "OK" :
        writer.close_status==PGWT_STREAM_CLOSE_ERROR ? "ERROR" : "UNKNOWN";
    TRY(formatted(a,"],\"run\":{\"writer_close_status\":\"%s\",\"writer_write_errors\":",close));
    TRY(optional(a,(pgwt_waits_optional){writer.errors_known,writer.write_errors}));
    return formatted(a,",\"nice_opt_in\":%s,\"test_only_kinds_present\":%s,\"records\":[",
        nice ? "true" : "false",test_only ? "true" : "false");
}
static int replay(adapter *a, pgwt_normalize *session, bool run, uint64_t index)
{
    pgwt_normalize_cursor *lease=NULL;pgwt_waits_cursor cursor;
    int rc=pgwt_normalize_cursor_open(session,run,index,&lease,&cursor);if (rc) return rc;
    /* Held leases prevent session destruction without consuming the session. */
    if (pgwt_normalize_close(session)!=-4) a->identity=false;
    pgwt_stream_record record;uint64_t ordinal=0;bool eof=false,first=true;
    rc=cursor.rewind(cursor.ctx);
    while (!rc) {
        rc=cursor.next(cursor.ctx,&record,&ordinal,&eof);if (rc || eof) break;
        if (!first) rc=write_text(a,",");
        first=false;
        if (!rc) rc=raw_json(a,&record);
    }
    int close=pgwt_normalize_cursor_close(lease);if (!rc) rc=close;
    return rc;
}
static int session_json(adapter *a, pgwt_normalize *session, const pgwt_normalize_result *result)
{
    if (result->verdict!=PGWT_STREAM_VALID) return invalid_json(a,result->verdict);
    TRY(write_text(a,"{\"status\":\"VALID\",\"lifetimes\":["));
    for (uint64_t i=0;i<result->lifetime_count;++i) {
        pgwt_waits_input life;TRY(pgwt_normalize_lifetime(session,i,&life));
        a->identity &= life.source_token==result->source_token && life.has_lifetime && life.upstream==PGWT_STREAM_VALID;
        TRY(formatted(a,"%s{\"pid\":%" PRIu32 ",\"lifetime_index\":%" PRIu64 ",\"exit_stamp\":",
            i ? "," : "",life.pid,life.lifetime_index));
        TRY(optional(a,life.exit_stamp));TRY(write_text(a,",\"observations\":["));
        TRY(replay(a,session,false,i));TRY(write_text(a,"]}"));
    }
    TRY(run_start(a,result->writer,result->nice_opt_in,result->test_only_kinds_present));
    TRY(replay(a,session,true,0));return write_text(a,"]}}");
}
static int secondary_json(adapter *a, const pgwt_stream_result *result)
{
    if (result->reason!=PGWT_STREAM_VALID) return invalid_json(a,result->reason);
    TRY(write_text(a,"{\"status\":\"VALID\",\"lifetimes\":["));
    for (size_t i=0;i<result->lifetime_count;++i) {
        const pgwt_stream_lifetime *life=&result->lifetimes[i];
        TRY(formatted(a,"%s{\"pid\":%" PRIu32 ",\"lifetime_index\":%zu,\"exit_stamp\":",
            i ? "," : "",life->pid,life->lifetime_index));
        TRY(optional(a,(pgwt_waits_optional){life->has_exit,life->exit_stamp}));
        TRY(write_text(a,",\"observations\":["));
        for (size_t j=0;j<life->observation_count;++j) {
            if (j) TRY(write_text(a,","));
            TRY(raw_json(a,&life->observations[j]));
        }
        TRY(write_text(a,"]}"));
    }
    TRY(run_start(a,result->writer,result->nice_opt_in,result->test_only_kinds_present));
    for (size_t i=0;i<result->run_record_count;++i) {
        if (i) TRY(write_text(a,","));
        TRY(raw_json(a,&result->run_records[i]));
    }
    return write_text(a,"]}}");
}
#undef TRY
