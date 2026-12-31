/* Standalone C11 driver. Product interposition is supplied only by the runner. */
#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#include "pure_accounting.h"
#include "rebuild_memory_runtime.h"
#include "rebuild_memory_hooks.h"
#include <inttypes.h>
#include <stdlib.h>
#include <string.h>

void *p6_product_malloc(size_t);
void *p6_product_calloc(size_t, size_t);
void *p6_product_realloc(void *, size_t);
int p6_product_posix_memalign(void **, size_t, size_t);
size_t p6_disk_fwrite(const void *, size_t, size_t, FILE *);

/* Supplement the unchanged accountant's phase rows with return, libc and disk
 * observations. All metadata has fixed capacity, independent of input size. */
typedef struct {
    const char *name;
    unsigned detail;
    uint64_t entry, returned, peak, largest, disk_entry, disk_return, disk_peak;
    uint64_t libc_entry[4], libc_return[4];
} observation;
static observation observations[128];
static unsigned observation_count, observation_stack[128], observation_depth;
static uint64_t direct_calls[4], canaries;
static p6_account *observed_account;
uint64_t r_memory_records;

static void insist(bool ok)
{
    if (!ok) { fputs("R_MEMORY_OBSERVER_ERROR\n", stderr); abort(); }
}
static void sample_disk(void)
{
    uint64_t disk = p6_disk_current();
    for (unsigned i = 0; i < observation_depth; ++i) {
        observation *p = &observations[observation_stack[i]];
        if (disk > p->disk_peak) { p->disk_peak = disk; }
    }
}
static void observe_phase(const char *name, unsigned detail, int begin)
{
    if (!observed_account) { return; }
    sample_disk();
    if (begin) {
        insist(observation_count < 128 && observation_depth < 128);
        observation *p = &observations[observation_count];
        memset(p, 0, sizeof(*p));
        p->name = name; p->detail = detail;
        p->entry = p->peak = observed_account->used;
        p->disk_entry = p->disk_peak = p6_disk_current();
        memcpy(p->libc_entry, direct_calls, sizeof(direct_calls));
        observation_stack[observation_depth++] = observation_count++;
    } else {
        insist(observation_depth > 0);
        observation *p = &observations[observation_stack[--observation_depth]];
        insist(!strcmp(name, p->name) && detail == p->detail);
        p->returned = observed_account->used; p->disk_return = p6_disk_current();
        memcpy(p->libc_return, direct_calls, sizeof(direct_calls));
    }
}
void r_memory_phase(const char *name, unsigned detail, int begin)
{
    p6_memory_phase(name, detail, begin);
    observe_phase(name, detail, begin);
}
static int observed_alloc(void *ctx, size_t n, void **out)
{
    for (unsigned i = 0; i < observation_depth; ++i) {
        observation *p = &observations[observation_stack[i]];
        if (n > p->largest) { p->largest = n; }
    }
    int rc = p6_memory_alloc(ctx, n, out);
    for (unsigned i = 0; i < observation_depth; ++i) {
        observation *p = &observations[observation_stack[i]];
        if (((p6_account *)ctx)->used > p->peak) { p->peak = ((p6_account *)ctx)->used; }
    }
    return rc;
}
static void begin(p6_account *account)
{
    observation_count = observation_depth = 0;
    memset(direct_calls, 0, sizeof(direct_calls));
    observed_account = account;
    observe_phase("rebuild", 0, 1);
    p6_memory_begin(account);
}
static int end(const char *label, uint64_t records, unsigned pid, int rc)
{
    observe_phase("rebuild", 0, 0);
    insist(observation_depth == 0);
    int measured = p6_memory_end(label, records, pid, rc);
    observed_account = NULL;
    for (unsigned i = 0; i < observation_count; ++i) {
        observation *p = &observations[i];
        printf("R_MEMORY_PHASE {\"label\":\"%s\",\"id\":%u,\"phase\":\"%s\",\"detail\":%u,"
               "\"entry\":%" PRIu64 ",\"return_used\":%" PRIu64 ",\"peak_delta\":%" PRIu64
               ",\"largest_request\":%" PRIu64 ",\"scratch_entry\":%" PRIu64
               ",\"scratch_return\":%" PRIu64 ",\"scratch_peak\":%" PRIu64 ",\"libc\":[",
               label, i, p->name, p->detail, p->entry, p->returned, p->peak-p->entry,
               p->largest, p->disk_entry, p->disk_return, p->disk_peak);
        for (unsigned k = 0; k < 4; ++k) {
            printf("%s%" PRIu64, k ? "," : "", p->libc_return[k]-p->libc_entry[k]);
        }
        puts("]}");
    }
    return measured;
}

/* Forward exactly once to the existing shims. Runtime-internal allocations
 * remain outside the product libc counters. Disk mutations sample every live
 * phase, including sorter writes between phase boundaries. */
void *r_memory_malloc(size_t n)
{ if (observed_account) { ++direct_calls[0]; } return p6_product_malloc(n); }
void *r_memory_calloc(size_t n, size_t w)
{ if (observed_account) { ++direct_calls[1]; } return p6_product_calloc(n, w); }
void *r_memory_realloc(void *p, size_t n)
{ if (observed_account) { ++direct_calls[2]; } return p6_product_realloc(p, n); }
int r_memory_posix_memalign(void **p, size_t a, size_t n)
{ if (observed_account) { ++direct_calls[3]; } return p6_product_posix_memalign(p, a, n); }
size_t r_memory_fwrite(const void *p, size_t s, size_t n, FILE *f)
{ size_t rc = p6_disk_fwrite(p, s, n, f); sample_disk(); return rc; }
ssize_t pgwt_sort_test_write(int, const void *, size_t);
ssize_t pgwt_normalize_test_pwrite(int, const void *, size_t, off_t);
ssize_t r_memory_sort_write(int fd, const void *p, size_t n)
{ ssize_t rc = pgwt_sort_test_write(fd, p, n); sample_disk(); return rc; }
ssize_t r_memory_normalize_write(int fd, const void *p, size_t n, off_t o)
{ ssize_t rc = pgwt_normalize_test_pwrite(fd, p, n, o); sample_disk(); return rc; }
void r_memory_canary_reached(unsigned index)
{ ++canaries; printf("R_MEMORY_CANARY reached=%u\n", index); }

/* A borrowed cursor creates only one kind-20 record at a time. Calls are
 * disjoint, so the active support cardinality is one at both scales. */
typedef struct { uint64_t n, at, maximum; } transport;
static int rewind_transport(void *ctx)
{ ((transport *)ctx)->at = 0; return 0; }
static int next_transport(void *ctx, pgwt_stream_record *r, uint64_t *ordinal, bool *eof)
{
    transport *t = ctx; *eof = t->at == t->n;
    if (!*eof) {
        uint64_t i = t->at++;
        memset(r, 0, sizeof(*r));
        r->kind = 20; r->pid = 7; r->seq = (uint32_t)(i+1); r->flags = i ? 16 : 24;
        r->ts = 3*i+2; r->end = r->ts+1; r->val = UINT32_C(0x05000001);
        *ordinal = i;
        if (t->at > t->maximum) { t->maximum = t->at; }
    }
    return 0;
}
typedef struct { uint64_t counts[10], previous_end; bool support_seen; } populations;
static int count_population(void *ctx, const pgwt_a_item *item)
{
    populations *p = ctx;
    if ((unsigned)item->tag >= 10) { return -4; }
    ++p->counts[item->tag];
    if (item->tag == PGWT_A_SUPPORT) {
        if (p->support_seen && item->value.support.s < p->previous_end) { return -4; }
        p->previous_end = item->value.support.e; p->support_seen = true;
    }
    return 0;
}
static int qualification(p6_account *a, const char *scratch, uint64_t n, size_t buffer, unsigned fan)
{
    transport t = {n, 0, 0};
    pgwt_waits_input in = {PGWT_STREAM_VALID, &t, true, 7, 0, 3*n+10, {false, 0}};
    pgwt_life_config config = {{a, observed_alloc, p6_memory_release}, scratch, buffer, fan};
    pgwt_life_cut cut = {in.stop, in.stop, {false, 0}, {false, 0}, {false, 0}, true};
    pgwt_waits_cursor cursor = {&t, rewind_transport, next_transport};
    pgwt_life *seed = NULL, *built = NULL;
    printf("R_MEMORY_CONFIG records=%" PRIu64 " kind=20 buffer_bytes=%zu fan_in=%u\n", n, buffer, fan);
    begin(a);
    int rc = pgwt_life_open(&config, &in, &seed);
    int measured = end("empty-open", 0, 7, rc);
    if (!rc) { rc = measured; }
    if (!rc) { rc = p6_disk_verify(scratch); }
    if (!rc) {
        r_memory_records = n;
        begin(a);
        rc = pgwt_life_rebuild(seed, &cursor, &cut, &built);
        measured = end("external", t.maximum, 7, rc);
        if (!rc) { rc = measured; }
    }
    if (!rc) { rc = p6_disk_verify(scratch); }
    populations p = {{0}, 0, false};
    pgwt_a_sink sink = {&p, count_population};
    if (!rc) { rc = pgwt_life_replay(built, &sink); }
    printf("R_MEMORY_POPULATIONS counts=[");
    for (unsigned i = 0; i < 10; ++i) { printf("%s%" PRIu64, i ? "," : "", p.counts[i]); }
    printf("] active_supports_max=%u\n", p.support_seen ? 1u : 0u);
    printf("REBUILD_SHAPE records=%" PRIu64 " rows=%" PRIu64 " pid=7\n", t.maximum, p.counts[PGWT_A_ROW]);
    if (!rc && (t.maximum != n || p.counts[PGWT_A_ROW] != 5 || !p.support_seen)) { rc = -4; }
    int closed = pgwt_life_close(built);
    if (!rc) { rc = closed; }
    closed = pgwt_life_close(seed);
    if (!rc) { rc = closed; }
    return rc;
}
#ifdef R_MEMORY_CANARIES
void r_memory_canary_0(void); void r_memory_canary_1(void); void r_memory_canary_2(void);
void r_memory_canary_3(void); void r_memory_canary_4(void); void r_memory_canary_5(void);
void r_memory_canary_6(void);
static int closure(p6_account *a)
{
    begin(a);
    r_memory_canary_0(); r_memory_canary_1(); r_memory_canary_2(); r_memory_canary_3();
    r_memory_canary_4(); r_memory_canary_5(); r_memory_canary_6();
    int rc = end("closure", 0, 7, 0);
    printf("R_MEMORY_CLOSURE executed=%" PRIu64 "\n", canaries);
    return rc;
}
#endif
int main(int argc, char **argv)
{
    p6_account account = {0, 0, UINT64_C(1073741824)};
    int rc = 2;
    if (argc == 6 && !strcmp(argv[1], "--synthetic")) {
        rc = qualification(&account, argv[3], strtoull(argv[2], NULL, 10),
                           (size_t)strtoull(argv[4], NULL, 10), (unsigned)strtoul(argv[5], NULL, 10));
    }
#ifdef R_MEMORY_CANARIES
    else if (argc == 2 && !strcmp(argv[1], "--closure")) { rc = closure(&account); }
#endif
    printf("MEMORY_DONE execution=%d residual_charged=%" PRIu64 " residual_scratch=%" PRIu64 "\n",
           rc, account.used, p6_disk_current());
    return rc || account.used || p6_disk_current() ? 2 : 0;
}
