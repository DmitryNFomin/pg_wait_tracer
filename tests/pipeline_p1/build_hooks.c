/* Use the suite's real syscall injectors; private calls isolate every site. */
#define main p1_original_driver_main
#include "driver.c"
#undef main
#include PGWT_HOOKS_SOURCE
#include "../pipeline_build_hooks.h"

static void hooks_fault(unsigned kind)
{
    fault_kind = kind;fault_index = 1;fault_mode = 0;
    memset(calls, 0, sizeof(calls));triggered = false;
}
static int hooks_sites(const char *directory, unsigned scoped)
{
    hooks_log log = {0};void *owner;hooks_reporter report;
    pgwt_sort_build_disk_scope(scoped ? &log : NULL, scoped ? hooks_report : NULL, &owner, &report);
    char path[1024];
    pgwt_sort s = {0};s.directory = (char *)directory;s.path[0] = path;s.fd[0] = -1;
    unsigned char byte = 0;
    hooks_fault(1);
    HOOK_REQUIRE(create_tape(&s, 0) == -3 && triggered, "P1.mkstemp-reached");
    HOOK_REQUIRE(hooks_event(&log, scoped, "P1.mkstemp", EIO), "P1.mkstemp-report");
    hooks_fault(0);
    HOOK_REQUIRE(!create_tape(&s, 0), "P1.fixture");
    hooks_fault(3);log.count = 0;
    HOOK_REQUIRE(write_full(s.fd[0], &byte, 1) == -3 && triggered, "P1.write-reached");
    HOOK_REQUIRE(hooks_event(&log, scoped, "P1.write", EIO), "P1.write-report");
    hooks_fault(2);log.count = 0;
    HOOK_REQUIRE(read_full(s.fd[0], &byte, 1) == -3 && triggered, "P1.read-reached");
    HOOK_REQUIRE(hooks_event(&log, scoped, "P1.read", EIO), "P1.read-report");
    hooks_fault(6);log.count = 0;
    HOOK_REQUIRE(seek_to(s.fd[0], 0) == -3 && triggered, "P1.lseek-reached");
    HOOK_REQUIRE(hooks_event(&log, scoped, "P1.lseek", EIO), "P1.lseek-report");
    /* The test-only large-offset helper contains a second lseek report site. */
    hooks_fault(0);HOOK_REQUIRE(!discard_tape(&s, 0), "P1.offset-cleanup");
    hooks_fault(6);log.count = 0;bool correct = false;
    HOOK_REQUIRE(pgwt_sort_test_offset(&s, &correct) == -3 && triggered, "P1.offset-lseek-reached");
    HOOK_REQUIRE(hooks_event(&log, scoped, "P1.lseek", EIO), "P1.offset-lseek-report");
    hooks_fault(4);log.count = 0;
    HOOK_REQUIRE(discard_tape(&s, 0) == -3 && triggered, "P1.close-reached");
    HOOK_REQUIRE(hooks_event(&log, scoped, "P1.close", EIO), "P1.close-report");
    hooks_fault(0);HOOK_REQUIRE(!create_tape(&s, 0), "P1.unlink-fixture");
    hooks_fault(5);log.count = 0;
    HOOK_REQUIRE(discard_tape(&s, 0) == -3 && triggered, "P1.unlink-reached");
    HOOK_REQUIRE(hooks_event(&log, scoped, "P1.unlink", EIO), "P1.unlink-report");
    /* EINTR is retried and zero progress is IO, neither is a reporter site. */
    hooks_fault(3);fault_mode = 2;log.count = 0;
    HOOK_REQUIRE(write_full(-1, &byte, 0) == 0 && !log.count, "P1.empty-no-report");
    pgwt_sort_build_disk_scope(owner, report, &owner, &report);
    return 0;
}
static int hooks_first(const char *directory)
{
    char path[1024];pgwt_sort s = {0};
    s.directory = (char *)directory;s.path[0] = path;s.fd[0] = -1;
    hooks_fault(0);HOOK_REQUIRE(!create_tape(&s, 0), "P1.first-fixture");
    hooks_log log = {0};void *owner;hooks_reporter report;
    pgwt_sort_build_disk_scope(&log, hooks_report, &owner, &report);
    hooks_fault(8);int rc = discard_tape(&s, 0);
    HOOK_REQUIRE(triggered && calls[4] == 1 && calls[5] == 2, "P1.first-both-reached");
    HOOK_REQUIRE(log.count == 2 && !strcmp(log.names[0], "P1.close") &&
                 !strcmp(log.names[1], "P1.unlink"), "P1.first-reports");
#ifdef PGWT_HOOKS_DISTINCT_ERRORS
    HOOK_REQUIRE(rc == -31, "P1.first-error-wins");
#else
    HOOK_REQUIRE(rc == -3, "P1.first-error-wins-production");
#endif
    pgwt_sort_build_disk_scope(owner, report, &owner, &report);
    return 0;
}
int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    (void)hooks_sites;(void)hooks_scopes;
#ifdef PGWT_HOOKS_DISTINCT_ERRORS
    int rc = hooks_first(argv[1]);
#else
    /* Keep the distinct-error probe compiled under -Werror in both builds. */
    (void)hooks_first;
    int rc = hooks_scopes(pgwt_sort_build_disk_scope);
    if (!rc) rc = hooks_sites(argv[1], 0);
    if (!rc) rc = hooks_sites(argv[1], 1);
    if (!rc) rc = hooks_first(argv[1]);
#endif
    if (!rc && (file_count(argv[1]) || live_fds)) return 2;
    if (!rc) rc = hooks_failed;
    if (!rc) puts("BUILD_HOOKS P1 PASS");
    return rc;
}
