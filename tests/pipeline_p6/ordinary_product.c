/* P0 test transport. Count every executed hook across resets in the ordinary
 * P6 adapter, including L_OUTPUT (which its seven-entry snapshots omit).
 * Product responses retain the ordinary driver's exact bytes. */
#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#ifndef P0_P6_DRIVER
#error "P0_P6_DRIVER must name the ordinary driver's temporary main wrapper"
#endif
#define pgwt_life_test_work p0_ordinary_life_work
#define pgwt_life_test_batch_work p0_ordinary_batch_work
#define pgwt_a_test_visit p0_ordinary_accounting_visit
#include P0_P6_DRIVER
#undef pgwt_life_test_work
#undef pgwt_life_test_batch_work
#undef pgwt_a_test_visit

static uint64_t p0_lifetime[8], p0_batch, p0_accounting[3];
static bool p0_overflow;

static void p0_add(uint64_t *total, uint64_t count)
{
    if (*total > UINT64_MAX - count) {
        p0_overflow = true;
        return;
    }
    *total += count;
}

void pgwt_life_test_work(unsigned kind, uint64_t count)
{
    if (kind >= 8) {
        p0_overflow = true;
        return;
    }
    p0_add(&p0_lifetime[kind], count);
    p0_ordinary_life_work(kind, count);
}

void pgwt_life_test_batch_work(uint64_t count)
{
    p0_add(&p0_batch, count);
    p0_ordinary_batch_work(count);
}

void pgwt_a_test_visit(unsigned kind)
{
    if (kind >= 3) {
        p0_overflow = true;
        return;
    }
    p0_add(&p0_accounting[kind], 1);
    p0_ordinary_accounting_visit(kind);
}

int main(int argc, char **argv)
{
    static const char *life_names[] = {
        "control", "data", "source", "observation", "io", "seek", "raw", "output"
    };
    static const char *accounting_names[] = {"comparisons", "provenance", "query_visits"};
    int rc = p0_ordinary_main(argc, argv);
    const char *path = getenv("PGWT_P0_WORK_FILE");
    if (!path || p0_overflow) {
        return 2;
    }
    FILE *output = fopen(path, "w");
    if (!output) {
        return 2;
    }
    int failed = fprintf(output, "{\"batch_W\":%" PRIu64, p0_batch) < 0;
    for (unsigned i = 0; i < 8; ++i) {
        if (fprintf(output, ",\"life.%s\":%" PRIu64, life_names[i], p0_lifetime[i]) < 0) {
            failed = 1;
        }
    }
    for (unsigned i = 0; i < 3; ++i) {
        if (fprintf(output, ",\"accounting.%s\":%" PRIu64, accounting_names[i], p0_accounting[i]) < 0) {
            failed = 1;
        }
    }
    if (fputs("}\n", output) == EOF) {
        failed = 1;
    }
    if (fclose(output)) {
        failed = 1;
    }
    return failed ? 2 : rc;
}
