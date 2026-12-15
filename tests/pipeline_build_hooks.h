/* Shared assertions for the P1/P4/P6 build-hook regressions. */
#ifndef PGWT_PIPELINE_BUILD_HOOKS_H
#define PGWT_PIPELINE_BUILD_HOOKS_H
#include <errno.h>
#include <stdio.h>
#include <string.h>
typedef void (*hooks_reporter)(void *, const char *, int);
typedef void (*hooks_scope)(void *, hooks_reporter, void **, hooks_reporter *);
typedef struct {
    unsigned count;
    const char *names[16];
    int errors[16];
} hooks_log;
static void hooks_report(void *ctx, const char *name, int error)
{
    hooks_log *log = ctx;
    if (log->count < 16) {
        log->names[log->count] = name;
        log->errors[log->count] = error;
    }
    ++log->count;
}
extern int pgwt_build_hooks_mutant_seen;
static int hooks_failed;
#define HOOK_REQUIRE(condition, label) do { \
    if (!(condition)) { printf("HOOK_ASSERT %s reached=%d\n", label, \
        pgwt_build_hooks_mutant_seen);hooks_failed = 1; } \
} while (0)
static int hooks_scopes(hooks_scope scope)
{
    hooks_log outer = {0}, inner = {0};
    void *owner, *previous;
    hooks_reporter report, previous_report;
    scope(&outer, hooks_report, &owner, &report);
    HOOK_REQUIRE(!owner && !report, "scope-initial");
    scope(&inner, hooks_report, &previous, &previous_report);
    HOOK_REQUIRE(previous == &outer && previous_report == hooks_report, "scope-nested");
    scope(previous, previous_report, &previous, &previous_report);
    HOOK_REQUIRE(previous == &inner && previous_report == hooks_report, "scope-restore-inner");
    scope(owner, report, &previous, &previous_report);
    HOOK_REQUIRE(previous == &outer && previous_report == hooks_report, "scope-restore-outer");
    return 0;
}
static int hooks_event(const hooks_log *log, unsigned scoped, const char *name, int error)
{
    return log->count == scoped && (!scoped ||
           (!strcmp(log->names[0], name) && log->errors[0] == error));
}
#endif
