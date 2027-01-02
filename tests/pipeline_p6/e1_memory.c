/* Unregistered E1 supplements. Reuse both existing memory drivers verbatim. */
#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#define main e1_native_memory_main
#include "external_route_memory.c"
#undef main
#include "pure_normalize.h"
static bool e1_measure_normalizer;
static int e1_normalize_build(const pgwt_normalize_config *config,
                             const pgwt_normalize_input *input,
                             const pgwt_normalize_source *src,
                             pgwt_normalize **session, pgwt_normalize_result *result);
static int e1_life_open(const pgwt_life_config *config, const pgwt_waits_input *input,
                        pgwt_life **out);
#define pgwt_normalize_build e1_normalize_build
#define pgwt_life_open e1_life_open
#define main e1_transport_memory_main
#include "rebuild_memory_driver.c"
#undef main
#undef pgwt_normalize_build
#undef pgwt_life_open

/* In external builds even the empty seed opens sorters. Give those events a
 * measured owner so they cannot masquerade as pre-rebuild normalizer sorts. */
static int e1_life_open(const pgwt_life_config *config, const pgwt_waits_input *input,
                        pgwt_life **out)
{
    p6_memory_begin(config->memory.ctx);
    int rc = pgwt_life_open(config, input, out);
    int measured = p6_memory_end("transport-empty-open", 0, input->pid, rc);
    return rc ? rc : measured;
}

/* Recordings measure normalization as well as each lifetime rebuild. The
 * existing reach helper keeps its original unowned-normalizer inventory. */
static int e1_normalize_build(const pgwt_normalize_config *config,
                             const pgwt_normalize_input *input,
                             const pgwt_normalize_source *src,
                             pgwt_normalize **session, pgwt_normalize_result *result)
{
    if (!e1_measure_normalizer) {
        return pgwt_normalize_build(config, input, src, session, result);
    }
    p6_memory_begin(config->memory.ctx);
    int rc = pgwt_normalize_build(config, input, src, session, result);
    int measured = p6_memory_end("normalizer", src->size / 64, 0, rc);
    return rc ? rc : measured;
}

/* One bounded census, independent of record count. The unit is supplied at
 * the hook call, so ordinary lifetime labels cannot stand in for external
 * build-stage reach. No allocation observations are added here. */
typedef struct {
    const char *unit, *name;
    uint64_t count;
} e1_seen;
static e1_seen e1_phases[32], e1_families[32];
static unsigned e1_phase_count, e1_family_count;
static void e1_note(e1_seen *rows, unsigned *length, const char *unit,
                    const char *name, uint64_t count)
{
    for (unsigned i = 0; i < *length; ++i) {
        if (!strcmp(rows[i].unit, unit) && !strcmp(rows[i].name, name)) {
            rows[i].count += count;
            return;
        }
    }
    insist(*length < 32);
    rows[(*length)++] = (e1_seen){unit, name, count};
}
void e1_memory_phase(const char *unit, const char *name, unsigned detail, int opening)
{
    r_memory_phase(name, detail, opening);
    if (opening) {
        e1_note(e1_phases, &e1_phase_count, unit, name, 1);
    }
}
void e1_memory_family(const char *name, unsigned tree, uint64_t count, int opening)
{
    (void)tree;
    if (opening && count) {
        e1_note(e1_families, &e1_family_count, "pure_life_build.c", name, count);
    }
}
static void e1_report(void)
{
    for (unsigned i = 0; i < e1_phase_count; ++i) {
        printf("E1_MEMORY_REACH {\"kind\":\"phase\",\"unit\":\"%s\",\"name\":\"%s\",\"count\":%" PRIu64 "}\n",
               e1_phases[i].unit, e1_phases[i].name, e1_phases[i].count);
    }
    for (unsigned i = 0; i < e1_family_count; ++i) {
        printf("E1_MEMORY_REACH {\"kind\":\"family\",\"unit\":\"%s\",\"name\":\"%s\",\"count\":%" PRIu64 "}\n",
               e1_families[i].unit, e1_families[i].name, e1_families[i].count);
    }
}
typedef struct { pgwt_stream_record records[3]; unsigned at; } e1_raw_shape;
static int e1_shape_rewind(void *ctx)
{
    ((e1_raw_shape *)ctx)->at = 0;
    return 0;
}
static int e1_shape_next(void *ctx, pgwt_stream_record *record, uint64_t *ordinal, bool *eof)
{
    e1_raw_shape *shape = ctx;
    *eof = shape->at == 3;
    if (!*eof) {
        *ordinal = shape->at;
        *record = shape->records[shape->at++];
    }
    return 0;
}
static int e1_shape(const char *scratch, size_t buffer, unsigned fan)
{
    /* A raw scheduler span and raw uncertainty mask require the ordinal join;
     * the completed call supplies observation links and category counts. */
    e1_raw_shape shape = {0};
    const unsigned kinds[] = {62, 20, 68};
    for (unsigned i = 0; i < 3; ++i) {
        pgwt_stream_record *r = &shape.records[i];
        r->kind = (uint16_t)kinds[i]; r->pid = 7; r->seq = i + 1;
        r->flags = i ? 16 : 24; r->ts = 3 * i + 2; r->end = r->ts + 1;
        r->val = i == 1 ? UINT32_C(0x05000001) : i == 2 ? 1 : 0;
    }
    p6_account account = {0, 0, UINT64_C(1073741824)};
    pgwt_waits_input in = {PGWT_STREAM_VALID, &shape, true, 7, 0, 20, {false, 0}};
    pgwt_waits_cursor cursor = {&shape, e1_shape_rewind, e1_shape_next};
    int rc = rebuild(&account, "raw-span-call-mask", scratch, in, cursor, buffer, fan);
    printf("MEMORY_DONE execution=%d residual_charged=%" PRIu64 " residual_scratch=%" PRIu64 "\n",
           rc, account.used, p6_disk_current());
    return rc || account.used || p6_disk_current() ? 2 : 0;
}
int main(int argc, char **argv)
{
    int rc;
    bool measured_reach = argc > 1 && !strcmp(argv[1], "--measure-normalizer");
    e1_measure_normalizer = measured_reach || (argc > 1 && !strcmp(argv[1], "--recording"));
    if (measured_reach) {
        argv[1] = "--sort-reach";
    }
    if (argc == 5 && !strcmp(argv[1], "--shape-raw")) {
        rc = e1_shape(argv[2], (size_t)strtoull(argv[3], NULL, 10), (unsigned)strtoul(argv[4], NULL, 10));
    } else if (argc > 1 && (!strcmp(argv[1], "--recording") ||
                     !strcmp(argv[1], "--sort-reach") || !strcmp(argv[1], "--control"))) {
        rc = e1_transport_memory_main(argc, argv);
    } else {
        rc = e1_native_memory_main(argc, argv);
    }
    if (rc) {
        return rc;
    }
    /* A zero native exit has already checked account.used and disk_current.
     * Repeat its successful cleanup suffix after the bounded census rows. */
    e1_report();
    printf("MEMORY_DONE execution=%d residual_charged=0 residual_scratch=%" PRIu64 "\n",
           rc, p6_disk_current());
    return rc;
}
