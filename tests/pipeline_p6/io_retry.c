/* Persistent failures model a full disk: the selected event and all later
 * events of that kind fail until the public resume boundary has returned.
 * p6_io_case phase 42 uses the review's multi-page ordinary-call lifetime. */
static struct {
    accountant account;
    p6_concurrent_input fixture;
    pgwt_life_config config;
    buffer before, after, actual;
    size_t baseline;
    uint64_t cases, failed;
} p6_retry;

static bool p6_retry_equal(const buffer *a, const buffer *b)
{ return a->n == b->n && !memcmp(a->p, b->p, a->n); }

static int p6_retry_resume(pgwt_life *trusted, pgwt_life **candidate)
{
    p6_concurrent_input *f = &p6_retry.fixture;
    p6_one_record one = {f->records[f->n], f->n, false};
    pgwt_waits_cursor delta = {&one, p6_one_rewind, p6_one_next};
    pgwt_life_cut cut = f->cut;cut.W += 10;cut.b = cut.W;
    cut.h.value = one.record.end;cut.Sc.value = cut.W;
    pgwt_life_step step = PGWT_LIFE_NEEDS_BATCH;
    int rc = pgwt_life_resume(trusted, &delta, &cut, candidate, &step);
    if ((!rc && (step != PGWT_LIFE_READY || !*candidate)) || (rc && *candidate)) return -4;
    return rc;
}

static int p6_io_retry_case(unsigned kind, uint64_t at, int code, uint64_t *counts)
{
    pgwt_life *trusted = NULL, *candidate = NULL, *retry = NULL;
    int rc = p6_concurrent_build(&p6_retry.fixture, p6_retry.config, &trusted);
    if (rc) return 2;
    reached = false;
    memset(life_io_calls, 0, sizeof(life_io_calls));
    life_io_kind = kind;life_io_at = at;life_io_code = code;life_io_persistent = true;
    int first = p6_retry_resume(trusted, &candidate);
    memcpy(counts, life_io_calls, sizeof(life_io_calls));
    life_io_kind = 8;life_io_persistent = false;
    const char *failure = NULL;
    /* Some cleanup closes are best effort. A successful first call still
     * owes a complete candidate; every failing call owes no publication. */
    if ((first && first != code) || (kind == 8 && first) ||
        (kind < 8 && counts[kind] <= at) || (first && candidate)) failure = "FIRST_RESULT";
    if (!first && (p6_concurrent_output(candidate, &p6_retry.fixture, &p6_retry.actual, 1) ||
                   !p6_retry_equal(&p6_retry.actual, &p6_retry.after))) failure = "FIRST_OUTPUT";
    int closed = pgwt_life_close(candidate);if (!rc) rc = closed;
    if (first) ++p6_retry.failed;
    bool trusted_equal = !p6_concurrent_output(trusted, &p6_retry.fixture, &p6_retry.actual, 0) &&
                         p6_retry_equal(&p6_retry.actual, &p6_retry.before);
    if (!trusted_equal) failure = "TRUSTED_OUTPUT";
    int retried = failure ? 0 : p6_retry_resume(trusted, &retry);
    if (!failure && retried) failure = "RETRY_SUCCESS";
    if (!failure && (p6_concurrent_output(retry, &p6_retry.fixture, &p6_retry.actual, 1) ||
                     !p6_retry_equal(&p6_retry.actual, &p6_retry.after))) failure = "RETRY_OUTPUT";
    closed = pgwt_life_close(retry);if (!rc) rc = closed;
    closed = pgwt_life_close(trusted);if (!rc) rc = closed;
    if (rc || p6_retry.account.used != p6_retry.baseline || p6_retry.account.bad_release)
        failure = "CLEANUP";
    ++p6_retry.cases;
    if (failure) {
        printf("PERSISTENT_RETRY RED kind=%u at=%" PRIu64 " first=%d retry=%d assertion=%s "
               "trusted_equal=%s balanced=%s reached=%s\n", kind, at, first, retried, failure,
               trusted_equal ? "true" : "false",
               p6_retry.account.used == p6_retry.baseline ? "true" : "false", reached ? "true" : "false");
        return 1;
    }
    return 0;
}

static int p6_io_retry(void)
{
    memset(&p6_retry, 0, sizeof(p6_retry));
    accountant *account = &p6_retry.account;
    account->limit = 1073741824;account->alloc_at = SIZE_MAX;account->code = -5;
    for (unsigned i = 0; i < 6; ++i) account->fail[i] = UINT64_MAX;
    pgwt_waits_memory memory = {account, accounted_alloc, accounted_release};
    p6_retry.config = (pgwt_life_config){memory, ".", 0, 8};
    p6_concurrent_input_init(&p6_retry.fixture, 0);
    p6_retry.before.memory = p6_retry.after.memory = p6_retry.actual.memory = memory;
    p6_hot_min = UINT64_MAX;p6_fd_error = false;p6_io_observer = p6_concurrent_fds;
    pgwt_life *trusted = NULL, *next = NULL;
    int rc = p6_concurrent_build(&p6_retry.fixture, p6_retry.config, &trusted);
    if (!rc) rc = p6_concurrent_output(trusted, &p6_retry.fixture, &p6_retry.before, 0);
    if (!rc) rc = p6_retry_resume(trusted, &next);
    if (!rc) rc = p6_concurrent_output(next, &p6_retry.fixture, &p6_retry.after, 1);
    /* Warm the reusable comparison buffer before recording the charge baseline. */
    if (!rc) rc = bytes(&p6_retry.actual, p6_retry.before.p, p6_retry.before.n);
    int closed = pgwt_life_close(next);if (!rc) rc = closed;
    closed = pgwt_life_close(trusted);if (!rc) rc = closed;
    p6_retry.baseline = account->used;
    uint64_t counts[8], calls[8];
    if (!rc) rc = p6_io_case(42, 8, UINT64_MAX, -3, counts);
    /* Try WRITE first so the deletion control reaches its first retry witness
     * promptly; the clean gate still enumerates every event of all four kinds. */
    const unsigned kinds[] = {4, 3, 5, 6};
    for (unsigned k = 0; k < 4 && !rc; ++k) {
        unsigned kind = kinds[k];
        if (!counts[kind]) rc = 2;
        for (uint64_t at = 0; at < counts[kind] && !rc; ++at)
            rc = p6_io_case(42, kind, at, -3, calls);
    }
    p6_io_observer = NULL;
    buffer_free(&p6_retry.before);buffer_free(&p6_retry.after);buffer_free(&p6_retry.actual);
    if (account->used || account->bad_release || p6_fd_error) return 2;
    DIR *directory = opendir(".");
    if (!directory) return 2;
    bool scratch = false;struct dirent *entry;
    while ((entry = readdir(directory)) != NULL)
        if (!strncmp(entry->d_name, "pgwt-life-", 10)) scratch = true;
    if (closedir(directory) || scratch) return 2;
    if (!rc && !p6_retry.failed) return 2;
    if (!rc) printf("PERSISTENT_RETRY PASS cases=%" PRIu64 " failures=%" PRIu64
                    " kinds=READ,WRITE,FLUSH,CLOSE records=4096 page=65536 hot_min=%" PRIu64
                    " trusted_replay_range_project_live=equal retry_output=equal scratch=empty used=0\n",
                    p6_retry.cases, p6_retry.failed, p6_hot_min);
    else puts("PERSISTENT_RETRY_CLEANUP used=0");
    return rc;
}
