/* Reuse the read-only P3 wire transport, charged test accountant, complete
 * representation inspector and batch driver. Its renamed entry also keeps
 * every baseline-only helper reachable under strict unused-function checks. */
#define main pgwt_p3_baseline_main
#include "../pipeline_p3/driver.c"
#undef main
extern int pgwt_life_compare_audit(const pgwt_life *, const pgwt_life *, pgwt_life_comparison *);
extern int pgwt_life_sparse_check(const pgwt_life_config *, uint64_t *);

static uint64_t life_work[7];
static bool p6_fast;
static bool p6_range_evidence;
static size_t p6_limit_used;
static int p6_accounted_alloc(void *ctx, size_t n, void **out)
{
    accountant *account = ctx;
    size_t before = account->used;
    int rc = accounted_alloc(ctx, n, out);
    if (rc == -1) p6_limit_used = before;
    return rc;
}
static uint64_t life_io_calls[8], life_io_at = UINT64_MAX;
static unsigned life_io_kind = 8;
static int life_io_code = -3;
int pgwt_life_test_io(unsigned kind)
{
    if (kind >= 8) return -4;
    uint64_t call = life_io_calls[kind]++;
    return kind == life_io_kind && call == life_io_at ? life_io_code : 0;
}
void pgwt_life_test_work(unsigned kind, uint64_t n)
{
    if (kind < 7) life_work[kind] += n;
}
static int p6_w_emit(void *ctx, pgwt_waits_action action, const pgwt_waits_observation *o)
{
    session *s = ctx;
    if (action != PGWT_WAITS_UPSERT) return -4;
    pgwt_a_item item = {0};
    item.tag = PGWT_A_OBSERVATION;
    item.id = s->tag_counts[PGWT_A_OBSERVATION];
    item.value.observation = *o;
    return session_emit(s, &item);
}
static int p6_nothing(void *ctx, const pgwt_a_item *item)
{
    uint64_t *n = ctx;
    if (item->tag == PGWT_A_OBSERVATION) ++*n;
    return 0;
}
typedef struct {
    session *destination;
    pgwt_a_window window;
    uint64_t b, last[10];
    bool seen[10];
    unsigned tag;
} p6_range_sink;
static int p6_range_emit(void *ctx, const pgwt_a_item *item)
{
    p6_range_sink *s = ctx;
    unsigned tag = (unsigned)item->tag;
    if (tag > 9 || tag < s->tag || (s->seen[tag] && item->id <= s->last[tag])) return -4;
    s->tag = tag;
    s->seen[tag] = true;
    s->last[tag] = item->id;
    if (tag == PGWT_A_SEGMENT && !(item->value.segment.s < s->window.r && item->value.segment.e > s->window.l)) return -4;
    if (tag == PGWT_A_COUNT && !(s->window.l <= item->value.count.stamp &&
        item->value.count.stamp < s->window.r && item->value.count.stamp <= s->b)) return -4;
    /* P3's test-only tape requires dense IDs. Validate the original stable
     * IDs above, then renumber this query-only staging copy for that adapter. */
    pgwt_a_item copy = *item;
    copy.id = s->destination->tag_counts[tag];
    return session_emit(s->destination, &copy);
}
typedef struct { adapter *owner; session *destination; const void *token; } p6_identity_sink;
static int p6_identity_emit(void *ctx, const pgwt_a_item *item)
{
    p6_identity_sink *s = ctx;
    if (item->tag == PGWT_A_LIFE && item->value.life.input.source_token != s->token) s->owner->identity = false;
    return session_emit(s->destination, item);
}
static int p6_empty_rewind(void *ctx)
{
    (void)ctx;
    return 0;
}
static int p6_empty_next(void *ctx, pgwt_stream_record *record, uint64_t *ordinal, bool *eof)
{
    (void)ctx;
    (void)record;
    (void)ordinal;
    *eof = true;
    return 0;
}
/* Each lifetime is genuinely opened/rebuilt/projected/replayed/closed. The
 * extra P3 session is test output staging, not retained production memory. */
static int p6_prepare(adapter *a, const pgwt_stream_result *stream,
                      const pgwt_a_window *windows, size_t nw, const char *name)
{
    pgwt_accounting_memory memory = a->raw.memory;
    a->identity = true;
    a->raw.w_unchanged = true;
    if (stream->reason != PGWT_STREAM_VALID) return 0;
    raw_cursor *raw = &a->raw;
    raw->records = stream->run_records;
    raw->n = stream->run_record_count;
    pgwt_waits_cursor cursor = {raw, raw_rewind, raw_next};
    int rc = pgwt_accounting_wake(&cursor, &memory, &a->wake);
    if (rc) return rc;
    uint64_t stop = 0;
    for (size_t i = 0; i < stream->run_record_count; ++i) {
        if (stream->run_records[i].kind == 78) stop = stream->run_records[i].ts;
    }
    for (size_t i = 0; i < stream->lifetime_count; ++i) {
        const pgwt_stream_lifetime *sl = &stream->lifetimes[i];
        pgwt_waits_input in = {PGWT_STREAM_VALID, stream, true, sl->pid, sl->lifetime_index,
                              stop, {sl->has_exit, sl->exit_stamp}};
        uint64_t b = sl->has_exit && sl->exit_stamp < stop ? sl->exit_stamp : stop;
        pgwt_life_cut cut = {stop, b, {false, 0}, {false, 0}, in.exit_stamp, false};
        pgwt_life_config config = {memory, ".", 65536, 8};
        pgwt_life *empty = NULL, *built = NULL;
        session single;
        memset(&single, 0, sizeof(single));
        raw->input = in;
        raw->records = sl->observations;
        raw->n = sl->observation_count;
        rc = pgwt_life_open(&config, &in, &empty);
        if (!rc) rc = pgwt_life_rebuild(empty, &cursor, &cut, &built);
        /* Two shared generations survive closing both predecessor handles.
         * Their complete output below is checked against the independent
         * anchors and old batch driver, not just against each other. */
        pgwt_waits_cursor no_delta = {NULL, p6_empty_rewind, p6_empty_next};
        for (unsigned generation = 0; generation < 2 && !rc; ++generation) {
            pgwt_life *shared = NULL;
            pgwt_life_step step = PGWT_LIFE_NEEDS_BATCH;
            cut.Sc = (pgwt_waits_optional){true, stop};
            rc = pgwt_life_resume(built, &no_delta, &cut, &shared, &step);
            if (!rc && (step != PGWT_LIFE_READY || !shared)) rc = -4;
            if (!rc) rc = pgwt_life_close(built);
            if (!rc) built = shared;
            else (void)pgwt_life_close(shared);
        }
        if (!rc) rc = session_open(&single, memory, stream);
        pgwt_a_sink local_sink = {&single, session_emit};
        if (!rc) rc = pgwt_life_replay(built, &local_sink);
        p6_identity_sink identity_sink = {a, &a->prepared, stream};
        pgwt_a_sink all_sink = {&identity_sink, p6_identity_emit};
        if (!rc) rc = pgwt_life_replay(built, &all_sink);
        /* The trusted empty generation survives successful replacement. */
        uint64_t old_observations = 0;
        pgwt_a_sink old_sink = {&old_observations, p6_nothing};
        if (!rc) rc = pgwt_life_replay(empty, &old_sink);
        if (!rc && old_observations) rc = -4;
        for (size_t w = 0; w < nw && !rc; ++w) {
            buffer projected = {0}, oracle = {0};
            projected.memory = oracle.memory = memory;
            pgwt_life_query q = {windows[w], a->wake, name, w};
            pgwt_a_json pj = {&projected, json_write}, oj = {&oracle, json_write};
            pgwt_a_cursor ac = {&single, session_rewind, session_next};
            uint64_t before = life_work[3];
            rc = pgwt_life_project(built, &q, NULL, &pj);
            if (!rc && life_work[3] != before) rc = -4;
            if (!rc) rc = pgwt_accounting_query(PGWT_STREAM_VALID, &q.wake, &ac, q.window,
                                                 name, w, &memory, &oj);
            if (!rc && (projected.n != oracle.n || memcmp(projected.p, oracle.p, oracle.n))) rc = -4;
            if (!rc && q.window.valid && q.window.l < q.window.r) {
                session ranged;
                memset(&ranged, 0, sizeof(ranged));
                rc = session_open(&ranged, memory, stream);
                p6_range_sink rs;
                memset(&rs, 0, sizeof(rs));
                rs.destination = &ranged;
                rs.window = q.window;
                rs.b = b;
                pgwt_a_sink range_sink = {&rs, p6_range_emit};
                if (!rc) rc = pgwt_life_replay_range(built, q.window, &range_sink);
                if (!rc && (ranged.tag_counts[PGWT_A_LIFE] != single.tag_counts[PGWT_A_LIFE] ||
                    ranged.tag_counts[PGWT_A_ROW] != single.tag_counts[PGWT_A_ROW] ||
                    ranged.tag_counts[PGWT_A_QUALIFICATION] != single.tag_counts[PGWT_A_QUALIFICATION])) rc = -4;
                pgwt_a_cursor range_cursor = {&ranged, session_rewind, session_next};
                buffer range_output = {0};
                range_output.memory = memory;
                pgwt_a_json rj = {&range_output, json_write};
                if (!rc) rc = pgwt_accounting_query(PGWT_STREAM_VALID, &q.wake, &range_cursor, q.window,
                                                     name, w, &memory, &rj);
                if (!rc && (range_output.n != oracle.n || memcmp(range_output.p, oracle.p, oracle.n))) rc = -4;
                buffer_free(&range_output);
                int closed = session_close(&ranged);
                if (!rc) rc = closed;
            }
            buffer_free(&projected);
            buffer_free(&oracle);
            /* Repeat without append; request complete W observations too. */
            projected.memory = memory;
            session wcopy;
            memset(&wcopy, 0, sizeof(wcopy));
            if (!rc) rc = session_open(&wcopy, memory, stream);
            pgwt_waits_sink ws = {&wcopy, p6_w_emit};
            if (!rc) rc = pgwt_life_project(built, &q, &ws, &pj);
            if (!rc && wcopy.tag_counts[PGWT_A_OBSERVATION] != single.tag_counts[PGWT_A_OBSERVATION]) rc = -4;
            int closed = session_close(&wcopy);
            if (!rc) rc = closed;
            buffer_free(&projected);
        }
        int closed = session_close(&single);
        if (!rc) rc = closed;
        closed = pgwt_life_close(built);
        if (!rc) rc = closed;
        closed = pgwt_life_close(empty);
        if (!rc) rc = closed;
        if (rc) return rc;
    }
    return 0;
}
static int p6_empty_a_next(void *ctx, pgwt_a_item *item, bool *eof)
{
    (void)ctx;
    (void)item;
    *eof = true;
    return 0;
}
/* Ordinary W/A test transport joins the lifetime arrays of real project
 * results. The four public batch APIs still supply the independent baseline;
 * the normal driver also runs all deep representation/range differentials. */
static int p6_fast_evaluate(adapter *a, const pgwt_stream_result *stream,
                             const pgwt_a_window *windows, size_t nw, const char *name)
{
    typedef struct { buffer output; size_t prefix; bool first; } window_output;
    pgwt_waits_memory memory = a->raw.memory;
    window_output *parts = NULL;
    if (nw > SIZE_MAX / sizeof(*parts)) return -4;
    int rc = memory.alloc(memory.ctx, nw * sizeof(*parts), (void **)&parts);
    if (!rc && !parts) rc = -2;
    if (!rc) memset(parts, 0, nw * sizeof(*parts));
    a->identity = a->raw.w_unchanged = true;
    raw_cursor *raw = &a->raw;
    raw->records = stream->run_records;
    raw->n = stream->run_record_count;
    pgwt_waits_cursor source = {raw, raw_rewind, raw_next};
    if (!rc && stream->reason == PGWT_STREAM_VALID) rc = pgwt_accounting_wake(&source, &memory, &a->wake);
    pgwt_a_cursor empty = {NULL, p6_empty_rewind, p6_empty_a_next};
    for (size_t w = 0; w < nw && !rc; ++w) {
        parts[w].output.memory = memory;
        parts[w].first = true;
        pgwt_a_json json = {&parts[w].output, json_write};
        rc = pgwt_accounting_query(stream->reason, &a->wake, &empty, windows[w], name, w, &memory, &json);
        if (!rc) {
            buffer *output = &parts[w].output;
            if (output->n < 2 || strcmp((const char *)output->p + output->n - 2, "]}")) rc = -4;
            else {
                output->n -= 2;
                output->p[output->n] = 0;
                parts[w].prefix = output->n;
            }
        }
    }
    uint64_t stop = 0;
    for (size_t i = 0; i < stream->run_record_count; ++i) {
        if (stream->run_records[i].kind == 78) stop = stream->run_records[i].ts;
    }
    for (size_t i = 0; stream->reason == PGWT_STREAM_VALID && i < stream->lifetime_count && !rc; ++i) {
        const pgwt_stream_lifetime *sl = &stream->lifetimes[i];
        pgwt_waits_input in = {PGWT_STREAM_VALID, stream, true, sl->pid, sl->lifetime_index,
                              stop, {sl->has_exit, sl->exit_stamp}};
        uint64_t b = sl->has_exit && sl->exit_stamp < stop ? sl->exit_stamp : stop;
        pgwt_life_cut cut = {stop, b, {false, 0}, {false, 0}, in.exit_stamp, true};
        pgwt_life_config config = {memory, ".", 65536, 8};
        raw->input = in;
        raw->records = sl->observations;
        raw->n = sl->observation_count;
        pgwt_life *opened = NULL, *built = NULL;
        rc = pgwt_life_open(&config, &in, &opened);
        if (!rc) rc = pgwt_life_rebuild(opened, &source, &cut, &built);
        p6_identity_sink identity = {a, &a->prepared, stream};
        pgwt_a_sink replay = {&identity, p6_identity_emit};
        if (!rc) rc = pgwt_life_replay(built, &replay);
        for (size_t w = 0; w < nw && !rc; ++w) {
            buffer single = {0};
            single.memory = memory;
            pgwt_a_json json = {&single, json_write};
            pgwt_life_query q = {windows[w], a->wake, name, w};
            rc = pgwt_life_project(built, &q, NULL, &json);
            if (!rc) {
                const char marker[] = "\"lifetimes\":[";
                const unsigned char *body = (const unsigned char *)strstr((const char *)single.p, marker);
                if (!body || single.n < 2 || strcmp((const char *)single.p + single.n - 2, "]}")) rc = -4;
                else {
                    body += sizeof(marker) - 1;
                    size_t prefix = (size_t)(body - single.p);
                    if (prefix != parts[w].prefix || memcmp(single.p, parts[w].output.p, prefix)) rc = -4;
                    else if (single.n - 2 > prefix) {
                        if (!parts[w].first) rc = literal(&parts[w].output, ",");
                        parts[w].first = false;
                        if (!rc) rc = bytes(&parts[w].output, body, single.n - 2 - prefix);
                    }
                }
            }
            buffer_free(&single);
        }
        int closed = pgwt_life_close(built);
        if (!rc) rc = closed;
        closed = pgwt_life_close(opened);
        if (!rc) rc = closed;
    }
    if (!rc) rc = literal(&a->output, "[");
    for (size_t w = 0; w < nw && !rc; ++w) {
        rc = literal(&parts[w].output, "]}");
        if (!rc && w) rc = literal(&a->output, ",");
        if (!rc) rc = bytes(&a->output, parts[w].output.p, parts[w].output.n);
    }
    if (!rc) rc = literal(&a->output, "]");
    if (parts) {
        for (size_t w = 0; w < nw; ++w) buffer_free(&parts[w].output);
        memory.release(memory.ctx, parts, nw * sizeof(*parts));
    }
    return rc;
}
static int p6_evaluate(adapter *a, const pgwt_stream_result *stream,
                        const pgwt_a_window *windows, size_t nw, const char *name)
{
    if (p6_fast) return p6_fast_evaluate(a, stream, windows, nw, name);
    int rc = p6_prepare(a, stream, windows, nw, name);
    pgwt_a_cursor cursor = {&a->prepared, session_rewind, session_next};
    pgwt_a_json json = {&a->output, json_write};
    if (!rc) rc = literal(&a->output, "[");
    for (size_t w = 0; w < nw && !rc; ++w) {
        if (w) rc = literal(&a->output, ",");
        if (!rc) rc = pgwt_accounting_query(stream->reason, &a->wake, &cursor, windows[w],
                                            name, w, &a->raw.memory, &json);
    }
    if (!rc) rc = literal(&a->output, "]");
    return rc;
}

static void p6_print_counters(const uint64_t *values)
{
    fputc('[', stdout);
    for (unsigned i = 0; i < 7; ++i) printf("%s%" PRIu64, i ? "," : "", values[i]);
    fputc(']', stdout);
}
static int p6_scale(const char *text)
{
    char *end = NULL;
    unsigned long long parsed = strtoull(text, &end, 10);
    if (!end || *end || parsed < 100 || parsed > 1000000) return 2;
    size_t n = (size_t)parsed;
    pgwt_stream_record *records = calloc(n, sizeof(*records));
    if (!records) return 2;
    for (size_t i = 0; i < n; ++i) {
        records[i].kind = 20;
        records[i].pid = 7;
        records[i].seq = (uint32_t)(i + 1);
        records[i].flags = 16 | (i ? 0 : 8);
        records[i].ts = 3 * i + 2;
        records[i].end = records[i].ts + 1;
        records[i].val = UINT32_C(0x05000001);
    }
    pgwt_stream_lifetime sl = {7, 0, false, 0, records, n};
    pgwt_stream_record run[2] = {{0}, {0}};
    run[0].kind = 73;
    run[0].flags = 16;
    run[1].kind = 78;
    run[1].flags = 16;
    run[1].ts = run[1].end = run[1].pre1 = UINT64_C(60000000010) + 3 * n;
    pgwt_stream_result stream = {0};
    stream.lifetimes = &sl;
    stream.lifetime_count = 1;
    stream.run_records = run;
    stream.run_record_count = 2;
    accountant account = {0};
    account.limit = 1073741824;
    account.alloc_at = SIZE_MAX;
    account.code = -5;
    for (unsigned i = 0; i < 6; ++i) account.fail[i] = UINT64_MAX;
    pgwt_waits_memory memory = {&account, accounted_alloc, accounted_release};
    pgwt_life_config config = {memory, ".", 65536, 8};
    pgwt_waits_input in = {PGWT_STREAM_VALID, &stream, true, 7, 0, run[1].ts, {false, 0}};
    pgwt_life_cut cut = {run[1].ts, run[1].ts, {true, 3 * n}, {true, run[1].ts}, {false, 0}, false};
    raw_cursor raw = {0};
    raw.memory = memory;
    raw.records = records;
    raw.n = n;
    raw.input = in;
    pgwt_waits_cursor cursor = {&raw, raw_rewind, raw_next};
    pgwt_life *empty = NULL, *built = NULL;
    memset(life_work, 0, sizeof(life_work));
    int rc = pgwt_life_open(&config, &in, &empty);
    if (!rc) rc = pgwt_life_rebuild(empty, &cursor, &cut, &built);
    uint64_t rebuild_work[7];
    memcpy(rebuild_work, life_work, sizeof(life_work));
    int closed = pgwt_life_close(empty);
    if (!rc) rc = closed;
    size_t retained = account.used;
    size_t rebuild_peak = account.peak;
    account.peak = account.used;
    pgwt_life *shared = NULL;
    pgwt_waits_cursor no_delta = {NULL, p6_empty_rewind, p6_empty_next};
    pgwt_life_step resume_step = PGWT_LIFE_NEEDS_BATCH;
    memset(life_work, 0, sizeof(life_work));
    if (!rc) rc = pgwt_life_resume(built, &no_delta, &cut, &shared, &resume_step);
    if (!rc && (resume_step != PGWT_LIFE_READY || !shared)) rc = -4;
    uint64_t resume_work[7];
    memcpy(resume_work, life_work, sizeof(resume_work));
    size_t resume_retained = account.used, resume_peak = account.peak;
    buffer cumulative = {0}, trailing = {0};
    cumulative.memory = trailing.memory = memory;
    pgwt_a_json cj = {&cumulative, json_write}, tj = {&trailing, json_write};
    pgwt_life_query live_q = {{true, 0, cut.W}, {"zero", {true, 0}, false}, "scale-live", 0};
    memset(life_work, 0, sizeof(life_work));
    if (!rc) rc = pgwt_life_live_project(shared, &live_q, &cj, NULL);
    uint64_t cumulative_work[7];
    memcpy(cumulative_work, life_work, sizeof(cumulative_work));
    live_q.window.l = cut.W - UINT64_C(60000000000);
    memset(life_work, 0, sizeof(life_work));
    if (!rc) rc = pgwt_life_live_project(shared, &live_q, &tj, NULL);
    uint64_t trailing_work[7];
    memcpy(trailing_work, life_work, sizeof(trailing_work));
    pgwt_life *advanced = NULL;
    pgwt_life_cut advanced_cut = cut;
    ++advanced_cut.W;
    ++advanced_cut.b;
    memset(life_work, 0, sizeof(life_work));
    account.peak = account.used;
    if (!rc) rc = pgwt_life_resume(shared, &no_delta, &advanced_cut, &advanced, &resume_step);
    if (!rc && (resume_step != PGWT_LIFE_READY || !advanced)) rc = -4;
    pgwt_life_comparison comparison;
    if (!rc) rc = pgwt_life_compare(shared, advanced, &comparison);
    if (!rc && (!comparison.identity_equal || !comparison.preserved || comparison.first_direct_ordinal.present)) rc = -4;
    uint64_t advance_work[7];
    memcpy(advance_work, life_work, sizeof(advance_work));
    size_t advance_retained = account.used, advance_peak = account.peak;
    buffer advanced_cumulative = {0}, advanced_trailing = {0};
    advanced_cumulative.memory = advanced_trailing.memory = memory;
    pgwt_a_json acj = {&advanced_cumulative, json_write}, atj = {&advanced_trailing, json_write};
    live_q.window = (pgwt_a_window){true, 0, advanced_cut.W};
    if (!rc) rc = pgwt_life_live_project(advanced, &live_q, &acj, NULL);
    live_q.window.l = advanced_cut.W - UINT64_C(60000000000);
    if (!rc) rc = pgwt_life_live_project(advanced, &live_q, &atj, NULL);
    buffer projected = {0}, oracle = {0}, ranged = {0};
    projected.memory = oracle.memory = ranged.memory = memory;
    pgwt_a_window window = {true, n * 3 - 20, n * 3 - 10};
    pgwt_life_query q = {window, {"zero", {true, 0}, false}, "scale", 0};
    pgwt_a_json pj = {&projected, json_write};
    memset(life_work, 0, sizeof(life_work));
    if (!rc) rc = pgwt_life_project(built, &q, NULL, &pj);
    uint64_t projection_work[7];
    memcpy(projection_work, life_work, sizeof(life_work));
    session range_session;
    memset(&range_session, 0, sizeof(range_session));
    if (!rc) rc = session_open(&range_session, memory, &stream);
    p6_range_sink rs;
    memset(&rs, 0, sizeof(rs));
    rs.destination = &range_session;
    rs.window = window;
    rs.b = cut.b;
    pgwt_a_sink range_sink = {&rs, p6_range_emit};
    memset(life_work, 0, sizeof(life_work));
    if (!rc) rc = pgwt_life_replay_range(built, window, &range_sink);
    uint64_t range_work[7];
    memcpy(range_work, life_work, sizeof(life_work));
    pgwt_a_cursor range_cursor = {&range_session, session_rewind, session_next};
    pgwt_a_json rj = {&ranged, json_write};
    if (!rc) rc = pgwt_accounting_query(PGWT_STREAM_VALID, &q.wake, &range_cursor, window,
                                         "scale", 0, &memory, &rj);
    adapter *baseline = NULL;
    if (!rc) rc = memory.alloc(memory.ctx, sizeof(*baseline), (void **)&baseline);
    if (baseline) {
        memset(baseline, 0, sizeof(*baseline));
        baseline->raw.memory = baseline->output.memory = memory;
        if (!rc) rc = session_open(&baseline->prepared, memory, &stream);
        baseline->prepared.query_only = true;
        if (!rc) rc = prepare_stream(baseline, &stream);
        pgwt_a_cursor bc = {&baseline->prepared, session_rewind, session_next};
        pgwt_a_json oj = {&oracle, json_write};
        if (!rc) rc = pgwt_accounting_query(PGWT_STREAM_VALID, &q.wake, &bc, window,
                                             "scale", 0, &memory, &oj);
    }
    if (!rc && (projected.n != oracle.n || memcmp(projected.p, oracle.p, oracle.n) ||
        ranged.n != oracle.n || memcmp(ranged.p, oracle.p, oracle.n) || projection_work[3])) rc = -4;
    uint64_t hash = projected.p ? hash_bytes(1, projected.p, projected.n) : 0;
    size_t peak = rebuild_peak > account.peak ? rebuild_peak : account.peak;
    if (baseline) {
        closed = session_close(&baseline->prepared);
        if (!rc) rc = closed;
        buffer_free(&baseline->output);
        memory.release(memory.ctx, baseline, sizeof(*baseline));
    }
    closed = session_close(&range_session);
    if (!rc) rc = closed;
    buffer_free(&projected);
    buffer_free(&oracle);
    buffer_free(&ranged);
    closed = pgwt_life_close(advanced);
    if (!rc) rc = closed;
    closed = pgwt_life_close(shared);
    if (!rc) rc = closed;
    closed = pgwt_life_close(built);
    if (!rc) rc = closed;
    free(records);
    if (rc || account.bad_release) {
        buffer_free(&cumulative);
        buffer_free(&trailing);
        buffer_free(&advanced_cumulative);
        buffer_free(&advanced_trailing);
        fprintf(stderr, "P6_SCALE execution=%s used=%zu\n", execution(rc), account.used);
        return 2;
    }
    printf("{\"N\":%zu,\"retained\":%zu,\"peak\":%zu,\"hash\":%" PRIu64 ",\"project\":", n, retained, peak, hash);
    p6_print_counters(projection_work);
    fputs(",\"range\":", stdout);
    p6_print_counters(range_work);
    fputs(",\"rebuild\":", stdout);
    p6_print_counters(rebuild_work);
    printf(",\"resume_retained\":%zu,\"resume_peak\":%zu,\"resume\":", resume_retained, resume_peak);
    p6_print_counters(resume_work);
    fputs(",\"cumulative_work\":", stdout);
    p6_print_counters(cumulative_work);
    fputs(",\"trailing_work\":", stdout);
    p6_print_counters(trailing_work);
    fputs(",\"cumulative\":", stdout);
    fputs(cumulative.p ? (const char *)cumulative.p : "null", stdout);
    fputs(",\"trailing\":", stdout);
    fputs(trailing.p ? (const char *)trailing.p : "null", stdout);
    printf(",\"advance_retained\":%zu,\"advance_peak\":%zu,\"advance\":", advance_retained, advance_peak);
    p6_print_counters(advance_work);
    fputs(",\"advanced_cumulative\":", stdout);
    fputs(advanced_cumulative.p ? (const char *)advanced_cumulative.p : "null", stdout);
    fputs(",\"advanced_trailing\":", stdout);
    fputs(advanced_trailing.p ? (const char *)advanced_trailing.p : "null", stdout);
    buffer_free(&cumulative);
    buffer_free(&trailing);
    buffer_free(&advanced_cumulative);
    buffer_free(&advanced_trailing);
    if (account.used || account.bad_release) return 2;
    puts("}");
    return 0;
}

typedef struct {
    const pgwt_stream_record *ordered;
    size_t count, position, physical_count;
    const unsigned char *physical;
    const uint64_t *ordinals;
    unsigned char *used;
} p6_origin_cursor;
static void p6_decode_record(const unsigned char *bytes, pgwt_stream_record *r)
{
    memset(r, 0, sizeof(*r));
    r->ts = get64(bytes);
    r->end = get64(bytes + 8);
    r->pre0 = get64(bytes + 16);
    r->pre1 = get64(bytes + 24);
    r->slp0 = get64(bytes + 32);
    r->slp1 = get64(bytes + 40);
    r->pid = (uint32_t)bytes[48] | (uint32_t)bytes[49] << 8 | (uint32_t)bytes[50] << 16 | (uint32_t)bytes[51] << 24;
    r->val = (uint32_t)bytes[52] | (uint32_t)bytes[53] << 8 | (uint32_t)bytes[54] << 16 | (uint32_t)bytes[55] << 24;
    r->seq = (uint32_t)bytes[56] | (uint32_t)bytes[57] << 8 | (uint32_t)bytes[58] << 16 | (uint32_t)bytes[59] << 24;
    r->kind = (uint16_t)((unsigned)bytes[60] | (unsigned)bytes[61] << 8);
    r->flags = (uint16_t)((unsigned)bytes[62] | (unsigned)bytes[63] << 8);
}
static int p6_origin_rewind(void *ctx)
{
    p6_origin_cursor *c = ctx;
    c->position = 0;
    if (c->physical_count) memset(c->used, 0, c->physical_count);
    return 0;
}
static int p6_origin_next(void *ctx, pgwt_stream_record *r, uint64_t *ordinal, bool *eof)
{
    p6_origin_cursor *c = ctx;
    *eof = c->position == c->count;
    if (*eof) return 0;
    *r = c->ordered[c->position++];
    for (size_t i = 0; i < c->physical_count; ++i) {
        if (c->used[i]) continue;
        pgwt_stream_record actual;
        p6_decode_record(c->physical + 64 * i, &actual);
        if (!memcmp(r, &actual, sizeof(*r))) {
            c->used[i] = 1;
            *ordinal = c->ordinals[i];
            return 0;
        }
    }
    return -4;
}
/* Small comparison fixtures retain physical global ordinals explicitly.
 * Fixture decoding/lookup is outside the engine and its measured work. */
static int p6_read_life(pgwt_waits_memory memory, const void *token,
                         uint32_t pid, uint64_t index, pgwt_life **out)
{
    *out = NULL;
    unsigned char header[56];
    if (fread(header, 1, sizeof(header), stdin) != sizeof(header)) return -3;
    uint64_t fields[7];
    for (unsigned i = 0; i < 7; ++i) fields[i] = get64(header + 8 * i);
    uint64_t length = fields[6];
    if (length % 64 || length > SIZE_MAX || fields[1] > 1 || fields[3] > 1 || fields[5] > 1) return -4;
    size_t nr = (size_t)length / 64;
    if (nr > SIZE_MAX / sizeof(uint64_t)) return -4;
    unsigned char *raw = length ? malloc((size_t)length) : NULL;
    uint64_t *ordinals = nr ? malloc(nr * sizeof(*ordinals)) : NULL;
    unsigned char *used = nr ? malloc(nr) : NULL;
    if (length && (!raw || !ordinals || !used)) {
        free(raw);
        free(ordinals);
        free(used);
        return -2;
    }
    int rc = 0;
    if (length && fread(raw, 1, (size_t)length, stdin) != length) rc = -3;
    for (size_t i = 0; i < nr && !rc; ++i) {
        unsigned char bytes[8];
        if (fread(bytes, 1, sizeof(bytes), stdin) != sizeof(bytes)) rc = -3;
        else ordinals[i] = get64(bytes);
    }
    pgwt_stream_result stream;
    memset(&stream, 0, sizeof(stream));
    if (!rc && pgwt_stream_validate(raw, (size_t)length,
        (pgwt_stream_writer){PGWT_STREAM_CLOSE_OK, true, 0}, &stream)) rc = -2;
    if (!rc && stream.reason != PGWT_STREAM_VALID) rc = -4;
    const pgwt_stream_lifetime *selected = NULL;
    for (size_t i = 0; i < stream.lifetime_count && !rc; ++i) {
        if (stream.lifetimes[i].pid == pid && stream.lifetimes[i].lifetime_index == index) selected = &stream.lifetimes[i];
    }
    pgwt_waits_input in = {PGWT_STREAM_VALID, token, selected != NULL, pid, index, fields[0], {false, 0}};
    if (selected) in.exit_stamp = (pgwt_waits_optional){selected->has_exit, selected->exit_stamp};
    uint64_t b = in.exit_stamp.present && in.exit_stamp.value < in.stop ? in.exit_stamp.value : in.stop;
    pgwt_life_cut cut = {fields[0], b, {fields[1] != 0, fields[2]},
                        {fields[3] != 0, fields[4]}, in.exit_stamp, fields[5] != 0};
    pgwt_life_config config = {memory, ".", 65536, 8};
    p6_origin_cursor source;
    memset(&source, 0, sizeof(source));
    source.ordered = selected ? selected->observations : NULL;
    source.count = selected ? selected->observation_count : 0;
    source.physical_count = nr;
    source.physical = raw;
    source.ordinals = ordinals;
    source.used = used;
    pgwt_waits_cursor cursor = {&source, p6_origin_rewind, p6_origin_next};
    pgwt_life *empty = NULL;
    if (!rc) rc = pgwt_life_open(&config, &in, &empty);
    if (!rc) rc = pgwt_life_rebuild(empty, &cursor, &cut, out);
    int closed = pgwt_life_close(empty);
    if (!rc) rc = closed;
    pgwt_stream_result_free(&stream);
    free(raw);
    free(ordinals);
    free(used);
    return rc;
}
static int p6_comparison_driver(void)
{
    for (;;) {
        unsigned char header[16];
        size_t got = fread(header, 1, sizeof(header), stdin);
        if (!got && feof(stdin)) return 0;
        if (got != sizeof(header) || get64(header) > UINT32_MAX) return 2;
        accountant account = {0};
        account.limit = 1073741824;
        account.alloc_at = SIZE_MAX;
        account.code = -5;
        for (unsigned i = 0; i < 6; ++i) account.fail[i] = UINT64_MAX;
        pgwt_waits_memory memory = {&account, accounted_alloc, accounted_release};
        pgwt_life *old = NULL, *now = NULL;
        int identity_token = 0;
        int rc = p6_read_life(memory, &identity_token, (uint32_t)get64(header), get64(header + 8), &old);
        if (!rc) rc = p6_read_life(memory, &identity_token, (uint32_t)get64(header), get64(header + 8), &now);
        memset(life_work, 0, sizeof(life_work));
        pgwt_life_comparison comparison;
        memset(&comparison, 0, sizeof(comparison));
        if (!rc) rc = pgwt_life_compare(old, now, &comparison);
        uint64_t work[7];
        memcpy(work, life_work, sizeof(work));
        int closed = pgwt_life_close(old);
        if (!rc) rc = closed;
        closed = pgwt_life_close(now);
        if (!rc) rc = closed;
        if (rc || account.used || account.bad_release) {
            fprintf(stderr, "COMPARE execution=%s used=%zu\n", execution(rc), account.used);
            return 2;
        }
        printf("{\"identity_equal\":%s,\"preserved\":%s,\"first_direct_ordinal\":",
               comparison.identity_equal ? "true" : "false", comparison.preserved ? "true" : "false");
        if (comparison.first_direct_ordinal.present) printf("%" PRIu64, comparison.first_direct_ordinal.value);
        else fputs("null", stdout);
        printf(",\"used\":%zu,\"peak\":%zu,\"work\":", account.used, account.peak);
        p6_print_counters(work);
        puts("}");
    }
}

typedef struct {
    unsigned char *raw, *used;
    uint64_t *ordinals;
    pgwt_stream_result stream;
    p6_origin_cursor source;
    pgwt_waits_input input;
    pgwt_life_cut cut;
} p6_w_fixture;
static void p6_w_fixture_free(p6_w_fixture *f)
{
    pgwt_stream_result_free(&f->stream);
    free(f->raw);
    free(f->used);
    free(f->ordinals);
    memset(f, 0, sizeof(*f));
}
static int p6_w_fixture_read(p6_w_fixture *f, uint32_t pid, uint64_t index, const void *token)
{
    memset(f, 0, sizeof(*f));
    unsigned char header[56];
    if (fread(header, 1, sizeof(header), stdin) != sizeof(header)) return -3;
    uint64_t fields[7];
    for (unsigned i = 0; i < 7; ++i) fields[i] = get64(header + 8 * i);
    uint64_t length = fields[6];
    if (length % 64 || length > SIZE_MAX || fields[1] > 1 || fields[3] > 1 || fields[5] > 1) return -4;
    size_t nr = (size_t)length / 64;
    if (nr > SIZE_MAX / sizeof(uint64_t)) return -4;
    f->raw = length ? malloc((size_t)length) : NULL;
    f->used = nr ? malloc(nr) : NULL;
    f->ordinals = nr ? malloc(nr * sizeof(*f->ordinals)) : NULL;
    if (length && (!f->raw || !f->used || !f->ordinals)) return -2;
    if (length && fread(f->raw, 1, (size_t)length, stdin) != length) return -3;
    for (size_t i = 0; i < nr; ++i) {
        unsigned char bytes[8];
        if (fread(bytes, 1, sizeof(bytes), stdin) != sizeof(bytes)) return -3;
        f->ordinals[i] = get64(bytes);
    }
    if (pgwt_stream_validate(f->raw, (size_t)length,
        (pgwt_stream_writer){PGWT_STREAM_CLOSE_OK, true, 0}, &f->stream)) return -2;
    if (f->stream.reason != PGWT_STREAM_VALID) return -4;
    const pgwt_stream_lifetime *selected = NULL;
    for (size_t i = 0; i < f->stream.lifetime_count; ++i) {
        if (f->stream.lifetimes[i].pid == pid && f->stream.lifetimes[i].lifetime_index == index) selected = &f->stream.lifetimes[i];
    }
    if (!selected) return -4;
    f->input = (pgwt_waits_input){PGWT_STREAM_VALID, token, true, pid, index, fields[0],
                               {selected->has_exit, selected->exit_stamp}};
    uint64_t b = selected->has_exit && selected->exit_stamp < fields[0] ? selected->exit_stamp : fields[0];
    f->cut = (pgwt_life_cut){fields[0], b, {fields[1] != 0, fields[2]},
                           {fields[3] != 0, fields[4]}, f->input.exit_stamp, fields[5] != 0};
    f->source.ordered = selected->observations;
    f->source.count = selected->observation_count;
    f->source.physical_count = nr;
    f->source.physical = f->raw;
    f->source.ordinals = f->ordinals;
    f->source.used = f->used;
    return 0;
}
static int p6_w_projection(pgwt_waits_machine *machine, session *destination, const void *token)
{
    pgwt_waits_sink sink = {destination, p6_w_emit};
    pgwt_waits_result result;
    int rc = pgwt_waits_machine_project(machine, &sink, &result);
    if (!rc && (result.verdict != PGWT_STREAM_VALID || result.source_token != token)) rc = -4;
    return rc;
}
static int p6_selected_delta(const p6_w_fixture *old, const p6_w_fixture *next,
                              p6_origin_cursor *delta, pgwt_stream_record **storage)
{
    *storage = NULL;
    uint64_t *ordinals = old->source.count ? malloc(old->source.count * sizeof(*ordinals)) : NULL;
    pgwt_stream_record *records = next->source.count ? malloc(next->source.count * sizeof(*records)) : NULL;
    if ((old->source.count && !ordinals) || (next->source.count && !records)) {
        free(ordinals);
        free(records);
        return -2;
    }
    p6_origin_cursor before = old->source, after = next->source;
    int rc = p6_origin_rewind(&before);
    for (size_t i = 0; i < before.count && !rc; ++i) {
        pgwt_stream_record record;
        bool eof;
        rc = p6_origin_next(&before, &record, &ordinals[i], &eof);
        if (!rc && eof) rc = -4;
    }
    size_t selected = 0;
    if (!rc) rc = p6_origin_rewind(&after);
    for (size_t i = 0; i < after.count && !rc; ++i) {
        pgwt_stream_record record;
        uint64_t ordinal;
        bool eof, found = false;
        rc = p6_origin_next(&after, &record, &ordinal, &eof);
        if (!rc && eof) rc = -4;
        for (size_t j = 0; j < before.count && !rc; ++j) {
            if (ordinals[j] == ordinal) found = true;
        }
        if (!rc && !found) records[selected++] = record;
    }
    free(ordinals);
    if (rc) {
        free(records);
        return rc;
    }
    *delta = next->source;
    delta->ordered = records;
    delta->count = selected;
    *storage = records;
    return 0;
}
static int p6_w_history(void)
{
    for (;;) {
        unsigned char header[24];
        size_t got = fread(header, 1, sizeof(header), stdin);
        if (!got && feof(stdin)) return 0;
        if (got != sizeof(header) || get64(header) > UINT32_MAX || get64(header + 16) < 2 || get64(header + 16) > 32) return 2;
        uint32_t pid = (uint32_t)get64(header);
        uint64_t index = get64(header + 8), states = get64(header + 16);
        accountant account = {0};
        account.limit = 1073741824;
        account.alloc_at = SIZE_MAX;
        account.code = -5;
        for (unsigned i = 0; i < 6; ++i) account.fail[i] = UINT64_MAX;
        pgwt_waits_memory memory = {&account, accounted_alloc, accounted_release};
        pgwt_life_config config = {memory, ".", 65536, 8};
        int token = 0;
        p6_w_fixture old;
        memset(&old, 0, sizeof(old));
        int rc = p6_w_fixture_read(&old, pid, index, &token);
        pgwt_waits_machine *trusted = NULL;
        pgwt_waits_cursor full = {&old.source, p6_origin_rewind, p6_origin_next};
        if (!rc) rc = pgwt_waits_machine_rebuild(&config, &old.input, &full, &old.cut, &trusted);
        uint64_t ready = 0, batch = 0;
        fputs("{\"steps\":[", stdout);
        for (uint64_t state = 1; state < states && !rc; ++state) {
            p6_w_fixture next;
            memset(&next, 0, sizeof(next));
            rc = p6_w_fixture_read(&next, pid, index, &token);
            session before, after, actual, oracle;
            memset(&before, 0, sizeof(before));
            memset(&after, 0, sizeof(after));
            memset(&actual, 0, sizeof(actual));
            memset(&oracle, 0, sizeof(oracle));
            if (!rc) rc = session_open(&before, memory, &token);
            if (!rc) rc = session_open(&after, memory, &token);
            if (!rc) rc = session_open(&actual, memory, &token);
            if (!rc) rc = session_open(&oracle, memory, &token);
            if (!rc) rc = p6_w_projection(trusted, &before, &token);
            p6_origin_cursor delta;
            memset(&delta, 0, sizeof(delta));
            pgwt_stream_record *delta_records = NULL;
            if (!rc) rc = p6_selected_delta(&old, &next, &delta, &delta_records);
            pgwt_waits_cursor cursor = {&delta, p6_origin_rewind, p6_origin_next};
            pgwt_waits_machine *candidate = NULL;
            pgwt_life_step step = PGWT_LIFE_NEEDS_BATCH;
            memset(life_work, 0, sizeof(life_work));
            size_t baseline = account.used;
            if (!rc) rc = pgwt_waits_machine_resume(trusted, &cursor, &next.cut, &candidate, &step);
            size_t retained = account.used - baseline;
            uint64_t append_work[7];
            memcpy(append_work, life_work, sizeof(life_work));
            if (!rc && step == PGWT_LIFE_NEEDS_BATCH && candidate) rc = -4;
            if (!rc && step == PGWT_LIFE_READY && !candidate) rc = -4;
            free(delta_records);
            full.ctx = &next.source;
            if (!rc && step == PGWT_LIFE_NEEDS_BATCH) {
                ++batch;
                rc = pgwt_waits_machine_rebuild(&config, &next.input, &full, &next.cut, &candidate);
            } else if (!rc) ++ready;
            if (!rc) rc = p6_w_projection(trusted, &after, &token);
            if (!rc) rc = p6_w_projection(candidate, &actual, &token);
            pgwt_waits_sink oracle_sink = {&oracle, p6_w_emit};
            pgwt_waits_result result;
            if (!rc) rc = pgwt_waits_evaluate(&next.input, &full, &memory, &oracle_sink, &result);
            if (!rc && (result.verdict != PGWT_STREAM_VALID || result.source_token != &token)) rc = -4;
            if (!rc) {
                if (state > 1) fputc(',', stdout);
                printf("{\"route\":\"%s\",\"retained_addition\":%zu,\"work\":", step == PGWT_LIFE_READY ? "READY" : "NEEDS_BATCH", retained);
                p6_print_counters(append_work);
                fputs(",\"before\":", stdout);
                rc = inspect(&before);
                if (!rc) {
                    fputs(",\"trusted_again\":", stdout);
                    rc = inspect(&after);
                }
                if (!rc) {
                    fputs(",\"actual\":", stdout);
                    rc = inspect(&actual);
                }
                if (!rc) {
                    fputs(",\"batch\":", stdout);
                    rc = inspect(&oracle);
                }
                fputc('}', stdout);
            }
            int closed = session_close(&before);
            if (!rc) rc = closed;
            closed = session_close(&after);
            if (!rc) rc = closed;
            closed = session_close(&actual);
            if (!rc) rc = closed;
            closed = session_close(&oracle);
            if (!rc) rc = closed;
            closed = pgwt_waits_machine_close(trusted);
            if (!rc) rc = closed;
            trusted = candidate;
            p6_w_fixture_free(&old);
            old = next;
        }
        int closed = pgwt_waits_machine_close(trusted);
        if (!rc) rc = closed;
        p6_w_fixture_free(&old);
        if (rc || account.used || account.bad_release) {
            fprintf(stderr, "W_RESUME execution=%s used=%zu\n", execution(rc), account.used);
            return 2;
        }
        printf("],\"ready\":%" PRIu64 ",\"batch\":%" PRIu64 ",\"used\":%zu,\"peak\":%zu}\n",
               ready, batch, account.used, account.peak);
    }
}
static int p6_live_driver(void)
{
    for (;;) {
        unsigned char header[24];
        size_t got = fread(header, 1, sizeof(header), stdin);
        if (!got && feof(stdin)) return 0;
        if (got != sizeof(header) || get64(header) > UINT32_MAX || !get64(header + 16)) return 2;
        uint64_t queries = get64(header + 16);
        accountant account = {0};
        account.limit = 1073741824;
        account.alloc_at = SIZE_MAX;
        account.code = -5;
        for (unsigned i = 0; i < 6; ++i) account.fail[i] = UINT64_MAX;
        pgwt_waits_memory memory = {&account, accounted_alloc, accounted_release};
        pgwt_life_config config = {memory, ".", 65536, 8};
        int token = 0;
        p6_w_fixture fixture;
        int rc = p6_w_fixture_read(&fixture, (uint32_t)get64(header), get64(header + 8), &token);
        pgwt_life *empty = NULL, *built = NULL, *shared = NULL;
        pgwt_waits_cursor source = {&fixture.source, p6_origin_rewind, p6_origin_next};
        if (!rc) rc = pgwt_life_open(&config, &fixture.input, &empty);
        if (!rc) rc = pgwt_life_rebuild(empty, &source, &fixture.cut, &built);
        pgwt_waits_cursor delta = {NULL, p6_empty_rewind, p6_empty_next};
        pgwt_life_step step = PGWT_LIFE_NEEDS_BATCH;
        if (!rc) rc = pgwt_life_resume(built, &delta, &fixture.cut, &shared, &step);
        if (!rc && (step != PGWT_LIFE_READY || !shared)) rc = -4;
        int closed = pgwt_life_close(built);
        if (!rc) rc = closed;
        closed = pgwt_life_close(empty);
        if (!rc) rc = closed;
        if (p6_range_evidence && !rc) {
            session full;
            memset(&full, 0, sizeof(full));
            rc = session_open(&full, memory, &token);
            pgwt_a_sink destination = {&full, session_emit};
            if (!rc) rc = pgwt_life_replay(shared, &destination);
            fputs("{\"full\":", stdout);
            if (!rc) rc = inspect(&full);
            int done = session_close(&full);
            if (!rc) rc = done;
            fputs(",\"queries\":[", stdout);
        } else fputs("{\"queries\":[", stdout);
        for (uint64_t query_index = 0; query_index < queries && !rc; ++query_index) {
            unsigned char parameters[32];
            if (fread(parameters, 1, sizeof(parameters), stdin) != sizeof(parameters) ||
                get64(parameters + 16) > 1 || get64(parameters + 24) > 7) {
                rc = -4;
                break;
            }
            buffer summary = {0}, segments = {0}, repeated = {0};
            summary.memory = segments.memory = repeated.memory = memory;
            pgwt_a_json sj = {&summary, json_write}, ej = {&segments, json_write}, rj = {&repeated, json_write};
            const char *states[] = {"absent", "multiple", "zero", "positive"};
            uint64_t wake = get64(parameters + 24);
            pgwt_a_wake evidence = {states[wake & 3], {true, (wake & 3) == 3}, (wake & 4) != 0};
            pgwt_life_query q = {{true, get64(parameters), get64(parameters + 8)}, evidence, "live", 0};
            size_t retained = account.used;
            memset(life_work, 0, sizeof(life_work));
            rc = pgwt_life_live_project(shared, &q, &sj, &ej);
            uint64_t first[7];
            memcpy(first, life_work, sizeof(first));
            memset(life_work, 0, sizeof(life_work));
            if (!rc) rc = pgwt_life_live_project(shared, &q, &rj, NULL);
            uint64_t warm[7];
            memcpy(warm, life_work, sizeof(warm));
            if (!rc && (summary.n != repeated.n || memcmp(summary.p, repeated.p, summary.n))) rc = -4;
            if (!rc && get64(parameters + 16) && (warm[1] || warm[2] || warm[3] || warm[4] || warm[5] || warm[6])) rc = -4;
            if (!rc) {
                if (query_index) fputc(',', stdout);
                fputs("{\"summary\":", stdout);
                fputs((const char *)summary.p, stdout);
                fputs(",\"segments\":", stdout);
                fputs((const char *)segments.p, stdout);
                printf(",\"retained\":%zu,\"first\":", retained);
                p6_print_counters(first);
                fputs(",\"warm\":", stdout);
                p6_print_counters(warm);
                if (p6_range_evidence) {
                    session range;
                    memset(&range, 0, sizeof(range));
                    rc = session_open(&range, memory, &token);
                    p6_range_sink state;
                    memset(&state, 0, sizeof(state));
                    state.destination = &range;
                    state.window = q.window;
                    state.b = fixture.cut.b;
                    pgwt_a_sink destination = {&state, p6_range_emit};
                    reached = false;
                    if (!rc) rc = pgwt_life_replay_range(shared, q.window, &destination);
                    printf(",\"range_reached\":%s,\"range\":", reached ? "true" : "false");
                    if (!rc) rc = inspect(&range);
                    int done = session_close(&range);
                    if (!rc) rc = done;
                }
                fputc('}', stdout);
            }
            buffer_free(&summary);
            buffer_free(&segments);
            buffer_free(&repeated);
        }
        closed = pgwt_life_close(shared);
        if (!rc) rc = closed;
        p6_w_fixture_free(&fixture);
        if (rc || account.used || account.bad_release) {
            fprintf(stderr, "LIVE execution=%s used=%zu\n", execution(rc), account.used);
            return 2;
        }
        printf("],\"used\":%zu,\"peak\":%zu}\n", account.used, account.peak);
    }
}
static int p6_live_fields(pgwt_life *life, const pgwt_life_cut *cut, pgwt_waits_memory memory)
{
    for (unsigned mode = 0; mode < 2; ++mode) {
        buffer summary = {0}, segments = {0};
        summary.memory = segments.memory = memory;
        pgwt_a_json sj = {&summary, json_write}, ej = {&segments, json_write};
        pgwt_life_query q = {{true, 0, cut->W}, {"zero", {true, 0}, false}, "life-history", 0};
        if (mode && cut->W > UINT64_C(60000000000)) q.window.l = cut->W - UINT64_C(60000000000);
        int rc = pgwt_life_live_project(life, &q, &sj, &ej);
        if (!rc) {
            printf(",\"%s\":", mode ? "trailing" : "cumulative");
            fputs((const char *)summary.p, stdout);
            printf(",\"%s_segments\":", mode ? "trailing" : "cumulative");
            fputs((const char *)segments.p, stdout);
        }
        buffer_free(&summary);
        buffer_free(&segments);
        if (rc) return rc;
    }
    return 0;
}
static int p6_append_queries(pgwt_life *life, session *batch, pgwt_waits_memory memory,
                              const pgwt_a_window *windows, size_t count)
{
    fputs(",\"accounting\":[", stdout);
    for (size_t w = 0; w < count; ++w) {
        buffer actual = {0}, oracle = {0};
        actual.memory = oracle.memory = memory;
        pgwt_a_json aj = {&actual, json_write}, bj = {&oracle, json_write};
        pgwt_life_query q = {windows[w], {"zero", {true, 0}, false}, "append", w};
        pgwt_a_cursor cursor = {batch, session_rewind, session_next};
        uint64_t before = life_work[3];
        int rc = pgwt_life_project(life, &q, NULL, &aj);
        if (!rc && life_work[3] != before) rc = -4;
        if (!rc) rc = pgwt_accounting_query(PGWT_STREAM_VALID, &q.wake, &cursor, q.window,
                                             q.scenario, w, &memory, &bj);
        if (!rc && (actual.n != oracle.n || memcmp(actual.p, oracle.p, actual.n))) rc = -4;
        if (!rc) {
            if (w) fputc(',', stdout);
            fputs((const char *)actual.p, stdout);
        }
        buffer_free(&actual);
        buffer_free(&oracle);
        if (rc) return rc;
    }
    fputc(']', stdout);
    return 0;
}
static int p6_life_history(bool append_windows)
{
    for (;;) {
        unsigned char header[24];
        size_t got = fread(header, 1, sizeof(header), stdin);
        if (!got && feof(stdin)) return 0;
        uint64_t states = get64(header + 16);
        if (got != sizeof(header) || get64(header) > UINT32_MAX || states < 2 || states > 32) return 2;
        pgwt_a_window *windows = NULL;
        uint64_t window_count = 0;
        if (append_windows) {
            unsigned char encoded[16];
            if (fread(encoded, 1, 8, stdin) != 8) return 2;
            window_count = get64(encoded);
            if (!window_count || window_count > SIZE_MAX / sizeof(*windows)) return 2;
            windows = calloc((size_t)window_count, sizeof(*windows));
            if (!windows) return 2;
            for (uint64_t w = 0; w < window_count; ++w) {
                if (fread(encoded, 1, 16, stdin) != 16) return 2;
                windows[w] = (pgwt_a_window){true, get64(encoded), get64(encoded + 8)};
            }
        }
        accountant account = {0};
        account.limit = 1073741824;
        account.alloc_at = SIZE_MAX;
        account.code = -5;
        for (unsigned i = 0; i < 6; ++i) account.fail[i] = UINT64_MAX;
        pgwt_waits_memory memory = {&account, accounted_alloc, accounted_release};
        pgwt_life_config config = {memory, ".", 65536, 8};
        int token = 0;
        p6_w_fixture old;
        int rc = p6_w_fixture_read(&old, (uint32_t)get64(header), get64(header + 8), &token);
        pgwt_waits_cursor full = {&old.source, p6_origin_rewind, p6_origin_next};
        pgwt_life *empty = NULL, *trusted = NULL;
        if (!rc) rc = pgwt_life_open(&config, &old.input, &empty);
        if (!rc) rc = pgwt_life_rebuild(empty, &full, &old.cut, &trusted);
        int closed = pgwt_life_close(empty);
        if (!rc) rc = closed;
        fputs("{\"steps\":[", stdout);
        for (uint64_t state = 1; state < states && !rc; ++state) {
            p6_w_fixture next;
            rc = p6_w_fixture_read(&next, (uint32_t)get64(header), get64(header + 8), &token);
            session copies[4];
            memset(copies, 0, sizeof(copies));
            pgwt_a_sink sinks[4];
            for (unsigned i = 0; i < 4; ++i) {
                sinks[i] = (pgwt_a_sink){&copies[i], session_emit};
                if (!rc) rc = session_open(&copies[i], memory, &token);
            }
            if (!rc) rc = pgwt_life_replay(trusted, &sinks[0]);
            p6_origin_cursor delta;
            memset(&delta, 0, sizeof(delta));
            pgwt_stream_record *delta_records = NULL;
            if (!rc) rc = p6_selected_delta(&old, &next, &delta, &delta_records);
            pgwt_waits_cursor cursor = {&delta, p6_origin_rewind, p6_origin_next};
            pgwt_life *candidate = NULL, *batch = NULL;
            pgwt_life_step step = PGWT_LIFE_NEEDS_BATCH;
            memset(life_work, 0, sizeof(life_work));
            size_t baseline = account.used;
            account.peak = account.used;
            if (!rc) rc = pgwt_life_resume(trusted, &cursor, &next.cut, &candidate, &step);
            uint64_t work[7];
            memcpy(work, life_work, sizeof(work));
            size_t retained = account.used - baseline, peak = account.peak - baseline;
            if (!rc && ((step == PGWT_LIFE_READY) != (candidate != NULL))) rc = -4;
            free(delta_records);
            full.ctx = &next.source;
            if (!rc && step == PGWT_LIFE_NEEDS_BATCH) rc = pgwt_life_rebuild(trusted, &full, &next.cut, &candidate);
            if (!rc) rc = pgwt_life_rebuild(trusted, &full, &next.cut, &batch);
            pgwt_life_comparison checked, audited;
            if (!rc) rc = pgwt_life_compare(trusted, candidate, &checked);
            if (!rc) rc = pgwt_life_compare_audit(trusted, candidate, &audited);
            if (!rc && (checked.identity_equal != audited.identity_equal || checked.preserved != audited.preserved ||
                checked.first_direct_ordinal.present != audited.first_direct_ordinal.present ||
                (checked.first_direct_ordinal.present && checked.first_direct_ordinal.value != audited.first_direct_ordinal.value))) rc = -4;
            if (!rc) rc = pgwt_life_replay(trusted, &sinks[1]);
            if (!rc) rc = pgwt_life_replay(candidate, &sinks[2]);
            if (!rc) rc = pgwt_life_replay(batch, &sinks[3]);
            if (!rc) {
                if (state > 1) fputc(',', stdout);
                printf("{\"route\":\"%s\",\"retained\":%zu,\"peak\":%zu,\"work\":",
                       step == PGWT_LIFE_READY ? "READY" : "NEEDS_BATCH", retained, peak);
                p6_print_counters(work);
                printf(",\"comparison\":{\"identity_equal\":%s,\"preserved\":%s,\"first_direct_ordinal\":",
                       checked.identity_equal ? "true" : "false", checked.preserved ? "true" : "false");
                if (checked.first_direct_ordinal.present) printf("%" PRIu64, checked.first_direct_ordinal.value);
                else fputs("null", stdout);
                fputc('}', stdout);
                const char *names[] = {"before", "trusted_again", "actual", "batch"};
                for (unsigned i = 0; i < 4 && !rc; ++i) {
                    printf(",\"%s\":", names[i]);
                    rc = inspect(&copies[i]);
                }
                if (!rc && !next.cut.finished) rc = p6_live_fields(candidate, &next.cut, memory);
                if (!rc && append_windows) rc = p6_append_queries(candidate, &copies[3], memory, windows, (size_t)window_count);
                fputc('}', stdout);
            }
            for (unsigned i = 0; i < 4; ++i) {
                closed = session_close(&copies[i]);
                if (!rc) rc = closed;
            }
            closed = pgwt_life_close(batch);
            if (!rc) rc = closed;
            closed = pgwt_life_close(trusted);
            if (!rc) rc = closed;
            trusted = candidate;
            p6_w_fixture_free(&old);
            old = next;
        }
        closed = pgwt_life_close(trusted);
        if (!rc) rc = closed;
        p6_w_fixture_free(&old);
        free(windows);
        if (rc || account.used || account.bad_release) {
            fprintf(stderr, "LIFE_HISTORY execution=%s used=%zu\n", execution(rc), account.used);
            return 2;
        }
        printf("],\"used\":%zu}\n", account.used);
    }
}
typedef struct {
    raw_cursor raw;
    pgwt_waits_input input;
    pgwt_waits_memory memory;
    const pgwt_waits_observation *candidate;
    unsigned candidates, baselines;
} p6_w_comparison;
static bool p6_equal_string(const char *a, const char *b)
{
    return a == b || (a && b && !strcmp(a, b));
}
static int p6_w_compare_batch(void *ctx, pgwt_waits_action action, const pgwt_waits_observation *b)
{
    p6_w_comparison *c = ctx;
    const pgwt_waits_observation *a = c->candidate;
    ++c->baselines;
    if (action != PGWT_WAITS_UPSERT || c->baselines != 1 ||
        a->id != b->id || a->observed_at != b->observed_at || a->episode != b->episode ||
        a->word != b->word || a->word_unknown != b->word_unknown || a->no_kernel_wait != b->no_kernel_wait ||
        !p6_equal_string(a->kind, b->kind) || !p6_equal_string(a->word_status, b->word_status) ||
        !p6_equal_string(a->timing_source, b->timing_source) || !p6_equal_string(a->call_family, b->call_family) ||
        !p6_equal_string(a->start_status, b->start_status) || !p6_equal_string(a->end_status, b->end_status) ||
        !p6_equal_string(a->ownership, b->ownership) || a->note_count != b->note_count ||
        a->source_seqs.count != b->source_seqs.count) return -4;
    pgwt_waits_optional left[] = {a->syscall, a->start, a->end, a->end_upper, a->duration_ns, a->call_seq};
    pgwt_waits_optional right[] = {b->syscall, b->start, b->end, b->end_upper, b->duration_ns, b->call_seq};
    for (unsigned i = 0; i < 6; ++i) {
        if (left[i].present != right[i].present || (left[i].present && left[i].value != right[i].value)) return -4;
    }
    for (size_t i = 0; i < a->note_count; ++i) {
        if (!p6_equal_string(a->notes[i], b->notes[i])) return -4;
    }
    for (uint64_t at = 0; at < a->source_seqs.count;) {
        uint32_t av[256], bv[256];
        size_t an = 0, bn = 0;
        int rc = a->source_seqs.read(a->source_seqs.ctx, at, av, 256, &an);
        if (!rc) rc = b->source_seqs.read(b->source_seqs.ctx, at, bv, 256, &bn);
        if (rc) return rc;
        if (!an || an != bn || memcmp(av, bv, an * sizeof(*av))) return -4;
        at += an;
    }
    /* Arbitrary and repeated source slices remain valid after full replay. */
    uint64_t slices[] = {a->source_seqs.count-1, a->source_seqs.count/2, 0};
    for (unsigned i = 0; i < 3; ++i) {
        uint64_t at = slices[i];
        uint32_t av, bv;
        size_t an = 0, bn = 0;
        int rc = a->source_seqs.read(a->source_seqs.ctx, at, &av, 1, &an);
        if (!rc) rc = b->source_seqs.read(b->source_seqs.ctx, at, &bv, 1, &bn);
        if (rc) return rc;
        if (an != 1 || bn != 1 || av != bv) return -4;
    }
    return 0;
}
static int p6_w_compare_candidate(void *ctx, pgwt_waits_action action, const pgwt_waits_observation *o)
{
    p6_w_comparison *c = ctx;
    if (action != PGWT_WAITS_UPSERT || ++c->candidates != 1) return -4;
    c->candidate = o;
    pgwt_waits_cursor cursor = {&c->raw, raw_rewind, raw_next};
    pgwt_waits_sink sink = {c, p6_w_compare_batch};
    pgwt_waits_result result;
    int rc = pgwt_waits_evaluate(&c->input, &cursor, &c->memory, &sink, &result);
    if (!rc && (result.verdict != c->input.upstream || result.source_token != c->input.source_token)) rc = -4;
    return rc;
}
typedef struct { pgwt_stream_record record; uint64_t ordinal; bool read; } p6_one_record;
static int p6_one_rewind(void *ctx)
{
    ((p6_one_record *)ctx)->read = false;
    return 0;
}
static int p6_one_next(void *ctx, pgwt_stream_record *record, uint64_t *ordinal, bool *eof)
{
    p6_one_record *s = ctx;
    *eof = s->read;
    if (!s->read) {
        *record = s->record;
        *ordinal = s->ordinal;
        s->read = true;
    }
    return 0;
}
static int p6_w_scale(const char *text)
{
    char *end = NULL;
    unsigned long long parsed = strtoull(text, &end, 10);
    if (!end || *end || parsed < 100 || parsed > 1000000) return 2;
    size_t n = (size_t)parsed;
    pgwt_stream_record *records = calloc(n + 1, sizeof(*records));
    if (!records) return 2;
    for (size_t i = 0; i <= n; ++i) {
        records[i].kind = 1;
        records[i].ts = 3 * i + 2;
        records[i].end = 4096;
        records[i].pid = 7;
        records[i].seq = (uint32_t)(i + 1);
        records[i].flags = i ? 16 : 24;
        records[i].val = UINT32_C(0x05000001);
    }
    records[n].ts = 3 * n + 10;
    accountant account = {0};
    account.limit = 1073741824;
    account.alloc_at = SIZE_MAX;
    account.code = -5;
    for (unsigned i = 0; i < 6; ++i) account.fail[i] = UINT64_MAX;
    pgwt_waits_memory memory = {&account, accounted_alloc, accounted_release};
    pgwt_life_config config = {memory, ".", 65536, 8};
    int token = 0;
    pgwt_waits_input input = {PGWT_STREAM_VALID, &token, true, 7, 0, 3 * n + 10, {false, 0}};
    pgwt_life_cut cut = {input.stop, input.stop, {true, records[n-1].ts}, {true, input.stop}, {false, 0}, false};
    raw_cursor raw = {0};
    raw.memory = memory;
    raw.input = input;
    raw.records = records;
    raw.n = n;
    pgwt_waits_cursor complete = {&raw, raw_rewind, raw_next};
    pgwt_waits_machine *trusted = NULL, *candidate = NULL;
    const char *phase = "rebuild";
    int rc = pgwt_waits_machine_rebuild(&config, &input, &complete, &cut, &trusted);
    size_t before = account.used;
    p6_one_record one = {records[n], (UINT64_C(1) << 40) + n, false};
    pgwt_waits_cursor delta = {&one, p6_one_rewind, p6_one_next};
    cut.W += 10;
    cut.b = cut.W;
    cut.h.value = records[n].ts;
    pgwt_life_step step = PGWT_LIFE_NEEDS_BATCH;
    account.peak = account.used;
    memset(life_work, 0, sizeof(life_work));
    phase = "resume";
    if (!rc) rc = pgwt_waits_machine_resume(trusted, &delta, &cut, &candidate, &step);
    if (!rc && (step != PGWT_LIFE_READY || !candidate)) rc = -4;
    size_t retained = account.used, peak = account.peak;
    uint64_t work[7];
    memcpy(work, life_work, sizeof(work));
    pgwt_waits_result result;
    if (!rc) rc = pgwt_waits_machine_project(trusted, NULL, &result);
    int closed = pgwt_waits_machine_close(trusted);
    if (!rc) rc = closed;
    p6_w_comparison comparison;
    memset(&comparison, 0, sizeof(comparison));
    comparison.memory = memory;
    comparison.input = input;
    comparison.input.stop = cut.W;
    comparison.raw = raw;
    comparison.raw.n = n + 1;
    comparison.raw.input = comparison.input;
    pgwt_waits_sink sink = {&comparison, p6_w_compare_candidate};
    memset(life_work, 0, sizeof(life_work));
    if (!rc) phase = "complete_projection";
    if (!rc) rc = pgwt_waits_machine_project(candidate, &sink, &result);
    uint64_t replay[7];
    memcpy(replay, life_work, sizeof(replay));
    if (!rc && (comparison.candidates != 1 || comparison.baselines != 1)) rc = -4;
    closed = pgwt_waits_machine_close(candidate);
    if (!rc) rc = closed;
    free(records);
    if (rc || account.used || account.bad_release) {
        fprintf(stderr, "W_SCALE execution=%s used=%zu phase=%s\n", execution(rc), account.used, phase);
        return 2;
    }
    printf("{\"N\":%zu,\"before\":%zu,\"retained\":%zu,\"peak\":%zu,\"sources\":%zu,\"work\":", n, before, retained, peak, n+1);
    p6_print_counters(work);
    fputs(",\"replay\":", stdout);
    p6_print_counters(replay);
    puts("}");
    return 0;
}
static int p6_same_files(FILE *a, FILE *b)
{
    if (fflush(a) || fflush(b) || fseek(a, 0, SEEK_END) || fseek(b, 0, SEEK_END)) return -3;
    long an = ftell(a), bn = ftell(b);
    if (an < 0 || an != bn || fseek(a, 0, SEEK_SET) || fseek(b, 0, SEEK_SET)) return -4;
    unsigned char av[4096], bv[4096];
    while (an) {
        size_t count = (unsigned long)an < sizeof(av) ? (size_t)an : sizeof(av);
        if (fread(av, 1, count, a) != count || fread(bv, 1, count, b) != count || memcmp(av, bv, count)) return -4;
        an -= (long)count;
    }
    return 0;
}
static int p6_io_case(unsigned phase, unsigned kind, uint64_t at, int code, uint64_t *counts)
{
    accountant account = {0};
    account.limit = 1073741824;
    account.alloc_at = SIZE_MAX;
    account.code = -5;
    for (unsigned i = 0; i < 6; ++i) account.fail[i] = UINT64_MAX;
    pgwt_waits_memory memory = {&account, accounted_alloc, accounted_release};
    pgwt_life_config config = {memory, ".", 256, 8};
    pgwt_stream_record records[4];
    memset(records, 0, sizeof(records));
    for (unsigned i = 0; i < 4; ++i) {
        records[i].kind = 20;
        records[i].pid = 7;
        records[i].seq = i + 1;
        records[i].flags = i ? 16 : 24;
        records[i].ts = 2 + i * 3;
        records[i].end = records[i].ts + 1;
        records[i].val = UINT32_C(0x05000001);
    }
    records[3].ts = 22;
    records[3].end = 23;
    int token = 0;
    pgwt_waits_input input = {PGWT_STREAM_VALID, &token, true, 7, 0, 20, {false, 0}};
    pgwt_life_cut cut = {20, 20, {true, 9}, {true, 10}, {false, 0}, false};
    raw_cursor raw = {0};
    raw.memory = memory;
    raw.input = input;
    raw.records = records;
    raw.n = 3;
    pgwt_waits_cursor full = {&raw, raw_rewind, raw_next};
    pgwt_life *empty = NULL, *trusted = NULL, *candidate = NULL;
    pgwt_waits_machine *wtrusted = NULL, *wcandidate = NULL;
    life_io_kind = 8;
    int rc = pgwt_life_open(&config, &input, &empty);
    if (!rc) rc = pgwt_life_rebuild(empty, &full, &cut, &trusted);
    int closed = pgwt_life_close(empty);
    if (!rc) rc = closed;
    if (!rc && phase >= 6) rc = pgwt_waits_machine_rebuild(&config, &input, &full, &cut, &wtrusted);
    session before, after, ranged;
    memset(&before, 0, sizeof(before));
    memset(&after, 0, sizeof(after));
    memset(&ranged, 0, sizeof(ranged));
    if (!rc) rc = session_open(&before, memory, &token);
    if (!rc) rc = session_open(&after, memory, &token);
    if (!rc) rc = session_open(&ranged, memory, &token);
    pgwt_a_sink bs = {&before, session_emit}, as = {&after, session_emit};
    if (!rc) rc = phase >= 6 ? p6_w_projection(wtrusted, &before, &token) : pgwt_life_replay(trusted, &bs);
    buffer original = {0}, repeated = {0}, output = {0};
    original.memory = repeated.memory = output.memory = memory;
    pgwt_a_json oj = {&original, json_write}, rj = {&repeated, json_write}, out = {&output, json_write};
    pgwt_life_query q = {{true, 0, 20}, {"zero", {true, 0}, false}, "io", 0};
    if (!rc) rc = pgwt_life_live_project(trusted, &q, &oj, NULL);
    size_t baseline = account.used;
    pgwt_life_cut next = {30, 30, {true, 23}, {true, 30}, {false, 0}, false};
    p6_one_record one = {records[3], UINT64_C(0x10000000003), false};
    pgwt_waits_cursor delta = {&one, p6_one_rewind, p6_one_next};
    raw.n = 4;
    if (!rc && phase == 4) rc = pgwt_life_rebuild(trusted, &full, &next, &candidate);
    if (!rc && phase == 5) {
        next.h = cut.h;
        pgwt_waits_cursor no_delta = {NULL, p6_empty_rewind, p6_empty_next};
        pgwt_life_step step;
        rc = pgwt_life_resume(trusted, &no_delta, &next, &candidate, &step);
        if (!rc && (step != PGWT_LIFE_READY || !candidate)) rc = -4;
    }
    if (!rc && phase == 7) {
        pgwt_life_step step;
        rc = pgwt_waits_machine_resume(wtrusted, &delta, &next, &wcandidate, &step);
        if (!rc && (step != PGWT_LIFE_READY || !wcandidate)) rc = -4;
    }
    if (rc) return 2;
    life_io_kind = kind;
    life_io_at = at;
    life_io_code = code;
    memset(life_io_calls, 0, sizeof(life_io_calls));
    int operation;
    if (phase == 0) operation = pgwt_life_rebuild(trusted, &full, &next, &candidate);
    else if (phase == 1) {
        next.h = cut.h;
        pgwt_waits_cursor delta = {NULL, p6_empty_rewind, p6_empty_next};
        pgwt_life_step step = PGWT_LIFE_NEEDS_BATCH;
        operation = pgwt_life_resume(trusted, &delta, &next, &candidate, &step);
        if (!operation && (step != PGWT_LIFE_READY || !candidate)) operation = -4;
    } else if (phase == 2) {
        q.window = (pgwt_a_window){true, 2, 13};
        operation = pgwt_life_live_project(trusted, &q, &out, &out);
    } else if (phase == 3) {
        p6_range_sink sink;
        memset(&sink, 0, sizeof(sink));
        sink.destination = &ranged;
        sink.window = (pgwt_a_window){true, 2, 13};
        sink.b = 20;
        pgwt_a_sink destination = {&sink, p6_range_emit};
        operation = pgwt_life_replay_range(trusted, sink.window, &destination);
    } else if (phase == 4 || phase == 5) {
        operation = pgwt_life_close(candidate);
        candidate = NULL;
    } else if (phase == 6) {
        pgwt_life_step step;
        operation = pgwt_waits_machine_resume(wtrusted, &delta, &next, &wcandidate, &step);
        if (!operation && (step != PGWT_LIFE_READY || !wcandidate)) operation = -4;
    } else {
        operation = p6_w_projection(wcandidate, &ranged, &token);
    }
    memcpy(counts, life_io_calls, sizeof(life_io_calls));
    life_io_kind = 8;
    int expected = kind < 8 ? code : 0;
    if (operation != expected || (operation && candidate && phase < 2) || (operation && wcandidate && phase == 6)) {
        fprintf(stderr, "IO_FAILURE phase=%u kind=%u at=%" PRIu64 " wanted=%d actual=%d candidate=%s\n",
                phase, kind, at, expected, operation, candidate ? "present" : "null");
        rc = -4;
    }
    closed = pgwt_life_close(candidate);
    if (!rc) rc = closed;
    closed = pgwt_waits_machine_close(wcandidate);
    if (!rc) rc = closed;
    buffer_free(&output);
    if (!rc && account.used != baseline) rc = -4;
    if (!rc) rc = phase >= 6 ? p6_w_projection(wtrusted, &after, &token) : pgwt_life_replay(trusted, &as);
    if (!rc) rc = p6_same_files(before.file, after.file);
    q.window = (pgwt_a_window){true, 0, 20};
    if (!rc) rc = pgwt_life_live_project(trusted, &q, &rj, NULL);
    if (!rc && (original.n != repeated.n || memcmp(original.p, repeated.p, original.n))) rc = -4;
    buffer_free(&original);
    buffer_free(&repeated);
    closed = session_close(&before);
    if (!rc) rc = closed;
    closed = session_close(&after);
    if (!rc) rc = closed;
    closed = session_close(&ranged);
    if (!rc) rc = closed;
    closed = pgwt_life_close(trusted);
    if (!rc) rc = closed;
    closed = pgwt_waits_machine_close(wtrusted);
    if (!rc) rc = closed;
    if (rc || account.used || account.bad_release) {
        fprintf(stderr, "IO_CLEANUP phase=%u kind=%u at=%" PRIu64 " code=%d used=%zu\n", phase, kind, at, rc, account.used);
        return 2;
    }
    return 0;
}
static int p6_io_resources(void)
{
    uint64_t injections = 0, reached[8] = {0};
    for (unsigned phase = 0; phase < 8; ++phase) {
        uint64_t counts[8], calls[8];
        if (p6_io_case(phase, 8, UINT64_MAX, -3, counts)) return 2;
        for (unsigned kind = 0; kind < 8; ++kind) {
            reached[kind] += counts[kind];
            for (uint64_t at = 0; at < counts[kind]; ++at) {
                for (int code = -3; code >= -5; code -= 2) {
                    if (p6_io_case(phase, kind, at, code, calls)) return 2;
                    ++injections;
                }
            }
        }
        printf("IO_PHASE phase=%u events=[", phase);
        for (unsigned kind = 0; kind < 8; ++kind) printf("%s%" PRIu64, kind ? "," : "", counts[kind]);
        puts("] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal");
        fflush(stdout);
    }
    for (unsigned kind = 0; kind < 8; ++kind) {
        if (!reached[kind]) return 2;
    }
    printf("IO_RESOURCE injections=%" PRIu64 " kinds=8 cleanup=PASS candidate_publication=none_on_failure\n", injections);
    accountant account = {0};
    account.limit = 1073741824;
    account.alloc_at = SIZE_MAX;
    pgwt_waits_memory memory = {&account, accounted_alloc, accounted_release};
    pgwt_life_config config = {memory, ".", 256, 8};
    uint64_t offset = 0;
    int rc = pgwt_life_sparse_check(&config, &offset);
    if (rc || account.used || account.bad_release) return 2;
    printf("WIDE_OFFSETS metadata_index_sources=%" PRIu64 " ordinal_bits=41 sources=2 used=%zu peak=%zu\n",
           offset, account.used, account.peak);
    return 0;
}
