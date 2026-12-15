/* Use the normalizer suite's existing POSIX fault injectors. */
#define main p4_original_driver_main
#include "driver.c"
#undef main
#include PGWT_HOOKS_SOURCE
#include "../pipeline_build_hooks.h"

static void hooks_fault(unsigned kind)
{
    fault_kind = kind;fault_index = 1;fault_mode = 0;
    memset(calls, 0, sizeof(calls));triggered = false;
}
static int hooks_session(const char *directory, accountant *a, pgwt_normalize **out)
{
    size_t charge = sizeof(pgwt_normalize) + TAPES * 1024;
    pgwt_normalize *s = NULL;
    HOOK_REQUIRE(!allocate(a, charge, (void **)&s), "P4.fixture-alloc");
    memset(s, 0, charge);s->charge = charge;
    s->config.memory = (pgwt_normalize_memory){a, allocate, release};
    s->directory = (char *)directory;
    for (unsigned i = 0; i < TAPES; ++i) {
        s->files[i].fd = -1;
        s->files[i].path = (char *)(s + 1) + i * 1024;
    }
    *out = s;return 0;
}
static int hooks_sites(const char *directory, unsigned scoped)
{
    hooks_log log = {0};void *owner;hooks_reporter report;
    pgwt_normalize_build_disk_scope(scoped ? &log : NULL, scoped ? hooks_report : NULL, &owner, &report);
    accountant a = {.limit=SIZE_MAX, .fail_at=SIZE_MAX};pgwt_normalize *s;
    if (hooks_session(directory, &a, &s)) return 2;
    hooks_fault(1);
    HOOK_REQUIRE(make_files(s) == -3 && triggered, "P4.mkstemp-reached");
    HOOK_REQUIRE(hooks_event(&log, scoped, "P4.mkstemp", EIO), "P4.mkstemp-report");
    hooks_fault(0);HOOK_REQUIRE(!make_files(s), "P4.fixture-files");
    unsigned char byte = 0;
    hooks_fault(3);log.count = 0;
    HOOK_REQUIRE(transfer(s->files[0].fd, &byte, 1, 0, true) == -3 && triggered, "P4.pwrite-reached");
    HOOK_REQUIRE(hooks_event(&log, scoped, "P4.pwrite", EIO), "P4.pwrite-report");
    hooks_fault(2);log.count = 0;
    HOOK_REQUIRE(transfer(s->files[0].fd, &byte, 1, 0, false) == -3 && triggered, "P4.pread-reached");
    HOOK_REQUIRE(hooks_event(&log, scoped, "P4.pread", EIO), "P4.pread-report");
    hooks_fault(6);log.count = 0;
    HOOK_REQUIRE(tape_reset(&s->files[0], true) == -3 && triggered, "P4.ftruncate-reached");
    HOOK_REQUIRE(hooks_event(&log, scoped, "P4.ftruncate", EIO), "P4.ftruncate-report");
    hooks_fault(4);log.count = 0;
    HOOK_REQUIRE(pgwt_normalize_close(s) == -3 && triggered, "P4.close-reached");
    HOOK_REQUIRE(hooks_event(&log, scoped, "P4.close", EIO), "P4.close-report");
    if (hooks_session(directory, &a, &s)) return 2;
    hooks_fault(0);HOOK_REQUIRE(!make_files(s), "P4.unlink-fixture");
    hooks_fault(5);log.count = 0;
    HOOK_REQUIRE(pgwt_normalize_close(s) == -3 && triggered, "P4.unlink-reached");
    HOOK_REQUIRE(hooks_event(&log, scoped, "P4.unlink", EIO), "P4.unlink-report");
    HOOK_REQUIRE(!a.used && !a.bad_release, "P4.memory-cleanup");
    HOOK_REQUIRE(pgwt_normalize_build_stage_record_bytes() ==
                 4 * sizeof(entry) + sizeof(catalog) + 32 + 2 * (sizeof(entry) + 16), "P4.record-bytes");
    pgwt_normalize_build_disk_scope(owner, report, &owner, &report);
    return 0;
}
static int hooks_first(const char *directory)
{
    accountant a = {.limit=SIZE_MAX, .fail_at=SIZE_MAX};pgwt_normalize *s;
    if (hooks_session(directory, &a, &s)) return 2;
    hooks_fault(0);HOOK_REQUIRE(!make_files(s), "P4.first-fixture");
    hooks_log log = {0};void *owner;hooks_reporter report;
    pgwt_normalize_build_disk_scope(&log, hooks_report, &owner, &report);
    hooks_fault(21);int rc = pgwt_normalize_close(s);
    HOOK_REQUIRE(triggered && calls[4] == TAPES && calls[5] == TAPES + 1, "P4.first-both-reached");
    HOOK_REQUIRE(log.count == 2 && !strcmp(log.names[0], "P4.close") &&
                 !strcmp(log.names[1], "P4.unlink"), "P4.first-reports");
#ifdef PGWT_HOOKS_DISTINCT_ERRORS
    HOOK_REQUIRE(rc == -31, "P4.first-error-wins");
#else
    HOOK_REQUIRE(rc == -3, "P4.first-error-wins-production");
#endif
    HOOK_REQUIRE(!a.used && !a.bad_release, "P4.first-cleanup");
    pgwt_normalize_build_disk_scope(owner, report, &owner, &report);
    return 0;
}
int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    (void)hooks_sites;(void)hooks_scopes;
#ifdef PGWT_HOOKS_DISTINCT_ERRORS
    int rc = hooks_first(argv[1]);
#else
    (void)hooks_first;
    int rc = hooks_scopes(pgwt_normalize_build_disk_scope);
    if (!rc) rc = hooks_sites(argv[1], 0);
    if (!rc) rc = hooks_sites(argv[1], 1);
    if (!rc) rc = hooks_first(argv[1]);
#endif
    if (!rc && (files(argv[1]) || live_fds)) return 2;
    if (!rc) rc = hooks_failed;
    if (!rc) puts("BUILD_HOOKS P4 PASS");
    return rc;
}
