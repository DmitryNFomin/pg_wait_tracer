#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
#define P6_TEST_BUFFER_BYTES 512u
#else
#define P6_TEST_BUFFER_BYTES 256u
#endif
/* Reuse the read-only P3 wire transport, charged test accountant, complete
 * representation inspector and batch driver. Its renamed entry also keeps
 * every baseline-only helper reachable under strict unused-function checks. */
#define main pgwt_p3_baseline_main
#include "../pipeline_p3/driver.c"
#undef main
extern int pgwt_life_compare_audit(const pgwt_life *, const pgwt_life *, pgwt_life_comparison *);
extern int pgwt_life_sparse_check(const pgwt_life_config *, uint64_t *);
extern int pgwt_life_dictionary_check(void);
extern int pgwt_life_workspace_check(const pgwt_life_config *,void *,int (*)(void *,size_t));
_Static_assert(sizeof(pgwt_stream_record) == 64, "raw audit uses 64-byte records plus 8-byte ordinals");
_Static_assert(sizeof(pgwt_a_item)+sizeof(uint64_t)+32<=512,"audit disk-item read upper width");

static uint64_t life_work[7], life_rows, life_batch_work, life_output_items;
void pgwt_life_test_batch_work(uint64_t n) { life_batch_work += n; }
static const char *life_route_reason;
void pgwt_life_test_route(const char *reason)
{
    if (!life_route_reason) life_route_reason = reason;
}
void pgwt_life_test_row(unsigned row)
{
    if (row < 35) life_rows |= UINT64_C(1) << row;
}
static bool p6_fast, p6_context_scale, p6_semantic_fault, p6_failure_scale, p6_exit_scale;
static bool p6_touching_scale;
static bool p6_mask_scale;
static bool p6_horizon_scale;
static bool p6_loss_scale;
static bool p6_range_evidence;
static FILE *p6_b_capture;
static FILE *p6_b_metrics;
#ifdef PGWT_P6_MIGRATION
static FILE *p6_migration_metrics;
static FILE *p6_migration_capture;
static int p6_migration_check(pgwt_waits_cursor *,const pgwt_life_cut *);
#endif
typedef struct {
    uint64_t objects,sources,hash,observations;
    buffer *canonical;
    FILE *capture;
    int error;
} p6_replay_size;
static int p6_measured_replay(void *,const pgwt_a_item *);
static bool p6_publication_control;
static uint64_t p6_publication_exposed, p6_publication_reached;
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
static bool life_io_persistent;
static void (*p6_io_observer)(unsigned);
int pgwt_life_test_io(unsigned kind)
{
    if (kind >= 8) return -4;
    if (p6_io_observer) p6_io_observer(kind);
    uint64_t call = life_io_calls[kind]++;
    return kind == life_io_kind && (call == life_io_at || (life_io_persistent && call >= life_io_at)) ? life_io_code : 0;
}
void pgwt_life_test_work(unsigned kind, uint64_t n)
{
    if (kind < 7) life_work[kind] += n;
    else if (kind == 7) life_output_items += n;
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
static size_t p6_word_padding(pgwt_a_item *item,unsigned char fill)
{
    pgwt_a_word *word=NULL;
    switch (item->tag) {
    case PGWT_A_SUPPORT:word=&item->value.support.word;break;
    case PGWT_A_SEGMENT:word=&item->value.segment.row.word;break;
    case PGWT_A_COUNT:word=&item->value.count.word;break;
    case PGWT_A_ROW:word=&item->value.row.word;break;
    default:return 0;
    }
    size_t first=offsetof(pgwt_a_word,known)+sizeof(word->known);
    size_t count=offsetof(pgwt_a_word,value)-first;
    memset((unsigned char *)word+first,fill,count);return count;
}
static int p6_session_emit(void *ctx,const pgwt_a_item *item)
{
    if (item->tag!=PGWT_A_SUPPORT && item->tag!=PGWT_A_SEGMENT &&
        item->tag!=PGWT_A_COUNT && item->tag!=PGWT_A_ROW) return session_emit(ctx,item);
    pgwt_a_item copy=*item;
    /* P3's native staging codec copies structure padding. Normalize only the
     * bytes between pgwt_a_word's two fields; retain every field value and the
     * exact byte comparison of the two staged representations. */
    (void)p6_word_padding(&copy,0);
    return session_emit(ctx,&copy);
}
#define session_emit p6_session_emit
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

/* Sum retained work and the reused numerical/batch reducers. Independent
 * batch oracle work in the W replay sink is excluded from that measurement. */
static void p6_work_reset(void)
{
    memset(life_work,0,sizeof(life_work));memset(visits,0,sizeof(visits));life_batch_work=0;life_output_items=0;
}
static void p6_work_snapshot(uint64_t out[7])
{
    memcpy(out,life_work,sizeof(life_work));out[0]+=visits[0]+life_batch_work;
    out[2]+=visits[1];out[1]+=visits[2];
}
static void p6_print_counters(const uint64_t *values)
{
    fputc('[', stdout);
    for (unsigned i = 0; i < 7; ++i) printf("%s%" PRIu64, i ? "," : "", values[i]);
    fputc(']', stdout);
}
typedef struct { pgwt_waits_cursor cursor;uint64_t count; } p6_b_input;
static int p6_b_rewind(void *ctx)
{
    p6_b_input *input=ctx;input->count=0;
    return input->cursor.rewind(input->cursor.ctx);
}
static int p6_b_next(void *ctx,pgwt_stream_record *record,uint64_t *ordinal,bool *eof)
{
    p6_b_input *input=ctx;
    int rc=input->cursor.next(input->cursor.ctx,record,ordinal,eof);
    if (!rc && !*eof) ++input->count;
    return rc;
}
static int p6_cost_rebuild(const pgwt_life *trusted,pgwt_waits_cursor *complete,
                            const pgwt_life_cut *cut,pgwt_life **candidate)
{
#ifdef PGWT_P6_MIGRATION
    if (p6_migration_metrics) {
        int check=p6_migration_check(complete,cut);
        if (check) { *candidate=NULL;return check; }
    }
#endif
    if (!p6_b_metrics || !complete || !complete->rewind || !complete->next)
        return pgwt_life_rebuild(trusted,complete,cut,candidate);
    p6_b_input input={*complete,0};
    pgwt_waits_cursor counted={&input,p6_b_rewind,p6_b_next};
    uint64_t before[7],after[7];p6_work_snapshot(before);
    reached=false;
    int rc=pgwt_life_rebuild(trusted,&counted,cut,candidate);
    bool build_reached=reached;
    p6_work_snapshot(after);
    /* Observe the completed output outside the measured B interval. Its
     * extra traversal retains the ordinary replay work hooks. */
    p6_replay_size size={0};pgwt_a_sink sink={&size,p6_measured_replay};
    if (!rc) rc=pgwt_life_replay(*candidate,&sink);
    fprintf(p6_b_metrics,"{\"N\":%" PRIu64 ",\"O\":%" PRIu64 ",\"P\":%" PRIu64
        ",\"Z\":%" PRIu64 ",\"exec\":%d,\"reached\":%s,\"work\":[",input.count,size.observations,size.sources,size.objects,rc,
        build_reached ? "true":"false");
    for (unsigned k=0;k<7;++k) fprintf(p6_b_metrics,"%s%" PRIu64,k ? ",":"",after[k]-before[k]);
    fputs("]}\n",p6_b_metrics);
    if (ferror(p6_b_metrics) && !rc) rc=-3;
    if (rc && candidate && *candidate) {
        (void)pgwt_life_close(*candidate);*candidate=NULL;
    }
    return rc;
}
#define pgwt_life_rebuild p6_cost_rebuild
static int p6_a_scale_run(pgwt_life *, raw_cursor *, pgwt_stream_record *, size_t, pgwt_life_cut, pgwt_life_config);
static int p6_scale(const char *text, bool append)
{
    char *end = NULL;
    unsigned long long parsed = strtoull(text, &end, 10);
    if (!end || *end || parsed < 100 || parsed > 1000000) return 2;
    size_t n = (size_t)parsed;
    pgwt_stream_record *records = calloc(n + (p6_loss_scale ? 3 : 1), sizeof(*records));
    if (!records) return 2;
    for (size_t i = 0; i < n; ++i) {
        records[i].kind = 20;
        records[i].pid = 7;
        records[i].seq = (uint32_t)(i + 1);
        records[i].flags = 16 | (i ? 0 : 8);
        records[i].ts = 3 * i + 2;
        records[i].end = records[i].ts + (p6_touching_scale ? 3 : 1);
        records[i].val = UINT32_C(0x05000001);
    }
    if (p6_failure_scale) {
        if (n%2) { free(records);return 2; }
        for (size_t i=0;i<n;++i) {
            pgwt_stream_record *r=&records[i];memset(r,0,sizeof(*r));
            r->pid=7;r->seq=(uint32_t)(i+1);r->ts=6*(i/2)+2;r->flags=i ? 16:24;
            if (!(i%2)) {
                r->kind=60;r->end=4096;r->val=1 | (2u<<8);r->pre0=UINT64_MAX-13;
                r->pre1=1;r->slp0=232u<<8;r->slp1=4096;
            } else { r->kind=20;r->flags=144;r->end=r->ts+(i+1==n ? 0:1);r->val=UINT32_C(0x05000001); }
        }
    }
    if (p6_mask_scale) {
        if (n%2) { free(records);return 2; }
        for (size_t i=0;i<n;++i) {
            pgwt_stream_record *r=&records[i];
            r->ts=6*(i/2)+(i%2 ? 4:2);r->end=r->ts+1;
            r->kind=i%2 ? 68:20;r->val=i%2 ? 1:UINT32_C(0x05000001);
        }
    }
    if (p6_horizon_scale) {
        memset(&records[0],0,sizeof(records[0]));
        records[0].kind=1;records[0].pid=7;records[0].seq=1;records[0].flags=24;
        records[0].ts=1;records[0].end=4096;
        for (size_t i=1;i<n;++i) {
            pgwt_stream_record *r=&records[i];memset(r,0,sizeof(*r));
            r->kind=60;r->pid=7;r->seq=(uint32_t)(i+1);r->flags=16;r->ts=2*i+1;
            r->end=4096;r->val=3 | (2u<<8);r->pre0=UINT64_MAX-13;r->pre1=1;r->slp1=4096;
        }
    }
    if (p6_loss_scale) {
        if (n%4) { free(records);return 2; }
        for (size_t i=0;i<n;++i) {
            pgwt_stream_record *r=&records[i];memset(r,0,sizeof(*r));
            r->pid=7;r->seq=(uint32_t)(i+1);r->flags=i ? 16:24;r->ts=3*i+2;
            r->kind=i%4==2 ? 61:1;r->end=r->kind==61 ? r->ts+1:4096;
            r->val=i%4==1 ? UINT32_C(0x05000001):i%4==2 ? 1:0;
        }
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
    if (p6_touching_scale) cut.h.value = records[n-1].end;
    if (p6_mask_scale) cut.h.value = records[n-1].end;
    if (p6_horizon_scale) cut.h.value = records[n-1].ts;
    if (p6_loss_scale) cut.h.value = records[n-1].ts;
    if (p6_failure_scale) cut.h.value=records[n-1].end;
    if (p6_context_scale) cut.Sc=(pgwt_waits_optional){true,100};
    raw_cursor raw = {0};
    raw.memory = memory;
    raw.records = records;
    raw.n = n;
    raw.input = in;
    pgwt_waits_cursor cursor = {&raw, raw_rewind, raw_next};
    pgwt_life *empty = NULL, *built = NULL;
    p6_work_reset();
    int rc = pgwt_life_open(&config, &in, &empty);
    if (!rc) rc = pgwt_life_rebuild(empty, &cursor, &cut, &built);
    uint64_t rebuild_work[7];
    p6_work_snapshot(rebuild_work);
    int closed = pgwt_life_close(empty);
    if (!rc) rc = closed;
    if (append) {
        if (rc) { (void)pgwt_life_close(built);free(records);return 2; }
        int result = p6_a_scale_run(built, &raw, records, n, cut, config);free(records);return result;
    }
    size_t retained = account.used;
    size_t rebuild_peak = account.peak;
    account.peak = account.used;
    pgwt_life *shared = NULL;
    pgwt_waits_cursor no_delta = {NULL, p6_empty_rewind, p6_empty_next};
    pgwt_life_step resume_step = PGWT_LIFE_NEEDS_BATCH;
    p6_work_reset();
    if (!rc) rc = pgwt_life_resume(built, &no_delta, &cut, &shared, &resume_step);
    if (!rc && (resume_step != PGWT_LIFE_READY || !shared)) rc = -4;
    uint64_t resume_work[7];
    p6_work_snapshot(resume_work);
    size_t resume_retained = account.used, resume_peak = account.peak;
    buffer cumulative = {0}, trailing = {0};
    cumulative.memory = trailing.memory = memory;
    pgwt_a_json cj = {&cumulative, json_write}, tj = {&trailing, json_write};
    pgwt_life_query live_q = {{true, 0, cut.W}, {"zero", {true, 0}, false}, "scale-live", 0};
    p6_work_reset();
    if (!rc) rc = pgwt_life_live_project(shared, &live_q, &cj, NULL);
    uint64_t cumulative_work[7];
    p6_work_snapshot(cumulative_work);
    live_q.window.l = cut.W - UINT64_C(60000000000);
    p6_work_reset();
    if (!rc) rc = pgwt_life_live_project(shared, &live_q, &tj, NULL);
    uint64_t trailing_work[7];
    p6_work_snapshot(trailing_work);
    pgwt_life *advanced = NULL;
    pgwt_life_cut advanced_cut = cut;
    ++advanced_cut.W;
    ++advanced_cut.b;
    p6_work_reset();
    account.peak = account.used;
    if (!rc) rc = pgwt_life_resume(shared, &no_delta, &advanced_cut, &advanced, &resume_step);
    if (!rc && (resume_step != PGWT_LIFE_READY || !advanced)) rc = -4;
    pgwt_life_comparison comparison;
    if (!rc) rc = pgwt_life_compare(shared, advanced, &comparison);
    if (!rc && (!comparison.identity_equal || !comparison.preserved || comparison.first_direct_ordinal.present)) rc = -4;
    uint64_t advance_work[7];
    p6_work_snapshot(advance_work);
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
    p6_work_reset();
    if (!rc) rc = pgwt_life_project(built, &q, NULL, &pj);
    uint64_t projection_work[7];
    p6_work_snapshot(projection_work);
    session range_session;
    memset(&range_session, 0, sizeof(range_session));
    if (!rc) rc = session_open(&range_session, memory, &stream);
    p6_range_sink rs;
    memset(&rs, 0, sizeof(rs));
    rs.destination = &range_session;
    rs.window = window;
    rs.b = cut.b;
    pgwt_a_sink range_sink = {&rs, p6_range_emit};
    p6_work_reset();
    if (!rc) rc = pgwt_life_replay_range(built, window, &range_sink);
    uint64_t range_work[7];
    p6_work_snapshot(range_work);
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
                              const pgwt_a_wake *wake, const pgwt_a_window *windows, size_t count)
{
    size_t differences = 0;
    fputs(",\"accounting\":[", stdout);
    for (size_t w = 0; w < count; ++w) {
        buffer actual = {0}, oracle = {0};
        actual.memory = oracle.memory = memory;
        pgwt_a_json aj = {&actual, json_write}, bj = {&oracle, json_write};
        pgwt_life_query q = {windows[w], *wake, "append", w};
        pgwt_a_cursor cursor = {batch, session_rewind, session_next};
        uint64_t before = life_work[3];
        int rc = pgwt_life_project(life, &q, NULL, &aj);
        if (!rc && life_work[3] != before) rc = -4;
        if (!rc) rc = pgwt_accounting_query(PGWT_STREAM_VALID, &q.wake, &cursor, q.window,
                                             q.scenario, w, &memory, &bj);
        if (!rc && (actual.n != oracle.n || memcmp(actual.p, oracle.p, actual.n))) ++differences;
        if (!rc) {
            if (w) fputc(',', stdout);
            fputs((const char *)actual.p, stdout);
        }
        buffer_free(&actual);
        buffer_free(&oracle);
        if (rc) return rc;
    }
    fputc(']', stdout);
    printf(",\"project_mismatch\":%zu", differences);
    return 0;
}
static int p6_same_files(FILE *, FILE *);
static int p6_append_ranges(pgwt_life *, pgwt_life *, pgwt_waits_memory,
                            const void *, const pgwt_a_window *, size_t);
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
        const char *phase = "read";
        uint64_t active_state = 0;
        p6_w_fixture old;
        int rc = p6_w_fixture_read(&old, (uint32_t)get64(header), get64(header + 8), &token);
        pgwt_waits_cursor full = {&old.source, p6_origin_rewind, p6_origin_next};
        pgwt_life *empty = NULL, *trusted = NULL;
        if (!rc) { phase = "open";rc = pgwt_life_open(&config, &old.input, &empty); }
        if (!rc) { phase = "initial B";rc = pgwt_life_rebuild(empty, &full, &old.cut, &trusted); }
        int closed = pgwt_life_close(empty);
        if (!rc) rc = closed;
        fputs("{\"steps\":[", stdout);
        for (uint64_t state = 1; state < states && !rc; ++state) {
            active_state = state;
            p6_w_fixture next;
            rc = p6_w_fixture_read(&next, (uint32_t)get64(header), get64(header + 8), &token);
            session copies[4];
            memset(copies, 0, sizeof(copies));
            pgwt_a_sink sinks[4];
            for (unsigned i = 0; i < 4; ++i) {
                sinks[i] = (pgwt_a_sink){&copies[i], session_emit};
                if (!rc) rc = session_open(&copies[i], memory, &token);
            }
            uint64_t full_replay[2][7]={{0}},full_audit[7]={0},full_output[2]={0};
            p6_work_reset();
            if (!rc) rc = pgwt_life_replay(trusted, &sinks[0]);
            p6_work_snapshot(full_replay[0]);full_output[0]=life_output_items;
            p6_origin_cursor delta;
            memset(&delta, 0, sizeof(delta));
            pgwt_stream_record *delta_records = NULL;
            if (!rc) rc = p6_selected_delta(&old, &next, &delta, &delta_records);
            pgwt_waits_cursor cursor = {&delta, p6_origin_rewind, p6_origin_next};
            pgwt_life *candidate = NULL, *batch = NULL;
            pgwt_life_step step = PGWT_LIFE_NEEDS_BATCH;
            memset(life_work, 0, sizeof(life_work));
            memset(visits, 0, sizeof(visits));
            life_route_reason = NULL;life_rows = 0;life_batch_work = 0;
            size_t baseline = account.used;
            account.peak = account.used;
            reached=false;
            if (!rc) { phase = "resume";rc = pgwt_life_resume(trusted, &cursor, &next.cut, &candidate, &step); }
            bool candidate_reached=reached;
            uint64_t work[7];
            memcpy(work, life_work, sizeof(work));
            work[0] += visits[0] + life_batch_work;work[2] += visits[1];work[1] += visits[2];
            size_t retained = account.used - baseline, peak = account.peak - baseline;
            if (!rc && ((step == PGWT_LIFE_READY) != (candidate != NULL))) rc = -4;
            free(delta_records);
            full.ctx = &next.source;
            reached=false;
            uint64_t rebuild_work[7] = {0};
            if (!rc && step == PGWT_LIFE_NEEDS_BATCH) {
                p6_work_reset();
                rc = pgwt_life_rebuild(trusted, &full, &next.cut, &candidate);
                p6_work_snapshot(rebuild_work);
            }
            bool fallback_reached=reached;
            uint64_t candidate_rows = life_rows;
            const char *candidate_reason = life_route_reason;
            uint64_t refresh_work[7] = {0};
            if (!rc && !next.cut.finished) {
                phase = "unchanged refresh";
                pgwt_waits_cursor empty_delta = {NULL, p6_empty_rewind, p6_empty_next};
                pgwt_life *refreshed = NULL;pgwt_life_step refresh_step;
                memset(life_work, 0, sizeof(life_work));
                rc = pgwt_life_resume(candidate, &empty_delta, &next.cut, &refreshed, &refresh_step);
                memcpy(refresh_work, life_work, sizeof(refresh_work));
                if (!rc && (refresh_step != PGWT_LIFE_READY || !refreshed || refresh_work[1] || refresh_work[2] ||
                    refresh_work[3] || refresh_work[6])) rc = -4;
                if (!rc) { rc = pgwt_life_close(candidate);candidate = refreshed; }
                else (void)pgwt_life_close(refreshed);
            }
            life_route_reason = candidate_reason;
            if (!rc) { phase = "oracle B";rc = pgwt_life_rebuild(trusted, &full, &next.cut, &batch); }
            life_rows = candidate_rows;
            pgwt_life_comparison checked, audited;
            reached=false;
            if (!rc) { phase = "compare";rc = pgwt_life_compare(trusted, candidate, &checked); }
            bool comparison_reached=reached;
            p6_work_reset();reached=false;
            if (!rc) { phase = "audit compare";rc = pgwt_life_compare_audit(trusted, candidate, &audited); }
            p6_work_snapshot(full_audit);
            bool audit_reached=reached;
            bool audit_mismatch = !rc && (checked.identity_equal != audited.identity_equal || checked.preserved != audited.preserved ||
                checked.first_direct_ordinal.present != audited.first_direct_ordinal.present ||
                (checked.first_direct_ordinal.present && checked.first_direct_ordinal.value != audited.first_direct_ordinal.value));
            if (!rc) rc = pgwt_life_replay(trusted, &sinks[1]);
            p6_work_reset();
            if (!rc) { phase = "candidate replay";rc = pgwt_life_replay(candidate, &sinks[2]); }
            p6_work_snapshot(full_replay[1]);full_output[1]=life_output_items;
            if (!rc) rc = pgwt_life_replay(batch, &sinks[3]);
            if (!rc) {
                if (state > 1) fputc(',', stdout);
                printf("{\"route\":\"%s\",\"retained\":%zu,\"peak\":%zu,\"work\":",
                       step == PGWT_LIFE_READY ? "READY" : "NEEDS_BATCH", retained, peak);
                p6_print_counters(work);
                fputs(",\"rebuild_work\":", stdout);p6_print_counters(rebuild_work);
                fputs(",\"refresh_work\":", stdout);p6_print_counters(refresh_work);
                fputs(",\"full_replay_work\":[",stdout);p6_print_counters(full_replay[0]);fputc(',',stdout);
                p6_print_counters(full_replay[1]);printf("],\"full_replay_output\":[%" PRIu64 ",%" PRIu64 "]",full_output[0],full_output[1]);fputs(",\"full_audit_work\":",stdout);p6_print_counters(full_audit);
                printf(",\"mutant_reached\":%s",candidate_reached ? "true":"false");
                printf(",\"fallback_mutant_reached\":%s",fallback_reached ? "true":"false");
                printf(",\"comparison_mutant_reached\":%s",comparison_reached ? "true":"false");
                printf(",\"audit_mutant_reached\":%s",audit_reached ? "true":"false");
                printf(",\"comparison_audit_mismatch\":%s",audit_mismatch ? "true":"false");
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
                reached=false;
                phase="live figures";
                if (!rc && !next.cut.finished) rc = p6_live_fields(candidate, &next.cut, memory);
                phase="window objects";
                if (!rc && append_windows) {
                    raw_cursor run_raw = {0};run_raw.memory = memory;
                    run_raw.records = next.stream.run_records;run_raw.n = next.stream.run_record_count;
                    pgwt_waits_cursor run_cursor = {&run_raw, raw_rewind, raw_next};
                    pgwt_a_wake wake;
                    rc = pgwt_accounting_wake(&run_cursor, &memory, &wake);
                    if (!rc) rc = p6_append_queries(candidate, &copies[3], memory, &wake, windows, (size_t)window_count);
                }
                phase="range closure";
                if (!rc && append_windows) rc = p6_append_ranges(candidate, batch, memory, &token, windows, (size_t)window_count);
                printf(",\"query_mutant_reached\":%s",reached ? "true":"false");
                printf(",\"route_reason\":\"%s\",\"frontier_rows\":%" PRIu64,
                    step == PGWT_LIFE_READY ? "incremental" : life_route_reason ? life_route_reason : "UNREPORTED", life_rows);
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
            fprintf(stderr, "LIFE_HISTORY execution=%s used=%zu state=%" PRIu64 " phase=%s\n", execution(rc), account.used, active_state, phase);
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
    int rc = 0;
#ifdef PGWT_P6_MIGRATION
    if (p6_migration_metrics) rc=p6_migration_check(&complete,&cut);
#endif
    if (!rc) rc = pgwt_waits_machine_rebuild(&config, &input, &complete, &cut, &trusted);
    size_t before = account.used;
    p6_one_record one = {records[n], (UINT64_C(1) << 40) + n, false};
    pgwt_waits_cursor delta = {&one, p6_one_rewind, p6_one_next};
    cut.W += 10;
    cut.b = cut.W;
    cut.h.value = records[n].ts;
    pgwt_life_step step = PGWT_LIFE_NEEDS_BATCH;
    account.peak = account.used;
    p6_work_reset();
    phase = "resume";
    if (!rc) rc = pgwt_waits_machine_resume(trusted, &delta, &cut, &candidate, &step);
    if (!rc && (step != PGWT_LIFE_READY || !candidate)) rc = -4;
    size_t retained = account.used, peak = account.peak;
    uint64_t work[7];
    p6_work_snapshot(work);
    pgwt_waits_result result;
    uint64_t null_work[2][7] = {{0}};
    for (unsigned i=0;i<2 && !rc;++i) {
        p6_work_reset();
        rc=pgwt_waits_machine_project(i ? candidate:trusted,NULL,&result);
        p6_work_snapshot(null_work[i]);
        if (!rc && (result.verdict!=input.upstream || result.source_token!=input.source_token)) rc=-4;
    }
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
#ifdef PGWT_P6_MIGRATION
    if (!rc && p6_migration_metrics) {
        pgwt_waits_cursor all={&comparison.raw,raw_rewind,raw_next};
        rc=p6_migration_check(&all,&cut);
    }
#endif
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
    fputs(",\"null_waits\":[",stdout);p6_print_counters(null_work[0]);fputc(',',stdout);
    p6_print_counters(null_work[1]);fputc(']',stdout);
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
typedef struct { p6_one_record one;accountant *account; } p6_io_delta;
static int p6_io_delta_rewind(void *ctx)
{
    p6_io_delta *d=ctx;int rc=fault(d->account,RAW);
    return rc ? rc:p6_one_rewind(&d->one);
}
static int p6_io_delta_next(void *ctx,pgwt_stream_record *record,uint64_t *ordinal,bool *eof)
{
    p6_io_delta *d=ctx;int rc=fault(d->account,RAW);
    return rc ? rc:p6_one_next(&d->one,record,ordinal,eof);
}
typedef struct { raw_cursor *raw;uint64_t last; } p6_io_full;
static int p6_io_full_rewind(void *ctx)
{ return raw_rewind(((p6_io_full *)ctx)->raw); }
static int p6_io_full_next(void *ctx,pgwt_stream_record *record,uint64_t *ordinal,bool *eof)
{
    p6_io_full *source=ctx;
    int rc=raw_next(source->raw,record,ordinal,eof);
    if (!rc && !*eof && source->raw->pos==source->raw->n) *ordinal=source->last;
    return rc;
}
static int p6_io_resume(const char *batch_reason,const pgwt_life *trusted,
                        pgwt_waits_cursor *delta,pgwt_waits_cursor *full,
                        const pgwt_life_cut *cut,pgwt_life **candidate)
{
    pgwt_life_step step=PGWT_LIFE_NEEDS_BATCH;
    life_route_reason=NULL;
    int rc=pgwt_life_resume(trusted,delta,cut,candidate,&step);
    if (rc) return rc;
    if (!batch_reason) return step==PGWT_LIFE_READY && *candidate ? 0:-4;
    if (step!=PGWT_LIFE_NEEDS_BATCH || *candidate || !life_route_reason || strcmp(life_route_reason,batch_reason)) {
        fprintf(stderr,"IO_BATCH_ROUTE wanted=%s actual=%s step=%u candidate=%s\n",batch_reason,
            life_route_reason ? life_route_reason:"none",(unsigned)step,*candidate ? "present":"null");
        return -4;
    }
    return pgwt_life_rebuild(trusted,full,cut,candidate);
}
static int p6_io_retry_case(unsigned, uint64_t, int, uint64_t *);
static int p6_io_retry(void);
static int p6_io_case(unsigned phase, unsigned kind, uint64_t at, int code, uint64_t *counts)
{
    if (phase == 42) return p6_io_retry_case(kind, at, code, counts);
    /* Extra shapes use the same append/compare/live/range failure matrix.
     * Keep each operation's existing publication and trusted-state guards. */
    unsigned shape = phase>=22 ? 1+(phase-22)/4 : 0;
    if (shape) {
        const unsigned operations[4]={8,11,10,13};
        phase=operations[(phase-22)%4];
    }
    bool wphase = phase == 6 || phase == 7;
    bool exit_phase = phase >= 14 && phase < 22;
    unsigned exit_operation = exit_phase ? (phase-14)%4 : 0;
    accountant account = {0};
    account.limit = 1073741824;
    account.alloc_at = SIZE_MAX;
    account.code = -5;
    for (unsigned i = 0; i < 6; ++i) account.fail[i] = UINT64_MAX;
    pgwt_waits_memory memory = {&account, accounted_alloc, accounted_release};
    pgwt_life_config config = {memory, ".", P6_TEST_BUFFER_BYTES, 8};
    pgwt_stream_record records[5];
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
    if (shape==1) {
        for (unsigned i=0;i<3;++i) records[i].end=records[i].ts+3;
    } else if (shape==2) {
        records[1].kind=68;records[1].end=7;records[1].val=1;
    } else if (shape==3) {
        for (unsigned i=0;i<4;++i) records[i].val+=(uint32_t)i;
    } else if (shape==4) {
        records[0].kind=1;records[0].end=4096;records[0].val=0;
        for (unsigned i=1;i<4;++i) {
            records[i].kind=60;records[i].end=4096;records[i].val=3 | (2u<<8);
            records[i].pre0=UINT64_MAX-13;records[i].pre1=1;records[i].slp1=4096;
        }
    } else if (shape==5) {
        records[0].kind=1;records[0].end=4096;records[0].val=0;
        records[1].kind=1;records[1].end=4096;
        for (unsigned i=2;i<4;++i) { records[i].kind=61;records[i].val=1; }
        records[4]=records[3];records[4].seq=5;
        records[3]=records[0];records[3].seq=4;records[3].flags=16;records[3].ts=11;
    }
    int token = 0;
    pgwt_waits_input input = {PGWT_STREAM_VALID, &token, true, 7, 0, 20, {false, 0}};
    pgwt_life_cut cut = {20, 20, {true, 9}, {true, 10}, {false, 0}, false};
    if (shape==1) cut.h.value=records[2].end;
    if (shape==4) cut.h.value=records[2].ts;
    if (shape==5) cut.h.value=records[3].ts;
    if (!shape && (phase==12 || phase==13)) {
        cut.h.value=2;
        for (unsigned i=0;i<3;++i) { records[i].kind=1;records[i].ts=2;records[i].end=4096; }
        records[3].kind=60;records[3].end=4096;records[3].val=4 | (4u<<8);
        records[3].pre0=UINT64_MAX-13;records[3].pre1=1;records[3].slp1=4096;
    }
    if (exit_phase) {
        records[3].kind=50;records[3].end=records[3].ts;records[3].val=1;
        if (phase>=18) {
            for (unsigned i=0;i<3;++i) { records[i].kind=1;records[i].end=4096; }
            cut.h.value=records[2].ts;
        }
    }
    if ((shape==1 && records[0].end!=records[0].ts+3) ||
        (shape==2 && records[1].kind!=68) ||
        (shape==3 && records[3].val!=UINT32_C(0x05000004)) ||
        (shape==4 && (records[0].kind!=1 || records[1].kind!=60 || (records[1].val&255)!=3)) ||
        (shape==5 && (records[1].kind!=1 || records[2].kind!=61 || records[3].kind!=1 || records[3].val || records[4].kind!=61))) return 2;

    raw_cursor raw = {0};
    raw.memory = memory;
    raw.input = input;
    raw.records = records;
    size_t base_count=shape==5 ? 4:3;
    raw.n = base_count;
    pgwt_waits_cursor full = {&raw, raw_rewind, raw_next};
    pgwt_life *empty = NULL, *trusted = NULL, *candidate = NULL;
    pgwt_waits_machine *wtrusted = NULL, *wcandidate = NULL;
    life_io_kind = 8;
    int rc = pgwt_life_open(&config, &input, &empty);
    if (!rc) rc = pgwt_life_rebuild(empty, &full, &cut, &trusted);
    int closed = pgwt_life_close(empty);
    if (!rc) rc = closed;
    if (!rc && wphase) rc = pgwt_waits_machine_rebuild(&config, &input, &full, &cut, &wtrusted);
    session before, after, ranged;
    memset(&before, 0, sizeof(before));
    memset(&after, 0, sizeof(after));
    memset(&ranged, 0, sizeof(ranged));
    if (!rc) rc = session_open(&before, memory, &token);
    if (!rc) rc = session_open(&after, memory, &token);
    if (!rc) rc = session_open(&ranged, memory, &token);
    pgwt_a_sink bs = {&before, session_emit}, as = {&after, session_emit};
    if (!rc) rc = wphase ? p6_w_projection(wtrusted, &before, &token) : pgwt_life_replay(trusted, &bs);
    buffer original = {0}, repeated = {0}, output = {0};
    original.memory = repeated.memory = output.memory = memory;
    pgwt_a_json oj = {&original, json_write}, rj = {&repeated, json_write}, out = {&output, json_write};
    pgwt_life_query q = {{true, 0, 20}, {"zero", {true, 0}, false}, "io", 0};
    if (!rc) rc = pgwt_life_live_project(trusted, &q, &oj, NULL);
    size_t baseline = account.used;
    pgwt_life_cut next = {30, 30, {true, 23}, {true, 30}, {false, 0}, false};
    if (!shape && (phase==12 || phase==13)) next.h.value=22;
    if (shape==4) next.h.value=records[3].ts;
    if (exit_phase) {
        next.b=records[3].ts;next.exit_stamp=(pgwt_waits_optional){true,records[3].ts};
        next.h=cut.h;
    }
    p6_io_delta one = {{records[base_count], (UINT64_C(1)<<40)+base_count, false},&account};
    pgwt_waits_cursor delta = {&one, p6_io_delta_rewind, p6_io_delta_next};
    raw.n = base_count+1;
    const char *batch_reason=shape==4 ? "O1_only_old_h":shape==5 ? "kind61":NULL;
    p6_io_full full_source={&raw,one.one.ordinal};
    pgwt_waits_cursor batch_full={&full_source,p6_io_full_rewind,p6_io_full_next};
    pgwt_waits_cursor *replacement_full=batch_reason ? &batch_full:&full;
    if (!rc && phase == 4) rc = pgwt_life_rebuild(trusted, &full, &next, &candidate);
    if (!rc && phase == 5) {
        next.h = cut.h;
        pgwt_waits_cursor no_delta = {NULL, p6_empty_rewind, p6_empty_next};
        pgwt_life_step step;
        rc = pgwt_life_resume(trusted, &no_delta, &next, &candidate, &step);
        if (!rc && (step != PGWT_LIFE_READY || !candidate)) rc = -4;
    }
    if (!rc && (phase == 9 || phase == 10 || phase == 11 || phase==13 || (exit_phase && exit_operation))) {
        rc=p6_io_resume(batch_reason,trusted,&delta,replacement_full,&next,&candidate);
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
    account.allocations=0;
    memset(account.calls,0,sizeof(account.calls));
    if (kind==9) { account.alloc_at=(size_t)at;account.code=code;life_io_kind=8; }
    if (kind==10 || kind==11 || kind==12) {
        unsigned callback=kind==10 ? RAW:kind==11 ? JSON:SINK;
        account.fail[callback]=at;account.code=code;life_io_kind=8;
    }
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
    } else if (phase==8 || phase==12 || (exit_phase && !exit_operation)) {
        operation=p6_io_resume(batch_reason,trusted,&delta,replacement_full,&next,&candidate);
    } else if (phase==9) {
        operation=pgwt_life_close(candidate);candidate=NULL;
    } else if (phase==10 || (exit_phase && exit_operation==2)) {
        q.window=(pgwt_a_window){true,2,24};
        operation=pgwt_life_live_project(candidate,&q,&out,&out);
    } else if (phase==11 || (exit_phase && exit_operation==1)) {
        pgwt_life_comparison comparison;
        operation=pgwt_life_compare(trusted,candidate,&comparison);
        if (!operation && (!comparison.identity_equal || !comparison.preserved || comparison.first_direct_ordinal.present)) operation=-4;
    } else if (phase==13 || (exit_phase && exit_operation==3)) {
        p6_range_sink sink;memset(&sink,0,sizeof(sink));sink.destination=&ranged;
        sink.window=(pgwt_a_window){true,5,24};sink.b=30;
        pgwt_a_sink destination={&sink,p6_range_emit};
        operation=pgwt_life_replay_range(candidate,sink.window,&destination);
    } else {
        operation = p6_w_projection(wcandidate, &ranged, &token);
    }
    memcpy(counts, life_io_calls, sizeof(life_io_calls));
    life_io_kind = 8;
    if (kind==8) { counts[8]=account.allocations;counts[9]=account.calls[RAW];counts[10]=account.calls[JSON];counts[11]=account.calls[SINK]; }
    account.alloc_at=SIZE_MAX;account.fail[RAW]=account.fail[JSON]=account.fail[SINK]=UINT64_MAX;
    int expected = kind < 8 || kind>=9 ? code : 0;
    bool exposed = operation && candidate && (phase < 2 || phase==8 || phase==12 || (exit_phase && !exit_operation));
    if (p6_publication_control && operation == expected && exposed) {
        ++p6_publication_exposed;
        if (reached) ++p6_publication_reached;
    } else if (operation != expected || exposed || (operation && wcandidate && phase == 6)) {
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
    if (!rc) rc = wphase ? p6_w_projection(wtrusted, &after, &token) : pgwt_life_replay(trusted, &as);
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
    for (unsigned phase = 0; phase < 42; ++phase) {
        uint64_t counts[12], calls[12];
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
        if (phase==8 || phase==10 || phase==12 || phase==13 || phase>=14) {
            for (uint64_t at=0;at<counts[8];++at) {
                for (int code=-1;code>=-5;--code) {
                    if (code==-3 || code==-4) continue;
                    if (p6_io_case(phase,9,at,code,calls)) return 2;
                    ++injections;
                }
            }
            printf("A_ALLOCATION_PHASE phase=%u allocations=%" PRIu64 " LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS\n",phase,counts[8]);
        }
        if (phase==8 || phase==10 || phase==12 || phase==13 || (phase>=14 && (phase-14)%4!=1)) {
            unsigned exit_operation=phase>=14 ? (phase-14)%4 : 0;
            unsigned slot=(phase==8 || phase==12 || (phase>=14 && !exit_operation)) ? 9:
                (phase==10 || (phase>=14 && exit_operation==2)) ? 10:11;
            if (!counts[slot]) return 2;
            for (uint64_t at=0;at<counts[slot];++at) {
                for (int code=-3;code>=-5;code-=2) {
                    if (p6_io_case(phase,slot+1,at,code,calls)) return 2;
                    ++injections;
                }
            }
            printf("A_CALLBACK_PHASE phase=%u callbacks=%" PRIu64 " IO_CANCELLED=PASS trusted=equal cleanup=PASS\n",phase,counts[slot]);
        }
        printf("IO_PHASE phase=%u events=[", phase);
        for (unsigned kind = 0; kind < 8; ++kind) printf("%s%" PRIu64, kind ? "," : "", counts[kind]);
        puts("] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal");
        if (phase>=22) printf("INDEX_IO_SHAPE shape=%s operation=%s all_reached_failures=PASS\n",
            phase<26 ? "touching_calls":phase<30 ? "masks_snapshots":phase<34 ? "catalog_growth":phase<38 ? "O1_only_h_B":"store_loss_B",
            (phase-22)%4==0 ? "append":(phase-22)%4==1 ? "compare":(phase-22)%4==2 ? "live":"range");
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
    pgwt_life_config config = {memory, ".", P6_TEST_BUFFER_BYTES, 8};
    uint64_t offset = 0;
    int rc = pgwt_life_sparse_check(&config, &offset);
    if (rc || account.used || account.bad_release) return 2;
    printf("WIDE_OFFSETS metadata_index_sources=%" PRIu64 " ordinal_bits=41 sources=2 used=%zu peak=%zu\n",
           offset, account.used, account.peak);
    return 0;
}

typedef struct { accountant *account;size_t required,charged; } p6_workspace_state;
static int p6_workspace_observe(void *ctx,size_t required)
{
    p6_workspace_state *state=ctx;
    state->required=required;
    state->charged=state->account->used-state->account->allocations*sizeof(allocation);
    return 0;
}
static int p6_workspace_probe(void)
{
    for (unsigned index=0;index<2;++index) {
        accountant account={0};account.limit=1073741824;account.alloc_at=SIZE_MAX;
        pgwt_waits_memory memory={&account,accounted_alloc,accounted_release};
        pgwt_life_config config={memory,".",index ? 65536:256,8};
        p6_workspace_state state={&account,0,0};reached=false;
        int rc=pgwt_life_workspace_check(&config,&state,p6_workspace_observe);
        if (rc || account.used || account.bad_release) return 2;
        printf("{\"buffer\":%zu,\"required\":%zu,\"charged\":%zu,\"used\":%zu,\"reached\":%s}\n",
               config.buffer_bytes,state.required,state.charged,account.used,reached ? "true":"false");
    }
    return 0;
}
static int p6_publication_probe(void)
{
    uint64_t counts[12],calls[12];p6_publication_control=true;
    p6_publication_exposed=p6_publication_reached=0;
    if (p6_io_case(8,8,UINT64_MAX,-3,counts)) return 2;
    uint64_t attempts=0;
    for (unsigned kind=0;kind<8;++kind) for (uint64_t at=0;at<counts[kind];++at) {
        reached=false;
        if (p6_io_case(8,kind,at,-3,calls)) return 2;
        ++attempts;
    }
    for (uint64_t at=0;at<counts[8];++at) {
        reached=false;
        if (p6_io_case(8,9,at,-1,calls)) return 2;
        ++attempts;
    }
    p6_publication_control=false;
    printf("{\"attempts\":%" PRIu64 ",\"exposed\":%" PRIu64 ",\"reached\":%" PRIu64
           ",\"trusted_preserved\":true,\"used\":0}\n",attempts,p6_publication_exposed,p6_publication_reached);
    return 0;
}

typedef struct { raw_cursor raw;uint64_t last_ordinal; } p6_scale_source;
static int p6_scale_source_rewind(void *ctx)
{ return raw_rewind(&((p6_scale_source *)ctx)->raw); }
static int p6_scale_source_next(void *ctx,pgwt_stream_record *record,uint64_t *ordinal,bool *eof)
{
    p6_scale_source *source=ctx;
    int rc=raw_next(&source->raw,record,ordinal,eof);
    if (!rc && !*eof && source->raw.pos==source->raw.n) *ordinal=source->last_ordinal;
    return rc;
}
typedef struct { raw_cursor raw;uint64_t base; } p6_extended_source;
static int p6_extended_rewind(void *ctx)
{ return raw_rewind(&((p6_extended_source *)ctx)->raw); }
static int p6_extended_next(void *ctx,pgwt_stream_record *record,uint64_t *ordinal,bool *eof)
{
    p6_extended_source *source=ctx;
    int rc=raw_next(&source->raw,record,ordinal,eof);
    if (!rc && !*eof && *ordinal>=source->base) *ordinal+=UINT64_C(1)<<40;
    return rc;
}
static void p6_hash_number(p6_replay_size *size,uint64_t value)
{
    unsigned char bytes[8];
    for (unsigned i=0;i<8;++i) bytes[i]=(unsigned char)(value>>(8*i));
    size->hash=hash_bytes(size->hash,bytes,sizeof(bytes));
    if (size->canonical && !size->error)
        size->error=json_write(size->canonical,bytes,sizeof(bytes));
    if (size->capture && !size->error && fwrite(bytes,1,sizeof(bytes),size->capture)!=sizeof(bytes))
        size->error=-3;
}
static void p6_hash_option(p6_replay_size *size,pgwt_waits_optional value)
{
    p6_hash_number(size,value.present);
    if (value.present) p6_hash_number(size,value.value);
}
static void p6_hash_string(p6_replay_size *size,const char *value)
{
    p6_hash_number(size,value!=NULL);
    if (value) {
        size_t length=strlen(value)+1;
        size->hash=hash_bytes(size->hash,(const unsigned char *)value,length);
        if (size->canonical && !size->error)
            size->error=json_write(size->canonical,(const unsigned char *)value,length);
        if (size->capture && !size->error && fwrite(value,1,length,size->capture)!=length)
            size->error=-3;
    }
}
static void p6_hash_row(p6_replay_size *size,pgwt_a_row row)
{
    p6_hash_string(size,row.class_name);p6_hash_string(size,row.cause);
    p6_hash_number(size,row.word.known);
    if (row.word.known) p6_hash_number(size,row.word.value);
}
/* Test-sink work is outside candidate counters. Fingerprint every typed
 * representation field, without pointers, native padding or borrowed state. */
static int p6_measured_replay(void *ctx,const pgwt_a_item *item)
{
    p6_replay_size *size=ctx;++size->objects;
    p6_hash_number(size,item->tag);p6_hash_number(size,item->id);
    p6_hash_option(size,item->observation_id);p6_hash_option(size,item->raw_ordinal);
    switch (item->tag) {
    case PGWT_A_LIFE:
        p6_hash_number(size,item->value.life.input.upstream);
        p6_hash_number(size,item->value.life.input.has_lifetime);
        p6_hash_number(size,item->value.life.input.pid);
        p6_hash_number(size,item->value.life.input.lifetime_index);
        p6_hash_number(size,item->value.life.input.stop);
        p6_hash_option(size,item->value.life.input.exit_stamp);
        p6_hash_option(size,item->value.life.a);p6_hash_number(size,item->value.life.b);
        p6_hash_number(size,item->value.life.ends_at_exit);break;
    case PGWT_A_OBSERVATION: {
        ++size->observations;
        const pgwt_waits_observation *o=&item->value.observation;
        uint64_t numbers[]={o->id,o->observed_at,o->episode,o->word,o->word_unknown,o->no_kernel_wait,o->note_count,o->source_seqs.count};
        for (size_t i=0;i<sizeof(numbers)/sizeof(*numbers);++i) p6_hash_number(size,numbers[i]);
        const char *strings[]={o->kind,o->word_status,o->timing_source,o->call_family,o->start_status,o->end_status,o->ownership};
        for (size_t i=0;i<sizeof(strings)/sizeof(*strings);++i) p6_hash_string(size,strings[i]);
        pgwt_waits_optional options[]={o->syscall,o->start,o->end,o->end_upper,o->duration_ns,o->call_seq};
        for (size_t i=0;i<sizeof(options)/sizeof(*options);++i) p6_hash_option(size,options[i]);
        for (size_t i=0;i<o->note_count;++i) p6_hash_string(size,o->notes[i]);
        break;
    }
    case PGWT_A_SUPPORT:
        p6_hash_number(size,item->value.support.s);p6_hash_number(size,item->value.support.e);
        p6_hash_number(size,item->value.support.word.known);p6_hash_number(size,item->value.support.word.value);
        p6_hash_string(size,item->value.support.cause);p6_hash_number(size,item->value.support.named);
        p6_hash_number(size,item->value.support.uncertain);p6_hash_number(size,item->value.support.unclassified);break;
    case PGWT_A_MASK:
        p6_hash_number(size,item->value.mask.s);p6_hash_number(size,item->value.mask.e);break;
    case PGWT_A_BOUNDARY:
        p6_hash_number(size,item->value.boundary.stamp);p6_hash_number(size,item->value.boundary.roles);break;
    case PGWT_A_SNAPSHOT:
        p6_hash_number(size,item->value.snapshot.stamp);p6_hash_number(size,item->value.snapshot.p);
        p6_hash_number(size,item->value.snapshot.s);break;
    case PGWT_A_SEGMENT:
        p6_hash_number(size,item->value.segment.s);p6_hash_number(size,item->value.segment.e);
        p6_hash_row(size,item->value.segment.row);p6_hash_number(size,item->value.segment.reasons);
        p6_hash_number(size,item->value.segment.cpu);p6_hash_number(size,item->value.segment.rq);
        p6_hash_number(size,item->value.segment.asleep);break;
    case PGWT_A_COUNT:
        p6_hash_number(size,item->value.count.stamp);p6_hash_string(size,item->value.count.category);
        p6_hash_number(size,item->value.count.word.known);p6_hash_number(size,item->value.count.word.value);break;
    case PGWT_A_ROW:p6_hash_row(size,item->value.row);break;
    case PGWT_A_QUALIFICATION:p6_hash_string(size,item->value.qualification);break;
    }
    if (item->tag==PGWT_A_OBSERVATION) {
        const pgwt_waits_sources *sources=&item->value.observation.source_seqs;
        uint32_t values[256];
        for (uint64_t at=0;at<sources->count;) {
            size_t got=0;int rc=sources->read(sources->ctx,at,values,256,&got);
            if (rc) return rc;
            if (!got || got>256 || got>sources->count-at) return -4;
            for (size_t i=0;i<got;++i) p6_hash_number(size,values[i]);
            size->sources+=got;at+=got;
        }
    }
    return size->error;
}
typedef struct {
    p6_replay_size values;
    pgwt_a_window window;
    uint64_t b, last[10];
    bool seen[10];
    unsigned tag;
    const void *token;
    uint64_t invalid;
    bool report_keys, key_seen;
} p6_comparison_range;
static int p6_comparison_range_emit(void *ctx,const pgwt_a_item *item)
{
    p6_comparison_range *state=ctx;
    unsigned tag=(unsigned)item->tag;
    if (tag>9) return -4;
    if (state->report_keys) {
        printf("%s[%u,%" PRIu64 "]",state->key_seen ? ",":"",tag,item->id);
        state->key_seen=true;
    }
    if (tag<state->tag || (state->seen[tag] && item->id<=state->last[tag])) ++state->invalid;
    state->seen[tag]=true;state->last[tag]=item->id;state->tag=tag;
    if (tag==PGWT_A_LIFE) {
        state->b=item->value.life.b;
        if (item->value.life.input.source_token!=state->token) ++state->invalid;
    }
    if (tag==PGWT_A_SEGMENT && !(item->value.segment.s<state->window.r && item->value.segment.e>state->window.l)) ++state->invalid;
    if (tag==PGWT_A_COUNT && !(state->window.l<=item->value.count.stamp &&
        item->value.count.stamp<state->window.r && item->value.count.stamp<=state->b)) ++state->invalid;
    return p6_measured_replay(&state->values,item);
}
static int p6_append_ranges(pgwt_life *life,pgwt_life *batch,pgwt_waits_memory memory,
                            const void *token,const pgwt_a_window *windows,size_t count)
{
    size_t differences=0;uint64_t invalid=0;
    fputs(",\"range_keys\":[",stdout);
    for (size_t w=0;w<count;++w) {
        fputs(w ? ",[":"[",stdout);
        buffer canonical[2];memset(canonical,0,sizeof(canonical));
        p6_comparison_range stages[2];memset(stages,0,sizeof(stages));
        int rc=0;
        for (unsigned i=0;i<2 && !rc;++i) {
            canonical[i].memory=memory;stages[i].values.canonical=&canonical[i];
            stages[i].window=windows[w];stages[i].token=token;
            stages[i].report_keys=i==0;
            pgwt_a_sink sink={&stages[i],p6_comparison_range_emit};
            rc=pgwt_life_replay_range(i ? batch:life,windows[w],&sink);
            if (!i) fputs("]",stdout);
        }
        /* This compares the exact typed encoding, including every original
         * sparse ID and every source entry. The fingerprint is not the gate. */
        if (!rc && (canonical[0].n!=canonical[1].n ||
            memcmp(canonical[0].p,canonical[1].p,canonical[0].n))) ++differences;
        invalid+=stages[0].invalid+stages[1].invalid;
        buffer_free(&canonical[0]);buffer_free(&canonical[1]);
        if (rc) return rc;
    }
    fputs("]",stdout);
    printf(",\"range_diffs\":%zu,\"range_windows\":%zu,\"range_invalid\":%" PRIu64,differences,count,invalid);
    return 0;
}
static int p6_a_scale_run(pgwt_life *trusted,raw_cursor *raw,pgwt_stream_record *records,
                          size_t n,pgwt_life_cut cut,pgwt_life_config config)
{
    accountant *account=config.memory.ctx;
    pgwt_waits_memory memory=config.memory;
    pgwt_stream_record *record=&records[n];
    *record=records[n-1];record->seq=(uint32_t)(n+1);record->flags=16;
    record->ts=cut.W+2;record->end=cut.W+3;
    if (p6_mask_scale) { record->kind=20;record->val=UINT32_C(0x05000001); }
    if (p6_horizon_scale) { record->ts=records[n-1].ts+2;record->end=4096; }
    if (p6_loss_scale) { record->kind=61;record->val=1; }
    if (p6_failure_scale) { record->ts=records[n-1].ts;record->flags=144; }
    if (p6_exit_scale) { record->kind=50;record->end=record->ts;record->val=1; }
    pgwt_life_cut after=cut;after.W+=10;after.b=after.W;
    after.h=(pgwt_waits_optional){true,record->end};after.Sc=(pgwt_waits_optional){true,p6_context_scale ? 100:after.W};
    if (p6_horizon_scale) after.h.value=record->ts;
    if (p6_exit_scale) { after.exit_stamp=(pgwt_waits_optional){true,record->ts};after.b=record->ts; }
    p6_one_record one={*record,(UINT64_C(1)<<40)+n,false};
    pgwt_waits_cursor delta={&one,p6_one_rewind,p6_one_next};
    pgwt_life *candidate=NULL,*batch=NULL;
    pgwt_life_step step=PGWT_LIFE_NEEDS_BATCH;
    size_t before=account->used;account->peak=before;
    p6_work_reset();
    life_route_reason=NULL;life_rows=0;life_batch_work=0;
    const char *phase="append";
    int rc=pgwt_life_resume(trusted,&delta,&after,&candidate,&step);
    uint64_t append[7];p6_work_snapshot(append);
    uint64_t replacement[7]={0},replacement_work[3][7]={{0}};
    bool replacement_reached[3]={false,false,false};
    p6_replay_size replacement_sizes[3]={{0},{0},{0}};
    if (!rc && (p6_horizon_scale || p6_loss_scale)) {
        const char *reason=p6_horizon_scale ? "O1_only_old_h":"kind61";
        if (step!=PGWT_LIFE_NEEDS_BATCH || candidate || !life_route_reason || strcmp(life_route_reason,reason)) rc=-4;
        p6_scale_source source={*raw,one.ordinal};source.raw.n=n+1;
        pgwt_waits_cursor complete={&source,p6_scale_source_rewind,p6_scale_source_next};
        if (!rc) { phase="mandatory B";p6_work_reset();reached=false;rc=pgwt_life_rebuild(trusted,&complete,&after,&candidate);p6_work_snapshot(replacement);replacement_reached[0]=reached; }
        if (!rc) {
            memcpy(replacement_work[0],replacement,sizeof(replacement));
            replacement_sizes[0].capture=p6_b_capture;
            pgwt_a_sink measured={&replacement_sizes[0],p6_measured_replay};
            phase="replacement output size";rc=pgwt_life_replay(candidate,&measured);
        }
    } else if (!rc && (step!=PGWT_LIFE_READY || !candidate)) rc=-4;
    for (unsigned round=1;p6_loss_scale && round<3 && !rc;++round) {
        records[n+round]=records[n];records[n+round].seq=(uint32_t)(n+round+1);
        records[n+round].ts=after.W+2;records[n+round].end=after.W+3;
        p6_one_record added={records[n+round],(UINT64_C(1)<<40)+n+round,false};
        pgwt_waits_cursor extra={&added,p6_one_rewind,p6_one_next};
        after.W+=10;after.b=after.W;after.h.value=added.record.end;after.Sc.value=after.W;
        pgwt_life *next=NULL;pgwt_life_step next_step=PGWT_LIFE_READY;
        phase="repeated loss preflight";life_route_reason=NULL;
        rc=pgwt_life_resume(candidate,&extra,&after,&next,&next_step);
        if (!rc && (next_step!=PGWT_LIFE_NEEDS_BATCH || next || !life_route_reason || strcmp(life_route_reason,"kind61"))) rc=-4;
        p6_extended_source source={*raw,n};source.raw.n=n+round+1;
        pgwt_waits_cursor complete={&source,p6_extended_rewind,p6_extended_next};
        if (!rc) {
            uint64_t measured[7];p6_work_reset();phase="repeated loss B";
            reached=false;
            rc=pgwt_life_rebuild(candidate,&complete,&after,&next);p6_work_snapshot(measured);
            replacement_reached[round]=reached;
            for (unsigned lane=0;lane<7;++lane) replacement[lane]+=measured[lane];
            if (!rc) {
                memcpy(replacement_work[round],measured,sizeof(measured));
                replacement_sizes[round].capture=p6_b_capture;
                pgwt_a_sink measured_output={&replacement_sizes[round],p6_measured_replay};
                phase="replacement output size";rc=pgwt_life_replay(next,&measured_output);
            }
        }
        if (!rc) { rc=pgwt_life_close(candidate);candidate=next; }
        else (void)pgwt_life_close(next);
    }
    size_t retained=account->used,peak=account->peak;
    uint64_t sc_work[7]={0};bool sc_reached=false;
    if (!rc && p6_context_scale) {
        pgwt_life *next=NULL;pgwt_waits_cursor empty_delta={NULL,p6_empty_rewind,p6_empty_next};
        after.Sc.value=102;p6_work_reset();phase="ancient Sc band";reached=false;
        rc=pgwt_life_resume(candidate,&empty_delta,&after,&next,&step);p6_work_snapshot(sc_work);sc_reached=reached;
        if (!rc && (step!=PGWT_LIFE_READY || !next)) rc=-4;
        if (!rc) { rc=pgwt_life_close(candidate);candidate=next; }
        else (void)pgwt_life_close(next);
        retained=account->used;peak=account->peak;
    }
    uint64_t compare[7]={0};pgwt_life_comparison comparison;
    if (!rc) {
        phase="changed-block comparison";p6_work_reset();
        rc=pgwt_life_compare(trusted,candidate,&comparison);p6_work_snapshot(compare);
        if (!rc && (!comparison.identity_equal || !comparison.preserved || comparison.first_direct_ordinal.present)) rc=-4;
    }
    p6_replay_size sizes[2]={{0},{0}};uint64_t replay[2][7]={{0}},audit[7]={0},output[2]={0};
    reached=false;
    for (unsigned i=0;i<2 && !rc;++i) {
        pgwt_a_sink sink={&sizes[i],p6_measured_replay};p6_work_reset();phase="complete replay";
        rc=pgwt_life_replay(i ? candidate:trusted,&sink);p6_work_snapshot(replay[i]);output[i]=life_output_items;
    }
    bool replay_reached=reached,audit_reached=false;
    if (!rc) {
        phase="full comparison audit";p6_work_reset();reached=false;
        pgwt_life_comparison checked;rc=pgwt_life_compare_audit(trusted,candidate,&checked);
        p6_work_snapshot(audit);
        audit_reached=reached;
        if (!rc && (!checked.identity_equal || !checked.preserved || checked.first_direct_ordinal.present)) rc=-4;
    }
    buffer summary[2],wanted[2];memset(summary,0,sizeof(summary));memset(wanted,0,sizeof(wanted));
    for (unsigned i=0;i<2;++i) summary[i].memory=wanted[i].memory=memory;
    uint64_t warm[7]={0};
    if (!rc) phase="live";
    for (unsigned i=0;i<2 && !rc;++i) {
        pgwt_life_query q={{true,i ? after.W-UINT64_C(60000000000):0,after.W},
            {"zero",{true,0},false},"append-scale",0};
        pgwt_a_json json={&summary[i],json_write};
        p6_work_reset();
        rc=pgwt_life_live_project(candidate,&q,&json,NULL);
        uint64_t measured[7];p6_work_snapshot(measured);
        for (unsigned j=0;j<7;++j) warm[j]+=measured[j];
    }
    p6_scale_source complete={*raw,one.ordinal};complete.raw.n=n+1;
    pgwt_waits_cursor cursor={&complete,p6_scale_source_rewind,p6_scale_source_next};
    p6_extended_source extended={*raw,n};extended.raw.n=n+3;
    if (p6_loss_scale) cursor=(pgwt_waits_cursor){&extended,p6_extended_rewind,p6_extended_next};
    if (!rc) { phase="fresh B";rc=pgwt_life_rebuild(trusted,&cursor,&after,&batch); }
    if (!rc) {
        p6_replay_size checked={0};pgwt_a_sink sink={&checked,p6_measured_replay};
        phase="complete replay fingerprint versus B";rc=pgwt_life_replay(batch,&sink);
        if (!rc && (checked.objects!=sizes[1].objects || checked.sources!=sizes[1].sources || checked.hash!=sizes[1].hash)) rc=-4;
    }
    for (unsigned i=0;i<2 && !rc;++i) {
        pgwt_life_query q={{true,i ? after.W-UINT64_C(60000000000):0,after.W},
            {"zero",{true,0},false},"append-scale",0};
        pgwt_a_json json={&wanted[i],json_write};
        rc=pgwt_life_live_project(batch,&q,&json,NULL);
        if (!rc && !p6_semantic_fault && (wanted[i].n!=summary[i].n || memcmp(wanted[i].p,summary[i].p,wanted[i].n))) rc=-4;
    }
    uint64_t project[7]={0},range[7]={0};
    buffer actual={0},expected={0};actual.memory=expected.memory=memory;
    pgwt_life_query q={{true,3*n-20,3*n-10},{"zero",{true,0},false},"append-scale",0};
    pgwt_a_json aj={&actual,json_write},bj={&expected,json_write};
    if (!rc) {
        phase="range project";p6_work_reset();
        rc=pgwt_life_project(candidate,&q,NULL,&aj);p6_work_snapshot(project);
    }
    if (!rc) rc=pgwt_life_project(batch,&q,NULL,&bj);
    if (!rc && (actual.n!=expected.n || memcmp(actual.p,expected.p,actual.n))) rc=-4;
    session ranged[2];memset(ranged,0,sizeof(ranged));
    for (unsigned i=0;i<2 && !rc;++i) rc=session_open(&ranged[i],memory,raw->input.source_token);
    for (unsigned i=0;i<2 && !rc;++i) {
        p6_range_sink state;memset(&state,0,sizeof(state));state.destination=&ranged[i];state.window=q.window;state.b=after.b;
        pgwt_a_sink sink={&state,p6_range_emit};p6_work_reset();phase="range evidence";
        rc=pgwt_life_replay_range(i ? batch:candidate,q.window,&sink);
        if (!i) p6_work_snapshot(range);
    }
    if (!rc) rc=p6_same_files(ranged[0].file,ranged[1].file);
    if (!rc && p6_failure_scale) {
        session whole[2];memset(whole,0,sizeof(whole));
        buffer ignored[2];memset(ignored,0,sizeof(ignored));
        for (unsigned i=0;i<2;++i) {
            ignored[i].memory=memory;
            if (!rc) rc=session_open(&whole[i],memory,raw->input.source_token);
            pgwt_waits_sink waits={&whole[i],p6_w_emit};pgwt_a_json json={&ignored[i],json_write};
            if (!rc) rc=pgwt_life_project(i ? batch:candidate,&q,&waits,&json);
        }
        if (!rc) rc=p6_same_files(whole[0].file,whole[1].file);
        for (unsigned i=0;i<2;++i) { int done=session_close(&whole[i]);if (!rc) rc=done;buffer_free(&ignored[i]); }
    }

    if (!rc) {
        printf("{\"N\":%zu,\"before\":%zu,\"retained\":%zu,\"peak\":%zu,\"work\":",n,before,retained,peak);
        p6_print_counters(append);fputs(",\"comparison\":",stdout);p6_print_counters(compare);
        fputs(",\"sc_work\":",stdout);p6_print_counters(sc_work);
        fputs(",\"project\":",stdout);p6_print_counters(project);
        fputs(",\"range\":",stdout);p6_print_counters(range);fputs(",\"warm\":",stdout);p6_print_counters(warm);
        printf(",\"Z\":[%" PRIu64 ",%" PRIu64 "],\"P\":[%" PRIu64 ",%" PRIu64 "]",sizes[0].objects,sizes[1].objects,sizes[0].sources,sizes[1].sources);
        printf(",\"R\":[%zu,%zu],\"I\":[0,%u]",n,n+(p6_loss_scale ? 3:1),(p6_horizon_scale || p6_loss_scale) ? 0u:1u);
        fputs(",\"replacement\":",stdout);p6_print_counters(replacement);
        printf(",\"batch_rounds\":%u",p6_loss_scale ? 3u:p6_horizon_scale ? 1u:0u);
        fputs(",\"replacement_metrics\":[",stdout);
        for (unsigned round=0;round<(p6_loss_scale ? 3u:p6_horizon_scale ? 1u:0u);++round) {
            printf("%s{\"N\":%zu,\"P\":%" PRIu64 ",\"Z\":%" PRIu64 ",\"O\":%" PRIu64
                ",\"calls\":%" PRIu64 ",\"io_calls\":%" PRIu64 ",\"reached\":%s,\"work\":",
                round ? ",":"",n+round+1,replacement_sizes[round].sources,
                replacement_sizes[round].objects,replacement_sizes[round].observations,
                replacement_work[round][5],replacement_work[round][4],replacement_reached[round] ? "true":"false");
            p6_print_counters(replacement_work[round]);fputc('}',stdout);
        }
        fputc(']',stdout);
        printf(",\"replay_hash\":[%" PRIu64 ",%" PRIu64 "]",sizes[0].hash,sizes[1].hash);
        printf(",\"replay_reached\":%s,\"audit_reached\":%s",replay_reached ? "true":"false",audit_reached ? "true":"false");
        fputs(",\"replay\":[",stdout);p6_print_counters(replay[0]);fputc(',',stdout);p6_print_counters(replay[1]);fputc(']',stdout);
        printf(",\"output\":[%" PRIu64 ",%" PRIu64 "]",output[0],output[1]);
        fputs(",\"audit\":",stdout);p6_print_counters(audit);

        fputs(",\"cumulative\":",stdout);fputs((const char *)summary[0].p,stdout);
        fputs(",\"trailing\":",stdout);fputs((const char *)summary[1].p,stdout);
        printf(",\"sc_reached\":%s",sc_reached ? "true":"false");
        fputs(",\"batch_cumulative\":",stdout);fputs((const char *)wanted[0].p,stdout);
        fputs(",\"batch_trailing\":",stdout);fputs((const char *)wanted[1].p,stdout);
        if ((p6_failure_scale || p6_exit_scale) && n==100) {
            session footprint[2];memset(footprint,0,sizeof(footprint));
            for (unsigned i=0;i<2;++i) {
                if (!rc) rc=session_open(&footprint[i],memory,raw->input.source_token);
                pgwt_a_sink sink={&footprint[i],session_emit};
                if (!rc) rc=pgwt_life_replay(i ? candidate:trusted,&sink);
                if (!rc) { fputs(i ? ",\"footprint_new\":" : ",\"footprint_old\":",stdout);rc=inspect(&footprint[i]); }
            }
            for (unsigned i=0;i<2;++i) { int done=session_close(&footprint[i]);if (!rc) rc=done; }
        }

    }
    for (unsigned i=0;i<2;++i) {
        int closed=session_close(&ranged[i]);if (!rc) rc=closed;
        buffer_free(&summary[i]);buffer_free(&wanted[i]);
    }
    buffer_free(&actual);buffer_free(&expected);
    int closed=pgwt_life_close(batch);if (!rc) rc=closed;
    closed=pgwt_life_close(candidate);if (!rc) rc=closed;
    closed=pgwt_life_close(trusted);if (!rc) rc=closed;
    if (rc || account->used || account->bad_release) {
        fprintf(stderr,"A_SCALE execution=%s used=%zu phase=%s\n",execution(rc),account->used,phase);return 2;
    }
    printf(",\"used\":%zu}\n",account->used);return 0;
}

static bool p6_same_comparison(pgwt_life_comparison a,pgwt_life_comparison b)
{
    return a.identity_equal==b.identity_equal && a.preserved==b.preserved &&
        a.first_direct_ordinal.present==b.first_direct_ordinal.present &&
        (!a.first_direct_ordinal.present || a.first_direct_ordinal.value==b.first_direct_ordinal.value);
}
static int p6_comparison_branches(void)
{
    accountant account={0};account.limit=1073741824;account.alloc_at=SIZE_MAX;account.code=-5;
    for (unsigned i=0;i<6;++i) account.fail[i]=UINT64_MAX;
    pgwt_waits_memory memory={&account,accounted_alloc,accounted_release};
    pgwt_life_config config={memory,".",P6_TEST_BUFFER_BYTES,8};int token=0;
    pgwt_waits_input input={PGWT_STREAM_VALID,&token,true,7,0,20,{false,0}};
    pgwt_stream_record records[3]={{0}};
    for (unsigned i=0;i<3;++i) {
        records[i].kind=20;records[i].pid=7;records[i].seq=i+1;records[i].flags=i ? 16:24;
        records[i].ts=2+3*i;records[i].end=records[i].ts+1;records[i].val=UINT32_C(0x05000001);
    }
    raw_cursor raw={0};raw.memory=memory;raw.input=input;raw.records=records;raw.n=3;
    pgwt_waits_cursor cursor={&raw,raw_rewind,raw_next};
    pgwt_life_cut cut={20,20,{true,9},{true,20},{false,0},false};
    pgwt_life *empty=NULL,*life[5]={NULL,NULL,NULL,NULL,NULL};
    int rc=pgwt_life_open(&config,&input,&empty);
    if (!rc) rc=pgwt_life_rebuild(empty,&cursor,&cut,&life[0]);
    int closed=pgwt_life_close(empty);if (!rc) rc=closed;
    for (unsigned i=1;i<5 && !rc;++i) {
        p6_one_record one={records[2],100,false};one.record.seq=4;one.record.flags=16;
        one.record.ts=22;one.record.end=23;
        if (i==3) one.record.val++;
        pgwt_life *parent=life[0];pgwt_life_cut next={30,30,{true,23},{true,30},{false,0},false};
        if (i==4) { parent=life[1];one.record.seq=5;one.ordinal=101;one.record.ts=32;one.record.end=33;
            next=(pgwt_life_cut){40,40,{true,33},{true,40},{false,0},false}; }
        pgwt_waits_cursor delta={&one,p6_one_rewind,p6_one_next};pgwt_life_step step;
        rc=pgwt_life_resume(parent,&delta,&next,&life[i],&step);
        if (!rc && (step!=PGWT_LIFE_READY || !life[i])) rc=-4;
    }
    unsigned pairs=0,unpreserved=0;
    for (unsigned i=0;i<5 && !rc;++i) for (unsigned j=0;j<5 && !rc;++j) {
        pgwt_life_comparison fast,audit;
        rc=pgwt_life_compare(life[i],life[j],&fast);
        if (!rc) rc=pgwt_life_compare_audit(life[i],life[j],&audit);
        if (!rc && !p6_same_comparison(fast,audit)) rc=-4;
        ++pairs;if (!fast.preserved) ++unpreserved;
        if (!rc && i==1 && j==2 && !fast.preserved) rc=-4;
        if (!rc && i==1 && j==3 && fast.preserved) rc=-4;
    }
    for (unsigned i=0;i<5;++i) { closed=pgwt_life_close(life[i]);if (!rc) rc=closed; }
    if (rc || account.used || account.bad_release || !unpreserved) return 2;
    printf("COMPARISON_BRANCHES pairs=%u unpreserved=%u normal_audit=equal cleanup=0\n",pairs,unpreserved);
    return 0;
}

static int p6_closure_scale(const char *text)
{
    char *end=NULL;unsigned long long parsed=strtoull(text,&end,10);
    if (!end || *end || parsed<100 || parsed>1000000) return 2;
    size_t n=(size_t)parsed;
    pgwt_stream_record *records=calloc(n+1,sizeof(*records));if (!records) return 2;
    for (size_t i=0;i<n;++i) {
        records[i].kind=1;records[i].pid=7;records[i].seq=(uint32_t)(i+1);records[i].flags=i ? 16:24;
        records[i].ts=2;records[i].end=4096;records[i].val=UINT32_C(0x05000001);
    }
    accountant account={0};account.limit=1073741824;account.alloc_at=SIZE_MAX;account.code=-5;
    for (unsigned i=0;i<6;++i) account.fail[i]=UINT64_MAX;
    pgwt_waits_memory memory={&account,accounted_alloc,accounted_release};
    pgwt_life_config config={memory,".",65536,8};int token=0;
    uint64_t W=UINT64_C(60000000010)+3*n;
    pgwt_waits_input input={PGWT_STREAM_VALID,&token,true,7,0,W,{false,0}};
    pgwt_life_cut cut={W,W,{true,2},{true,W},{false,0},false};
    raw_cursor raw={0};raw.memory=memory;raw.input=input;raw.records=records;raw.n=n;
    pgwt_waits_cursor full={&raw,raw_rewind,raw_next};
    pgwt_life *empty=NULL,*trusted=NULL,*candidate=NULL,*batch=NULL;
    int rc=pgwt_life_open(&config,&input,&empty);
    if (!rc) rc=pgwt_life_rebuild(empty,&full,&cut,&trusted);
    int closed=pgwt_life_close(empty);if (!rc) rc=closed;
    records[n]=(pgwt_stream_record){0};records[n].kind=60;records[n].pid=7;records[n].seq=(uint32_t)(n+1);
    records[n].flags=16;records[n].ts=W+2;records[n].end=4096;records[n].val=4 | (4u<<8);
    records[n].pre0=UINT64_MAX-13;records[n].pre1=1;records[n].slp1=4096;
    p6_one_record one={records[n],(UINT64_C(1)<<40)+n,false};
    pgwt_waits_cursor delta={&one,p6_one_rewind,p6_one_next};
    pgwt_life_cut after={W+10,W+10,{true,W+2},{true,W+10},{false,0},false};
    size_t before=account.used;account.peak=before;p6_work_reset();pgwt_life_step step;
    if (!rc) rc=pgwt_life_resume(trusted,&delta,&after,&candidate,&step);
    uint64_t work[7];p6_work_snapshot(work);size_t retained=account.used,peak=account.peak;
    if (!rc && (step!=PGWT_LIFE_READY || !candidate)) rc=-4;
    raw.n=n+1;p6_scale_source source={raw,one.ordinal};
    pgwt_waits_cursor complete={&source,p6_scale_source_rewind,p6_scale_source_next};
    if (!rc) rc=pgwt_life_rebuild(trusted,&complete,&after,&batch);
    session states[3];memset(states,0,sizeof(states));
    for (unsigned i=0;i<3 && !rc;++i) rc=session_open(&states[i],memory,&token);
    for (unsigned i=0;i<3 && !rc;++i) {
        pgwt_a_sink sink={&states[i],session_emit};rc=pgwt_life_replay(i==0 ? trusted:i==1 ? candidate:batch,&sink);
    }
    if (!rc) rc=p6_same_files(states[1].file,states[2].file);
    p6_replay_size sizes[3]={{0}};uint64_t replay[2][7]={{0}},audit[7]={0},output[2]={0};
    for (unsigned i=0;i<3 && !rc;++i) {
        pgwt_a_sink sink={&sizes[i],p6_measured_replay};p6_work_reset();
        rc=pgwt_life_replay(i==0 ? trusted:i==1 ? candidate:batch,&sink);
        if (i<2) { p6_work_snapshot(replay[i]);output[i]=life_output_items; }
    }
    if (!rc && sizes[1].hash!=sizes[2].hash) rc=-4;
    if (!rc) {
        pgwt_life_comparison checked;p6_work_reset();
        rc=pgwt_life_compare_audit(trusted,candidate,&checked);p6_work_snapshot(audit);
        if (!rc && (!checked.identity_equal || !checked.preserved || checked.first_direct_ordinal.present)) rc=-4;
    }
    buffer summary[2],wanted[2],segments[2],wanted_segments[2];
    memset(summary,0,sizeof(summary));memset(wanted,0,sizeof(wanted));
    memset(segments,0,sizeof(segments));memset(wanted_segments,0,sizeof(wanted_segments));
    for (unsigned i=0;i<2;++i) summary[i].memory=wanted[i].memory=segments[i].memory=wanted_segments[i].memory=memory;
    for (unsigned i=0;i<2 && !rc;++i) {
        pgwt_life_query q={{true,i ? after.W-UINT64_C(60000000000):0,after.W},{"zero",{true,0},false},"closure",0};
        pgwt_a_json actual={&summary[i],json_write},expected={&wanted[i],json_write};
        pgwt_a_json actual_segments={&segments[i],json_write},expected_segments={&wanted_segments[i],json_write};
        rc=pgwt_life_live_project(candidate,&q,&actual,&actual_segments);
        if (!rc) rc=pgwt_life_live_project(batch,&q,&expected,&expected_segments);
        if (!rc && (summary[i].n!=wanted[i].n || memcmp(summary[i].p,wanted[i].p,summary[i].n) ||
            segments[i].n!=wanted_segments[i].n || memcmp(segments[i].p,wanted_segments[i].p,segments[i].n))) rc=-4;
    }
    if (!rc) {
        printf("{\"N\":%zu,\"before\":%zu,\"retained\":%zu,\"peak\":%zu,\"work\":",n,before,retained,peak);p6_print_counters(work);
        printf(",\"Z\":[%" PRIu64 ",%" PRIu64 "],\"P\":[%" PRIu64 ",%" PRIu64 "]",sizes[0].objects,sizes[1].objects,sizes[0].sources,sizes[1].sources);
        printf(",\"R\":[%zu,%zu],\"I\":[0,1]",n,n+1);
        fputs(",\"replay\":[",stdout);p6_print_counters(replay[0]);fputc(',',stdout);p6_print_counters(replay[1]);
        printf("],\"output\":[%" PRIu64 ",%" PRIu64 "]",output[0],output[1]);
        fputs(",\"audit\":",stdout);p6_print_counters(audit);
        fputs(",\"old\":",stdout);rc=inspect(&states[0]);
        if (!rc) { fputs(",\"actual\":",stdout);rc=inspect(&states[1]); }
        if (!rc) { fputs(",\"cumulative\":",stdout);fputs((const char *)summary[0].p,stdout);
            fputs(",\"trailing\":",stdout);fputs((const char *)summary[1].p,stdout); }
    }
    for (unsigned i=0;i<3;++i) { closed=session_close(&states[i]);if (!rc) rc=closed; }
    for (unsigned i=0;i<2;++i) { buffer_free(&summary[i]);buffer_free(&wanted[i]);buffer_free(&segments[i]);buffer_free(&wanted_segments[i]); }
    closed=pgwt_life_close(batch);if (!rc) rc=closed;
    closed=pgwt_life_close(candidate);if (!rc) rc=closed;
    closed=pgwt_life_close(trusted);if (!rc) rc=closed;free(records);
    if (rc || account.used || account.bad_release) {
        fprintf(stderr,"CLOSURE_SCALE execution=%s used=%zu\n",execution(rc),account.used);return 2;
    }
    printf(",\"used\":%zu}\n",account.used);return 0;
}

typedef struct { size_t n;uint64_t W,seen;p6_replay_size replay; } p6_catalog_check;
static int p6_catalog_emit(void *ctx,const pgwt_a_item *item)
{
    p6_catalog_check *check=ctx;
    if (item->tag==PGWT_A_OBSERVATION) {
        const pgwt_waits_observation *o=&item->value.observation;
        uint64_t id=++check->seen,stamp=id<=check->n ? 3*(id-1)+2:check->W+2;
        uint32_t source=0;size_t got=0;
        if (o->id!=id || o->episode!=id || o->observed_at!=stamp || o->word_unknown ||
            o->word!=UINT32_C(0x05000001)+(uint32_t)(id-1) || o->no_kernel_wait || o->note_count ||
            strcmp(o->kind,"completed_kernel_call") || strcmp(o->word_status,"entry") ||
            strcmp(o->start_status,"observed") || strcmp(o->end_status,"observed") ||
            strcmp(o->ownership,"kernel") || strcmp(o->timing_source,"kernel_call") || strcmp(o->call_family,"epoll") ||
            !o->start.present || o->start.value!=stamp || !o->end.present || o->end.value!=stamp+1 || o->end_upper.present ||
            !o->duration_ns.present || o->duration_ns.value!=1 || !o->call_seq.present || o->call_seq.value!=id ||
            !o->syscall.present || o->syscall.value!=232 || o->source_seqs.count!=1) return -4;
        int rc=o->source_seqs.read(o->source_seqs.ctx,0,&source,1,&got);
        if (rc) return rc;
        if (got!=1 || source!=id) return -4;
    }
    return p6_measured_replay(&check->replay,item);
}
static int p6_catalog_json(void *ctx,const unsigned char *bytes,size_t count)
{
    (void)ctx;
    return fwrite(bytes,1,count,stdout)==count ? 0:-3;
}
static int p6_catalog_scale(const char *text)
{
    char *end=NULL;unsigned long long parsed=strtoull(text,&end,10);
    if (!end || *end || parsed<100 || parsed>1000000) return 2;
    size_t n=(size_t)parsed;
    pgwt_stream_record *records=calloc(n+1,sizeof(*records));if (!records) return 2;
    uint64_t W=UINT64_C(60000000010)+3*n;
    for (size_t i=0;i<=n;++i) {
        records[i].kind=20;records[i].pid=7;records[i].seq=(uint32_t)(i+1);records[i].flags=i ? 16:24;
        records[i].ts=i==n ? W+2:3*i+2;records[i].end=records[i].ts+1;
        records[i].val=UINT32_C(0x05000001)+(uint32_t)i;
    }
    accountant account={0};account.limit=1073741824;account.alloc_at=SIZE_MAX;account.code=-5;
    for (unsigned i=0;i<6;++i) account.fail[i]=UINT64_MAX;
    pgwt_waits_memory memory={&account,accounted_alloc,accounted_release};
    pgwt_life_config config={memory,".",65536,8};int token=0;
    pgwt_waits_input input={PGWT_STREAM_VALID,&token,true,7,0,W,{false,0}};
    pgwt_life_cut cut={W,W,{true,3*n},{true,W},{false,0},false};
    raw_cursor raw={0};raw.memory=memory;raw.input=input;raw.records=records;raw.n=n;
    pgwt_waits_cursor full={&raw,raw_rewind,raw_next};
    pgwt_life *empty=NULL,*trusted=NULL,*candidate=NULL;
    const char *phase="initial_B";
    int rc=pgwt_life_open(&config,&input,&empty);
    if (!rc) rc=pgwt_life_rebuild(empty,&full,&cut,&trusted);
    int closed=pgwt_life_close(empty);if (!rc) rc=closed;
    bool limited=rc==-1 && !trusted;
    p6_catalog_check before={n,W,0,{0}},after={n,W,0,{0}};
    before.replay.capture=p6_b_capture;after.replay.capture=p6_b_capture;
    pgwt_a_sink bs={&before,p6_catalog_emit},as={&after,p6_catalog_emit};
    if (!rc) rc=pgwt_life_replay(trusted,&bs);
    if (!rc && before.seen!=n) rc=-4;
    size_t baseline=account.used,retained=0,peak=account.peak;
    uint64_t work[7]={0},queries[2][7]={{0}};
    bool marker=false;
    if (!rc) {
        phase="resume";account.peak=baseline;p6_work_reset();reached=false;
        p6_one_record one={records[n],(UINT64_C(1)<<40)+n,false};
        pgwt_waits_cursor delta={&one,p6_one_rewind,p6_one_next};
        cut.W+=10;cut.b=cut.W;cut.h.value=W+3;cut.Sc.value=cut.W;
        pgwt_life_step step=PGWT_LIFE_NEEDS_BATCH;
        rc=pgwt_life_resume(trusted,&delta,&cut,&candidate,&step);p6_work_snapshot(work);marker=reached;
        retained=account.used;peak=account.peak;
        if (rc==-1 && !candidate) limited=true;
        if (!rc && (step!=PGWT_LIFE_READY || !candidate)) rc=-4;
    }
    if (limited && trusted) {
        p6_catalog_check repeated={n,W,0,{0}};pgwt_a_sink sink={&repeated,p6_catalog_emit};
        int checked=pgwt_life_replay(trusted,&sink);
        if (checked || repeated.replay.hash!=before.replay.hash || repeated.replay.objects!=before.replay.objects || repeated.seen!=n) { limited=false;rc=-4; }
    }
    if (!rc) {
        phase="candidate_replay";rc=pgwt_life_replay(candidate,&as);
        if (!rc && after.seen!=n+1) rc=-4;
    }
#ifdef PGWT_P6_MIGRATION
    if (!rc && p6_migration_metrics) {
        /* Catalog growth normally has no fresh B. Compare its actual complete
         * post-append input as well, retaining the extended global ordinal. */
        p6_extended_source all={raw,n};all.raw.n=n+1;
        pgwt_waits_cursor source={&all,p6_extended_rewind,p6_extended_next};
        rc=p6_migration_check(&source,&cut);
    }
#endif
    if (!rc) {
        printf("{\"status\":\"OK\",\"N\":%zu,\"before\":%zu,\"retained\":%zu,\"peak\":%zu,\"work\":",n,baseline,retained,peak);
        p6_print_counters(work);printf(",\"reached\":%s,\"W_observations\":%" PRIu64 "}\n",marker ? "true":"false",after.seen);
        for (unsigned mode=0;mode<2 && !rc;++mode) {
            pgwt_life_query q={{true,mode ? cut.W-UINT64_C(60000000000):0,cut.W},{"zero",{true,0},false},"catalog",0};
            pgwt_a_json json={NULL,p6_catalog_json};p6_work_reset();phase="live_query";
            rc=pgwt_life_live_project(candidate,&q,&json,NULL);p6_work_snapshot(queries[mode]);fputc('\n',stdout);
        }
    }
    size_t requested=account.requested;bool checked_trusted=limited && trusted!=NULL;
    closed=pgwt_life_close(candidate);if (!rc) rc=closed;
    closed=pgwt_life_close(trusted);if (!rc) rc=closed;free(records);
    if (limited && rc==-1 && !closed && !account.used && !account.bad_release) {
        printf("{\"status\":\"LIMIT\",\"N\":%zu,\"phase\":\"%s\",\"cap\":%zu,\"peak\":%zu,\"requested\":%zu,\"candidate_null\":true,\"trusted_survived\":%s,\"used\":0}\n",
            n,phase,account.limit,peak,requested,checked_trusted ? "true":"false");return 0;
    }
    if (rc || account.used || account.bad_release || ferror(stdout)) {
        fprintf(stderr,"CATALOG_SCALE execution=%s phase=%s used=%zu\n",execution(rc),phase,account.used);return 2;
    }
    fputs("{\"queries\":[",stdout);p6_print_counters(queries[0]);fputc(',',stdout);p6_print_counters(queries[1]);
    printf("],\"used\":%zu}\n",account.used);return 0;
}
static int p6_padding_probe(void)
{
    accountant account={0};account.limit=1073741824;account.alloc_at=SIZE_MAX;account.code=-5;
    for (unsigned i=0;i<6;++i) account.fail[i]=UINT64_MAX;
    pgwt_waits_memory memory={&account,accounted_alloc,accounted_release};int token=0;
    session states[3];memset(states,0,sizeof(states));int rc=0;size_t padding=0;
    for (unsigned i=0;i<3 && !rc;++i) {
        rc=session_open(&states[i],memory,&token);
        pgwt_a_item row;memset(&row,0,sizeof(row));row.tag=PGWT_A_ROW;
        row.value.row.class_name="named_wait";row.value.row.word.known=true;
        row.value.row.word.value=UINT32_C(0x05000001)+(i==2);
        padding=p6_word_padding(&row,i ? 0xa5:0x5a);
        p6_range_sink sink;memset(&sink,0,sizeof(sink));sink.destination=&states[i];
        if (!rc) rc=p6_range_emit(&sink,&row);
    }
    if (!rc) rc=p6_same_files(states[0].file,states[1].file);
    if (!rc && p6_same_files(states[0].file,states[2].file)!=-4) rc=-4;
    for (unsigned i=0;i<3;++i) { int closed=session_close(&states[i]);if (!rc) rc=closed; }
    if (rc || account.used || account.bad_release) return 2;
    printf("CANONICAL_WORD_PADDING PASS padded_bytes=%zu padding_only=equal real_field_change=rejected native_byte_guard=retained cleanup=0\n",padding);
    return 0;
}
