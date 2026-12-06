/* Test adapter only: A1 owns the immutable whole-buffer projection. Ordinals
 * here are CANONICAL TEST ORDINALS, not physical source positions. */
#include "pure_waits.h"
#include <inttypes.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef union { max_align_t alignment; struct { size_t bytes; } h; } allocation;
typedef struct {
    size_t limit, used, peak, requested, calls, fail_at;
    int fail_code;
    bool bad_release;
} accountant;
static int accounted_alloc(void *ctx, size_t bytes, void **out)
{
    accountant *a=ctx;*out=NULL;
    if (bytes>SIZE_MAX-sizeof(allocation)) return -4;
    size_t charge=bytes+sizeof(allocation);
    a->requested=charge;
    if (charge>a->limit-a->used) return -1;
    if (a->calls++==a->fail_at) return a->fail_code;
    allocation *p=malloc(charge);if (!p) return -2;
    p->h.bytes=bytes;a->used+=charge;if (a->used>a->peak) a->peak=a->used;
    *out=p+1;return 0;
}
static void accounted_release(void *ctx, void *ptr, size_t bytes)
{
    accountant *a=ctx;allocation *p=(allocation *)ptr-1;
    if (p->h.bytes!=bytes || bytes+sizeof(*p)>a->used) { a->bad_release=true;return; }
    a->used-=bytes+sizeof(*p);free(p);
}
typedef struct {
    pgwt_waits_memory memory;
    char *text;
    size_t size, capacity;
    char format[512];
    uint32_t chunk[64], repeat[64];
    uint32_t first_source, middle_source;
    const pgwt_stream_lifetime *life;
    size_t position, batch, batch_end;
    size_t emits, sink_fail_at, cursor_calls, cursor_fail_at;
    int sink_code, cursor_code;
    bool first_observation, identity;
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
static int optional(adapter *a, pgwt_waits_optional n)
{ return n.present ? formatted(a,"%" PRIu64,n.value) : write_text(a,"null"); }
static int rewind_life(void *ctx)
{
    adapter *a=ctx;a->position=a->batch_end=0;
    if (a->cursor_calls++==a->cursor_fail_at) return a->cursor_code;
    return 0;
}
static int next_record(void *ctx, pgwt_stream_record *r, uint64_t *ordinal, bool *eof)
{
    adapter *a=ctx;
    if (a->cursor_calls++==a->cursor_fail_at) return a->cursor_code;
    *eof=a->position==a->life->observation_count;
    if (*eof) return 0;
    /* A batch ends without changing the cursor's logical selection. */
    if (a->position==a->batch_end) {
        size_t left=a->life->observation_count-a->position;
        a->batch_end=a->position+(left<a->batch ? left : a->batch);
    }
    *r=a->life->observations[a->position];*ordinal=a->position++;
    return 0;
}
#define TRY(x) do { int rc_=(x);if (rc_) return rc_; } while (0)
static int observation_sink(void *ctx, pgwt_waits_action action, const pgwt_waits_observation *o)
{
    adapter *a=ctx;
    if (a->emits++==a->sink_fail_at) return a->sink_code;
    if (action!=PGWT_WAITS_UPSERT) return -4;
    TRY(write_text(a,a->first_observation ? "" : ","));a->first_observation=false;
    TRY(formatted(a,"{\"id\":%" PRIu64 ",\"kind\":\"%s\",\"word\":",o->id,o->kind));
    if (o->word_unknown) TRY(write_text(a,"\"unknown\""));else TRY(formatted(a,"%" PRIu32,o->word));
    TRY(formatted(a,",\"word_status\":\"%s\",\"timing_source\":\"%s\",\"call_family\":\"%s\",\"syscall\":",
                  o->word_status,o->timing_source,o->call_family));
    TRY(optional(a,o->syscall));
    TRY(formatted(a,",\"observed_at\":%" PRIu64 ",\"start\":",o->observed_at));TRY(optional(a,o->start));
    TRY(formatted(a,",\"start_status\":\"%s\",\"end\":",o->start_status));TRY(optional(a,o->end));
    TRY(formatted(a,",\"end_status\":\"%s\",\"end_upper\":",o->end_status));TRY(optional(a,o->end_upper));
    TRY(write_text(a,",\"duration_ns\":"));TRY(optional(a,o->duration_ns));
    TRY(formatted(a,",\"ownership\":\"%s\",\"episode\":%" PRIu64 ",\"call_seq\":",o->ownership,o->episode));
    TRY(optional(a,o->call_seq));
    TRY(formatted(a,",\"no_kernel_wait\":%s,\"source_seqs\":[",o->no_kernel_wait ? "true" : "false"));
    size_t got=99;
    if (o->source_seqs.read(o->source_seqs.ctx,o->source_seqs.count,a->chunk,1,&got) || got) return -4;
    uint64_t middle=o->source_seqs.count/2;
    if (o->source_seqs.count) {
        if (o->source_seqs.read(o->source_seqs.ctx,middle,a->chunk,1,&got) || got!=1) return -4;
        a->middle_source=a->chunk[0];
        if (o->source_seqs.read(o->source_seqs.ctx,0,a->chunk,1,&got) || got!=1) return -4;
        a->first_source=a->chunk[0];
    }
    uint32_t last=0;
    for (uint64_t i=0;i<o->source_seqs.count;) {
        size_t capacity=1+(size_t)(i%64);
        if (o->source_seqs.read(o->source_seqs.ctx,i,a->chunk,capacity,&got) || !got ||
            got>capacity || got>o->source_seqs.count-i) return -4;
        size_t again=0;
        if (o->source_seqs.read(o->source_seqs.ctx,i,a->repeat,capacity,&again) || again!=got ||
            memcmp(a->chunk,a->repeat,got*sizeof(*a->chunk))) return -4;
        for (size_t j=0;j<got;++j) {
            if (a->chunk[j]<=last) return -4;
            if (i+j==middle && a->chunk[j]!=a->middle_source) return -4;
            TRY(formatted(a,"%s%" PRIu32,(i || j) ? "," : "",a->chunk[j]));last=a->chunk[j];
        }
        i+=got;
    }
    /* A backwards indexed read must reproduce the first source. */
    if (o->source_seqs.count && (o->source_seqs.read(o->source_seqs.ctx,0,a->chunk,1,&got) ||
                               got!=1 || a->chunk[0]!=a->first_source)) return -4;
    TRY(write_text(a,"],\"notes\":["));
    for (size_t i=0;i<o->note_count;++i) {
        if (i && strcmp(o->notes[i-1],o->notes[i])>=0) return -4;
        TRY(formatted(a,"%s\"%s\"",i ? "," : "",o->notes[i]));
    }
    TRY(write_text(a,"]}"));return 0;
}
static int evaluate_one(adapter *a, const pgwt_stream_result *stream,
                        const pgwt_stream_lifetime *life, uint64_t stop)
{
    pgwt_waits_input in={stream->reason,stream,life!=NULL,life ? life->pid : 0,
        life ? life->lifetime_index : 0,stop,{life ? life->has_exit : false,life ? life->exit_stamp : 0}};
    pgwt_waits_input original=in;
    a->life=life;pgwt_waits_cursor cursor={a,rewind_life,next_record};
    pgwt_waits_sink sink={a,observation_sink};pgwt_waits_result out;
    int rc=pgwt_waits_evaluate(&in,&cursor,&a->memory,&sink,&out);
    a->identity &= memcmp(&in,&original,sizeof(in))==0;
    if (rc) {
        if (out.verdict!=PGWT_STREAM_INTERNAL_ERROR || out.source_token!=NULL) a->identity=false;
    } else a->identity &= out.source_token==stream && out.verdict==stream->reason;
    return rc;
}
static int evaluate_stream(adapter *a, const pgwt_stream_result *stream)
{
    if (stream->reason!=PGWT_STREAM_VALID) {
        TRY(evaluate_one(a,stream,NULL,0));
        return formatted(a,"{\"status\":\"INVALID\",\"reason\":\"%s\"}",pgwt_stream_reason_name(stream->reason));
    }
    uint64_t stop=0;
    for (size_t i=0;i<stream->run_record_count;++i)
        if (stream->run_records[i].kind==78) stop=stream->run_records[i].ts;
    TRY(write_text(a,"{\"status\":\"VALID\",\"lifetimes\":["));
    if (!stream->lifetime_count) TRY(evaluate_one(a,stream,NULL,stop));
    for (size_t i=0;i<stream->lifetime_count;++i) {
        const pgwt_stream_lifetime *life=&stream->lifetimes[i];
        TRY(formatted(a,"%s{\"pid\":%" PRIu32 ",\"lifetime_index\":%zu,\"exit_stamp\":",
                      i ? "," : "",life->pid,life->lifetime_index));
        TRY(optional(a,(pgwt_waits_optional){life->has_exit,life->exit_stamp}));
        TRY(write_text(a,",\"observations\":["));a->first_observation=true;
        TRY(evaluate_one(a,stream,life,stop));TRY(write_text(a,"]}"));
    }
    TRY(write_text(a,"]}"));return 0;
}
#undef TRY
