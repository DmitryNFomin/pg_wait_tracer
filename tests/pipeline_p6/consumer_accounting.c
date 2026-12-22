/* Test-only preparation adapter. The driver and its assertions are extracted
 * verbatim from S; both routes continue into the same query/wake consumer. */
#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#include "pure_accounting_external.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static unsigned long long g1_preparations,g1_queries,g1_wakes,g1_transport_errors;
static int g1_transport_result(int rc)
{
    if (rc) ++g1_transport_errors;
    return rc;
}
#ifdef PGWT_G1_HEAP_FIXTURE
/* Two ordered named supports covering the same interval exercise heap
 * ordering directly through the public preparation feed. The S run freezes
 * the segment stream; this synthetic transport makes no truth claim about
 * a raw trace reconstructed by W. */
typedef struct { const pgwt_a_waits *feed;const pgwt_waits_sink *sink; } g1_heap_context;
static int g1_heap_emit(void *ctx,pgwt_waits_action action,const pgwt_waits_observation *o)
{
    g1_heap_context *c=ctx;
    if (o->id>UINT64_MAX/2-1) return -4;
    pgwt_waits_observation copy=*o;copy.id=o->id*2;
    int rc=c->sink->emit(c->sink->ctx,action,&copy);
    if (rc) return rc;
    if (copy.duration_ns.present && copy.duration_ns.value && !copy.word_unknown) {
        ++copy.id;copy.word^=1u;
        return c->sink->emit(c->sink->ctx,action,&copy);
    }
    return 0;
}
static int g1_heap_replay(void *ctx,const pgwt_waits_sink *sink,pgwt_waits_result *result)
{
    const pgwt_a_waits *feed=ctx;g1_heap_context context={feed,sink};
    pgwt_waits_sink proxy={&context,g1_heap_emit};
    return feed->replay(feed->ctx,&proxy,result);
}
#endif
static int g1_prepare(const pgwt_waits_input *in, pgwt_waits_cursor *raw,
                      const pgwt_a_waits *feed, const pgwt_accounting_memory *memory,
                      const pgwt_a_sink *sink, pgwt_waits_result *out)
{
    ++g1_preparations;
#ifdef PGWT_G1_HEAP_FIXTURE
    pgwt_a_waits proxy={(void *)feed,g1_heap_replay};
    if (feed) feed=&proxy;
#endif
    const char *route=getenv("PGWT_G1_CONSUMER_ROUTE");
    if (route && !strcmp(route,"external")) {
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
        pgwt_accounting_memory m={0};
        if (memory) m=*memory;
        pgwt_life_config config={m,getenv("PGWT_G1_SCRATCH"),4096,2};
        pgwt_b_env env={&config,NULL,NULL};
        return g1_transport_result(pgwt_accounting_prepare_external(&env,in,raw,feed,sink,out));
#else
        return g1_transport_result(-4);
#endif
    }
    return g1_transport_result(pgwt_accounting_prepare(in,raw,feed,memory,sink,out));
}
static int g1_query(pgwt_stream_reason reason,const pgwt_a_wake *wake,pgwt_a_cursor *cursor,
                   pgwt_a_window window,const char *scenario,uint64_t index,
                   const pgwt_accounting_memory *memory,const pgwt_a_json *json)
{
    if (getenv("PGWT_G1_CONTROL_NO_CONSUMER")) return 0;
    ++g1_queries;
    return pgwt_accounting_query(reason,wake,cursor,window,scenario,index,memory,json);
}
static int g1_wake(pgwt_waits_cursor *raw,const pgwt_accounting_memory *memory,pgwt_a_wake *out)
{
    ++g1_wakes;
    return g1_transport_result(pgwt_accounting_wake(raw,memory,out));
}
#define pgwt_accounting_prepare g1_prepare
#define pgwt_accounting_query g1_query
#define pgwt_accounting_wake g1_wake
#define main g1_original_main
#include "driver.c"
#undef main
#undef pgwt_accounting_prepare
#undef pgwt_accounting_query
#undef pgwt_accounting_wake
int main(int argc, char **argv)
{
    int rc=g1_original_main(argc,argv);
    const char *path=getenv("PGWT_G1_INVOCATIONS");
    if (!path) return 2;
    FILE *f=fopen(path,"w");
    if (!f) return 2;
    if (fprintf(f,"%llu %llu %llu %llu\n",g1_preparations,g1_queries,g1_wakes,g1_transport_errors)<0 || fclose(f)) return 2;
    return rc;
}
