/* Observation pages use the existing complete typed encoder, copying notes
 * and source sequences during emit. Compare pages with full canonical replay. */
#include "../pipeline_build_hooks.h"
extern int pgwt_p6_build_hooks_disk(const char *);
typedef struct {
    p6_replay_size encoded;
    uint64_t after, previous, count, fail_at;
    int failure;
} hooks_page;
static int hooks_page_emit(void *ctx, pgwt_waits_action action, const pgwt_waits_observation *o)
{
    hooks_page *page = ctx;
    HOOK_REQUIRE(action == PGWT_WAITS_UPSERT, "P6.page-action");
    HOOK_REQUIRE(o->id > page->after && (!page->count || o->id > page->previous), "P6.page-exclusive");
    ++page->count;page->previous = o->id;
    if (page->failure && page->count == page->fail_at) return page->failure;
    pgwt_a_item item = {0};item.tag = PGWT_A_OBSERVATION;
    item.id = o->id;item.value.observation = *o;
    return p6_measured_replay(&page->encoded, &item);
}
static int hooks_full_emit(void *ctx, const pgwt_a_item *item)
{
    if (item->tag != PGWT_A_OBSERVATION) return 0;
    return hooks_page_emit(ctx, PGWT_WAITS_UPSERT, &item->value.observation);
}
static int hooks_bytes_equal(const buffer *left, const buffer *right)
{ return left->n == right->n && !memcmp(left->p, right->p, left->n); }
static int hooks_pages(pgwt_life *life, pgwt_waits_memory memory)
{
    buffer expected = {0}, single = {0}, pages = {0};
    expected.memory = single.memory = pages.memory = memory;
    hooks_page full = {0};full.encoded.canonical = &expected;
    pgwt_a_sink replay = {&full, hooks_full_emit};
    if (pgwt_life_replay(life, &replay)) return 2;
    HOOK_REQUIRE(full.count > 3 && full.encoded.sources > 0, "P6.page-fixture");
    hooks_page one = {0};one.encoded.canonical = &single;
    pgwt_waits_sink sink = {&one, hooks_page_emit};
    pgwt_waits_optional last = {true, 999};bool more = true;
    int rc = pgwt_life_observations(life, 0, SIZE_MAX, &sink, &last, &more);
    HOOK_REQUIRE(!rc && !more && last.present && last.value == full.previous &&
                 one.count == full.count && hooks_bytes_equal(&expected, &single), "P6.page-full");
    hooks_page paged = {0};paged.encoded.canonical = &pages;sink.ctx = &paged;
    uint64_t after = 0;
    for (unsigned iteration = 0; iteration < 32; ++iteration) {
        uint64_t before = paged.count;
        paged.after = after;
        /* Probe before every page, including empty EOF, without emitting. */
        last = (pgwt_waits_optional){true, 999};more = true;
        rc = pgwt_life_observations(life, after, 0, &sink, &last, &more);
        HOOK_REQUIRE(!rc && !last.present && !last.value && paged.count == before &&
                     more == (before < full.count), "P6.page-zero-limit");
        if (!more) break;
        rc = pgwt_life_observations(life, after, 3, &sink, &last, &more);
        HOOK_REQUIRE(!rc && last.present && last.value > after && last.value == paged.previous &&
                     paged.count - before <= 3, "P6.page-cursor");
        after = last.value;
        if (!more) break;
    }
    HOOK_REQUIRE(paged.count == full.count && hooks_bytes_equal(&expected, &pages), "P6.page-concatenation");
    uint64_t before = paged.count;
    last = (pgwt_waits_optional){true, 999};more = true;
    rc = pgwt_life_observations(life, UINT64_MAX, SIZE_MAX, &sink, &last, &more);
    HOOK_REQUIRE(!rc && !last.present && !last.value && !more && paged.count == before, "P6.page-max-id");
    /* Both early and late sink refusals must clear both output parameters. */
    for (unsigned fail_at = 1; fail_at <= 3; fail_at += 2) {
        hooks_page failed = {0};failed.failure = -5;failed.fail_at = fail_at;sink.ctx = &failed;
        last = (pgwt_waits_optional){true, 999};more = true;
        rc = pgwt_life_observations(life, 0, SIZE_MAX, &sink, &last, &more);
        HOOK_REQUIRE(rc == -5 && failed.count == fail_at && !last.present && !last.value && !more,
                     "P6.page-error-reset");
    }
    /* Checked-call cleanup can fail after all callbacks succeeded. */
    hooks_page drained = {0};sink.ctx = &drained;
    memset(life_io_calls, 0, sizeof(life_io_calls));
    life_io_kind = 6;life_io_at = 0;life_io_code = -5;
    last = (pgwt_waits_optional){true, 999};more = true;
    rc = pgwt_life_observations(life, 0, 3, &sink, &last, &more);
    life_io_kind = 8;
    HOOK_REQUIRE(rc == -5 && drained.count == 3 && life_io_calls[6] &&
                 !last.present && !last.value && !more, "P6.page-release-error-reset");
    for (unsigned invalid = 0; invalid < 5; ++invalid) {
        hooks_page unused = {0};sink = (pgwt_waits_sink){&unused, invalid == 2 ? NULL : hooks_page_emit};
        last = (pgwt_waits_optional){true, 999};more = true;
        rc = pgwt_life_observations(invalid == 0 ? NULL : life, 0, 3, invalid == 1 ? NULL : &sink,
                                    invalid == 3 ? NULL : &last, invalid == 4 ? NULL : &more);
        HOOK_REQUIRE(rc == -4 && !unused.count && (invalid == 3 || (!last.present && !last.value)) &&
                     (invalid == 4 || !more), "P6.page-invalid-reset");
    }
    buffer_free(&pages);buffer_free(&single);buffer_free(&expected);
    return hooks_failed;
}
static int p6_build_hooks(const char *directory)
{
    (void)hooks_event;(void)hooks_scopes;
    int rc = pgwt_p6_build_hooks_disk(directory);
    if (rc) return rc;
    accountant account = {0};account.limit = 1073741824;account.alloc_at = SIZE_MAX;account.code = -5;
    for (unsigned i = 0; i < 6; ++i) account.fail[i] = UINT64_MAX;
    pgwt_waits_memory memory = {&account, accounted_alloc, accounted_release};
    pgwt_life_config config = {memory, directory, 4096, 8};
    p6_concurrent_input fixture;p6_concurrent_input_init(&fixture, 0);
    fixture.n = 12;fixture.lifetime.observation_count = fixture.n;
    fixture.cut.h.value = 3 * fixture.n;
    fixture.records[fixture.n].ts = fixture.cut.W + 2;
    fixture.records[fixture.n].end = fixture.cut.W + 3;
    raw_cursor raw = {0};raw.memory = memory;raw.records = fixture.records;raw.n = fixture.n;raw.input = fixture.input;
    pgwt_waits_cursor source = {&raw, raw_rewind, raw_next};
    pgwt_life *empty = NULL, *life = NULL;
    rc = pgwt_life_open(&config, &fixture.input, &empty);
    if (!rc) rc = pgwt_life_rebuild(empty, &source, &fixture.cut, &life);
    int closed = pgwt_life_close(empty);if (!rc) rc = closed;
    if (!rc) rc = hooks_pages(life, memory);
    if (!rc) rc = p6_concurrent_append(&life, &fixture);
    if (!rc) rc = hooks_pages(life, memory);
    closed = pgwt_life_close(life);if (!rc) rc = closed;
    HOOK_REQUIRE(!account.used && !account.bad_release, "P6.page-cleanup");
    if (!rc) rc = hooks_failed;
    if (!rc) puts("BUILD_HOOKS P6 PASS initial_and_COW_pages=equal_full_replay");
    return rc;
}
