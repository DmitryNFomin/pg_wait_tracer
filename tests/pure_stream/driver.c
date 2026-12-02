/* Test-only binary protocol: repeated [close:u8, count-known:u8,
 * final-errors:u64le, byte-length:u64le, raw bytes]. One JSON line per request.
 * IO errors, allocation failures and malformed protocol headers are harness
 * errors (exit 2), never contract INVALID results or mutant kills. */
#include "pure_stream.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef PGWT_STREAM_TEST_ALLOCATOR
static size_t allocation_limit=SIZE_MAX, allocation_count;
void *pgwt_stream_test_malloc(size_t size)
{ return allocation_count++==allocation_limit ? NULL : malloc(size); }
void *pgwt_stream_test_calloc(size_t count, size_t size)
{ return allocation_count++==allocation_limit ? NULL : calloc(count,size); }
#endif

static bool projection(const pgwt_stream_result *r)
{
    return r->lifetimes || r->lifetime_count || r->run_records || r->run_record_count ||
           r->nice_opt_in || r->test_only_kinds_present || r->writer.close_status ||
           r->writer.errors_known || r->writer.write_errors;
}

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
#ifdef PGWT_STREAM_TEST_ALLOCATOR
static int allocation_test(void)
{
    /* A valid store, setting and terminal exercise every allocation site. */
    unsigned char bytes[192]={0};
    bytes[0]=1;bytes[48]=1;bytes[56]=1;bytes[60]=1;bytes[62]=24;
    bytes[64+16]='1';bytes[64+52]=1;bytes[64+60]=71;bytes[64+62]=17;
    bytes[128+60]=78;bytes[128+62]=16;
    for (size_t limit=0;limit<32;++limit) {
        allocation_limit=limit;allocation_count=0;
        pgwt_stream_result out;
        int rc=pgwt_stream_validate(bytes,sizeof(bytes),(pgwt_stream_writer){PGWT_STREAM_CLOSE_OK,true,0},&out);
        if (rc==-1) {
            if (out.reason!=PGWT_STREAM_INTERNAL_ERROR || projection(&out)) {
                fprintf(stderr,"internal failure reads as contract result at allocation %zu\n",limit);
                pgwt_stream_result_free(&out);return 4;
            }
        } else if (rc==0 && out.reason==PGWT_STREAM_VALID && allocation_count<=limit) {
            pgwt_stream_result_free(&out);
            printf("allocation-failure sentinel: %zu allocation sites PASS\n",limit);return 0;
        } else { pgwt_stream_result_free(&out);return 4; }
        pgwt_stream_result_free(&out);
    }
    return 4;
}
#endif
int main(int argc, char **argv)
{
#ifdef PGWT_STREAM_TEST_ALLOCATOR
    if (argc==2 && !strcmp(argv[1],"--allocation-test")) return allocation_test();
#else
    (void)argc;(void)argv;
#endif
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
        if (out.reason!=PGWT_STREAM_VALID && projection(&out)) {
            fprintf(stderr,"INVALID carries projection (harness error, not a kill)\n");
            pgwt_stream_result_free(&out);return 3;
        }
        result(&out);pgwt_stream_result_free(&out);
        if (ferror(stdout)) return 2;
    }
}
