/* Test-only A1c retained-export obligation. Include the real candidate body;
 * the multi-count build applies the original M71 recipe before inclusion. */
#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
void pgwt_a_mutant_reached(void) {}
void pgwt_p2_mutant_reached(void) {}
#include "candidate-accounting.c"
typedef struct { size_t bytes;bool bad_release; } export_memory;
static int export_alloc(void *ctx,size_t n,void **out)
{
    export_memory *m=ctx;*out=malloc(n);
    if (!*out) return -2;
    m->bytes+=n;return 0;
}
static void export_release(void *ctx,void *p,size_t n)
{
    export_memory *m=ctx;
    if (m->bytes<n) m->bad_release=true;
    else m->bytes-=n;
    free(p);
}
static void export_optional(pgwt_waits_optional value)
{
    printf("[%s,%llu]",value.present ? "true":"false",(unsigned long long)value.value);
}
static void export_word(pgwt_a_word value)
{
    printf("[%s,%u]",value.known ? "true":"false",value.value);
}
static void export_item(const pgwt_a_item *item,bool is_count)
{
    printf("{\"tag\":%u,\"id\":%llu,\"observation_id\":",(unsigned)item->tag,(unsigned long long)item->id);
    export_optional(item->observation_id);printf(",\"raw_ordinal\":");export_optional(item->raw_ordinal);
    if (is_count) {
        printf(",\"stamp\":%llu,\"category\":\"%s\",\"word\":",
               (unsigned long long)item->value.count.stamp,item->value.count.category);
        export_word(item->value.count.word);
    } else {
        printf(",\"s\":%llu,\"e\":%llu,\"word\":",(unsigned long long)item->value.support.s,
               (unsigned long long)item->value.support.e);
        export_word(item->value.support.word);
        printf(",\"cause\":%s%s%s,\"named\":%s,\"uncertain\":%s,\"unclassified\":%s",
               item->value.support.cause ? "\"":"",item->value.support.cause ? item->value.support.cause:"null",
               item->value.support.cause ? "\"":"",item->value.support.named ? "true":"false",
               item->value.support.uncertain ? "true":"false",item->value.support.unclassified ? "true":"false");
    }
    printf("}");
}
#ifdef PGWT_G1_MULTI
typedef struct { bool done; } export_run;
static int export_rewind(void *ctx)
{ ((export_run *)ctx)->done=false;return 0; }
static int export_next(void *ctx,pgwt_stream_record *record,uint64_t *ordinal,bool *eof)
{
    export_run *run=ctx;*eof=run->done;
    if (!*eof) { memset(record,0,sizeof(*record));record->kind=77;record->end=2;*ordinal=0;run->done=true; }
    return 0;
}
#endif
int main(int argc,char **argv)
{
    if (argc!=2) return 2;
    export_memory account={0};pgwt_accounting_memory memory={&account,export_alloc,export_release};
    pgwt_waits_input in={0};in.stop=100;
    pgwt_waits_observation o={0};o.id=1;o.observed_at=10;o.word=5;
    o.kind=!strcmp(argv[1],"zero") ? "diagnostic":"completed_kernel_call";
    o.timing_source="kernel_call";o.ownership="kernel";o.end_status="observed";
    o.start=(pgwt_waits_optional){true,10};o.end=(pgwt_waits_optional){true,20};
    o.duration_ns=(pgwt_waits_optional){true,10};
    pgwt_waits_input saved_in=in;pgwt_waits_observation saved_o=o;
    pgwt_a_item support_out={0},count_out={0};bool has_count=false;
#ifdef PGWT_G1_MULTI
    export_run run={false};pgwt_waits_cursor cursor={&run,export_rewind,export_next};pgwt_a_wake wake;
    if (pgwt_accounting_wake(&cursor,&memory,&wake)) return 3;
#endif
    int rc=pgwt_accounting_retained_observation(&in,&o,(pgwt_waits_optional){0},
                                              &memory,&support_out,&count_out,&has_count);
    printf("{\"rc\":%d,\"released\":%s,\"input_unchanged\":%s,\"published\":%s,"
           "\"has_count\":%s,\"support\":",
           rc,!account.bytes && !account.bad_release ? "true":"false",
           !memcmp(&in,&saved_in,sizeof(in)) && !memcmp(&o,&saved_o,sizeof(o)) ? "true":"false",
           support_out.tag==PGWT_A_SUPPORT || count_out.tag==PGWT_A_COUNT || has_count ? "true":"false",
           has_count ? "true":"false");
    if (!rc) export_item(&support_out,false);else printf("null");
    printf(",\"count\":");
    if (!rc && has_count) export_item(&count_out,true);else printf("null");
    printf("}\n");
    return 0;
}
