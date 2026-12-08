/* P6 public-call regression: independent retained machines, one active call.
 * Borrowed input and output staging are bounded test transport. Product state
 * and staging buffers share the ordinary 1-GiB test accountant. */
#include <dirent.h>
#include <sys/stat.h>
#include <unistd.h>

static uint64_t p6_charged_bound = UINT64_MAX;
static bool p6_inflate_charge;
#define P6_CONCURRENT_CACHES (UINT64_C(16) * 1024 * 1024)
#define P6_CONCURRENT_FDS 64u
static size_t p6_cache_used, p6_cache_peak, p6_fd_peak, p6_fd_base;
static uint64_t p6_hot_file, p6_hot_min;
static bool p6_fd_error;

static int p6_concurrent_alloc(void *ctx, size_t n, void **out)
{
    int rc = accounted_alloc(ctx, n, out);
    /* Conservatively includes any staging allocation of the same size. */
    if (!rc && n == 4u * 65536u) {
        p6_cache_used += n;
        if (p6_cache_used > p6_cache_peak) p6_cache_peak = p6_cache_used;
    }
    return rc;
}
static void p6_concurrent_release(void *ctx, void *ptr, size_t n)
{
    if (n == 4u * 65536u) p6_cache_used -= n;
    accounted_release(ctx, ptr, n);
}
static void p6_concurrent_fds(unsigned kind)
{
    /* Opens are sampled after mkstemp/fdopen by the second I_OPEN hook;
     * I_CLOSE samples before fclose, including every reopened descriptor.
     * Every successfully opened handle eventually reaches a close hook. */
    if (kind != 1 && kind != 6) return;
    DIR *directory = opendir("/dev/fd");
    if (!directory) directory = opendir("/proc/self/fd");
    if (!directory) { p6_fd_error = true;return; }
    size_t count = 0;
    struct dirent *entry;
    while ((entry = readdir(directory)) != NULL) {
        char *end = NULL;
        long fd = strtol(entry->d_name, &end, 10);
        if (!*entry->d_name || !end || *end || fd < 0 || fd > INT_MAX || fd == dirfd(directory)) continue;
        struct stat st;
        if (fstat((int)fd, &st)) { p6_fd_error = true;continue; }
        ++count;
        if (fd > 2 && S_ISREG(st.st_mode) && st.st_size > 0 && (uint64_t)st.st_size > p6_hot_file)
            p6_hot_file = (uint64_t)st.st_size;
    }
    if (closedir(directory)) p6_fd_error = true;
    if (count > p6_fd_peak) p6_fd_peak = count;
}

typedef struct {
    pgwt_stream_record records[4098], run[2];
    pgwt_stream_lifetime lifetime;
    pgwt_stream_result stream;
    pgwt_waits_input input;
    pgwt_life_cut cut;
    size_t n;
} p6_concurrent_input;

static void p6_concurrent_input_init(p6_concurrent_input *f, unsigned variant)
{
    memset(f, 0, sizeof(*f));f->n = 4096 + variant;
    for (size_t i = 0; i <= f->n; ++i) {
        pgwt_stream_record *r = &f->records[i];
        r->kind = 20;r->pid = 7 + variant;r->seq = (uint32_t)(i + 1);
        r->flags = i ? 16 : 24;r->ts = 3 * i + 2;r->end = r->ts + 1;
        r->val = UINT32_C(0x05000001) + variant;
    }
    f->lifetime = (pgwt_stream_lifetime){7 + variant, 0, false, 0, f->records, f->n};
    f->run[0].kind = 73;f->run[0].flags = 16;
    f->run[1].kind = 78;f->run[1].flags = 16;
    f->run[1].ts = f->run[1].end = f->run[1].pre1 = UINT64_C(60000000010) + 3 * f->n;
    f->stream.lifetimes = &f->lifetime;f->stream.lifetime_count = 1;
    f->stream.run_records = f->run;f->stream.run_record_count = 2;
    f->input = (pgwt_waits_input){PGWT_STREAM_VALID, &f->stream, true, 7 + variant, 0,
                                f->run[1].ts, {false, 0}};
    f->cut = (pgwt_life_cut){f->run[1].ts, f->run[1].ts, {true, 3 * f->n},
                            {true, f->run[1].ts}, {false, 0}, false};
    f->records[f->n].ts = f->cut.W + 2;
    f->records[f->n].end = f->cut.W + 3;
}

static int p6_concurrent_build(p6_concurrent_input *f, pgwt_life_config config, pgwt_life **out)
{
    raw_cursor raw = {0};raw.memory = config.memory;raw.records = f->records;
    raw.n = f->n;raw.input = f->input;
    pgwt_waits_cursor source = {&raw, raw_rewind, raw_next};
    pgwt_life *empty = NULL;
    int rc = pgwt_life_open(&config, &f->input, &empty);
    p6_hot_file = 0;
    if (!rc) rc = pgwt_life_rebuild(empty, &source, &f->cut, out);
    int closed = pgwt_life_close(empty);
    if (!rc) rc = closed;
    /* Check every machine, rather than one large file somewhere in the run.
     * Raw alone is 4096 * (64 + 8) = 294912 bytes. */
    if (!rc && p6_hot_file <= 262144) rc = -4;
    if (!rc && p6_hot_file < p6_hot_min) p6_hot_min = p6_hot_file;
    return rc;
}

static int p6_concurrent_output(pgwt_life *life, p6_concurrent_input *f, buffer *out, unsigned stage)
{
    out->n = 0;
    p6_replay_size canonical = {0};canonical.canonical = out;
    pgwt_a_sink replay = {&canonical, p6_measured_replay};
    int rc = pgwt_life_replay(life, &replay);
    pgwt_a_window window = {true, stage ? f->cut.W : 3 * f->n - 20,
                                 stage ? f->cut.W + 10 : 3 * f->n + 10};
    if (!rc) rc = pgwt_life_replay_range(life, window, &replay);
    pgwt_life_query q = {window, {"zero", {true, 0}, false}, "concurrency", 0};
    pgwt_a_json json = {out, json_write};
    if (!rc) rc = pgwt_life_project(life, &q, NULL, &json);
    q.window = (pgwt_a_window){true, 0, f->cut.W + 10 * stage};
    if (!rc) rc = pgwt_life_live_project(life, &q, &json, NULL);
    q.window.l = q.window.r - UINT64_C(60000000000);
    if (!rc) rc = pgwt_life_live_project(life, &q, &json, NULL);
    return rc;
}

static int p6_concurrent_append(pgwt_life **life, p6_concurrent_input *f)
{
    p6_one_record one = {f->records[f->n], f->n, false};
    pgwt_waits_cursor delta = {&one, p6_one_rewind, p6_one_next};
    pgwt_life_cut after = f->cut;after.W += 10;after.b = after.W;
    after.h.value = one.record.end;after.Sc.value = after.W;
    pgwt_life *next = NULL;pgwt_life_step step = PGWT_LIFE_NEEDS_BATCH;
    int rc = pgwt_life_resume(*life, &delta, &after, &next, &step);
    if (!rc && (step != PGWT_LIFE_READY || !next)) {
        fprintf(stderr, "CONCURRENCY_APPEND step=%u route=%s\n", (unsigned)step,
                life_route_reason ? life_route_reason : "none");
        rc = -4;
    }
    if (!rc) { rc = pgwt_life_close(*life);*life = next; }
    else (void)pgwt_life_close(next);
    return rc;
}

static const char *p6_concurrent_bound(const accountant *account)
{
    if (p6_fd_error) return "FD_MEASUREMENT";
    if (account->peak > p6_charged_bound) return "CHARGED_BYTES";
    if (p6_cache_peak > P6_CONCURRENT_CACHES) return "CACHE_BYTES";
    if (p6_fd_peak > p6_fd_base + P6_CONCURRENT_FDS) return "OPEN_DESCRIPTORS";
    return NULL;
}

static int p6_concurrency(const char *text)
{
    char *end = NULL;unsigned long count = strtoul(text, &end, 10);
    if (!end || *end || !count || count > 1024) return 2;
    accountant account = {0};account.limit = 1073741824;
    account.alloc_at = SIZE_MAX;account.code = -5;
    for (unsigned i = 0; i < 6; ++i) account.fail[i] = UINT64_MAX;
    pgwt_waits_memory memory = {&account, p6_concurrent_alloc, p6_concurrent_release};
    pgwt_life_config config = {memory, ".", 0, 8};
    p6_concurrent_input *fixtures = calloc(2, sizeof(*fixtures));
    pgwt_life **machines = calloc(count, sizeof(*machines));
    void **inflated = calloc(count, sizeof(*inflated));
    if (!fixtures || !machines || !inflated) { free(fixtures);free(machines);free(inflated);return 2; }
    p6_concurrent_input_init(&fixtures[0], 0);p6_concurrent_input_init(&fixtures[1], 1);
    buffer expected[2][2];memset(expected, 0, sizeof(expected));
    buffer actual = {0};actual.memory = memory;
    for (unsigned v = 0; v < 2; ++v)
        for (unsigned s = 0; s < 2; ++s) expected[v][s].memory = memory;
    p6_cache_used = p6_cache_peak = p6_fd_peak = 0;p6_fd_error = false;p6_hot_min = UINT64_MAX;
    p6_concurrent_fds(6);p6_fd_base = p6_fd_peak;
    p6_io_observer = p6_concurrent_fds;
    p6_charged_bound = UINT64_MAX;
    size_t per_machine = 0, serial_peak = 0;
    int rc = 0;const char *failure = NULL;size_t serial = 0, built = 0, checked = 0;
    /* The complete same N jobs run one machine at a time first. Two alternating
     * input shapes permit bounded exact output staging, without just hashes. */
    for (size_t i = 0; i < count && !rc && !failure; ++i) {
        unsigned v = (unsigned)(i % 2);pgwt_life *life = NULL;
        rc = p6_concurrent_build(&fixtures[v], config, &life);
        for (unsigned s = 0; s < 2 && !rc; ++s) {
            if (s) rc = p6_concurrent_append(&life, &fixtures[v]);
            if (!rc) rc = p6_concurrent_output(life, &fixtures[v], &actual, s);
            if (!rc && i < 2) rc = bytes(&expected[v][s], actual.p, actual.n);
            else if (!rc && (actual.n != expected[v][s].n ||
                             memcmp(actual.p, expected[v][s].p, actual.n))) failure = "SERIAL_OUTPUT";
            /* Subtract all five charged staging buffers and live cache
             * arenas. Max over both stages, variants and all serial jobs. */
            size_t staging = actual.p ? actual.cap + sizeof(allocation) : 0;
            for (unsigned v0 = 0; v0 < 2; ++v0)
                for (unsigned s0 = 0; s0 < 2; ++s0)
                    if (expected[v0][s0].p) staging += expected[v0][s0].cap + sizeof(allocation);
            if (!rc && account.used >= staging + p6_cache_used &&
                account.used - staging - p6_cache_used > per_machine)
                per_machine = account.used - staging - p6_cache_used;
        }
        int closed = pgwt_life_close(life);if (!rc) rc = closed;
        if (!rc && !failure) ++serial;
        if (!failure) failure = p6_concurrent_bound(&account);
    }
    /* One active job's complete serial peak covers staging and transient
     * allocations; N copies of max serial retained state cover idle machines.
     * Add the independently fixed cache cap. This must remain below allocator
     * refusal so CHARGED_BYTES is an observable assertion. */
    serial_peak = account.peak;
    p6_charged_bound = count * (uint64_t)per_machine + serial_peak + P6_CONCURRENT_CACHES;
    if (!failure && (!per_machine || p6_charged_bound >= account.limit)) failure = "BOUND_DERIVATION";
    for (size_t i = 0; i < count && !rc && !failure; ++i) {
        rc = p6_concurrent_build(&fixtures[i % 2], config, &machines[i]);
        if (!rc) ++built;
        if (!rc && p6_inflate_charge)
            rc = memory.alloc(memory.ctx, 1024u * 1024u, &inflated[i]);
        if (!failure) failure = p6_concurrent_bound(&account);
    }
    size_t idle_bytes = account.used;
    /* Revisit all machines after every build has returned; then append to all,
     * retaining the rest throughout. Old idle caches cannot hide behind close. */
    for (unsigned s = 0; s < 2 && !rc && !failure; ++s) {
        for (size_t i = 0; i < count && !rc && !failure; ++i) {
            unsigned v = (unsigned)(i % 2);
            if (s) rc = p6_concurrent_append(&machines[i], &fixtures[v]);
            if (!rc) rc = p6_concurrent_output(machines[i], &fixtures[v], &actual, s);
            if (!rc && (actual.n != expected[v][s].n ||
                        memcmp(actual.p, expected[v][s].p, actual.n))) failure = "CONCURRENT_OUTPUT";
            if (!rc && !failure) ++checked;
            if (!failure) failure = p6_concurrent_bound(&account);
        }
    }
    size_t peak = account.peak;
    for (size_t i = 0; i < count; ++i) {
        int closed = pgwt_life_close(machines[i]);if (!rc) rc = closed;
        if (inflated[i]) memory.release(memory.ctx, inflated[i], 1024u * 1024u);
    }
    buffer_free(&actual);
    for (unsigned v = 0; v < 2; ++v)
        for (unsigned s = 0; s < 2; ++s) buffer_free(&expected[v][s]);
    p6_io_observer = NULL;free(machines);free(fixtures);free(inflated);
    if (!failure && (account.used || account.bad_release || p6_cache_used)) failure = "CLEANUP";
    if (!failure && rc) failure = "EXECUTION";
    printf("CONCURRENCY %s N=%lu limit=1073741824 serial=%zu built=%zu checked=%zu "
           "hot_min=%" PRIu64 " peak_bytes=%zu idle_bytes=%zu peak_cache_bytes=%zu "
           "peak_fds=%zu baseline_fds=%zu bounds_bytes=%" PRIu64 " bounds_cache=%" PRIu64
           " bounds_extra_fds=%u per_machine=%zu serial_peak=%zu inflated_charge=%u used=%zu rc=%d assertion=%s reached=%s\n",
           failure ? "RED" : "PASS", count, serial, built, checked, p6_hot_min, peak, idle_bytes,
           p6_cache_peak, p6_fd_peak, p6_fd_base, p6_charged_bound, P6_CONCURRENT_CACHES,
           P6_CONCURRENT_FDS, per_machine, serial_peak, p6_inflate_charge ? 1048576u : 0u, account.used, rc, failure ? failure : "none", reached ? "true" : "false");
    return failure ? 1 : 0;
}
