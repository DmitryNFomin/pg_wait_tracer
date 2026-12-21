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
static unsigned long long g1_invocations;
static int g1_prepare(const pgwt_waits_input *in, pgwt_waits_cursor *raw,
                      const pgwt_a_waits *feed, const pgwt_accounting_memory *memory,
                      const pgwt_a_sink *sink, pgwt_waits_result *out)
{
    if (!getenv("PGWT_G1_CONTROL_NO_CONSUMER")) ++g1_invocations;
    const char *route=getenv("PGWT_G1_CONSUMER_ROUTE");
    if (route && !strcmp(route,"external")) {
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
        pgwt_accounting_memory m={0};
        if (memory) m=*memory;
        pgwt_life_config config={m,getenv("PGWT_G1_SCRATCH"),4096,2};
        pgwt_b_env env={&config,NULL,NULL};
        return pgwt_accounting_prepare_external(&env,in,raw,feed,sink,out);
#else
        return -4;
#endif
    }
    return pgwt_accounting_prepare(in,raw,feed,memory,sink,out);
}
#define pgwt_accounting_prepare g1_prepare
#define main g1_original_main
#include "driver.c"
#undef main
#undef pgwt_accounting_prepare
int main(int argc, char **argv)
{
    int rc=g1_original_main(argc,argv);
    const char *path=getenv("PGWT_G1_INVOCATIONS");
    if (!path) return 2;
    FILE *f=fopen(path,"w");
    if (!f) return 2;
    if (fprintf(f,"%llu\n",g1_invocations)<0 || fclose(f)) return 2;
    return rc;
}
