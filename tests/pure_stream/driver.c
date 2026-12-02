/* Test-only binary protocol: repeated [close:u8, count-known:u8,
 * final-errors:u64le, byte-length:u64le, raw bytes]. One JSON line per request.
 * IO errors, allocation failures and malformed protocol headers are harness
 * errors (exit 2), never contract INVALID results or mutant kills. */
#include "pure_stream.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>

static uint64_t get64(const unsigned char *p)
{
    uint64_t v=0;
    for (unsigned i=0;i<8;++i) v|=(uint64_t)p[i]<<(8*i);
    return v;
}
static void record(const pgwt_stream_record *r)
{
    printf("{\"ts\":%" PRIu64 ",\"end\":%" PRIu64 ",\"pre0\":%" PRIu64
           ",\"pre1\":%" PRIu64 ",\"slp0\":%" PRIu64 ",\"slp1\":%" PRIu64
           ",\"pid\":%" PRIu32 ",\"val\":%" PRIu32 ",\"seq\":%" PRIu32
           ",\"kind\":%u,\"flags\":%u}",r->ts,r->end,r->pre0,r->pre1,r->slp0,r->slp1,
           r->pid,r->val,r->seq,(unsigned)r->kind,(unsigned)r->flags);
}
static void result(const pgwt_stream_result *r)
{
    if (r->reason) {
        printf("{\"status\":\"INVALID\",\"reason\":\"%s\"}\n",pgwt_stream_reason_name(r->reason));
        return;
    }
    printf("{\"status\":\"VALID\",\"lifetimes\":[");
    for (size_t i=0;i<r->lifetime_count;++i) {
        const pgwt_stream_lifetime *l=&r->lifetimes[i];
        printf("%s{\"pid\":%" PRIu32 ",\"lifetime_index\":%zu,\"exit_stamp\":",i ? "," : "",l->pid,l->lifetime_index);
        if (l->has_exit) printf("%" PRIu64,l->exit_stamp);else printf("null");
        printf(",\"observations\":[");
        for (size_t j=0;j<l->observation_count;++j) { if (j) printf(",");record(&l->observations[j]); }
        printf("]}");
    }
    printf("],\"run\":{\"writer_close_status\":\"OK\",\"writer_write_errors\":0,"
           "\"nice_opt_in\":%s,\"test_only_kinds_present\":%s,\"records\":[",
           r->nice_opt_in ? "true" : "false",r->test_only_kinds_present ? "true" : "false");
    for (size_t i=0;i<r->run_record_count;++i) { if (i) printf(",");record(&r->run_records[i]); }
    printf("]}}\n");
}
int main(void)
{
    unsigned char header[18];
    for (;;) {
        size_t got=fread(header,1,sizeof(header),stdin);
        if (!got && feof(stdin)) return ferror(stdout) ? 2 : 0;
        if (got!=sizeof(header) || header[1]>1) return 2;
        uint64_t length=get64(header+10);
        if (length>SIZE_MAX) return 2;
        size_t size=(size_t)length;
        unsigned char *bytes=size ? malloc(size) : NULL;
        if (size && (!bytes || fread(bytes,1,size,stdin)!=size)) { free(bytes);return 2; }
        pgwt_stream_writer writer={(pgwt_stream_close)header[0],header[1]!=0,get64(header+2)};
        pgwt_stream_result out;
        int rc=pgwt_stream_validate(bytes,size,writer,&out);
        free(bytes);
        if (rc) return 2;
        result(&out);pgwt_stream_result_free(&out);
        if (ferror(stdout)) return 2;
    }
}
