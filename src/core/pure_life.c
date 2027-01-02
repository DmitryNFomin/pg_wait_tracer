/* Private, session-only lifetime generations. Native tapes are deliberately
 * not a restart format: all pointers are erased on disk and rebound at read.
 * Batch W/A remain the semantic authority for capped rebuilds. */
#define _POSIX_C_SOURCE 200809L
#include "pure_accounting.h"
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
#include "pure_life_build.h"
#include "pure_waits_external.h"
#include "pure_accounting_external.h"
#endif
/* Internal reducer calls keep the outer call's pages. The exported boundaries
 * below drain their working set once, after the complete operation succeeds or
 * fails; helper calls do not repeatedly evict/reopen the same files. */
static int pgwt_waits_machine_close_impl(pgwt_waits_machine *m);
#define pgwt_waits_machine_close pgwt_waits_machine_close_impl
static int pgwt_waits_machine_open_impl(const pgwt_life_config *c, const pgwt_waits_input *in,
                            pgwt_waits_machine **out);
#define pgwt_waits_machine_open pgwt_waits_machine_open_impl
static int pgwt_waits_machine_rebuild_impl(const pgwt_life_config *c, const pgwt_waits_input *in,
                               pgwt_waits_cursor *complete, const pgwt_life_cut *cut,
                               pgwt_waits_machine **out);
#define pgwt_waits_machine_rebuild pgwt_waits_machine_rebuild_impl
static int pgwt_waits_machine_project_impl(const pgwt_waits_machine *machine, const pgwt_waits_sink *sink,
                              pgwt_waits_result *result);
#define pgwt_waits_machine_project pgwt_waits_machine_project_impl
static int pgwt_life_close_impl(pgwt_life *life);
#define pgwt_life_close pgwt_life_close_impl
static int pgwt_life_open_impl(const pgwt_life_config *c, const pgwt_waits_input *in, pgwt_life **out);
#define pgwt_life_open pgwt_life_open_impl
static int pgwt_life_rebuild_impl(const pgwt_life *trusted, pgwt_waits_cursor *complete,
                      const pgwt_life_cut *cut, pgwt_life **out);
#define pgwt_life_rebuild pgwt_life_rebuild_impl
static int pgwt_life_replay_impl(const pgwt_life *life, const pgwt_a_sink *sink);
#define pgwt_life_replay pgwt_life_replay_impl
static int pgwt_life_resume_impl(const pgwt_life *trusted, pgwt_waits_cursor *delta,
                     const pgwt_life_cut *cut, pgwt_life **out, pgwt_life_step *step);
#define pgwt_life_resume pgwt_life_resume_impl
static int pgwt_life_live_project_impl(const pgwt_life *life, const pgwt_life_query *q,
                           const pgwt_a_json *summary, const pgwt_a_json *segments);
#define pgwt_life_live_project pgwt_life_live_project_impl
static int pgwt_life_project_impl(const pgwt_life *life, const pgwt_life_query *q,
                      const pgwt_waits_sink *waits, const pgwt_a_json *json);
#define pgwt_life_project pgwt_life_project_impl
static int pgwt_life_replay_range_impl(const pgwt_life *life, pgwt_a_window window, const pgwt_a_sink *sink);
#define pgwt_life_replay_range pgwt_life_replay_range_impl
static int pgwt_life_compare_impl(const pgwt_life *trusted, const pgwt_life *candidate, pgwt_life_comparison *out);
#define pgwt_life_compare pgwt_life_compare_impl
static int pgwt_life_compare_audit_impl(const pgwt_life *trusted, const pgwt_life *candidate, pgwt_life_comparison *out);
#define pgwt_life_compare_audit pgwt_life_compare_audit_impl
static int pgwt_waits_machine_resume_impl(const pgwt_waits_machine *trusted, pgwt_waits_cursor *delta,
                              const pgwt_life_cut *cut, pgwt_waits_machine **out, pgwt_life_step *step);
#define pgwt_waits_machine_resume pgwt_waits_machine_resume_impl
static int pgwt_life_observations_impl(const pgwt_life *life, uint64_t after_id, size_t limit,
                           const pgwt_waits_sink *sink, pgwt_waits_optional *last_id, bool *more);
#define pgwt_life_observations pgwt_life_observations_impl

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <limits.h>
#include <errno.h>
/* Optional historical-build diagnostics. Standalone callers have no scope.
 * Kept in this unit so isolated P1/P4/P6 builds need no extra dependency. */
typedef void (*pgwt_build_disk_report)(void *,const char *,int);
static _Thread_local void *build_disk_owner;
static _Thread_local pgwt_build_disk_report build_disk_reporter;
void pgwt_life_build_disk_scope(void *owner,pgwt_build_disk_report report,
                           void **previous_owner,pgwt_build_disk_report *previous_report)
{
    *previous_owner=build_disk_owner;*previous_report=build_disk_reporter;
    build_disk_owner=owner;build_disk_reporter=report;
}
static int build_disk_error(const char *operation,int error)
{
    if (build_disk_reporter) build_disk_reporter(build_disk_owner,operation,error);
    return -3;
}

#ifndef PGWT_REBUILD_PHASE
#define PGWT_REBUILD_PHASE(name, detail, begin) ((void)0)
#endif
#ifndef PGWT_REBUILD_SORT
#define PGWT_REBUILD_SORT(name, count, width, runs, passes) ((void)0)
#endif
#ifndef PGWT_LIFE_WORK
#define PGWT_LIFE_WORK(kind, n) ((void)0)
#endif
#ifndef PGWT_LIFE_IO
#define PGWT_LIFE_IO(kind) 0
#endif
#define LTRY(x) do { int lrc_ = (x); if (lrc_) return lrc_; } while (0)
#ifndef PGWT_LIFE_ROUTE
#define PGWT_LIFE_ROUTE(reason) ((void)(reason))
#endif
#ifndef PGWT_LIFE_ROW
#define PGWT_LIFE_ROW(row) ((void)(row))
#endif
static int life_batch(const char *reason)
{ PGWT_LIFE_ROUTE(reason);return 0; }
static bool life_departure(const char *reason)
{ PGWT_LIFE_ROUTE(reason);return true; }
#define LIFE_FIXED 65536u
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
#define LIFE_TAGS ((unsigned)PGWT_LB_TAGS)
#else
#define LIFE_TAGS 10u
#endif
_Static_assert(LIFE_TAGS == 10u, "old LIFE_TAGS");
#define LIFE_NOTES 25u
/* Private W stage boundary; the public batch entry remains unchanged. */
extern int pgwt_waits_evaluate_retained(const pgwt_waits_input *, pgwt_waits_cursor *,
    const pgwt_waits_memory *, const pgwt_waits_sink *, pgwt_waits_result *, bool *);
extern bool pgwt_waits_retained_candidate(const pgwt_stream_record *, const pgwt_stream_record *);
extern int pgwt_waits_retained_call(const pgwt_stream_record *, const pgwt_stream_record *,
    uint64_t, pgwt_waits_observation *, const char **, size_t);
extern uint32_t pgwt_accounting_live_arithmetic(bool, bool, uint64_t, uint64_t,
    bool, bool, uint64_t, uint64_t, uint64_t, uint64_t *, uint64_t *, uint64_t *);
extern int pgwt_accounting_live_build(pgwt_a_cursor *, pgwt_a_window, const pgwt_accounting_memory *, void **);
extern void pgwt_accounting_live_close(void *);
extern int pgwt_accounting_live_checkpoint(void *, const pgwt_a_json *);
extern int pgwt_accounting_live_clone(void *, pgwt_a_window, const pgwt_accounting_memory *, void **);
extern int pgwt_accounting_live_adjust(void *, pgwt_a_cursor *, pgwt_a_window, bool);
extern int pgwt_accounting_live_context(void *, const pgwt_a_item *);
extern int pgwt_accounting_live_render(void *, const pgwt_a_wake *, const pgwt_a_json *);
extern int pgwt_accounting_live_segments(pgwt_a_cursor *, pgwt_a_window, const pgwt_a_wake *,
    const pgwt_accounting_memory *, const pgwt_a_json *);
extern int pgwt_accounting_retained_observation(const pgwt_waits_input *, const pgwt_waits_observation *,
    pgwt_waits_optional, const pgwt_accounting_memory *, pgwt_a_item *, pgwt_a_item *, bool *);
extern int pgwt_accounting_retained_region(pgwt_a_cursor *, pgwt_a_window, uint32_t,
    const pgwt_accounting_memory *, const pgwt_a_sink *);
extern int pgwt_accounting_live_catalog(void *, pgwt_a_cursor *);
extern int pgwt_accounting_live_retain(void *);
extern void pgwt_accounting_live_family(void *, uint64_t);
extern int pgwt_accounting_live_adjust_pair(void *, void *, pgwt_a_cursor *, pgwt_a_window, pgwt_a_window, bool);
extern int pgwt_accounting_live_reclip(void *, pgwt_a_cursor *, pgwt_a_window, pgwt_a_window);
/* Counters distinguish control, data, provenance, observations and descriptor
 * calls. The reservation includes bounded automatic formatting/record copies. */
enum { L_CONTROL, L_DATA, L_SOURCE, L_OBSERVATION, L_IO, L_SEEK, L_RAW, L_OUTPUT };
enum { I_CREATE, I_OPEN, I_SEEK, I_READ, I_WRITE, I_FLUSH, I_CLOSE, I_REMOVE };

#define LIFE_PAGES 4u
typedef struct { uint64_t page;size_t valid;bool cached; } life_page;
typedef struct life_file {
    pgwt_waits_memory memory;
    FILE *handle;
    char *path;
    size_t path_bytes, buffer_bytes;
    unsigned char *buffer, *arena;
    life_page pages[LIFE_PAGES];
    unsigned active, victim;
    uint64_t position, length, page, physical, stored;
    size_t valid;
    bool cached, dirty;
    unsigned char stdio_charge[sizeof(FILE) + 512];
    struct life_file *next, **previous;
} life_file;

/* Files unlink before their owner is freed, so failure cleanup never leaves a
 * dangling entry. Nested callers drain their own newly touched files.
 * Thread-local scope bookkeeping owns no heap and never walks idle machines. */
typedef struct life_call { life_file *files;struct life_call *parent; } life_call;
static _Thread_local life_call *current_call;
static void file_touch(life_file *f)
{
    if (!current_call || f->previous) return;
    PGWT_LIFE_WORK(L_CONTROL, 1);
    f->next = current_call->files;
    f->previous = &current_call->files;
    if (f->next) f->next->previous = &f->next;
    current_call->files = f;
}
static void file_unlink(life_file *f)
{
    if (!f->previous) return;
    *f->previous = f->next;
    if (f->next) f->next->previous = f->previous;
    f->next = NULL;
    f->previous = NULL;
}

static int lalloc(pgwt_waits_memory m, size_t n, void **out)
{
    *out = NULL;
    LTRY(m.alloc(m.ctx, n, out));
    return *out ? 0 : -2;
}
static int file_open(life_file *f, const pgwt_life_config *c)
{
    memset(f, 0, sizeof(*f));
    f->memory = c->memory;
    file_touch(f);
    size_t n = strlen(c->scratch_dir);
    PGWT_LIFE_WORK(L_CONTROL, n + 1);
    if (n > SIZE_MAX - 32) return -4;
    f->path_bytes = n + 32;
    LTRY(lalloc(f->memory, f->path_bytes, (void **)&f->path));
    memcpy(f->path, c->scratch_dir, n);
    memcpy(f->path + n, "/pgwt-life-XXXXXX", 18);
    f->buffer_bytes = c->buffer_bytes ? c->buffer_bytes : 65536;
    if (f->buffer_bytes > SIZE_MAX / LIFE_PAGES) return -4;
    PGWT_LIFE_WORK(L_IO, 1);
    LTRY(PGWT_LIFE_IO(I_CREATE));
    int fd = mkstemp(f->path);
    if (fd < 0) return build_disk_error("P6.mkstemp", errno);
    PGWT_LIFE_WORK(L_IO, 1);
    int injected = PGWT_LIFE_IO(I_OPEN);
    if (injected) {
        PGWT_LIFE_WORK(L_IO, 1);
        (void)close(fd);
        return injected;
    }
    f->handle = fdopen(fd, "w+b");
    if (!f->handle) {
        int rc = build_disk_error("P6.fdopen", errno);
        PGWT_LIFE_WORK(L_IO, 1);
        (void)close(fd);
        return rc;
    }
    PGWT_LIFE_WORK(L_IO, 1);
    LTRY(PGWT_LIFE_IO(I_OPEN));
    if (setvbuf(f->handle, NULL, _IONBF, 0)) return -3;
    return 0;
}
static int file_flush(life_file *);
static int file_release(life_file *f)
{
    int rc = 0;
    file_unlink(f);
    PGWT_LIFE_WORK(L_CONTROL, 1);
    if (f->handle) {
        rc = file_flush(f);
        PGWT_LIFE_WORK(L_IO, 1);
        int injected = PGWT_LIFE_IO(I_CLOSE);
        int closed = fclose(f->handle);
        if (closed) (void)build_disk_error("P6.fclose", errno);
        if (!rc) rc = injected ? injected : closed ? -3 : 0;
        f->handle = NULL;
    }
    if (f->arena) {
        f->memory.release(f->memory.ctx, f->arena, f->buffer_bytes * LIFE_PAGES);
        f->buffer = f->arena = NULL;
    }
    /* Failed append tails are private, but the shared physical file survives.
     * A later call must never try to preload bytes discarded with this page. */
    if (rc) {
        f->length = f->stored;
        if (f->position > f->length) f->position = f->length;
    }
    memset(f->pages, 0, sizeof(f->pages));
    f->active = f->victim = 0;
    f->cached = f->dirty = false;
    f->valid = 0;
    f->physical = 0;
    return rc;
}
static int file_close(life_file *f)
{
    int rc = file_release(f);
    if (f->path) {
        /* A path which still ends in XXXXXX was never opened. */
        size_t n = strlen(f->path);
        PGWT_LIFE_WORK(L_CONTROL, n + 1);
        if (n >= 6 && strcmp(f->path + n - 6, "XXXXXX")) {
            PGWT_LIFE_WORK(L_IO, 1);
            int injected = PGWT_LIFE_IO(I_REMOVE);
            int removed = remove(f->path);
            if (removed) (void)build_disk_error("P6.remove", errno);
            if (!rc) rc = injected ? injected : removed ? -3 : 0;
            if (removed) {
                /* Match sorter/normalizer cleanup: retry removal once, but
                 * retain the first error even when the retry succeeds. */
                PGWT_LIFE_WORK(L_IO, 1);
                (void)PGWT_LIFE_IO(I_REMOVE);
                (void)remove(f->path);
            }
        }
        f->memory.release(f->memory.ctx, f->path, f->path_bytes);
        f->path = NULL;
    }
    return rc;
}
static void life_call_begin(life_call *call)
{
    PGWT_LIFE_WORK(L_CONTROL, 1);
    call->files = NULL;
    call->parent = current_call;
    current_call = call;
}
static int life_call_end(life_call *call, int rc)
{
    PGWT_LIFE_WORK(L_CONTROL, 1);
    while (call->files) {
        int released = file_release(call->files);
        if (!rc) rc = released;
    }
    current_call = call->parent;
    return rc;
}
static int file_seek(life_file *f, uint64_t offset)
{
    if (offset == f->position) return 0;
    PGWT_LIFE_WORK(L_SEEK, 1);
    if (offset > INT64_MAX) return -4;
    f->position = offset;
    return 0;
}
/* Four explicitly charged pages per file. Only the active page can be dirty;
 * a switch flushes it before retaining it as a clean read page. Fixed cache
 * probes have no history-sized search or hidden library buffering. */
static int file_position(life_file *f, uint64_t offset)
{
    if (offset == f->physical) return 0;
    PGWT_LIFE_WORK(L_IO, 1);
    LTRY(PGWT_LIFE_IO(I_SEEK));
    if (fseeko(f->handle, (off_t)offset, SEEK_SET)) return build_disk_error("P6.fseeko", errno);
    f->physical = offset;
    return 0;
}
static int file_flush(life_file *f)
{
    LTRY(PGWT_LIFE_IO(I_FLUSH));
    if (!f->dirty) return 0;
    if (f->page > UINT64_MAX - f->valid) return -4;
    LTRY(file_position(f, f->page));
    PGWT_LIFE_WORK(L_IO, 1);
    LTRY(PGWT_LIFE_IO(I_WRITE));
    size_t put = fwrite(f->buffer, 1, f->valid, f->handle);
    f->physical += put;
    if (put && f->physical > f->stored) f->stored = f->physical;
    if (put != f->valid) return build_disk_error("P6.fwrite", errno);
    f->dirty = false;
    return 0;
}
static int file_page(life_file *f)
{
    file_touch(f);
    if (!f->arena) {
        LTRY(lalloc(f->memory, f->buffer_bytes * LIFE_PAGES, (void **)&f->arena));
        f->buffer = f->arena;
    }
    if (!f->handle) {
        PGWT_LIFE_WORK(L_IO, 1);
        LTRY(PGWT_LIFE_IO(I_OPEN));
        f->handle = fopen(f->path, "r+b");
        if (!f->handle) return build_disk_error("P6.fopen", errno);
        PGWT_LIFE_WORK(L_IO, 1);
        LTRY(PGWT_LIFE_IO(I_OPEN));
        if (setvbuf(f->handle, NULL, _IONBF, 0)) return -3;
        f->physical = 0;
    }
    uint64_t base = f->position - f->position % f->buffer_bytes;
    if (f->cached && f->page == base) return 0;
    LTRY(file_flush(f));
    f->pages[f->active] = (life_page){f->page, f->valid, f->cached};
    unsigned slot;
    if (f->pages[0].cached && f->pages[0].page == base) slot = 0;
    else if (f->pages[1].cached && f->pages[1].page == base) slot = 1;
    else if (f->pages[2].cached && f->pages[2].page == base) slot = 2;
    else if (f->pages[3].cached && f->pages[3].page == base) slot = 3;
    else slot = LIFE_PAGES;
    if (slot < LIFE_PAGES) {
        f->active = slot;f->buffer = f->arena + slot * f->buffer_bytes;
        f->page = base;f->valid = f->pages[slot].valid;f->cached = true;
        return 0;
    }
    slot = f->victim;f->victim = (f->victim + 1) % LIFE_PAGES;
    f->active = slot;f->buffer = f->arena + slot * f->buffer_bytes;
    f->pages[slot].cached = false;
    f->cached = false;
    f->page = base;
    f->valid = 0;
    if (base < f->length) {
        uint64_t left = f->length - base;
        size_t n = left < f->buffer_bytes ? (size_t)left : f->buffer_bytes;
        LTRY(file_position(f, base));
        PGWT_LIFE_WORK(L_IO, 1);
        LTRY(PGWT_LIFE_IO(I_READ));
        size_t got = fread(f->buffer, 1, n, f->handle);
        f->physical += got;
        if (got != n) return build_disk_error("P6.fread", errno);
        f->valid = n;
    }
    f->cached = true;
    return 0;
}
static int file_read(life_file *f, void *p, size_t n)
{
    if (f->position > f->length || n > f->length - f->position) return -3;
    LTRY(PGWT_LIFE_IO(I_READ));
    /* Fixed records normally fit in the already charged page. Avoid entering
     * the fragment-copy loop (and its work) for that case. The slow path still
     * counts every page fragment and every underlying descriptor operation. */
    if (f->cached && f->position >= f->page &&
        f->position - f->page <= f->valid && n <= f->valid - (size_t)(f->position - f->page)) {
        memcpy(p, f->buffer + (size_t)(f->position - f->page), n);
        f->position += n;
        return 0;
    }
    unsigned char *out = p;
    while (n) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        LTRY(file_page(f));
        size_t at = (size_t)(f->position - f->page);
        size_t take = f->valid - at;
        if (take > n) take = n;
        if (!take) return -3;
        memcpy(out, f->buffer + at, take);
        f->position += take;
        out += take;
        n -= take;
    }
    return 0;
}
/* A cached immutable record can be read without moving the append cursor.
 * Index accessors count their node visits explicitly; cache misses still use
 * the original checked, injected and descriptor-counted file operations. */
static int file_read_at(life_file *f, uint64_t offset, void *p, size_t n)
{
    if (offset > INT64_MAX) return -4;
    if (offset > f->length || n > f->length - offset) return -3;
    if (f->cached && offset >= f->page && offset - f->page <= f->valid &&
        n <= f->valid - (size_t)(offset - f->page)) {
        LTRY(PGWT_LIFE_IO(I_READ));
        if (n) memcpy(p, f->buffer + (size_t)(offset - f->page), n);
        return 0;
    }
    uint64_t base = offset - offset % f->buffer_bytes;
    size_t at = (size_t)(offset - base);
    unsigned slot;
    if (f->pages[0].cached && f->pages[0].page == base) slot = 0;
    else if (f->pages[1].cached && f->pages[1].page == base) slot = 1;
    else if (f->pages[2].cached && f->pages[2].page == base) slot = 2;
    else if (f->pages[3].cached && f->pages[3].page == base) slot = 3;
    else slot = LIFE_PAGES;
    if (slot < LIFE_PAGES && at <= f->pages[slot].valid && n <= f->pages[slot].valid - at) {
        LTRY(PGWT_LIFE_IO(I_READ));
        if (n) memcpy(p, f->arena + slot * f->buffer_bytes + at, n);
        return 0;
    }
    LTRY(file_seek(f, offset));
    return file_read(f, p, n);
}
static int file_write(life_file *f, const void *p, size_t n)
{
    if (n > INT64_MAX || f->position > INT64_MAX - n) return -4;
    LTRY(PGWT_LIFE_IO(I_WRITE));
    if (!n) return 0;
    /* A fixed record that fits the resident page needs no fragment loop.
     * Page changes and crossing records retain the fully counted slow path. */
    if (f->cached && f->position >= f->page &&
        f->position - f->page <= f->buffer_bytes &&
        n <= f->buffer_bytes - (size_t)(f->position - f->page)) {
        size_t at = (size_t)(f->position - f->page);
        if (at > f->valid) memset(f->buffer + f->valid, 0, at - f->valid);
        memcpy(f->buffer + at, p, n);
        if (at + n > f->valid) f->valid = at + n;
        f->dirty = true;f->position += n;
        if (f->position > f->length) f->length = f->position;
        return 0;
    }
    const unsigned char *in = p;
    while (n) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        LTRY(file_page(f));
        size_t at = (size_t)(f->position - f->page);
        size_t take = f->buffer_bytes - at;
        if (take > n) take = n;
        if (at > f->valid) memset(f->buffer + f->valid, 0, at - f->valid);
        memcpy(f->buffer + at, in, take);
        if (at + take > f->valid) f->valid = at + take;
        f->dirty = true;
        f->position += take;
        if (f->position > f->length) f->length = f->position;
        in += take;
        n -= take;
    }
    return 0;
}
/* Lifetime-entry configuration: zero buffer selects 65536; positive values
 * are preserved. Zero fan-in selects 8; otherwise it must be in [2,64].
 * Invalid configurations return -4 before allocation or scratch creation.
 * External sorter entries require at least PGWT_LB_MIN_BUFFER bytes, so no
 * sorter refuses for buffer size: every record width has a fit assertion.
 * This is an acceptance floor, not a tuning recommendation. The sorter keeps
 * its defensive width/arithmetic checks; direct build-stage defaults stay.
 * The test-only workspace probe opens no sorter and is exempt from the
 * minimum, while still normalizing defaults and checking the fan-in. */
static int life_config_normalize(const pgwt_life_config *input,
                                 pgwt_life_config *normalized, bool sorts)
{
    if (!input || !input->memory.alloc || !input->memory.release ||
        !input->scratch_dir || !*input->scratch_dir) return -4;
    *normalized = *input;
    if (!normalized->buffer_bytes) normalized->buffer_bytes = 65536;
    if (!normalized->fan_in) normalized->fan_in = 8;
    if (normalized->fan_in < 2 || normalized->fan_in > 64) return -4;
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (sorts && normalized->buffer_bytes < PGWT_LB_MIN_BUFFER) return -4;
#else
    (void)sorts;
#endif
    return 0;
}
#ifdef PGWT_ACCOUNTING_TEST
/* Observe live heap ownership, independently of the allocator's own peak.
 * This private probe exposes no numerical state or persistent layout. */
int pgwt_life_workspace_check(const pgwt_life_config *config, void *ctx,
                              int (*observe)(void *, size_t))
{
    pgwt_life_config normalized;
    if (!observe || life_config_normalize(config, &normalized, false)) return -4;
    config = &normalized;
    life_file file;
    int rc = file_open(&file, config);
    if (!rc) rc = file_page(&file);
    if (!rc) {
        size_t workspace = file.buffer_bytes * LIFE_PAGES;
        if (workspace > SIZE_MAX - file.path_bytes) rc = -4;
        else rc = observe(ctx, workspace + file.path_bytes);
    }
    int closed = file_close(&file);
    return rc ? rc : closed;
}
#endif
static int offset_at(uint64_t base, uint64_t index, size_t width, uint64_t *out)
{
    if (index > (UINT64_MAX - base) / width) return -4;
    *out = base + index * width;
    return *out <= INT64_MAX ? 0 : -4;
}

/* Closed W/A vocabularies, not borrowed strings. Null has code zero. */
static const char *const life_words[] = { NULL,
    "completed_kernel_call", "unclassified_call", "store_wait", "diagnostic",
    "end_not_observed", "open_at_stop", "point", "entry", "exit", "store",
    "unknown", "latch", "kernel_call", "store_probe", "none", "epoll", "file",
    "observed", "unobserved", "unobserved_bounded", "unknown_at_stop", "kernel",
    "address_coverage_lost", "ambiguous_entry_failure", "call_overlap",
    "first_store_start_unknown", "latch_completion", "may_still_be_open",
    "missing_entry_failure", "ownership_unknown", "retry_without_observed_call",
    "retry", "stop_precedes_observation", "store_call_overlap", "store_coverage_lost",
    "terminated", "timeout_completion", "trailing_store_at_exit", "word_read_at_exit",
    "word_unknown", "named_wait", "unclassified_kernel_call", "ownership_not_established",
    "outside_wait", "uncovered", "ownership_conflict", "end_unobserved", "start_unknown",
    "end_bounded", "completed_waits", "point_events", "unclassified_calls",
    "ends_not_observed", "unattributed_completions", "AFTER_STORE_DURING_ADDRESS_LOSS",
    "CALL_OVERLAP", "EVIDENCE_AFTER_BOUNDARY", "OFFCPU_EXCEEDS_SEGMENT",
    "SNAPSHOT_CONFLICT", "STORE_CALL_OVERLAP", "TOTAL_REGRESSION"
};
static int word_code(const char *s, uint32_t *out)
{
    *out = 0;
    if (!s) return 0;
    if (!*s) return -4;
    PGWT_LIFE_WORK(L_CONTROL, 1);
    unsigned prefix = (unsigned char)s[0] | ((unsigned)(unsigned char)s[1] << 8);
    switch (prefix) {
    case ((unsigned char)'C' | ((unsigned)(unsigned char)'A' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[56])) { *out = 56;return 0; }
        break;
    case ((unsigned char)'A' | ((unsigned)(unsigned char)'F' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[55])) { *out = 55;return 0; }
        break;
    case ((unsigned char)'O' | ((unsigned)(unsigned char)'F' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[58])) { *out = 58;return 0; }
        break;
    case ((unsigned char)'S' | ((unsigned)(unsigned char)'N' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[59])) { *out = 59;return 0; }
        break;
    case ((unsigned char)'T' | ((unsigned)(unsigned char)'O' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[61])) { *out = 61;return 0; }
        break;
    case ((unsigned char)'S' | ((unsigned)(unsigned char)'T' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[60])) { *out = 60;return 0; }
        break;
    case ((unsigned char)'E' | ((unsigned)(unsigned char)'V' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[57])) { *out = 57;return 0; }
        break;
    case ((unsigned char)'c' | ((unsigned)(unsigned char)'a' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[25])) { *out = 25;return 0; }
        break;
    case ((unsigned char)'l' | ((unsigned)(unsigned char)'a' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[12])) { *out = 12;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[27])) { *out = 27;return 0; }
        break;
    case ((unsigned char)'m' | ((unsigned)(unsigned char)'a' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[28])) { *out = 28;return 0; }
        break;
    case ((unsigned char)'n' | ((unsigned)(unsigned char)'a' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[41])) { *out = 41;return 0; }
        break;
    case ((unsigned char)'o' | ((unsigned)(unsigned char)'b' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[18])) { *out = 18;return 0; }
        break;
    case ((unsigned char)'a' | ((unsigned)(unsigned char)'d' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[23])) { *out = 23;return 0; }
        break;
    case ((unsigned char)'k' | ((unsigned)(unsigned char)'e' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[13])) { *out = 13;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[22])) { *out = 22;return 0; }
        break;
    case ((unsigned char)'r' | ((unsigned)(unsigned char)'e' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[31])) { *out = 31;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[32])) { *out = 32;return 0; }
        break;
    case ((unsigned char)'t' | ((unsigned)(unsigned char)'e' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[36])) { *out = 36;return 0; }
        break;
    case ((unsigned char)'d' | ((unsigned)(unsigned char)'i' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[4])) { *out = 4;return 0; }
        break;
    case ((unsigned char)'f' | ((unsigned)(unsigned char)'i' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[17])) { *out = 17;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[26])) { *out = 26;return 0; }
        break;
    case ((unsigned char)'m' | ((unsigned)(unsigned char)'i' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[29])) { *out = 29;return 0; }
        break;
    case ((unsigned char)'t' | ((unsigned)(unsigned char)'i' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[37])) { *out = 37;return 0; }
        break;
    case ((unsigned char)'a' | ((unsigned)(unsigned char)'m' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[24])) { *out = 24;return 0; }
        break;
    case ((unsigned char)'e' | ((unsigned)(unsigned char)'n' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[5])) { *out = 5;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[8])) { *out = 8;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[47])) { *out = 47;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[49])) { *out = 49;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[53])) { *out = 53;return 0; }
        break;
    case ((unsigned char)'u' | ((unsigned)(unsigned char)'n' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[2])) { *out = 2;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[11])) { *out = 11;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[19])) { *out = 19;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[20])) { *out = 20;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[21])) { *out = 21;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[42])) { *out = 42;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[45])) { *out = 45;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[52])) { *out = 52;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[54])) { *out = 54;return 0; }
        break;
    case ((unsigned char)'c' | ((unsigned)(unsigned char)'o' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[1])) { *out = 1;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[50])) { *out = 50;return 0; }
        break;
    case ((unsigned char)'n' | ((unsigned)(unsigned char)'o' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[15])) { *out = 15;return 0; }
        break;
    case ((unsigned char)'p' | ((unsigned)(unsigned char)'o' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[7])) { *out = 7;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[51])) { *out = 51;return 0; }
        break;
    case ((unsigned char)'w' | ((unsigned)(unsigned char)'o' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[39])) { *out = 39;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[40])) { *out = 40;return 0; }
        break;
    case ((unsigned char)'e' | ((unsigned)(unsigned char)'p' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[16])) { *out = 16;return 0; }
        break;
    case ((unsigned char)'o' | ((unsigned)(unsigned char)'p' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[6])) { *out = 6;return 0; }
        break;
    case ((unsigned char)'t' | ((unsigned)(unsigned char)'r' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[38])) { *out = 38;return 0; }
        break;
    case ((unsigned char)'s' | ((unsigned)(unsigned char)'t' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[3])) { *out = 3;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[10])) { *out = 10;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[14])) { *out = 14;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[33])) { *out = 33;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[34])) { *out = 34;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[35])) { *out = 35;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[48])) { *out = 48;return 0; }
        break;
    case ((unsigned char)'o' | ((unsigned)(unsigned char)'u' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[44])) { *out = 44;return 0; }
        break;
    case ((unsigned char)'o' | ((unsigned)(unsigned char)'w' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[30])) { *out = 30;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[43])) { *out = 43;return 0; }
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[46])) { *out = 46;return 0; }
        break;
    case ((unsigned char)'e' | ((unsigned)(unsigned char)'x' << 8)):
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!strcmp(s, life_words[9])) { *out = 9;return 0; }
        break;
    default: break;
    }
    return -4;
}
/* Metadata is fixed-width for EVERY tag. Provenance lives on another tape,
 * so (tag,id) is an arithmetic disk address, never a resident offset array. */
typedef struct {
    pgwt_a_item item;
    uint64_t source_offset;
    uint8_t strings[7 + LIFE_NOTES];
} life_disk_item;
_Static_assert(7 + LIFE_NOTES == 32, "packed dictionary-code groups");
_Static_assert(sizeof(life_words) / sizeof(*life_words) <= 128, "byte dictionary");
static int disk_word_code(const char *text, uint8_t *out)
{
    uint32_t code;
    LTRY(word_code(text, &code));
    if (code > UINT8_MAX) return -4;
    *out = (uint8_t)code;
    return 0;
}
/* Check eight independent byte lanes in one machine word. The high-bit test
 * excludes values >=128 before addition, so no addition carries into another
 * lane. This preserves the per-code range guard without a per-field walk.
 * Writers zero unused lanes; checking the last group's padding is safe. */
static int disk_codes_valid(const uint8_t codes[32], unsigned used)
{
    if (used > 32) return -3;
    const uint64_t ones = UINT64_C(0x0101010101010101), high = ones * 128;
    const uint64_t bias = ones * (128 - sizeof(life_words) / sizeof(*life_words));
    for (unsigned at = 0; at < used; at += 8) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        uint64_t lanes;
        memcpy(&lanes, codes + at, sizeof(lanes));
        if ((lanes & high) || ((lanes + bias) & high)) return -3;
    }
    return 0;
}
#ifdef PGWT_ACCOUNTING_TEST
int pgwt_life_dictionary_check(void)
{
    uint8_t codes[32];
    for (unsigned lane = 0; lane < 32; ++lane) {
        for (unsigned value = 0; value <= UINT8_MAX; ++value) {
            for (unsigned i = 0; i < 32; ++i)
                codes[i] = (uint8_t)((i * 17 + value) % (sizeof(life_words) / sizeof(*life_words)));
            codes[lane] = (uint8_t)value;
            int expected = value < sizeof(life_words) / sizeof(*life_words) ? 0 : -3;
            for (unsigned used = lane + 1; used <= 32; ++used)
                if (disk_codes_valid(codes, used) != expected) return -4;
        }
    }
    return disk_codes_valid(codes, 33) == -3 ? 0 : -4;
}
#endif
typedef struct {
    uint64_t magic, count, sources;
    uint64_t begin[LIFE_TAGS], counts[LIFE_TAGS];
    uint64_t index_begin[LIFE_TAGS];
    uint64_t raw_support_begin, raw_support_count;
    uint64_t observation_support_begin, observation_support_count;
    uint64_t count_view_begin, count_view_count;
    uint64_t cow_begin[LIFE_TAGS + 3u], cow_end[LIFE_TAGS + 3u];
} life_manifest;
typedef struct { uint64_t s, e, id, maximum; } life_index;
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
#define COW_BASE PGWT_LB_COW_BASE
#define COW_TREES ((unsigned)PGWT_LB_TREES)
#define COW_SUPPORT ((unsigned)PGWT_LB_COW_SUPPORT)
#define COW_MASK ((unsigned)PGWT_LB_COW_MASK)
#define COW_COUNT ((unsigned)PGWT_LB_COW_COUNT)
#else
#define COW_BASE (UINT64_C(1) << 63)
#define COW_TREES (LIFE_TAGS + 3u)
#define COW_SUPPORT LIFE_TAGS
#define COW_MASK (LIFE_TAGS + 1u)
#define COW_COUNT (LIFE_TAGS + 2u)
#endif
_Static_assert(COW_TREES == 13u, "old COW_TREES");
_Static_assert(COW_SUPPORT == 10u, "old COW_SUPPORT");
_Static_assert(COW_MASK == 11u, "old COW_MASK");
_Static_assert(COW_COUNT == 12u, "old COW_COUNT");
_Static_assert(COW_BASE == UINT64_C(0x8000000000000000), "old COW_BASE");
typedef struct {
    uint64_t key[4], value, left, right, count, weight, s, e, maximum, left_count, positive_maximum;
    uint32_t height, reserved;
} cow_node;
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
_Static_assert(PGWT_LB_COUNT_CATEGORIES == 6u, "old count categories");
_Static_assert(sizeof(life_index) == sizeof(pgwt_lb_index), "index stride");
_Static_assert(sizeof(cow_node) == sizeof(pgwt_lb_node), "node stride");
#endif
typedef struct { uint64_t stamp, p, s, count;bool present; } life_pair;
typedef struct {
    uint64_t key, value, left, right, count;
    uint32_t height, reserved;
    uint64_t start, end, maximum;
} life_node;
typedef struct {
    pgwt_waits_machine *origin;
    uint64_t next;
    life_node path[64];
    unsigned depth;
} node_iterator;
typedef struct life_tape {
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    pgwt_life_config build_config;
#endif
    life_file data, sources, indexes, cow, updates;
    life_manifest manifest;
    const void *token;
    uint64_t source_offset, source_count;
    const char *notes[LIFE_NOTES];
    uint32_t source_buffer[256];
    unsigned last_tag;
    bool sealed;
    struct life_tape *base;
    uint64_t base_W, base_b;
    pgwt_life_cut view_cut;
    struct pgwt_waits_machine *waits;
    uint64_t roots[LIFE_TAGS + 3u], qual_counts[7];
    uint64_t graph_root, graph_count, generation_offset;
    node_iterator graph_cursor;
    uint64_t graph_index;
    bool graph_ready;
    uint64_t key_ordinal;
    uint32_t key_sequence;
    uint16_t key_kind;
    bool key_ready;
    uint64_t written_root, written_count;
    bool written_ready;
    bool cow_active, cow_virtual;
    life_pair previous_pair, last_pair;
    pgwt_waits_optional envelope_start;
    uint64_t pending_masks;
} life_tape;
static int cow_item(life_tape *, unsigned, uint64_t, pgwt_a_item *);
static int cow_build(life_tape *);
static int cow_initialize_catalog(life_tape *);
static int cow_initial_quals(life_tape *);
static int cow_manifest(life_tape *);
static int cow_index(life_tape *, unsigned, uint64_t, life_index *);
static int cow_stamp_lower(life_tape *, unsigned, uint64_t, bool, bool, uint64_t *);
static int cow_resume(pgwt_life *, const pgwt_life *, pgwt_waits_cursor *);
static bool life_closed(const pgwt_waits_machine *);
static bool raw_call_kind(uint16_t);
static uint64_t observation_stamp(const pgwt_stream_record *);
static bool string_equal(const char *, const char *);
static bool option_equal(pgwt_waits_optional, pgwt_waits_optional);
static bool same_live_cut(const pgwt_life_cut *, const pgwt_life_cut *);
typedef struct {
    life_tape *tape;cow_node path[64];unsigned tag,depth;uint64_t rank,last_value,last_key;bool ready;
    uint64_t base_next,base_end,base_offset;
    cow_node base_node;
} cow_reader;
static int cow_reader_seek(cow_reader *, life_tape *, unsigned, uint64_t);
static int cow_reader_item(cow_reader *, pgwt_a_item *);
static life_tape *tape_physical(life_tape *t)
{
    return t->base ? t->base : t;
}
static int tape_open(life_tape *t, const pgwt_life_config *c, const void *token)
{
    memset(t, 0, sizeof(*t));
    t->token = token;
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    t->build_config = *c;
#endif
    t->manifest.magic = UINT64_C(0x504757544c494631);
    LTRY(file_open(&t->data, c));
    LTRY(file_open(&t->sources, c));
    LTRY(file_open(&t->indexes, c));
    return file_write(&t->data, &t->manifest, sizeof(t->manifest));
}
static int tape_close(life_tape *t)
{
    int rc = file_close(&t->cow);
    int updates = file_close(&t->updates);
    if (!rc) rc = updates;
    updates = file_close(&t->data);
    if (!rc) rc = updates;
    int second = file_close(&t->sources);
    if (!rc) rc = second;
    second = file_close(&t->indexes);
    return rc ? rc : second;
}
static void accounting_reached(const pgwt_a_item *item)
{
    switch (item->tag) {
    case PGWT_A_LIFE: PGWT_LIFE_ROW(17);break;
    case PGWT_A_SUPPORT: PGWT_LIFE_ROW(19);break;
    case PGWT_A_MASK: PGWT_LIFE_ROW(20);break;
    case PGWT_A_BOUNDARY: PGWT_LIFE_ROW(22);break;
    case PGWT_A_SNAPSHOT: PGWT_LIFE_ROW(23);break;
    case PGWT_A_SEGMENT: PGWT_LIFE_ROW(21);PGWT_LIFE_ROW(26);break;
    case PGWT_A_COUNT:
        PGWT_LIFE_ROW(33);
        if (!strcmp(item->value.count.category, "point_events")) PGWT_LIFE_ROW(30);
        else if (!strcmp(item->value.count.category, "unclassified_calls")) PGWT_LIFE_ROW(31);
        else if (!strcmp(item->value.count.category, "open_at_stop") || !strcmp(item->value.count.category, "ends_not_observed")) PGWT_LIFE_ROW(32);
        else PGWT_LIFE_ROW(29);
        break;
    case PGWT_A_ROW: PGWT_LIFE_ROW(27);break;
    case PGWT_A_QUALIFICATION: PGWT_LIFE_ROW(34);break;
    case PGWT_A_OBSERVATION: break;
    }
}
static int tape_emit(void *ctx, const pgwt_a_item *item)
{
    life_tape *t = ctx;
    accounting_reached(item);
    unsigned tag = (unsigned)item->tag;
    PGWT_LIFE_WORK(L_DATA, 1);
    if (t->sealed || tag >= LIFE_TAGS || tag < t->last_tag ||
        item->id != t->manifest.counts[tag] || t->manifest.count == UINT64_MAX) return -4;
    t->last_tag = tag;
    if (!t->manifest.counts[tag]) t->manifest.begin[tag] = t->data.position;
    life_disk_item d;
    memset(&d, 0, sizeof(d));
    d.item = *item;
    uint64_t sources = 0;
    switch (item->tag) {
    case PGWT_A_LIFE:
        t->envelope_start = item->value.life.a;
        d.item.value.life.input.source_token = NULL;
        break;
    case PGWT_A_OBSERVATION: {
        const pgwt_waits_observation *o = &item->value.observation;
        const char *str[] = {o->kind, o->word_status, o->timing_source, o->call_family,
                            o->start_status, o->end_status, o->ownership};
        for (unsigned i = 0; i < 7; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            LTRY(disk_word_code(str[i], &d.strings[i]));
        }
        if (o->note_count > LIFE_NOTES) return -4;
        for (size_t i = 0; i < o->note_count; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            LTRY(disk_word_code(o->notes[i], &d.strings[7 + i]));
        }
        pgwt_waits_observation *copy = &d.item.value.observation;
        copy->kind = copy->word_status = copy->timing_source = copy->call_family = NULL;
        copy->start_status = copy->end_status = copy->ownership = NULL;
        copy->notes = NULL;
        copy->source_seqs.ctx = NULL;
        copy->source_seqs.read = NULL;
        sources = o->source_seqs.count;
        d.source_offset = t->sources.position;
        break;
    }
    case PGWT_A_SUPPORT:
        LTRY(disk_word_code(item->value.support.cause, &d.strings[0]));
        d.item.value.support.cause = NULL;
        break;
    case PGWT_A_SEGMENT:
        LTRY(disk_word_code(item->value.segment.row.class_name, &d.strings[0]));
        LTRY(disk_word_code(item->value.segment.row.cause, &d.strings[1]));
        d.item.value.segment.row.class_name = d.item.value.segment.row.cause = NULL;
        break;
    case PGWT_A_COUNT:
        LTRY(disk_word_code(item->value.count.category, &d.strings[0]));
        d.item.value.count.category = NULL;
        break;
    case PGWT_A_ROW:
        LTRY(disk_word_code(item->value.row.class_name, &d.strings[0]));
        LTRY(disk_word_code(item->value.row.cause, &d.strings[1]));
        d.item.value.row.class_name = d.item.value.row.cause = NULL;
        break;
    case PGWT_A_QUALIFICATION:
        LTRY(disk_word_code(item->value.qualification, &d.strings[0]));
        d.item.value.qualification = NULL;
        break;
    default:
        break;
    }
    LTRY(file_write(&t->data, &d, sizeof(d)));
    for (uint64_t at = 0; at < sources;) {
        size_t got = 0;
        if (!item->value.observation.source_seqs.read) return -4;
        LTRY(item->value.observation.source_seqs.read(item->value.observation.source_seqs.ctx,
                                                    at, t->source_buffer, 256, &got));
        if (!got || got > 256 || got > sources - at) return -4;
        PGWT_LIFE_WORK(L_SOURCE, got);
        LTRY(file_write(&t->sources, t->source_buffer, got * sizeof(*t->source_buffer)));
        at += got;
    }
    if (sources > UINT64_MAX - t->manifest.sources) return -4;
    t->manifest.sources += sources;
    ++t->manifest.count;
    ++t->manifest.counts[tag];
    return 0;
}
static int tape_build_indexes(life_tape *);
static int tape_item(life_tape *, unsigned, uint64_t, pgwt_a_item *);
static int tape_seal(life_tape *t)
{
    t->sealed = true;
    LTRY(tape_build_indexes(t));
    LTRY(file_seek(&t->data, 0));
    LTRY(file_write(&t->data, &t->manifest, sizeof(t->manifest)));
    LTRY(file_flush(&t->data));
    LTRY(file_flush(&t->sources));
    LTRY(file_flush(&t->indexes));
    return 0;
}
static bool index_less(life_index a, life_index b)
{
    PGWT_LIFE_WORK(L_CONTROL, 1);
    if (a.s != b.s) return a.s < b.s;
    if (a.e != b.e) return a.e < b.e;
    return a.id < b.id;
}
static void index_sift(life_index *v, size_t root, size_t n)
{
    while (root < n / 2) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        size_t child = root * 2 + 1;
        if (child + 1 < n && index_less(v[child], v[child + 1])) ++child;
        if (!index_less(v[root], v[child])) break;
        life_index copy = v[root];
        v[root] = v[child];
        v[child] = copy;
        root = child;
    }
}
static void index_sort(life_index *v, size_t n)
{
    PGWT_REBUILD_SORT("life.index", n, sizeof(*v), n ? 1 : 0, 0);
    if (n < 2) return;
    bool ordered = true;
    for (size_t i = 1; i < n; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (index_less(v[i], v[i - 1])) {
            ordered = false;
            break;
        }
    }
    if (ordered) return;
    for (size_t i = n / 2; i--;) index_sift(v, i, n);
    for (size_t end = n; --end;) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        life_index copy = v[0];
        v[0] = v[end];
        v[end] = copy;
        index_sift(v, 0, end);
    }
}
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
static pgwt_b_env life_lb_env(const pgwt_life_config *config)
{
    pgwt_b_env env = {config, build_disk_owner, build_disk_reporter};
    return env;
}
static int life_lb_item(void *ctx, pgwt_a_tag tag, uint64_t rank, pgwt_a_item *item)
{
    return tape_item(ctx, (unsigned)tag, rank, item);
}
static int life_lb_word_code(void *ctx, const char *name, uint32_t *code)
{
    (void)ctx;
    return word_code(name, code);
}
static int life_lb_index_emit(void *ctx, unsigned stream, uint64_t offset,
                              const pgwt_lb_index *entry)
{
    life_tape *t = ctx;
    (void)stream;
    life_index copy = {entry->s, entry->e, entry->id, entry->maximum};
    LTRY(file_seek(&t->indexes, offset));
    return file_write(&t->indexes, &copy, sizeof(copy));
}
static int life_lb_index_layout(life_tape *t, const pgwt_lb_layout *layout)
{
    for (unsigned tag = PGWT_A_OBSERVATION; tag <= PGWT_A_COUNT; ++tag)
        t->manifest.index_begin[tag] = layout->begin[tag];
    t->manifest.raw_support_begin = layout->begin[10];
    t->manifest.raw_support_count = layout->count[10];
    t->manifest.observation_support_begin = layout->begin[11];
    t->manifest.observation_support_count = layout->count[11];
    t->manifest.count_view_begin = layout->begin[12];
    t->manifest.count_view_count = layout->count[12];
    return 0;
}
static int tape_build_indexes(life_tape *t)
{
    pgwt_b_env env = life_lb_env(&t->build_config);
    pgwt_lb_items items = {0};
    items.ctx = t;
    memcpy(items.counts, t->manifest.counts, sizeof(items.counts));
    items.read = life_lb_item;
    items.word_code = life_lb_word_code;
    pgwt_lb_sink sink = {t, NULL, life_lb_index_emit, NULL};
    pgwt_lb_layout layout;
    LTRY(pgwt_life_build_indexes(&env, &items, t->waits != NULL,
                                 t->indexes.position, &sink, &layout));
    LTRY(file_flush(&t->indexes));
    return life_lb_index_layout(t, &layout);
}
#else
static uint64_t index_maxima(life_index *v, size_t begin, size_t end)
{
    if (begin == end) return 0;
    PGWT_LIFE_WORK(L_CONTROL, 1);
    size_t mid = begin + (end - begin) / 2;
    uint64_t maximum = v[mid].s < v[mid].e ? v[mid].e : 0;
    uint64_t left = index_maxima(v, begin, mid);
    uint64_t right = index_maxima(v, mid + 1, end);
    if (left > maximum) maximum = left;
    if (right > maximum) maximum = right;
    v[mid].maximum = maximum;
    return maximum;
}
/* Rebuild is the capped path. Temporary sorting workspace is charged and
 * released before publication; retained indexes and their maxima live on disk.
 * Resume will replace changed ranges rather than retain these build arrays. */
static int tape_build_indexes(life_tape *t)
{
    PGWT_REBUILD_PHASE("tape_build_indexes", t->waits != NULL, 1);
    for (unsigned tag = PGWT_A_OBSERVATION; tag <= PGWT_A_COUNT; ++tag) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        uint64_t count = t->manifest.counts[tag];
        if (count > SIZE_MAX / sizeof(life_index)) return -4;
        if (!count) continue;
        life_index *v = NULL;
        LTRY(lalloc(t->data.memory, (size_t)count * sizeof(*v), (void **)&v));
        int rc = 0;
        for (uint64_t i = 0; i < count && !rc; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            pgwt_a_item item;
            rc = tape_item(t, tag, i, &item);
            if (rc) break;
            life_index entry = {0, 0, i, 0};
            switch ((pgwt_a_tag)tag) {
            case PGWT_A_OBSERVATION:
                entry.s = entry.e = item.value.observation.id;
                break;
            case PGWT_A_SUPPORT:
                entry.s = item.value.support.s;
                entry.e = item.value.support.e;
                break;
            case PGWT_A_MASK:
                entry.s = item.value.mask.s;
                entry.e = item.value.mask.e;
                break;
            case PGWT_A_BOUNDARY:
                entry.s = entry.e = item.value.boundary.stamp;
                break;
            case PGWT_A_SNAPSHOT:
                entry.s = entry.e = item.value.snapshot.stamp;
                break;
            case PGWT_A_SEGMENT:
                entry.s = item.value.segment.s;
                entry.e = item.value.segment.e;
                break;
            case PGWT_A_COUNT:
                entry.s = item.value.count.stamp;
                {
                    static const char *const order[] = {"completed_waits", "ends_not_observed",
                        "open_at_stop", "point_events", "unattributed_completions", "unclassified_calls"};
                    unsigned category = 0;
                    for (; category < 6; ++category) {
                        PGWT_LIFE_WORK(L_CONTROL, 1);
                        if (!strcmp(item.value.count.category, order[category])) break;
                    }
                    if (category == 6) rc = -4;
                    entry.e = ((uint64_t)category << 33) |
                        ((uint64_t)item.value.count.word.known << 32) | item.value.count.word.value;
                }
                break;
            default:
                rc = -4;
                break;
            }
            v[i] = entry;
        }
        if (!rc) {
            index_sort(v, (size_t)count);
            (void)index_maxima(v, 0, (size_t)count);
            t->manifest.index_begin[tag] = t->indexes.position;
            rc = file_write(&t->indexes, v, (size_t)count * sizeof(*v));
        }
        t->data.memory.release(t->data.memory.ctx, v, (size_t)count * sizeof(*v));
        if (rc) return rc;
    }
    uint64_t count = t->manifest.counts[PGWT_A_SUPPORT];
    if (count > SIZE_MAX / sizeof(life_index)) return -4;
    for (unsigned mode = 0; count && mode < 2; ++mode) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        life_index *v = NULL;
        LTRY(lalloc(t->data.memory, (size_t)count * sizeof(*v), (void **)&v));
        uint64_t used = 0;
        int rc = 0;
        for (uint64_t i = 0; i < count && !rc; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            pgwt_a_item item;
            rc = tape_item(t, PGWT_A_SUPPORT, i, &item);
            pgwt_waits_optional key = mode ? item.observation_id : item.raw_ordinal;
            if (!rc && key.present) {
                v[used++] = (life_index){key.value, 0, i, 0};
            }
        }
        if (!rc) {
            index_sort(v, (size_t)used);
            if (mode) {
                t->manifest.observation_support_begin = t->indexes.position;
                t->manifest.observation_support_count = used;
            } else {
                t->manifest.raw_support_begin = t->indexes.position;
                t->manifest.raw_support_count = used;
            }
            rc = file_write(&t->indexes, v, (size_t)used * sizeof(*v));
        }
        t->data.memory.release(t->data.memory.ctx, v, (size_t)count * sizeof(*v));
        if (rc) return rc;
    }
    count = t->manifest.counts[PGWT_A_COUNT];
    if (count > SIZE_MAX / sizeof(life_index)) return -4;
    if (count) {
        life_index *v = NULL;
        LTRY(lalloc(t->data.memory, (size_t)count * sizeof(*v), (void **)&v));
        int rc = 0;
        for (uint64_t i = 0; i < count && !rc; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            pgwt_a_item item;
            rc = tape_item(t, PGWT_A_COUNT, i, &item);
            if (rc) break;
            if (!item.observation_id.present) {
                rc = -4;
                break;
            }
            uint32_t category;
            rc = word_code(item.value.count.category, &category);
            v[i] = (life_index){item.observation_id.value, item.value.count.stamp, category,
                item.value.count.word.value | ((uint64_t)item.value.count.word.known << 32)};
        }
        if (!rc) {
            index_sort(v, (size_t)count);
            t->manifest.count_view_begin = t->indexes.position;
            t->manifest.count_view_count = count;
            rc = file_write(&t->indexes, v, (size_t)count * sizeof(*v));
        }
        t->data.memory.release(t->data.memory.ctx, v, (size_t)count * sizeof(*v));
        if (rc) return rc;
    }
    PGWT_REBUILD_PHASE("tape_build_indexes", t->waits != NULL, 0);
    return 0;
}
#endif
static int tape_sources(void *ctx, uint64_t index, uint32_t *out, size_t capacity, size_t *got)
{
    life_tape *t = ctx;
    if (!got || index > t->source_count || (capacity && !out)) return -4;
    *got = 0;
    uint64_t remaining = t->source_count - index;
    size_t n = remaining < capacity ? (size_t)remaining : capacity;
    uint64_t offset;
    LTRY(offset_at(t->source_offset, index, sizeof(uint32_t), &offset));
    if (n > SIZE_MAX / sizeof(uint32_t)) return -4;
    LTRY(file_seek(&t->sources, offset));
    LTRY(file_read(&t->sources, out, n * sizeof(uint32_t)));
    PGWT_LIFE_WORK(L_SOURCE, n);
    *got = n;
    return 0;
}
static int tape_item(life_tape *t, unsigned tag, uint64_t index, pgwt_a_item *item)
{
    if (t->cow_active) return cow_item(t, tag, index, item);
    if (t->base) {
        LTRY(tape_item(t->base, tag, index, item));
        PGWT_LIFE_WORK(L_CONTROL, 1);
        bool extends = t->base_b == t->base_W && t->view_cut.b != t->base_b;
        switch (item->tag) {
        case PGWT_A_LIFE:
            item->value.life.input.stop = t->view_cut.W;
            item->value.life.b = t->view_cut.b;
            break;
        case PGWT_A_SUPPORT:
            if (extends && item->value.support.e == t->base_b) item->value.support.e = t->view_cut.b;
            break;
        case PGWT_A_MASK:
            if (extends && item->value.mask.e == t->base_b) item->value.mask.e = t->view_cut.b;
            break;
        case PGWT_A_BOUNDARY:
            if (extends && item->value.boundary.stamp == t->base_b) item->value.boundary.stamp = t->view_cut.b;
            break;
        case PGWT_A_SEGMENT:
            if (extends && item->value.segment.e == t->base_b) item->value.segment.e = t->view_cut.b;
            break;
        case PGWT_A_COUNT:
            if (!strcmp(item->value.count.category, "open_at_stop")) item->value.count.stamp = t->view_cut.W;
            break;
        default:
            break;
        }
        return 0;
    }
    if (!t->sealed || tag >= LIFE_TAGS || index >= t->manifest.counts[tag]) return -4;
    uint64_t offset;
    LTRY(offset_at(t->manifest.begin[tag], index, sizeof(life_disk_item), &offset));
    life_disk_item d;
    LTRY(file_read_at(&t->data, offset, &d, sizeof(d)));
    PGWT_LIFE_WORK(L_DATA, 1);
    if ((unsigned)d.item.tag != tag || d.item.id != index) return -3;
    unsigned codes_used = tag == PGWT_A_OBSERVATION ? 7u + (unsigned)d.item.value.observation.note_count :
        tag == PGWT_A_SEGMENT || tag == PGWT_A_ROW ? 2u :
        tag == PGWT_A_SUPPORT || tag == PGWT_A_COUNT || tag == PGWT_A_QUALIFICATION ? 1u : 0u;
    LTRY(disk_codes_valid(d.strings, codes_used));
    *item = d.item;
    const uint8_t *codes = d.strings;
    switch (item->tag) {
    case PGWT_A_LIFE:
        item->value.life.input.source_token = t->token;
        break;
    case PGWT_A_OBSERVATION: {
        PGWT_LIFE_WORK(L_OBSERVATION, 1);
        pgwt_waits_observation *o = &item->value.observation;
        o->kind = life_words[codes[0]];
        o->word_status = life_words[codes[1]];
        o->timing_source = life_words[codes[2]];
        o->call_family = life_words[codes[3]];
        o->start_status = life_words[codes[4]];
        o->end_status = life_words[codes[5]];
        o->ownership = life_words[codes[6]];
        if (o->note_count > LIFE_NOTES) return -3;
        for (size_t i = 0; i < o->note_count; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            t->notes[i] = life_words[codes[7 + i]];
        }
        o->notes = t->notes;
        t->source_offset = d.source_offset;
        t->source_count = o->source_seqs.count;
        o->source_seqs.ctx = t;
        o->source_seqs.read = tape_sources;
        break;
    }
    case PGWT_A_SUPPORT:
        item->value.support.cause = life_words[codes[0]];
        break;
    case PGWT_A_SEGMENT:
        item->value.segment.row.class_name = life_words[codes[0]];
        item->value.segment.row.cause = life_words[codes[1]];
        break;
    case PGWT_A_COUNT:
        item->value.count.category = life_words[codes[0]];
        break;
    case PGWT_A_ROW:
        item->value.row.class_name = life_words[codes[0]];
        item->value.row.cause = life_words[codes[1]];
        break;
    case PGWT_A_QUALIFICATION:
        item->value.qualification = life_words[codes[0]];
        break;
    default:
        break;
    }
    return 0;
}
typedef struct { life_tape *tape; unsigned tag; uint64_t index; bool numerical; cow_reader reader; } tape_cursor;
static int tape_rewind(void *ctx)
{
    tape_cursor *c = ctx;
    c->tag = 0;
    c->index = 0;c->reader.ready = false;
    return 0;
}
static int tape_next(void *ctx, pgwt_a_item *item, bool *eof)
{
    tape_cursor *c = ctx;
    if (c->tag == LIFE_TAGS) {
        *eof = true;
        return 0;
    }
    if ((c->numerical && c->tag > PGWT_A_LIFE && c->tag < PGWT_A_SEGMENT) ||
        c->index == c->tape->manifest.counts[c->tag]) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        ++c->tag;
        c->index = 0;
        return tape_next(ctx, item, eof);
    }
    *eof = false;
    if (c->tape->cow_active && c->tag != PGWT_A_LIFE) {
        if (!c->reader.ready || c->reader.tag != c->tag || c->reader.rank != c->index)
            LTRY(cow_reader_seek(&c->reader, c->tape, c->tag, c->index));
        ++c->index;
        return cow_reader_item(&c->reader, item);
    }
    return tape_item(c->tape, c->tag, c->index++, item);
}

typedef struct { pgwt_stream_record record; uint64_t ordinal; } life_raw;
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
_Static_assert(sizeof(life_raw) == sizeof(pgwt_lb_raw), "raw stride");
#endif
/* Mandatory raw tape payload; numerical/provenance indexes are later growth. */
size_t pgwt_life_build_stage_record_bytes(void) { return sizeof(life_raw); }
static int raw_by_sequence(pgwt_waits_machine *, uint32_t, life_raw *);
static int raw_by_ordinal(pgwt_waits_machine *, uint64_t, life_raw *, bool *);
typedef struct {
    uint64_t magic, count, positive_count;
    pgwt_waits_input input; /* source_token is always null on disk */
    pgwt_life_cut cut;
} life_raw_manifest;
typedef struct {
    bool present, agrees;
    uint64_t stamp, root, source_count;
    uint32_t word;
} life_read_group;
typedef struct {
    pgwt_stream_record first;
    uint64_t failures, users, unique_call;
} life_failure_hook;
struct pgwt_waits_machine {
    pgwt_life_config config;
    pgwt_waits_input input;
    pgwt_life_cut cut;
    life_file raw;
    life_file sequence;
    life_file ordinals, hook4;
    life_file nodes, source_roots, future_observations, future_raw, generations;
    struct pgwt_waits_machine *origin;
    size_t leases;
    uint64_t observation_root, raw_root, sequence_root, change_root, ordinal_root, hook4_root;
    uint64_t observation_count, observation_ranks, qid_ranks, generation_offset;
    uint64_t raw_count, raw_index, positive_count;
    uint64_t hook4_count;
    pgwt_waits_optional open_store_start;
    pgwt_a_word open_store_word;
    uint64_t open_store_id;
    bool open_store_conflict;
    pgwt_waits_optional pending_id, retry_target;
    uint64_t pending_episode;
    pgwt_a_word pending_word;
    bool pending_kernel, armed;
    pgwt_stream_record last_two[2], predecessor;
    unsigned last_count;
    bool has_predecessor;
    uint64_t raw_start_max, last_barrier_stamp, last_barrier_fragment, interruption_root;
    bool has_barrier_fragment;
    bool store_zero, first_store_seen;
    life_read_group latest_read, previous_read;
    pgwt_waits_optional read_barrier, loss_end;
    bool failure_stamp_present;
    uint64_t failure_stamp;
    life_failure_hook failure_hooks[2];
    life_tape observations;
    char *scratch_path;
    size_t scratch_bytes;
};
struct pgwt_life {
    pgwt_waits_machine *waits;
    life_tape accounting;
    struct pgwt_life *origin;
    size_t leases;
    void *cumulative, *trailing;
    life_file numerical;
};
static int life_init_live(pgwt_life *);
static int life_advance_live(pgwt_life *, const pgwt_life *);
static int life_checkpoint_live(pgwt_life *);
static life_tape *life_accounting(const pgwt_life *life)
{
    return (life_tape *)&life->accounting;
}
/* Session-only manifests contain native values and file offsets, never
 * pointers. The retained control tail has no pointer-bearing fields. */
static int machine_manifest(pgwt_waits_machine *m)
{
    pgwt_waits_machine *origin = m->origin ? m->origin : m;
    struct {
        uint64_t magic, raw_count, positive_count, observation_count;
        uint64_t observations, raw, sequence, ranks, qids, changed, ordinals, hook4, interruptions;
        pgwt_waits_input input;
        pgwt_life_cut cut;
        unsigned char control[offsetof(pgwt_waits_machine, observations) -
                              offsetof(pgwt_waits_machine, open_store_start)];
    } manifest;
    memset(&manifest, 0, sizeof(manifest));
    manifest.magic = UINT64_C(0x5047575447454e31);
    manifest.raw_count = m->raw_count;
    manifest.positive_count = m->positive_count;
    manifest.observation_count = m->observation_count;
    manifest.observations = m->observation_root;
    manifest.raw = m->raw_root;
    manifest.sequence = m->sequence_root;
    manifest.ranks = m->observation_ranks;
    manifest.qids = m->qid_ranks;
    manifest.changed=m->change_root;manifest.ordinals=m->ordinal_root;
    manifest.hook4=m->hook4_root;manifest.interruptions=m->interruption_root;
    manifest.input = m->input;
    manifest.input.source_token = NULL;
    manifest.cut = m->cut;
    memcpy(manifest.control, &m->open_store_start, sizeof(manifest.control));
    m->generation_offset = origin->generations.length;
    LTRY(file_seek(&origin->generations, m->generation_offset));
    LTRY(file_write(&origin->generations, &manifest, sizeof(manifest)));
    return file_flush(&origin->generations);
}
static bool input_ok(const pgwt_waits_input *in)
{
    return in && in->upstream >= PGWT_STREAM_VALID && in->upstream < PGWT_STREAM_INTERNAL_ERROR &&
        (in->upstream != PGWT_STREAM_VALID || !in->has_lifetime || (in->pid && in->source_token));
}
int pgwt_waits_machine_close(pgwt_waits_machine *m)
{
    if (!m) return 0;
    if (m->origin) {
        pgwt_waits_machine *origin = m->origin;
        pgwt_waits_memory memory = m->config.memory;
        memory.release(memory.ctx, m, sizeof(*m) + LIFE_FIXED);
        return pgwt_waits_machine_close(origin);
    }
    if (--m->leases) return 0;
    pgwt_waits_memory memory = m->config.memory;
    int rc = tape_close(&m->observations);
    int second = file_close(&m->raw);
    if (!rc) rc = second;
    second = file_close(&m->sequence);
    if (!rc) rc = second;
    second = file_close(&m->ordinals);
    if (!rc) rc = second;
    second = file_close(&m->hook4);
    if (!rc) rc = second;
    second = file_close(&m->nodes);
    if (!rc) rc = second;
    second = file_close(&m->source_roots);
    if (!rc) rc = second;
    second = file_close(&m->future_observations);
    if (!rc) rc = second;
    second = file_close(&m->future_raw);
    if (!rc) rc = second;
    second = file_close(&m->generations);
    if (!rc) rc = second;
    if (m->scratch_path) memory.release(memory.ctx, m->scratch_path, m->scratch_bytes);
    memory.release(memory.ctx, m, sizeof(*m) + LIFE_FIXED);
    return rc;
}
int pgwt_waits_machine_open(const pgwt_life_config *c, const pgwt_waits_input *in,
                            pgwt_waits_machine **out)
{
    if (!out) return -4;
    *out = NULL;
    pgwt_life_config normalized;
    if (life_config_normalize(c, &normalized, true) || !input_ok(in)) return -4;
    c = &normalized;
    pgwt_waits_machine *m = NULL;
    LTRY(lalloc(c->memory, sizeof(*m) + LIFE_FIXED, (void **)&m));
    memset(m, 0, sizeof(*m));
    m->config = *c;
    m->leases = 1;
    m->input = *in;
    m->cut.W = in->stop;
    m->cut.b = in->exit_stamp.present && in->exit_stamp.value < in->stop ? in->exit_stamp.value : in->stop;
    m->cut.exit_stamp = in->exit_stamp;
    m->cut.finished = true;
    size_t n = strlen(c->scratch_dir);
    PGWT_LIFE_WORK(L_CONTROL, n + 1);
    int rc = n == SIZE_MAX ? -4 : lalloc(c->memory, n + 1, (void **)&m->scratch_path);
    if (!rc) {
        m->scratch_bytes = n + 1;
        memcpy(m->scratch_path, c->scratch_dir, n + 1);
        m->config.scratch_dir = m->scratch_path;
        rc = file_open(&m->raw, &m->config);
    }
    if (!rc) rc = file_open(&m->sequence, &m->config);
    if (!rc) rc = file_open(&m->ordinals, &m->config);
    if (!rc) rc = file_open(&m->hook4, &m->config);
    if (!rc) rc = file_open(&m->nodes, &m->config);
    if (!rc) rc = file_open(&m->source_roots, &m->config);
    if (!rc) rc = file_open(&m->future_observations, &m->config);
    if (!rc) rc = file_open(&m->future_raw, &m->config);
    if (!rc) rc = file_open(&m->generations, &m->config);
    if (!rc) {
        unsigned char reserved[64] = {0};
        rc = file_write(&m->nodes, reserved, sizeof(reserved));
    }
    if (!rc) rc = tape_open(&m->observations, &m->config, in->source_token);
    if (!rc) {
        life_raw_manifest manifest;
        memset(&manifest, 0, sizeof(manifest));
        manifest.magic = UINT64_C(0x5047575452415731);
        manifest.input = *in;
        manifest.input.source_token = NULL;
        manifest.cut = m->cut;
        rc = file_write(&m->raw, &manifest, sizeof(manifest));
    }
    if (!rc) rc = tape_seal(&m->observations);
    if (!rc) m->observation_count = m->observations.manifest.counts[PGWT_A_OBSERVATION];
    if (!rc) rc = machine_manifest(m);
    if (rc) {
        (void)pgwt_waits_machine_close(m);
        return rc;
    }
    *out = m;
    return 0;
}
/* Immutable AVL nodes in the session append log. Generations retain roots,
 * rather than predecessor handles or resident per-record offset arrays. */
_Static_assert(sizeof(life_node) == 72, "fixed-width session index node");
static pgwt_waits_machine *machine_origin(pgwt_waits_machine *m)
{
    return m->origin ? m->origin : m;
}
static int node_read(pgwt_waits_machine *m, uint64_t root, life_node *node)
{
    memset(node, 0, sizeof(*node));
    if (!root) return 0;
    PGWT_LIFE_WORK(L_SEEK, 1);
    return file_read_at(&m->nodes, root, node, sizeof(*node));
}
static int node_write(pgwt_waits_machine *m, const life_node *node, uint64_t *root)
{
    *root = m->nodes.length;
    LTRY(file_seek(&m->nodes, *root));
    return file_write(&m->nodes, node, sizeof(*node));
}
static int node_make_known(pgwt_waits_machine *m, uint64_t key, uint64_t value,
                            uint64_t left, uint64_t right, uint64_t start, uint64_t end,
                            life_node a, life_node b, uint64_t *root)
{
    if (a.count == UINT64_MAX || b.count > UINT64_MAX - a.count - 1) return -4;
    uint32_t height = a.height > b.height ? a.height : b.height;
    if (height >= 64) return -4;
    life_node out;
    memset(&out, 0, sizeof(out));
    out.key = key;
    out.value = value;
    out.left = left;
    out.right = right;
    out.count = a.count + b.count + 1;
    out.height = height + 1;
    out.start = start;
    out.end = out.maximum = end;
    if (a.maximum > out.maximum) out.maximum = a.maximum;
    if (b.maximum > out.maximum) out.maximum = b.maximum;
    return node_write(m, &out, root);
}
static int node_make(pgwt_waits_machine *m, uint64_t key, uint64_t value,
                       uint64_t left, uint64_t right, uint64_t start, uint64_t end, uint64_t *root)
{
    life_node a, b;
    LTRY(node_read(m, left, &a));
    LTRY(node_read(m, right, &b));
    return node_make_known(m, key, value, left, right, start, end, a, b, root);
}
static int node_balance(pgwt_waits_machine *m, uint64_t key, uint64_t value,
                          uint64_t left, uint64_t right, uint64_t start, uint64_t end, uint64_t *root)
{
    life_node a, b;
    LTRY(node_read(m, left, &a));
    LTRY(node_read(m, right, &b));
    if (a.height > b.height + 1) {
        life_node al, ar;
        LTRY(node_read(m, a.left, &al));
        LTRY(node_read(m, a.right, &ar));
        uint64_t lower, upper;
        if (al.height >= ar.height) {
            LTRY(node_make(m, key, value, a.right, right, start, end, &lower));
            return node_make(m, a.key, a.value, a.left, lower, a.start, a.end, root);
        }
        LTRY(node_make(m, a.key, a.value, a.left, ar.left, a.start, a.end, &lower));
        LTRY(node_make(m, key, value, ar.right, right, start, end, &upper));
        return node_make(m, ar.key, ar.value, lower, upper, ar.start, ar.end, root);
    }
    if (b.height > a.height + 1) {
        life_node bl, br;
        LTRY(node_read(m, b.left, &bl));
        LTRY(node_read(m, b.right, &br));
        uint64_t lower, upper;
        if (br.height >= bl.height) {
            LTRY(node_make(m, key, value, left, b.left, start, end, &lower));
            return node_make(m, b.key, b.value, lower, b.right, b.start, b.end, root);
        }
        LTRY(node_make(m, key, value, left, bl.left, start, end, &lower));
        LTRY(node_make(m, b.key, b.value, bl.right, b.right, b.start, b.end, &upper));
        return node_make(m, bl.key, bl.value, lower, upper, bl.start, bl.end, root);
    }
    /* Rebalancing already read both immutable children to inspect heights.
     * Reuse their metadata instead of reading them a second time to write the
     * unchanged-height parent. Each real node/descriptor visit stays charged. */
    return node_make_known(m, key, value, left, right, start, end, a, b, root);
}
static int node_insert_span(pgwt_waits_machine *m, uint64_t old, uint64_t key, uint64_t value,
                              uint64_t start, uint64_t end, uint64_t *root)
{
    PGWT_LIFE_WORK(L_CONTROL, 1);
    if (!old) return node_make(m, key, value, 0, 0, start, end, root);
    life_node n;
    LTRY(node_read(m, old, &n));
    if (key == n.key) {
        if (value == n.value && start == n.start && end == n.end) {
            *root = old;
            return 0;
        }
        return node_make(m, key, value, n.left, n.right, start, end, root);
    }
    uint64_t child;
    if (key < n.key) {
        LTRY(node_insert_span(m, n.left, key, value, start, end, &child));
        if (child == n.left) {
            *root = old;
            return 0;
        }
        return node_balance(m, n.key, n.value, child, n.right, n.start, n.end, root);
    }
    LTRY(node_insert_span(m, n.right, key, value, start, end, &child));
    if (child == n.right) {
        *root = old;
        return 0;
    }
    return node_balance(m, n.key, n.value, n.left, child, n.start, n.end, root);
}
static int node_insert(pgwt_waits_machine *m, uint64_t old, uint64_t key, uint64_t value, uint64_t *root)
{
    return node_insert_span(m, old, key, value, 0, 0, root);
}
static int node_remove(pgwt_waits_machine *m, uint64_t old, uint64_t key, uint64_t *root)
{
    PGWT_LIFE_WORK(L_CONTROL, 1);
    if (!old) { *root=0;return 0; }
    life_node n;LTRY(node_read(m,old,&n));uint64_t child;
    if (key<n.key) {
        LTRY(node_remove(m,n.left,key,&child));
        return node_balance(m,n.key,n.value,child,n.right,n.start,n.end,root);
    }
    if (key>n.key) {
        LTRY(node_remove(m,n.right,key,&child));
        return node_balance(m,n.key,n.value,n.left,child,n.start,n.end,root);
    }
    if (!n.left || !n.right) { *root=n.left ? n.left:n.right;return 0; }
    life_node next;uint64_t at=n.right;
    do { LTRY(node_read(m,at,&next));at=next.left; } while (at);
    LTRY(node_remove(m,n.right,next.key,&child));
    return node_balance(m,next.key,next.value,n.left,child,next.start,next.end,root);
}
static int node_find(pgwt_waits_machine *m, uint64_t root, uint64_t key, uint64_t *value, bool *found)
{
    *found = false;
    while (root) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        life_node node;
        LTRY(node_read(m, root, &node));
        if (key == node.key) {
            *value = node.value;
            *found = true;
            return 0;
        }
        root = key < node.key ? node.left : node.right;
    }
    return 0;
}
static int node_next(node_iterator *it, life_node *node, bool *eof)
{
    while (it->next) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (it->depth == 64) return -4;
        LTRY(node_read(it->origin, it->next, &it->path[it->depth]));
        it->next = it->path[it->depth++].left;
    }
    *eof = it->depth == 0;
    if (*eof) return 0;
    *node = it->path[--it->depth];
    it->next = node->right;
    return 0;
}
typedef struct {
    const pgwt_waits_sources *source;
    uint64_t offset;
    size_t position, count;
    uint32_t buffer[256], previous;
    bool has_previous;
} source_builder;
static int source_next(source_builder *reader, uint32_t *value)
{
    if (reader->position == reader->count) {
        reader->position = 0;
        reader->count = 0;
        LTRY(reader->source->read(reader->source->ctx, reader->offset, reader->buffer, 256, &reader->count));
        if (!reader->count || reader->count > 256 || reader->count > reader->source->count - reader->offset) return -4;
        reader->offset += reader->count;
    }
    *value = reader->buffer[reader->position++];
    PGWT_LIFE_WORK(L_SOURCE, 1);
    if (!*value || (reader->has_previous && *value <= reader->previous)) return -4;
    reader->previous = *value;
    reader->has_previous = true;
    return 0;
}
static int source_build(pgwt_waits_machine *m, source_builder *reader, uint64_t count,
                          uint64_t *root, uint32_t *height)
{
    if (!count) {
        *root = 0;
        *height = 0;
        return 0;
    }
    PGWT_LIFE_WORK(L_CONTROL, 1);
    uint64_t left, right;
    uint32_t lh, rh, value;
    LTRY(source_build(m, reader, count / 2, &left, &lh));
    LTRY(source_next(reader, &value));
    LTRY(source_build(m, reader, count - count / 2 - 1, &right, &rh));
    life_node node;
    memset(&node, 0, sizeof(node));
    node.key = node.value = value;
    node.left = left;
    node.right = right;
    node.count = count;
    node.height = (lh > rh ? lh : rh) + 1;
    *height = node.height;
    return node_write(m, &node, root);
}
typedef struct { pgwt_waits_machine *origin; uint64_t root, count; } graph_sources;
static int source_range(pgwt_waits_machine *m, uint64_t root, uint64_t index,
                          uint32_t *out, size_t capacity, size_t *written)
{
    if (!root || !capacity) return 0;
    PGWT_LIFE_WORK(L_CONTROL, 1);
    life_node node, left;
    LTRY(node_read(m, root, &node));
    LTRY(node_read(m, node.left, &left));
    if (index < left.count) {
        LTRY(source_range(m, node.left, index, out, capacity, written));
        size_t used = *written;
        if (used == capacity) return 0;
        out += used;
        capacity -= used;
        index = left.count;
    }
    if (index == left.count && capacity) {
        if (node.key > UINT32_MAX) return -3;
        *out++ = (uint32_t)node.key;
        ++*written;
        --capacity;
        PGWT_LIFE_WORK(L_SOURCE, 1);
        ++index;
    }
    if (capacity && index > left.count) {
        size_t got = 0;
        LTRY(source_range(m, node.right, index - left.count - 1, out, capacity, &got));
        *written += got;
    }
    return 0;
}
static int graph_read(void *ctx, uint64_t index, uint32_t *out, size_t capacity, size_t *got)
{
    graph_sources *g = ctx;
    if (!got || index > g->count || (capacity && !out)) return -4;
    *got = 0;
    if (g->count - index < capacity) capacity = (size_t)(g->count - index);
    return source_range(g->origin, g->root, index, out, capacity, got);
}
static int machine_base_root(pgwt_waits_machine *m, uint64_t index, uint64_t *root)
{
    uint64_t offset;
    LTRY(offset_at(0, index, sizeof(*root), &offset));
    LTRY(file_seek(&m->source_roots, offset));
    return file_read(&m->source_roots, root, sizeof(*root));
}

static int raw_rewind(void *ctx)
{
    pgwt_waits_machine *m = ctx;
    m->raw_index = 0;
    return 0;
}
static int raw_next(void *ctx, pgwt_stream_record *record, uint64_t *ordinal, bool *eof)
{
    pgwt_waits_machine *m = ctx;
    if (m->raw_index == m->raw_count) {
        *eof = true;
        return 0;
    }
    uint64_t offset;
    pgwt_waits_machine *origin = machine_origin(m);
    life_file *file = &origin->raw;
    if (m->origin && m->raw_index >= origin->raw_count) {
        bool found;
        LTRY(node_find(origin, m->raw_root, m->raw_index, &offset, &found));
        if (!found) return -3;
        file = &origin->future_raw;
    } else LTRY(offset_at(sizeof(life_raw_manifest), m->raw_index, sizeof(life_raw), &offset));
    LTRY(file_seek(file, offset));
    life_raw r;
    LTRY(file_read(file, &r, sizeof(r)));
    PGWT_LIFE_WORK(L_RAW, 1);
    *record = r.record;
    *ordinal = r.ordinal;
    ++m->raw_index;
    *eof = false;
    return 0;
}
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
/* A private ordinal cursor never changes the replay position in the machine. */
typedef struct {
    life_file *file;
    uint64_t base, count, next;
} life_lb_cursor;
static int life_lb_cursor_rewind(void *ctx)
{
    life_lb_cursor *c = ctx;
    c->next = 0;
    return 0;
}
static int life_lb_cursor_next(void *ctx, pgwt_stream_record *record,
                               uint64_t *ordinal, bool *eof)
{
    life_lb_cursor *c = ctx;
    *eof = c->next == c->count;
    if (*eof) return 0;
    uint64_t offset;
    LTRY(offset_at(c->base, c->next, sizeof(life_raw), &offset));
    life_raw raw;
    LTRY(file_read_at(c->file, offset, &raw, sizeof(raw)));
    *record = raw.record;
    *ordinal = raw.ordinal;
    ++c->next;
    return 0;
}
static int life_lb_raw_emit(void *ctx, const pgwt_lb_raw *raw)
{
    pgwt_waits_machine *m = ctx;
    life_raw copy = {raw->record, raw->ordinal};
    return file_write(&m->ordinals, &copy, sizeof(copy));
}
static int raw_ordinal_index(pgwt_waits_machine *m)
{
    pgwt_b_env env = life_lb_env(&m->config);
    life_lb_cursor c = {&m->raw, sizeof(life_raw_manifest), m->raw_count, 0};
    pgwt_waits_cursor cursor = {&c, life_lb_cursor_rewind, life_lb_cursor_next};
    pgwt_lb_sink sink = {m, life_lb_raw_emit, NULL, NULL};
    uint64_t count;
    LTRY(pgwt_life_build_ordinals(&env, &cursor, &sink, &count));
    if (count != m->raw_count) return -4;
    return file_flush(&m->ordinals);
}
#else
static bool raw_less(life_raw a, life_raw b)
{
    PGWT_LIFE_WORK(L_CONTROL, 1);
    return a.ordinal < b.ordinal;
}
static void raw_sift(life_raw *v, size_t root, size_t n)
{
    while (root < n / 2) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        size_t child = root * 2 + 1;
        if (child + 1 < n && raw_less(v[child], v[child + 1])) ++child;
        if (!raw_less(v[root], v[child])) break;
        life_raw copy = v[root];
        v[root] = v[child];
        v[child] = copy;
        root = child;
    }
}
static int raw_ordinal_index(pgwt_waits_machine *m)
{
    if (!m->raw_count) return 0;
    if (m->raw_count > SIZE_MAX / sizeof(life_raw)) return -4;
    size_t n = (size_t)m->raw_count;
    PGWT_REBUILD_SORT("life.raw_ordinal", n, sizeof(life_raw), n ? 1 : 0, 0);
    life_raw *v = NULL;
    LTRY(lalloc(m->config.memory, n * sizeof(*v), (void **)&v));
    int rc = file_seek(&m->raw, sizeof(life_raw_manifest));
    if (!rc) rc = file_read(&m->raw, v, n * sizeof(*v));
    bool ordered = true;
    for (size_t i = 1; i < n && !rc; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (raw_less(v[i], v[i - 1])) {
            ordered = false;
            break;
        }
    }
    if (!rc && !ordered) {
        for (size_t i = n / 2; i--;) raw_sift(v, i, n);
        for (size_t end = n; --end;) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            life_raw copy = v[0];
            v[0] = v[end];
            v[end] = copy;
            raw_sift(v, 0, end);
        }
    }
    for (size_t i = 1; i < n && !rc; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (v[i].ordinal == v[i - 1].ordinal) rc = -4;
    }
    if (!rc) rc = file_write(&m->ordinals, v, n * sizeof(*v));
    if (!rc) rc = file_flush(&m->ordinals);
    m->config.memory.release(m->config.memory.ctx, v, n * sizeof(*v));
    return rc;
}
#endif
static int waits_emit(void *ctx, pgwt_waits_action action, const pgwt_waits_observation *o)
{
    pgwt_waits_machine *m = ctx;
    life_tape *t = &m->observations;
    if (action != PGWT_WAITS_UPSERT) return -4;
    pgwt_a_item item;
    memset(&item, 0, sizeof(item));
    item.tag = PGWT_A_OBSERVATION;
    item.id = t->manifest.counts[PGWT_A_OBSERVATION];
    item.value.observation = *o;
    source_builder reader;
    memset(&reader, 0, sizeof(reader));
    reader.source = &o->source_seqs;
    uint64_t root;
    uint32_t height;
    LTRY(source_build(m, &reader, o->source_seqs.count, &root, &height));
    LTRY(file_write(&m->source_roots, &root, sizeof(root)));
    if (m->pending_id.present && m->pending_id.value == o->id) {
        m->pending_episode = o->episode;
        m->pending_word = (pgwt_a_word){!o->word_unknown, o->word};
        m->pending_kernel = !strcmp(o->ownership, "kernel");
    }
    if (!strcmp(o->timing_source, "store_probe") && !strcmp(o->end_status, "unknown_at_stop")) {
        m->open_store_start = (pgwt_waits_optional){true, o->observed_at};
        m->open_store_word = (pgwt_a_word){!o->word_unknown, o->word};
        m->open_store_id = o->id;
        for (size_t i = 0; i < o->note_count; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            if (!strcmp(o->notes[i], "store_call_overlap")) m->open_store_conflict = true;
        }
    }
    return tape_emit(t, &item);
}
static bool cut_ok(const pgwt_life_cut *cut)
{
    if (!cut) return false;
    uint64_t b = cut->exit_stamp.present && cut->exit_stamp.value < cut->W ? cut->exit_stamp.value : cut->W;
    return cut->b == b && (!cut->h.present || cut->h.value <= cut->b);
}
static bool record_transparent(const pgwt_stream_record *r)
{
    unsigned hook = r->val & 255;
    return r->kind == 60 && (hook == 1 || hook == 2 || hook == 5 || hook == 6);
}
static void retain_sequence(pgwt_waits_machine *m, const pgwt_stream_record *r)
{
    PGWT_LIFE_ROW(15);
    if (r->ts > m->raw_start_max) m->raw_start_max = r->ts;
    if (!r->seq) return;
    switch (r->kind) {
    case 20:
        m->pending_id = (pgwt_waits_optional){true, r->seq};
        m->armed = false;
        break;
    case 30:
        m->armed = m->pending_id.present;
        break;
    case 60:
        if (record_transparent(r)) break;
        m->pending_id.present = false;
        m->armed = false;
        break;
    default:
        m->pending_id.present = false;
        m->armed = false;
        break;
    }
    if (!record_transparent(r)) {
        m->predecessor = *r;
        m->has_predecessor = true;
        m->retry_target = r->kind == 30 ? m->pending_id : (pgwt_waits_optional){false, 0};
    }
    if (m->last_count < 2) m->last_two[m->last_count++] = *r;
    else {
        m->last_two[0] = m->last_two[1];
        m->last_two[1] = *r;
    }
}
static bool machine_read_stamp(const pgwt_stream_record *r, uint64_t *stamp)
{
    if (r->kind == 2 || r->kind == 32 || (r->kind == 1 && !(r->flags & 64))) *stamp = r->ts;
    else if ((r->kind == 20 || r->kind == 22) && !(r->flags & 256)) *stamp = r->flags & 128 ? r->end : r->ts;
    else if ((r->kind == 53 || r->kind == 54 || r->kind == 66) && !(r->flags & 256)) *stamp = r->ts;
    else if (r->kind == 62 || r->kind == 63) *stamp = r->end;
    else return false;
    return true;
}
static void keep_max(pgwt_waits_optional *out, uint64_t value)
{
    if (!out->present || value > out->value) *out = (pgwt_waits_optional){true, value};
}
static int retain_reads(pgwt_waits_machine *m, const pgwt_stream_record *r, bool indexed)
{
    if (r->kind == 61 || r->kind == 68) keep_max(&m->loss_end, r->end);
    if ((r->kind == 60 && (r->val & 255) >= 1 && (r->val & 255) <= 5) || r->kind == 67 ||
        ((r->kind == 20 || r->kind == 22 || r->kind == 53 || r->kind == 54 || r->kind == 66) &&
         (r->flags & (128 | 256 | 512)))) keep_max(&m->read_barrier, r->ts);
    if (r->kind == 1) m->first_store_seen = true;
    if (m->first_store_seen) return 0;
    uint64_t stamp;
    if (!machine_read_stamp(r, &stamp)) return 0;
    life_read_group *group = NULL;
    if (!m->latest_read.present || stamp > m->latest_read.stamp) {
        m->previous_read = m->latest_read;
        memset(&m->latest_read, 0, sizeof(m->latest_read));
        group = &m->latest_read;
    } else if (stamp == m->latest_read.stamp) group = &m->latest_read;
    else if (!m->previous_read.present || stamp > m->previous_read.stamp) {
        memset(&m->previous_read, 0, sizeof(m->previous_read));
        group = &m->previous_read;
    } else if (stamp == m->previous_read.stamp) group = &m->previous_read;
    if (!group) return 0;
    if (!group->present) {
        group->present = group->agrees = true;
        group->stamp = stamp;
        group->word = r->val;
    } else if (group->word != r->val) group->agrees = false;
    if (r->seq) {
        if (group->source_count == UINT64_MAX) return -4;
        ++group->source_count;
        if (indexed) {
            pgwt_waits_machine *origin = machine_origin(m);
            LTRY(node_insert(origin, group->root, r->seq, r->seq, &group->root));
        }
    }
    return 0;
}
typedef struct {
    pgwt_waits_machine *machine;
    uint64_t stamp, raw_index, delivered;
} raw_read_group;
static int raw_read_group_sources(void *ctx, uint64_t index, uint32_t *out, size_t capacity, size_t *got)
{
    raw_read_group *group = ctx;
    *got = 0;
    if (index != group->delivered) return -4;
    while (*got < capacity && group->raw_index < group->machine->raw_count) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        uint64_t offset;
        LTRY(offset_at(sizeof(life_raw_manifest), group->raw_index++, sizeof(life_raw), &offset));
        life_raw raw;
        LTRY(file_seek(&group->machine->raw, offset));
        LTRY(file_read(&group->machine->raw, &raw, sizeof(raw)));
        PGWT_LIFE_WORK(L_RAW, 1);
        uint64_t stamp;
        if (raw.record.seq && machine_read_stamp(&raw.record, &stamp) && stamp == group->stamp) out[(*got)++] = raw.record.seq;
    }
    group->delivered += *got;
    return 0;
}
static int rebuild_read_group(pgwt_waits_machine *m, life_read_group *group)
{
    if (!group->present || !group->source_count) return 0;
    raw_read_group raw = {m, group->stamp, 0, 0};
    pgwt_waits_sources source = {group->source_count, &raw, raw_read_group_sources};
    source_builder reader;
    memset(&reader, 0, sizeof(reader));
    reader.source = &source;
    uint32_t height;
    return source_build(m, &reader, source.count, &group->root, &height);
}

static int retain_failures(pgwt_waits_machine *, const pgwt_stream_record *, bool,
                           pgwt_stream_record *, bool *, uint64_t *);

int pgwt_waits_machine_rebuild(const pgwt_life_config *c, const pgwt_waits_input *in,
                               pgwt_waits_cursor *complete, const pgwt_life_cut *cut,
                               pgwt_waits_machine **out)
{
    if (!out) return -4;
    *out = NULL;
    if (!cut_ok(cut) || !complete || !complete->rewind || !complete->next) return -4;
    pgwt_waits_machine *m = NULL;
    LTRY(pgwt_waits_machine_open(c, in, &m));
    m->cut = *cut;
    m->input.stop = cut->W;
    m->input.exit_stamp = cut->exit_stamp;
    int rc = complete->rewind(complete->ctx);
    while (!rc) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        life_raw r;
        memset(&r, 0, sizeof(r));
        bool eof = false;
        rc = complete->next(complete->ctx, &r.record, &r.ordinal, &eof);
        if (rc || eof) break;
        if (m->raw_count == UINT64_MAX || r.record.pid != in->pid) {
            rc = -4;
            break;
        }
        if (r.record.seq) {
            if (r.record.seq != m->positive_count + 1) {
                rc = -4;
                break;
            }
            rc = file_write(&m->sequence, &m->raw_count, sizeof(m->raw_count));
            if (!rc) ++m->positive_count;
        }
        if (!rc) rc = file_write(&m->raw, &r, sizeof(r));
        if (!rc) ++m->raw_count;
        if (!rc) retain_sequence(m, &r.record);
        if (!rc) rc = retain_reads(m, &r.record, false);
        if (!rc) { pgwt_stream_record f;bool matched;uint64_t degree;
            rc = retain_failures(m, &r.record, false, &f, &matched, &degree); }

        if (!rc && r.record.kind == 60 && (r.record.val & 255) == 4) {
            rc = file_write(&m->hook4, &r.record.ts, sizeof(r.record.ts));
            if (!rc) ++m->hook4_count;
        }
    }
    if (!rc) rc = file_flush(&m->raw);
    if (!rc) {
        life_raw_manifest manifest;
        memset(&manifest, 0, sizeof(manifest));
        manifest.magic = UINT64_C(0x5047575452415731);
        manifest.count = m->raw_count;
        manifest.positive_count = m->positive_count;
        manifest.input = m->input;
        manifest.input.source_token = NULL;
        manifest.cut = *cut;
        rc = file_seek(&m->raw, 0);
        if (!rc) rc = file_write(&m->raw, &manifest, sizeof(manifest));
        if (!rc) rc = file_flush(&m->raw);
    }
    if (!rc) rc = file_flush(&m->sequence);
    m->observations.sealed = false;
    /* Open sealed an empty tape; only its manifest has been written. */
    if (!rc) rc = file_seek(&m->observations.data, sizeof(life_manifest));
    pgwt_waits_cursor cursor = {m, raw_rewind, raw_next};
    pgwt_waits_sink sink = {m, waits_emit};
    pgwt_waits_result result;
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    if (!rc) {
        pgwt_b_env env = life_lb_env(&m->config);
        rc = pgwt_waits_evaluate_external(&env, &m->input, &cursor, &sink, &result, &m->store_zero);
    }
#else
    PGWT_REBUILD_PHASE("W_evaluate", 0, 1);
    if (!rc) rc = pgwt_waits_evaluate_retained(&m->input, &cursor, &m->config.memory, &sink, &result, &m->store_zero);
    PGWT_REBUILD_PHASE("W_evaluate", 0, 0);
#endif
    if (!rc && (result.verdict != in->upstream || result.source_token != in->source_token)) rc = -4;
    if (!rc) rc = tape_seal(&m->observations);
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
#else
    PGWT_REBUILD_PHASE("raw_ordinal_index", 0, 1);
#endif
    if (!rc) rc = raw_ordinal_index(m);
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
#else
    PGWT_REBUILD_PHASE("raw_ordinal_index", 0, 0);
#endif
    if (!rc) m->observation_count = m->observations.manifest.counts[PGWT_A_OBSERVATION];
    if (!rc && !m->first_store_seen) rc = rebuild_read_group(m, &m->latest_read);
    if (!rc && !m->first_store_seen) rc = rebuild_read_group(m, &m->previous_read);
    if (!rc) rc = file_flush(&m->hook4);
    if (!rc) rc = file_flush(&m->nodes);
    if (!rc) rc = file_flush(&m->source_roots);
    if (!rc) rc = machine_manifest(m);
    if (rc) {
        (void)pgwt_waits_machine_close(m);
        return rc;
    }
    *out = m;
    return 0;
}
static int project_resumed(pgwt_waits_machine *, const pgwt_waits_sink *);
int pgwt_waits_machine_project(const pgwt_waits_machine *machine, const pgwt_waits_sink *sink,
                              pgwt_waits_result *result)
{
    if (!result) return -4;
    *result = (pgwt_waits_result){PGWT_STREAM_INTERNAL_ERROR, NULL};
    if (!machine || (sink && !sink->emit)) return -4;
    /* Logical state is immutable; only bounded file caches/cursor scratch move. */
    life_tape *t = (life_tape *)&machine->observations;
    if (sink && machine->origin) {
        LTRY(project_resumed((pgwt_waits_machine *)machine, sink));
    } else if (sink) {
        for (uint64_t i = 0; i < t->manifest.counts[PGWT_A_OBSERVATION]; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            pgwt_a_item item;
            LTRY(tape_item(t, PGWT_A_OBSERVATION, i, &item));
            LTRY(sink->emit(sink->ctx, PGWT_WAITS_UPSERT, &item.value.observation));
        }
    }
    *result = (pgwt_waits_result){machine->input.upstream, machine->input.source_token};
    return 0;
}
static int waits_replay(void *ctx, const pgwt_waits_sink *sink, pgwt_waits_result *result)
{
    return pgwt_waits_machine_project(ctx, sink, result);
}
static int life_prepare(pgwt_life *life)
{
    pgwt_waits_machine *m = life->waits;
    pgwt_waits_cursor cursor = {m, raw_rewind, raw_next};
    pgwt_a_waits feed = {m, waits_replay};
    pgwt_a_sink sink = {&life->accounting, tape_emit};
    pgwt_waits_result result;
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    pgwt_b_env env = life_lb_env(&m->config);
    LTRY(pgwt_accounting_prepare_external(&env, &m->input, &cursor, &feed, &sink, &result));
#else
    LTRY(pgwt_accounting_prepare(&m->input, &cursor, &feed, &m->config.memory, &sink, &result));
#endif
    if (result.verdict != m->input.upstream || result.source_token != m->input.source_token) return -4;
    return tape_seal(&life->accounting);
}
int pgwt_life_close(pgwt_life *life)
{
    if (!life) return 0;
    pgwt_waits_memory memory = life->waits->config.memory;
    if (life->origin) {
        pgwt_life *origin = life->origin;
        if (life->trailing != life->cumulative) pgwt_accounting_live_close(life->trailing);
        pgwt_accounting_live_close(life->cumulative);
        int rc = file_close(&life->numerical);
        int second = pgwt_waits_machine_close(life->waits);
        if (!rc) rc = second;
        memory.release(memory.ctx, life, sizeof(*life) + LIFE_FIXED);
        second = pgwt_life_close(origin);
        return rc ? rc : second;
    }
    if (--life->leases) return 0;
    if (life->trailing != life->cumulative) pgwt_accounting_live_close(life->trailing);
    pgwt_accounting_live_close(life->cumulative);
    int rc = file_close(&life->numerical);
    int second = tape_close(&life->accounting);
    if (!rc) rc = second;
    second = pgwt_waits_machine_close(life->waits);
    if (!rc) rc = second;
    memory.release(memory.ctx, life, sizeof(*life) + LIFE_FIXED);
    return rc;
}
static int life_wrap(pgwt_waits_machine *m, pgwt_life **out)
{
    pgwt_life *life = NULL;
    int rc = lalloc(m->config.memory, sizeof(*life) + LIFE_FIXED, (void **)&life);
    if (rc) {
        (void)pgwt_waits_machine_close(m);
        return rc;
    }
    memset(life, 0, sizeof(*life));
    life->waits = m;
    life->leases = 1;
    rc = tape_open(&life->accounting, &m->config, m->input.source_token);
    life->accounting.waits = m;
    if (!rc) rc = life_prepare(life);
    if (!rc) rc = cow_build(&life->accounting);
    if (!rc) rc = cow_initialize_catalog(&life->accounting);
    if (!rc) rc = cow_initial_quals(&life->accounting);
    if (!rc) rc = cow_manifest(&life->accounting);
    if (!rc) rc = life_init_live(life);
    if (rc) {
        (void)pgwt_life_close(life);
        return rc;
    }
    *out = life;
    return 0;
}
int pgwt_life_open(const pgwt_life_config *c, const pgwt_waits_input *in, pgwt_life **out)
{
    if (!out) return -4;
    *out = NULL;
    pgwt_waits_machine *m = NULL;
    LTRY(pgwt_waits_machine_open(c, in, &m));
    return life_wrap(m, out);
}
int pgwt_life_rebuild(const pgwt_life *trusted, pgwt_waits_cursor *complete,
                      const pgwt_life_cut *cut, pgwt_life **out)
{
    if (!out) return -4;
    *out = NULL;
    if (!trusted) return -4;
    pgwt_waits_machine *m = NULL;
    LTRY(pgwt_waits_machine_rebuild(&trusted->waits->config, &trusted->waits->input,
                                   complete, cut, &m));
    return life_wrap(m, out);
}
int pgwt_life_replay(const pgwt_life *life, const pgwt_a_sink *sink)
{
    if (!life || !sink || !sink->emit) return -4;
    tape_cursor state = {.tape = life_accounting(life)};
    LTRY(tape_rewind(&state));
    bool eof = false;
    PGWT_LIFE_WORK(L_CONTROL, 1);
    for (;;) {
        pgwt_a_item item;
        LTRY(tape_next(&state, &item, &eof));
        if (eof) return 0;
        /* The specification accounts mandatory full-output traversal
         * separately from representation/index/provenance work. */
        PGWT_LIFE_WORK(L_OUTPUT, 1);
        LTRY(sink->emit(sink->ctx, &item));
    }
}

/* The numerical cursor never reads observation/support tapes. Index probes
 * are counted as seeks, including inspected-but-rejected entries and I/O. */
static int index_read(life_tape *t, unsigned tag, uint64_t position, life_index *entry)
{
    if (t->cow_active) return cow_index(t, tag, position, entry);
    if (t->base) {
        LTRY(index_read(t->base, tag, position, entry));
        PGWT_LIFE_WORK(L_CONTROL, 1);
        bool extends = t->base_b == t->base_W && t->view_cut.b != t->base_b;
        if (extends) {
            if (tag == PGWT_A_SEGMENT || tag == PGWT_A_SUPPORT || tag == PGWT_A_MASK) {
                if (entry->e == t->base_b) entry->e = t->view_cut.b;
                if (entry->maximum == t->base_b) entry->maximum = t->view_cut.b;
            } else if (tag == PGWT_A_BOUNDARY && entry->s == t->base_b) {
                entry->s = entry->e = t->view_cut.b;
            }
        }
        if (tag == PGWT_A_COUNT && entry->s == t->base_W) entry->s = t->view_cut.W;
        return 0;
    }
    if (tag >= LIFE_TAGS || position >= t->manifest.counts[tag]) return -4;
    uint64_t offset;
    LTRY(offset_at(t->manifest.index_begin[tag], position, sizeof(*entry), &offset));
    PGWT_LIFE_WORK(L_SEEK, 1);
    LTRY(file_seek(&t->indexes, offset));
    return file_read(&t->indexes, entry, sizeof(*entry));
}
static int index_lower(life_tape *t, unsigned tag, uint64_t stamp, bool ending, bool strict,
                        uint64_t *position)
{
    if (t->cow_active) return cow_stamp_lower(t, tag, stamp, ending, strict, position);
    uint64_t lo = 0, hi = t->manifest.counts[tag];
    while (lo < hi) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        uint64_t mid = lo + (hi - lo) / 2;
        life_index item;
        LTRY(index_read(t, tag, mid, &item));
        uint64_t value = ending ? item.e : item.s;
        if (value < stamp || (strict && value == stamp)) lo = mid + 1;
        else hi = mid;
    }
    *position = lo;
    return 0;
}
static int index_next(life_tape *t, unsigned tag, uint64_t position, life_index *entry)
{
    if (t->base || t->cow_active) return index_read(t, tag, position, entry);
    if (tag >= LIFE_TAGS || position >= t->manifest.counts[tag]) return -4;
    uint64_t offset;
    LTRY(offset_at(t->manifest.index_begin[tag], position, sizeof(*entry), &offset));
    /* Sequential index visits remain counted as work. Only a discontinuity
     * needs a logical seek; physical page reads/seeks retain their counters. */
    PGWT_LIFE_WORK(L_CONTROL, 1);
    LTRY(file_seek(&t->indexes, offset));
    return file_read(&t->indexes, entry, sizeof(*entry));
}
int pgwt_life_resume(const pgwt_life *trusted, pgwt_waits_cursor *delta,
                     const pgwt_life_cut *cut, pgwt_life **out, pgwt_life_step *step)
{
    if (out) *out = NULL;
    if (step) *step = PGWT_LIFE_NEEDS_BATCH;
    if (!trusted || !out || !step || !delta || !delta->rewind || !delta->next || !cut_ok(cut)) return -4;
    const pgwt_life_cut *old = &trusted->waits->cut;
    /* Departures remain private and request complete B. O1-only old h is
     * never retained as a permanent evidence boundary. */
    if (old->finished || cut->finished) { PGWT_LIFE_ROW(4);PGWT_LIFE_ROW(16);return life_batch("actual_finish"); }
    if (cut->W < old->W) return life_batch("backwards_W");
    bool moving = cut->W != old->W;
    bool split_moving = old->Sc.present != cut->Sc.present ||
        (old->Sc.present && old->Sc.value != cut->Sc.value);
    bool horizon_moving = old->h.present != cut->h.present || (old->h.present && old->h.value != cut->h.value);
    if ((old->Sc.present && (!cut->Sc.present || cut->Sc.value < old->Sc.value))) return life_batch("backwards_Sc");
    if (horizon_moving) {
        PGWT_LIFE_ROW(22);
        if (!old->h.present) return life_batch("null_h_initialization");
        if (!cut->h.present || cut->h.value < old->h.value) return life_batch("old_h_removal");
        uint64_t at;
        life_tape *t = life_accounting(trusted);
        LTRY(index_lower(t, PGWT_A_BOUNDARY, old->h.value, false, false, &at));
        if (at == t->manifest.counts[PGWT_A_BOUNDARY]) return life_batch("O1_only_old_h");
        pgwt_a_item boundary;
        LTRY(tape_item(t, PGWT_A_BOUNDARY, at, &boundary));
        if (boundary.value.boundary.stamp != old->h.value) return life_batch("O1_only_old_h");
    }
    if (moving) {
        /* Equality at the old stop can be a genuine finite endpoint in an
         * ordinary batch input. Such a cut is outside the strict live premise;
         * do not reinterpret a known loss end or selected exit as synthetic. */
        if ((old->h.present && old->h.value >= old->W) ||
            (!old->h.present && trusted->waits->positive_count) ||
            (old->exit_stamp.present && old->exit_stamp.value >= old->W)) return life_batch("finite_stop_dependency");
        life_tape *t = life_accounting(trusted);
        for (uint64_t i = 0; i < t->manifest.counts[PGWT_A_QUALIFICATION]; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            pgwt_a_item item;
            LTRY(tape_item(t, PGWT_A_QUALIFICATION, i, &item));
            if (!strcmp(item.value.qualification, "EVIDENCE_AFTER_BOUNDARY")) return life_batch("evidence_after_boundary");
        }
        if (old->b == old->W && t->manifest.counts[PGWT_A_BOUNDARY]) {
            pgwt_a_item boundary;
            LTRY(tape_item(t, PGWT_A_BOUNDARY, t->manifest.counts[PGWT_A_BOUNDARY] - 1, &boundary));
            if (boundary.value.boundary.stamp == old->W && (boundary.value.boundary.roles & (8u | 16u))) return life_batch("finite_stop_dependency");
            if (!t->manifest.counts[PGWT_A_SEGMENT]) return life_batch("finite_stop_dependency");
        }
    }
    LTRY(delta->rewind(delta->ctx));
    pgwt_stream_record record;
    uint64_t ordinal;
    bool eof = false;
    LTRY(delta->next(delta->ctx, &record, &ordinal, &eof));
    PGWT_LIFE_WORK(L_CONTROL, 1);
    bool accounting_changed = !eof || trusted->accounting.cow_active || horizon_moving;
    pgwt_life *origin = trusted->origin ? trusted->origin : (pgwt_life *)trusted;
    if (origin->leases == SIZE_MAX) return -4;
    pgwt_life *candidate = NULL;
    pgwt_waits_memory memory = trusted->waits->config.memory;
    LTRY(lalloc(memory, sizeof(*candidate) + LIFE_FIXED, (void **)&candidate));
    memset(candidate, 0, sizeof(*candidate));
    int rc = pgwt_waits_machine_resume(trusted->waits, delta, cut, &candidate->waits, step);
    if (rc || *step == PGWT_LIFE_NEEDS_BATCH) {
        memory.release(memory.ctx, candidate, sizeof(*candidate) + LIFE_FIXED);
        return rc;
    }
    candidate->origin = origin;
    ++origin->leases;
    candidate->accounting.base = &origin->accounting;
    candidate->accounting.manifest = origin->accounting.manifest;
    candidate->accounting.sealed = true;
    candidate->accounting.base_W = origin->waits->cut.W;
    candidate->accounting.base_b = origin->waits->cut.b;
    candidate->accounting.view_cut = *cut;
    candidate->accounting.waits = candidate->waits;
    candidate->accounting.envelope_start = trusted->accounting.envelope_start;
    const life_tape *roots = trusted->accounting.cow_active ? &trusted->accounting : &origin->accounting;
    memcpy(candidate->accounting.roots, roots->roots, sizeof(roots->roots));
    memcpy(candidate->accounting.qual_counts, roots->qual_counts, sizeof(roots->qual_counts));
    candidate->accounting.previous_pair = roots->previous_pair;candidate->accounting.last_pair = roots->last_pair;
    candidate->accounting.pending_masks = roots->pending_masks;
    uint64_t before_left = old->W > UINT64_C(60000000000) ? old->W - UINT64_C(60000000000) : 0;
    uint64_t after_left = cut->W > UINT64_C(60000000000) ? cut->W - UINT64_C(60000000000) : 0;
    pgwt_waits_optional a = candidate->accounting.envelope_start;
    bool left_same = before_left == after_left || !a.present ||
        (after_left <= a.value) || (before_left > old->b);
    bool split_same = !split_moving || (old->Sc.present && old->Sc.value > old->b);
    bool metadata_only = eof && !horizon_moving && old->b == cut->b && left_same && split_same;
    if (eof && !horizon_moving && !moving && !split_moving) metadata_only = true;
    if (metadata_only) {
        candidate->accounting.cow_active = trusted->accounting.cow_active;
        candidate->accounting.cow_virtual = trusted->accounting.cow_virtual;
        candidate->accounting.manifest = trusted->accounting.manifest;
        candidate->accounting.generation_offset = trusted->accounting.generation_offset;
        const pgwt_life *cache = trusted;
        if (!cache->cumulative && cache->origin && same_live_cut(&cache->waits->cut, &cache->origin->waits->cut)) cache = cache->origin;
        if (moving && cache->cumulative) {
            pgwt_a_window window = {true, 0, cut->W};
            rc = pgwt_accounting_live_clone(cache->cumulative, window, &memory, &candidate->cumulative);
            window.l = after_left;
            if (!rc && !after_left) candidate->trailing = candidate->cumulative;
            else if (!rc) rc = pgwt_accounting_live_clone(cache->trailing, window, &memory, &candidate->trailing);
            pgwt_a_item context;
            if (!rc) rc = tape_item(&candidate->accounting, PGWT_A_LIFE, 0, &context);
            if (!rc) rc = pgwt_accounting_live_context(candidate->cumulative, &context);
            if (!rc && candidate->trailing != candidate->cumulative) rc = pgwt_accounting_live_context(candidate->trailing, &context);
            if (!rc) rc = life_checkpoint_live(candidate);
        } else {
            rc = pgwt_accounting_live_retain(cache->cumulative);
            if (!rc) candidate->cumulative = cache->cumulative;
            if (!rc && cache->trailing != cache->cumulative) rc = pgwt_accounting_live_retain(cache->trailing);
            if (!rc) candidate->trailing = cache->trailing;
        }
    } else if (eof && !horizon_moving && old->b==cut->b) {
        candidate->accounting.cow_active=trusted->accounting.cow_active;
        candidate->accounting.cow_virtual=trusted->accounting.cow_virtual;
        candidate->accounting.manifest=trusted->accounting.manifest;
        candidate->accounting.generation_offset=trusted->accounting.generation_offset;
        rc=life_advance_live(candidate,trusted);
    } else if (accounting_changed) {
        candidate->accounting.cow_active = true;
        candidate->accounting.manifest = trusted->accounting.manifest;
        candidate->accounting.cow_virtual = !trusted->accounting.cow_active && trusted->accounting.base &&
            trusted->waits->cut.b != origin->waits->cut.b;
        candidate->accounting.view_cut = trusted->waits->cut;
        rc = cow_resume(candidate, trusted, delta);
    } else rc = moving || split_moving ? life_advance_live(candidate, trusted) : life_init_live(candidate);
    if (rc) {
        (void)pgwt_life_close(candidate);
        *step = PGWT_LIFE_NEEDS_BATCH;
        return rc;
    }
    *out = candidate;
    return 0;
}
typedef struct {
    life_tape *tape;
    pgwt_a_window window;
    uint64_t b, begin[2], end[2], position;
    unsigned tag;
    bool no_counts, no_catalogs;
    cow_reader reader;
} range_cursor;
static int range_rewind(void *ctx)
{
    range_cursor *c = ctx;
    c->tag = c->no_catalogs ? PGWT_A_SEGMENT : 0;
    c->position = 0;c->reader.ready = false;
    /* Disjoint positive segments are ordered by both endpoints. */
    LTRY(index_lower(c->tape, PGWT_A_SEGMENT, c->window.l, true, true, &c->begin[0]));
    LTRY(index_lower(c->tape, PGWT_A_SEGMENT, c->window.r, false, false, &c->end[0]));
    c->begin[1] = c->end[1] = 0;
    if (!c->no_counts) {
        LTRY(index_lower(c->tape, PGWT_A_COUNT, c->window.l, false, false, &c->begin[1]));
        LTRY(index_lower(c->tape, PGWT_A_COUNT, c->window.r, false, false, &c->end[1]));
    }
    if (!c->no_counts && c->b < c->window.r) {
        uint64_t bound;
        LTRY(index_lower(c->tape, PGWT_A_COUNT, c->b, false, true, &bound));
        if (bound < c->end[1]) c->end[1] = bound;
    }
    if (c->no_catalogs) c->position = c->begin[0];
    return 0;
}
static int range_next(void *ctx, pgwt_a_item *item, bool *eof)
{
    range_cursor *c = ctx;
    while (c->tag < LIFE_TAGS) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (c->no_catalogs && c->tag >= PGWT_A_ROW) break;
        if (c->tag > PGWT_A_LIFE && c->tag < PGWT_A_SEGMENT) {
            c->tag = PGWT_A_SEGMENT;
            c->position = c->begin[0];
        }
        uint64_t end = c->tape->manifest.counts[c->tag];
        if (c->tag == PGWT_A_SEGMENT || c->tag == PGWT_A_COUNT) end = c->end[c->tag - PGWT_A_SEGMENT];
        if (c->position < end) {
            *eof = false;
            uint64_t position = c->position++;
            if (c->tape->cow_active && c->tag != PGWT_A_LIFE) {
                if (!c->reader.ready || c->reader.tag != c->tag || c->reader.rank != position)
                    LTRY(cow_reader_seek(&c->reader, c->tape, c->tag, position));
                return cow_reader_item(&c->reader, item);
            }
            /* Count keys are (stamp,category,word,id). Stable IDs still
             * address the complete original representation for replay. */
            if (c->tag == PGWT_A_COUNT) {
                life_index entry;
                LTRY(index_next(c->tape, c->tag, position, &entry));
                position = entry.id;
            }
            return tape_item(c->tape, c->tag, position, item);
        }
        ++c->tag;
        c->position = c->tag == PGWT_A_COUNT ? c->begin[1] : 0;
    }
    *eof = true;
    return 0;
}

typedef struct {
    range_cursor range;
    const pgwt_life *life;
    const pgwt_life_cut *cut;
    pgwt_a_item remainder;
    bool pending;
} live_cursor;
static int live_rewind(void *ctx)
{
    live_cursor *c = ctx;
    c->pending = false;
    return range_rewind(&c->range);
}
static int live_pair(life_tape *t, uint64_t stamp, bool *present, bool *conflict,
                      uint64_t *p, uint64_t *s)
{
    uint64_t begin, end;
    LTRY(index_lower(t, PGWT_A_SNAPSHOT, stamp, false, false, &begin));
    LTRY(index_lower(t, PGWT_A_SNAPSHOT, stamp, false, true, &end));
    *present = begin != end;
    *conflict = end - begin > 1;
    *p = *s = 0;
    if (begin != end) {
        pgwt_a_item item;
        LTRY(tape_item(t, PGWT_A_SNAPSHOT, begin, &item));
        *p = item.value.snapshot.p;
        *s = item.value.snapshot.s;
    }
    return 0;
}
static int live_next(void *ctx, pgwt_a_item *item, bool *eof)
{
    live_cursor *c = ctx;
    pgwt_waits_machine *m = c->life->waits;
    const pgwt_life_cut *cut = c->cut ? c->cut : &m->cut;
    bool split = c->pending;
    if (c->pending) {
        *item = c->remainder;
        c->pending = false;
        *eof = false;
    } else LTRY(range_next(&c->range, item, eof));
    if (*eof) return 0;
    PGWT_LIFE_WORK(L_CONTROL, 1);
    bool closed = cut->exit_stamp.present && cut->exit_stamp.value <= cut->W;
    if (item->tag == PGWT_A_COUNT) {
        item->raw_ordinal.present = closed || (cut->h.present && item->value.count.stamp < cut->h.value);
    } else if (item->tag == PGWT_A_SEGMENT) {
        uint64_t s = item->value.segment.s, e = item->value.segment.e;
        if (cut->h.present && s < cut->h.value && cut->h.value < e) {
            c->remainder = *item;
            c->remainder.value.segment.s = cut->h.value;
            c->pending = true;
            item->value.segment.e = e = cut->h.value;
            split = true;
        }
        uint32_t bits = item->value.segment.reasons;
        if (split) {
            bool ap, ac, bp, bc;
            uint64_t p0, s0, p1, s1;
            LTRY(live_pair(c->range.tape, s, &ap, &ac, &p0, &s0));
            LTRY(live_pair(c->range.tape, e, &bp, &bc, &p1, &s1));
            bits = (bits & 3u) | pgwt_accounting_live_arithmetic(ap, ac, p0, s0, bp, bc, p1, s1,
                e - s, &item->value.segment.cpu, &item->value.segment.rq, &item->value.segment.asleep);
        }
        bool pending = false;
        if (strcmp(item->value.segment.row.class_name, "uncovered")) {
            if (m->open_store_start.present && m->open_store_start.value <= s && e <= cut->b) {
                item->value.segment.row = (pgwt_a_row){"pending", "OPEN_STORE_FRAGMENT", m->open_store_word};
                pending = true;
            } else if (!closed && (!cut->h.present || s >= cut->h.value)) {
                item->value.segment.row = (pgwt_a_row){"pending", "NO_RECORD_SINCE_H", {false, 0}};
                pending = true;
            }
        }
        if (pending) bits |= 1u << 11;
        if (!closed && (!cut->h.present || e >= cut->h.value)) bits |= 1u << 10;
        if (!cut->Sc.present || e >= cut->Sc.value) bits |= 1u << 12;
        if (closed || (!pending && cut->h.present && e <= cut->h.value)) bits |= 1u << 13;
        item->value.segment.reasons = bits;
    }
    return 0;
}
static void live_cursor_init(live_cursor *c, const pgwt_life *life, pgwt_a_window window)
{
    memset(c, 0, sizeof(*c));
    c->life = life;
    c->range.tape = life_accounting(life);
    c->range.window = window;
    c->range.b = life->waits->cut.b;
}
static bool same_live_cut(const pgwt_life_cut *a, const pgwt_life_cut *b)
{
    return a->W == b->W && a->b == b->b && a->h.present == b->h.present &&
        (!a->h.present || a->h.value == b->h.value) && a->Sc.present == b->Sc.present &&
        (!a->Sc.present || a->Sc.value == b->Sc.value);
}
static int live_checkpoint_write(void *ctx, const unsigned char *bytes, size_t n)
{
    return file_write(ctx, bytes, n);
}
static int life_checkpoint_live(pgwt_life *life)
{
    pgwt_waits_machine *m = life->waits;
    pgwt_life *owner = life->origin ? life->origin : life;
    if (!owner->numerical.path) LTRY(file_open(&owner->numerical, &m->config));
    LTRY(file_seek(&owner->numerical, owner->numerical.length));
    LTRY(file_write(&owner->numerical, &m->cut, sizeof(m->cut)));
    pgwt_a_json bytes = {&owner->numerical, live_checkpoint_write};
    LTRY(pgwt_accounting_live_checkpoint(life->cumulative, &bytes));
    LTRY(pgwt_accounting_live_checkpoint(life->trailing, &bytes));
    return file_flush(&owner->numerical);
}
static int life_init_live(pgwt_life *life)
{
    pgwt_waits_machine *m = life->waits;
    if (m->cut.finished || !m->cut.W || m->input.upstream != PGWT_STREAM_VALID || !m->input.has_lifetime) return 0;
    if (life->origin && same_live_cut(&m->cut, &life->origin->waits->cut)) return 0;
    live_cursor state;
    pgwt_a_window window = {true, 0, m->cut.W};
    live_cursor_init(&state, life, window);
    pgwt_a_cursor cursor = {&state, live_rewind, live_next};
    LTRY(pgwt_accounting_live_build(&cursor, window, &m->config.memory, &life->cumulative));
    if (m->cut.W <= UINT64_C(60000000000)) {
        life->trailing = life->cumulative;
    } else {
        window.l = m->cut.W - UINT64_C(60000000000);
        live_cursor_init(&state, life, window);
        if (!life->accounting.envelope_start.present || window.l <= life->accounting.envelope_start.value)
            LTRY(pgwt_accounting_live_clone(life->cumulative, window, &m->config.memory, &life->trailing));
        else {
            LTRY(pgwt_accounting_live_build(&cursor, window, &m->config.memory, &life->trailing));
            pgwt_accounting_live_family(life->trailing, 1);
        }
    }
    return life_checkpoint_live(life);
}
static int life_adjust_region(void *statistics, const pgwt_life *life, pgwt_a_window region,
                               pgwt_a_window clip, bool insert, bool segments_only,
                               const pgwt_life_cut *cut)
{
    live_cursor state;
    live_cursor_init(&state, life, region);
    state.range.no_counts = segments_only;
    state.range.no_catalogs = true;
    state.cut = cut;
    pgwt_a_cursor cursor = {&state, live_rewind, live_next};
    return pgwt_accounting_live_adjust(statistics, &cursor, clip, insert);
}
static int life_adjust_split_region(pgwt_life *life, const pgwt_life_cut *old,
                                     pgwt_a_window region)
{
    pgwt_life_cut before = life->waits->cut;
    before.Sc = old->Sc;
    for (unsigned mode = 0; mode < 2; ++mode) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (mode && (!life->trailing || life->trailing == life->cumulative)) break;
        uint64_t W = life->waits->cut.W;
        pgwt_a_window window = {true, 0, W};
        if (mode && W > UINT64_C(60000000000)) window.l = W - UINT64_C(60000000000);
        pgwt_a_window intersection = region;
        if (intersection.l < window.l) intersection.l = window.l;
        if (intersection.r > window.r) intersection.r = window.r;
        if (intersection.l >= intersection.r) continue;
        void *statistics = mode ? life->trailing : life->cumulative;
        LTRY(life_adjust_region(statistics, life, intersection, window, false, true, &before));
        LTRY(life_adjust_region(statistics, life, intersection, window, true, true, NULL));
    }
    return 0;
}
static int life_advance_split(pgwt_life *life, const pgwt_life_cut *old, uint64_t limit)
{
    const pgwt_life_cut *cut = &life->waits->cut;
    if (old->Sc.present == cut->Sc.present && (!old->Sc.present || old->Sc.value == cut->Sc.value)) return 0;
    if (old->Sc.present && old->Sc.value>limit) return 0;
    life_tape *t = life_accounting(life);
    uint64_t begin = 0, end;
    if (old->Sc.present) LTRY(index_lower(t, PGWT_A_SEGMENT, old->Sc.value, true, false, &begin));
    LTRY(index_lower(t, PGWT_A_SEGMENT, cut->Sc.value, true, false, &end));
    uint64_t last;
    LTRY(index_lower(t, PGWT_A_SEGMENT, limit, true, true, &last));
    if (end>last) end=last;
    if (begin < end) {
        pgwt_a_item first, last;
        LTRY(tape_item(t, PGWT_A_SEGMENT, begin, &first));
        LTRY(tape_item(t, PGWT_A_SEGMENT, end - 1, &last));
        pgwt_a_window region = {true, first.value.segment.s, last.value.segment.e};
        LTRY(life_adjust_split_region(life, old, region));
    }
    /* A transient h can split one original segment; its first piece has a
     * different end from the stamp-indexed original. No pair is invented. */
    if (cut->h.present && (!old->Sc.present || old->Sc.value <= cut->h.value) &&
        cut->h.value < cut->Sc.value) {
        uint64_t position;
        LTRY(index_lower(t, PGWT_A_SEGMENT, cut->h.value, true, true, &position));
        if (position < t->manifest.counts[PGWT_A_SEGMENT] && !(begin <= position && position < end)) {
            pgwt_a_item item;
            LTRY(tape_item(t, PGWT_A_SEGMENT, position, &item));
            if (item.value.segment.e<=limit && item.value.segment.s < cut->h.value && cut->h.value < item.value.segment.e) {
                pgwt_a_window region = {true, item.value.segment.s, item.value.segment.e};
                LTRY(life_adjust_split_region(life, old, region));
            }
        }
    }
    return 0;
}
static int life_advance_live(pgwt_life *life, const pgwt_life *trusted)
{
    const pgwt_life *cache = trusted;
    if (!cache->cumulative && cache->origin && same_live_cut(&cache->waits->cut, &cache->origin->waits->cut)) cache = cache->origin;
    if (!cache->cumulative) return life_init_live(life);
    uint64_t oldW = trusted->waits->cut.W, W = life->waits->cut.W;
    pgwt_life_cut intermediate = life->waits->cut;
    intermediate.Sc = trusted->waits->cut.Sc;
    life_tape *old = life_accounting(trusted);
    pgwt_waits_optional tail = {false, 0};
    if (old->manifest.counts[PGWT_A_SEGMENT]) {
        pgwt_a_item item;
        LTRY(tape_item(old, PGWT_A_SEGMENT, old->manifest.counts[PGWT_A_SEGMENT] - 1, &item));
        tail = (pgwt_waits_optional){true, item.value.segment.s};
    }
    pgwt_a_item context;
    LTRY(tape_item(life_accounting(life), PGWT_A_LIFE, 0, &context));
    for (unsigned mode = 0; mode < 2; ++mode) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (mode && W <= UINT64_C(60000000000)) {
            life->trailing = life->cumulative;
            break;
        }
        pgwt_a_window before = {true, 0, oldW}, after = {true, 0, W};
        void *source = cache->cumulative;
        void **destination = &life->cumulative;
        if (mode) {
            if (oldW > UINT64_C(60000000000)) before.l = oldW - UINT64_C(60000000000);
            after.l = W - UINT64_C(60000000000);
            source = cache->trailing;
            destination = &life->trailing;
        }
        LTRY(pgwt_accounting_live_clone(source, after, &life->waits->config.memory, destination));
        LTRY(pgwt_accounting_live_context(*destination, &context));
        bool tail_handled = false;
        if (before.l < after.l) {
            pgwt_a_window region = {true, before.l, after.l};
            LTRY(life_adjust_region(*destination, trusted, region, before, false, false, NULL));
            LTRY(life_adjust_region(*destination, life, region, after, true, false, &intermediate));
            tail_handled = tail.present && after.l > tail.value;
        }
        if (W != oldW && tail.present && !tail_handled) {
            pgwt_a_window region = {true, tail.value, W};
            LTRY(life_adjust_region(*destination, trusted, region, before, false, true, NULL));
            LTRY(life_adjust_region(*destination, life, region, after, true, true, &intermediate));
        }
    }
    LTRY(life_advance_split(life, &trusted->waits->cut, UINT64_MAX));
    return life_checkpoint_live(life);
}
int pgwt_life_live_project(const pgwt_life *life, const pgwt_life_query *q,
                           const pgwt_a_json *summary, const pgwt_a_json *segments)
{
    if (!life || !q || !summary || !summary->write || (segments && !segments->write) ||
        !q->window.valid || q->window.l >= q->window.r || life->waits->cut.finished ||
        life->waits->input.upstream != PGWT_STREAM_VALID || !life->waits->input.has_lifetime ||
        !q->wake.state || (strcmp(q->wake.state, "absent") && strcmp(q->wake.state, "multiple") &&
        strcmp(q->wake.state, "zero") && strcmp(q->wake.state, "positive"))) return -4;
    PGWT_LIFE_ROW(24);PGWT_LIFE_ROW(33);
    const pgwt_life *cached = life;
    if (!life->cumulative && life->origin && same_live_cut(&life->waits->cut, &life->origin->waits->cut)) cached = life->origin;
    void *state = NULL, *temporary = NULL;
    uint64_t W = life->waits->cut.W;
    if (q->window.r == W) {
        if (!q->window.l) state = cached->cumulative;
        else if (W > UINT64_C(60000000000) && q->window.l == W - UINT64_C(60000000000)) state = cached->trailing;
    }
    live_cursor numeric;
    live_cursor_init(&numeric, life, q->window);
    pgwt_a_cursor cursor = {&numeric, live_rewind, live_next};
    pgwt_waits_memory memory = life->waits->config.memory;
    int rc = 0;
    if (!state) {
        rc = pgwt_accounting_live_build(&cursor, q->window, &memory, &temporary);
        state = temporary;
    }
    if (!rc) rc = pgwt_accounting_live_render(state, &q->wake, summary);
    if (!rc && segments) rc = pgwt_accounting_live_segments(&cursor, q->window, &q->wake, &memory, segments);
    pgwt_accounting_live_close(temporary);
    return rc;
}

int pgwt_life_project(const pgwt_life *life, const pgwt_life_query *q,
                      const pgwt_waits_sink *waits, const pgwt_a_json *json)
{
    if (!life || !q || !json || !json->write) return -4;
    PGWT_LIFE_ROW(18);PGWT_LIFE_ROW(28);
    pgwt_waits_result result;
    LTRY(pgwt_waits_machine_project(life->waits, waits, &result));
    range_cursor state;
    memset(&state, 0, sizeof(state));
    state.tape = life_accounting(life);
    state.window = q->window;
    state.b = life->waits->cut.b;
    pgwt_a_cursor cursor = {&state, range_rewind, range_next};
    return pgwt_accounting_query(result.verdict, &q->wake, &cursor, q->window,
                                  q->scenario, q->window_index, &life->waits->config.memory, json);
}

typedef struct range_refs {
    pgwt_waits_memory memory;
    life_index *items;
    size_t *slots;
    size_t count, capacity;
} range_refs;
static int cow_range_refs(life_tape *, unsigned, pgwt_a_window, range_refs *);
static int cow_linked_refs(life_tape *, bool, uint64_t, range_refs *);
static int cow_count_view(life_tape *, uint64_t, life_index *);
static int cow_endpoint_refs(life_tape *, uint64_t, range_refs *);
static int cow_observation_ref(life_tape *, uint64_t, range_refs *);
static int refs_add_located(range_refs *, unsigned, uint64_t, uint64_t, uint64_t);
static int range_ref_item(life_tape *, const life_index *, pgwt_a_item *);
static uint64_t ref_hash(unsigned tag, uint64_t id)
{
    uint64_t value = id ^ ((uint64_t)tag * UINT64_C(0x9e3779b97f4a7c15));
    value ^= value >> 30;
    value *= UINT64_C(0xbf58476d1ce4e5b9);
    value ^= value >> 27;
    value *= UINT64_C(0x94d049bb133111eb);
    return value ^ (value >> 31);
}
static size_t ref_slot(const life_index *v, const size_t *slots, size_t capacity,
                       unsigned tag, uint64_t id)
{
    size_t slot = (size_t)ref_hash(tag, id) & (capacity * 2 - 1);
    while (slots[slot]) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        const life_index *item = &v[slots[slot] - 1];
        if (item->s == tag && item->e == id) break;
        slot = (slot + 1) & (capacity * 2 - 1);
    }
    return slot;
}
static void refs_free(range_refs *r)
{
    if (r->items) r->memory.release(r->memory.ctx, r->items, r->capacity * sizeof(*r->items));
    if (r->slots) r->memory.release(r->memory.ctx, r->slots, r->capacity * 2 * sizeof(*r->slots));
    r->items = NULL;
    r->slots = NULL;
    r->count = r->capacity = 0;
}
static int refs_grow(range_refs *r)
{
    if (r->capacity > SIZE_MAX / 2) return -4;
    size_t capacity = r->capacity ? r->capacity * 2 : 16;
    if (capacity > SIZE_MAX / sizeof(life_index) || capacity > SIZE_MAX / 2 / sizeof(size_t)) return -4;
    life_index *items = NULL;
    size_t *slots = NULL;
    LTRY(lalloc(r->memory, capacity * sizeof(*items), (void **)&items));
    int rc = lalloc(r->memory, capacity * 2 * sizeof(*slots), (void **)&slots);
    if (rc) {
        r->memory.release(r->memory.ctx, items, capacity * sizeof(*items));
        return rc;
    }
    memset(slots, 0, capacity * 2 * sizeof(*slots));
    if (r->count) memcpy(items, r->items, r->count * sizeof(*items));
    for (size_t i = 0; i < r->count; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        size_t slot = ref_slot(items, slots, capacity, (unsigned)items[i].s, items[i].e);
        slots[slot] = i + 1;
    }
    if (r->items) r->memory.release(r->memory.ctx, r->items, r->capacity * sizeof(*items));
    if (r->slots) r->memory.release(r->memory.ctx, r->slots, r->capacity * 2 * sizeof(*slots));
    r->items = items;
    r->slots = slots;
    r->capacity = capacity;
    return 0;
}
static int refs_add(range_refs *r, unsigned tag, uint64_t id)
{
    PGWT_LIFE_WORK(L_CONTROL, 1);
    if (r->capacity) {
        size_t slot = ref_slot(r->items, r->slots, r->capacity, tag, id);
        if (r->slots[slot]) return 0;
    }
    if (r->count == r->capacity) LTRY(refs_grow(r));
    size_t slot = ref_slot(r->items, r->slots, r->capacity, tag, id);
    r->items[r->count] = (life_index){tag, id, id, 0};
    r->slots[slot] = ++r->count;
    return 0;
}
static int interval_refs(life_tape *t, unsigned tag, uint64_t begin, uint64_t end,
                          pgwt_a_window window, range_refs *refs)
{
    if (t->cow_active) return cow_range_refs(t, tag, window, refs);
    if (begin == end) return 0;
    PGWT_LIFE_WORK(L_CONTROL, 1);
    uint64_t mid = begin + (end - begin) / 2;
    life_index item;
    LTRY(index_read(t, tag, mid, &item));
    if (item.maximum <= window.l) return 0;
    LTRY(interval_refs(t, tag, begin, mid, window, refs));
    if (item.s >= window.r) return 0;
    if (item.s < item.e && item.e > window.l) LTRY(refs_add(refs, tag, item.id));
    return interval_refs(t, tag, mid + 1, end, window, refs);
}
static int endpoint_refs(life_tape *t, uint64_t stamp, range_refs *refs)
{
    if (refs->capacity && refs->slots[ref_slot(refs->items, refs->slots, refs->capacity, LIFE_TAGS, stamp)]) return 0;
    LTRY(refs_add(refs, LIFE_TAGS, stamp));
    if (t->cow_active) return cow_endpoint_refs(t, stamp, refs);
    for (unsigned tag = PGWT_A_BOUNDARY; tag <= PGWT_A_SNAPSHOT; ++tag) {
        uint64_t position;
        LTRY(index_lower(t, tag, stamp, false, false, &position));
        while (position < t->manifest.counts[tag]) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            life_index item;
            LTRY(index_read(t, tag, position++, &item));
            if (item.s != stamp) break;
            LTRY(refs_add(refs, tag, item.id));
        }
    }
    return 0;
}
static int observation_ref(life_tape *t, uint64_t id, range_refs *refs)
{
    if (t->cow_active) return cow_observation_ref(t, id, refs);
    uint64_t position;
    LTRY(index_lower(t, PGWT_A_OBSERVATION, id, false, false, &position));
    if (position < t->manifest.counts[PGWT_A_OBSERVATION]) {
        life_index item;
        LTRY(index_read(t, PGWT_A_OBSERVATION, position, &item));
        if (item.s == id) return refs_add(refs, PGWT_A_OBSERVATION, item.id);
    }
    return 0;
}
static int linked_supports(life_tape *t, bool observation, uint64_t key, range_refs *refs)
{
    if (t->cow_active) return cow_linked_refs(t, observation, key, refs);
    life_file *file = &tape_physical(t)->indexes;
    uint64_t base = observation ? t->manifest.observation_support_begin : t->manifest.raw_support_begin;
    uint64_t count = observation ? t->manifest.observation_support_count : t->manifest.raw_support_count;
    uint64_t lo = 0, hi = count;
    while (lo < hi) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        uint64_t mid = lo + (hi - lo) / 2, offset;
        life_index item;
        LTRY(offset_at(base, mid, sizeof(item), &offset));
        PGWT_LIFE_WORK(L_SEEK, 1);
        LTRY(file_seek(file, offset));
        LTRY(file_read(file, &item, sizeof(item)));
        if (item.s < key) lo = mid + 1;
        else hi = mid;
    }
    while (lo < count) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        uint64_t offset;
        life_index item;
        LTRY(offset_at(base, lo++, sizeof(item), &offset));
        PGWT_LIFE_WORK(L_SEEK, 1);
        LTRY(file_seek(file, offset));
        LTRY(file_read(file, &item, sizeof(item)));
        if (item.s != key) break;
        LTRY(refs_add(refs, PGWT_A_SUPPORT, item.id));
    }
    return 0;
}
static int source_refs(pgwt_waits_machine *m, life_tape *t, uint32_t sequence, range_refs *refs)
{
    life_raw raw;
    LTRY(raw_by_sequence(m, sequence, &raw));
    LTRY(observation_ref(t, sequence, refs));
    LTRY(linked_supports(t, true, sequence, refs));
    if (t->cow_active && raw.record.kind != 62 && raw.record.kind != 63 && raw.record.kind != 67) return 0;
    return linked_supports(t, false, raw.ordinal, refs);
}
static int range_dependencies(pgwt_waits_machine *m, life_tape *t, range_refs *refs)
{
    /* Output-sensitive closure over stable references, including anchor-only
     * sources. The hash set prevents cycles in symmetric conflict evidence. */
    for (size_t at = 0; at < refs->count; ++at) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        unsigned tag = (unsigned)refs->items[at].s;
        if (tag >= LIFE_TAGS || tag == PGWT_A_LIFE || tag == PGWT_A_ROW || tag == PGWT_A_QUALIFICATION ||
            tag == PGWT_A_BOUNDARY || tag == PGWT_A_SNAPSHOT) continue;
        pgwt_a_item item;
        LTRY(range_ref_item(t, &refs->items[at], &item));
        if (item.observation_id.present) LTRY(observation_ref(t, item.observation_id.value, refs));
        if (tag == PGWT_A_OBSERVATION) {
            const pgwt_waits_sources *sources = &item.value.observation.source_seqs;
            uint32_t chunk[256];
            for (uint64_t source = 0; source < sources->count;) {
                size_t got = 0;
                LTRY(sources->read(sources->ctx, source, chunk, 256, &got));
                if (!got || got > 256 || got > sources->count - source) return -3;
                for (size_t i = 0; i < got; ++i) {
                    PGWT_LIFE_WORK(L_CONTROL, 1);
                    LTRY(source_refs(m, t, chunk[i], refs));
                }
                source += got;
            }
        } else if (tag == PGWT_A_SUPPORT) {
            LTRY(endpoint_refs(t, item.value.support.s, refs));
            LTRY(endpoint_refs(t, item.value.support.e, refs));
        } else if (tag == PGWT_A_MASK) {
            LTRY(endpoint_refs(t, item.value.mask.s, refs));
            LTRY(endpoint_refs(t, item.value.mask.e, refs));
        } else if (tag == PGWT_A_SEGMENT) {
            LTRY(endpoint_refs(t, item.value.segment.s, refs));
            LTRY(endpoint_refs(t, item.value.segment.e, refs));
        }
    }
    return 0;
}
int pgwt_life_replay_range(const pgwt_life *life, pgwt_a_window window, const pgwt_a_sink *sink)
{
    if (!life || !sink || !sink->emit || !window.valid || window.l >= window.r) return -4;
    life_tape *t = life_accounting(life);
    range_refs refs;
    memset(&refs, 0, sizeof(refs));
    refs.memory = life->waits->config.memory;
    range_cursor state;
    memset(&state, 0, sizeof(state));
    state.tape = t;
    state.window = window;
    state.b = life->waits->cut.b;
    int rc = range_rewind(&state);
    bool eof = false;
    while (!rc) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        pgwt_a_item item;
        rc = range_next(&state, &item, &eof);
        if (rc || eof) break;
        rc = t->cow_active && item.tag != PGWT_A_LIFE ?
            refs_add_located(&refs, (unsigned)item.tag, item.id, state.reader.last_value, state.reader.last_key) :
            refs_add(&refs, (unsigned)item.tag, item.id);
    }
    if (!rc) rc = interval_refs(t, PGWT_A_SUPPORT, 0, t->manifest.counts[PGWT_A_SUPPORT], window, &refs);
    if (!rc) rc = interval_refs(t, PGWT_A_MASK, 0, t->manifest.counts[PGWT_A_MASK], window, &refs);
    if (!rc) rc = range_dependencies(life->waits, t, &refs);
    if (!rc) {
        index_sort(refs.items, refs.count);
        for (size_t i = 0; i < refs.count && !rc; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            if (refs.items[i].s >= LIFE_TAGS) continue;
            pgwt_a_item item;
            rc = range_ref_item(t, &refs.items[i], &item);
            if (!rc) rc = sink->emit(sink->ctx, &item);
        }
    }
    refs_free(&refs);
    return rc;
}

static bool option_equal(pgwt_waits_optional a, pgwt_waits_optional b)
{
    return a.present == b.present && (!a.present || a.value == b.value);
}
static bool life_closed(const pgwt_waits_machine *m)
{
    return m->input.exit_stamp.present && m->input.exit_stamp.value <= m->cut.W;
}
/* Accounting's persistent ordered indexes. Base nodes are built once by B;
 * append path-copies only touched search paths into the root's session log.
 * Every tree node and metadata record is on disk, behind charged page caches. */
static int cow_key(life_tape *, const pgwt_a_item *, unsigned, uint64_t [4]);
static int cow_a_observation(life_tape *, uint64_t, uint64_t, pgwt_a_item *);
static unsigned cow_tag(unsigned tree)
{
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    return (unsigned)pgwt_lb_tree_tag(tree);
#else
    return tree == COW_SUPPORT ? PGWT_A_SUPPORT : tree == COW_MASK ? PGWT_A_MASK :
        tree == COW_COUNT ? PGWT_A_COUNT : tree;
#endif
}
static int cow_cmp(const uint64_t a[4], const uint64_t b[4])
{
    PGWT_LIFE_WORK(L_CONTROL, 1);
    if (a[0] != b[0]) return a[0] < b[0] ? -1 : 1;
    if (a[1] != b[1]) return a[1] < b[1] ? -1 : 1;
    if (a[2] != b[2]) return a[2] < b[2] ? -1 : 1;
    return a[3] < b[3] ? -1 : a[3] > b[3] ? 1 : 0;
}
static int cow_read(life_tape *t, uint64_t root, cow_node *node)
{
    memset(node, 0, sizeof(*node));
    if (!root) return 0;
    life_file *f = &tape_physical(t)->cow;
    PGWT_LIFE_WORK(L_SEEK, 1);
    LTRY(file_read_at(f, root, node, sizeof(*node)));
    if (t->cow_virtual) {
        if ((node->value & COW_BASE) && (node->reserved == PGWT_A_SUPPORT || node->reserved == PGWT_A_MASK ||
            node->reserved == PGWT_A_SEGMENT || node->reserved == COW_SUPPORT || node->reserved == COW_MASK) && node->e == t->base_b)
            node->e = t->view_cut.b;
        if (node->maximum == t->base_b) node->maximum = t->view_cut.b;
        if (node->positive_maximum == t->base_b) node->positive_maximum = t->view_cut.b;
        if ((node->value & COW_BASE) && node->reserved == PGWT_A_BOUNDARY && node->key[0] == t->base_b)
            node->key[0] = t->view_cut.b;
        if ((node->value & COW_BASE) && node->reserved == PGWT_A_COUNT && node->key[0] == t->base_W)
            node->key[0] = t->view_cut.W;
        if ((node->value & COW_BASE) && node->reserved == COW_COUNT && node->key[1] == t->base_W)
            node->key[1] = t->view_cut.W;
    }
    return 0;
}
static int cow_write_node(life_tape *t, const cow_node *node, uint64_t *root)
{
    life_file *f = &tape_physical(t)->cow;
    *root = f->length;
    LTRY(file_seek(f, *root));
    LTRY(file_write(f, node, sizeof(*node)));
    t->written_root = *root;t->written_count = node->count;t->written_ready = true;
    return 0;
}
static int cow_write_known(life_tape *t, cow_node node, cow_node left, cow_node right, uint64_t *root)
{
    if (left.count == UINT64_MAX || right.count > UINT64_MAX - left.count - 1) return -4;
    node.count = left.count + right.count + 1;node.left_count = left.count;
    node.height = (left.height > right.height ? left.height : right.height) + 1;
    if (node.height > 64) return -4;
    node.maximum = node.e;
    if (left.maximum > node.maximum) node.maximum = left.maximum;
    if (right.maximum > node.maximum) node.maximum = right.maximum;
    node.positive_maximum = node.s < node.e ? node.e : 0;
    if (left.positive_maximum > node.positive_maximum) node.positive_maximum = left.positive_maximum;
    if (right.positive_maximum > node.positive_maximum) node.positive_maximum = right.positive_maximum;
    return cow_write_node(t, &node, root);
}
static int cow_write(life_tape *t, cow_node node, uint64_t *root)
{
    cow_node left, right;
    LTRY(cow_read(t, node.left, &left));LTRY(cow_read(t, node.right, &right));
    return cow_write_known(t, node, left, right, root);
}
static int cow_balance(life_tape *t, cow_node node, uint64_t *root)
{
    cow_node a, b;
    LTRY(cow_read(t, node.left, &a));
    LTRY(cow_read(t, node.right, &b));
    if (a.height > b.height + 1) {
        cow_node al, ar;
        LTRY(cow_read(t, a.left, &al));
        LTRY(cow_read(t, a.right, &ar));
        if (al.height >= ar.height) {
            node.left = a.right;
            LTRY(cow_write(t, node, &a.right));
            return cow_write(t, a, root);
        }
        a.right = ar.left;
        node.left = ar.right;
        LTRY(cow_write(t, a, &ar.left));
        LTRY(cow_write(t, node, &ar.right));
        return cow_write(t, ar, root);
    }
    if (b.height > a.height + 1) {
        cow_node bl, br;
        LTRY(cow_read(t, b.left, &bl));
        LTRY(cow_read(t, b.right, &br));
        if (br.height >= bl.height) {
            node.right = b.left;
            LTRY(cow_write(t, node, &b.left));
            return cow_write(t, b, root);
        }
        node.right = bl.left;
        b.left = bl.right;
        LTRY(cow_write(t, node, &bl.left));
        LTRY(cow_write(t, b, &bl.right));
        return cow_write(t, bl, root);
    }
    return cow_write_known(t, node, a, b, root);
}
static int cow_min(life_tape *t, uint64_t root, cow_node *node)
{
    do {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        LTRY(cow_read(t, root, node));
        root = node->left;
    } while (root);
    return 0;
}
static int cow_change(life_tape *t, uint64_t old, const cow_node *value, bool remove, uint64_t *root)
{
    PGWT_LIFE_WORK(L_CONTROL, 1);
    if (!old) {
        *root = 0;
        return remove ? 0 : cow_write(t, *value, root);
    }
    cow_node node;
    LTRY(cow_read(t, old, &node));
    int order = cow_cmp(value->key, node.key);
    if (!order) {
        if (!remove) {
            if (node.value == value->value && node.weight == value->weight && node.s == value->s && node.e == value->e) {
                *root = old;return 0;
            }
            /* Replacing only the payload preserves every subtree statistic.
             * No child needs to be fetched to rediscover the same metadata. */
            if (node.s == value->s && node.e == value->e) {
                node.value = value->value;
                node.weight = value->weight;
                return cow_write_node(t, &node, root);
            }
            cow_node next = *value;
            next.left = node.left;
            next.right = node.right;
            return cow_write(t, next, root);
        }
        if (!node.left || !node.right) {
            *root = node.left ? node.left : node.right;
            return 0;
        }
        cow_node next;
        LTRY(cow_min(t, node.right, &next));
        next.left = node.left;
        LTRY(cow_change(t, node.right, &next, true, &next.right));
        return cow_balance(t, next, root);
    }
    if (order < 0) LTRY(cow_change(t, node.left, value, remove, &node.left));
    else LTRY(cow_change(t, node.right, value, remove, &node.right));
    return cow_balance(t, node, root);
}
static int cow_find(life_tape *t, unsigned tree, const uint64_t key[4], cow_node *node, bool *found)
{
    uint64_t root = t->roots[tree];
    *found = false;
    while (root) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        LTRY(cow_read(t, root, node));
        int order = cow_cmp(key, node->key);
        if (!order) {
            *found = true;
            return 0;
        }
        root = order < 0 ? node->left : node->right;
    }
    return 0;
}
static int cow_find_rank(life_tape *t, unsigned tree, const uint64_t key[4], cow_node *node, uint64_t *rank, bool *found)
{
    uint64_t root = t->roots[tree];*rank = 0;*found = false;
    while (root) {
        PGWT_LIFE_WORK(L_CONTROL, 1);LTRY(cow_read(t, root, node));
        int order = cow_cmp(key, node->key);
        if (!order) { *rank += node->left_count;*found = true;return 0; }
        if (order < 0) root = node->left;
        else { *rank += node->left_count + 1;root = node->right; }
    }
    return 0;
}
static int cow_select(life_tape *t, unsigned tree, uint64_t rank, cow_node *node)
{
    uint64_t root = t->roots[tree];
    while (root) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        LTRY(cow_read(t, root, node));
        if (rank == node->left_count) return 0;
        if (rank < node->left_count) root = node->left;
        else {
            rank -= node->left_count + 1;
            root = node->right;
        }
    }
    return -4;
}
static int cow_lower(life_tape *t, unsigned tree, const uint64_t key[4], uint64_t *rank)
{
    uint64_t root = t->roots[tree];
    *rank = 0;
    while (root) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        cow_node node;
        LTRY(cow_read(t, root, &node));
        if (cow_cmp(node.key, key) < 0) {
            *rank += node.left_count + 1;
            root = node.right;
        } else root = node.left;
    }
    return 0;
}
static int cow_stamp_bound(life_tape *t, unsigned tag, uint64_t stamp, bool ending, bool strict,
                            uint64_t *rank, cow_node *first)
{
    uint64_t root = t->roots[tag];*rank = 0;
    while (root) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        cow_node node;
        LTRY(cow_read(t, root, &node));
        uint64_t value = tag == PGWT_A_SEGMENT ? (ending ? node.e : node.s) : node.key[0];
        if (value < stamp || (strict && value == stamp)) {
            *rank += node.left_count + 1;root = node.right;
        } else {
            if (first) *first = node;
            root = node.left;
        }
    }
    return 0;
}
static int cow_stamp_lower(life_tape *t, unsigned tag, uint64_t stamp, bool ending, bool strict, uint64_t *rank)
{
    return cow_stamp_bound(t, tag, stamp, ending, strict, rank, NULL);
}
static int cow_decode(life_tape *t, unsigned tag, const cow_node *node, pgwt_a_item *item)
{
    if (tag == PGWT_A_OBSERVATION && !(node->value & COW_BASE))
        return cow_a_observation(t, node->key[0], node->value, item);
    if (node->value & COW_BASE) {
        LTRY(tape_item(tape_physical(t), tag, (node->value & ~COW_BASE) - 1, item));
        if (t->cow_virtual) {
            if (tag == PGWT_A_SUPPORT && item->value.support.e == t->base_b) item->value.support.e = t->view_cut.b;
            if (tag == PGWT_A_MASK && item->value.mask.e == t->base_b) item->value.mask.e = t->view_cut.b;
            if (tag == PGWT_A_SEGMENT && item->value.segment.e == t->base_b) item->value.segment.e = t->view_cut.b;
            if (tag == PGWT_A_BOUNDARY && item->value.boundary.stamp == t->base_b) item->value.boundary.stamp = t->view_cut.b;
            if (tag == PGWT_A_COUNT && !strcmp(item->value.count.category, "open_at_stop")) item->value.count.stamp = t->view_cut.W;
        }
        return 0;
    }
    life_disk_item d;
    life_file *f = &tape_physical(t)->updates;
    if (!node->value) return -3;
    LTRY(file_read_at(f, node->value - 1, &d, sizeof(d)));
    PGWT_LIFE_WORK(L_DATA, 1);
    *item = d.item;
    if (d.strings[0] >= sizeof(life_words) / sizeof(*life_words) ||
        d.strings[1] >= sizeof(life_words) / sizeof(*life_words)) return -3;
    switch (tag) {
    case PGWT_A_SUPPORT: item->value.support.cause = life_words[d.strings[0]]; break;
    case PGWT_A_SEGMENT:
        item->value.segment.row.class_name = life_words[d.strings[0]];
        item->value.segment.row.cause = life_words[d.strings[1]];
        break;
    case PGWT_A_COUNT: item->value.count.category = life_words[d.strings[0]]; break;
    case PGWT_A_ROW:
        item->value.row.class_name = life_words[d.strings[0]];
        item->value.row.cause = life_words[d.strings[1]];
        break;
    case PGWT_A_QUALIFICATION: item->value.qualification = life_words[d.strings[0]]; break;
    default: break;
    }
    return 0;
}
static int cow_indexed_item(life_tape *t, unsigned tag, const cow_node *node, pgwt_a_item *item)
{
    if (tag != PGWT_A_SNAPSHOT) return cow_decode(t, tag, node, item);
    /* A snapshot's complete value is its ordered key. Its index visit and
     * descriptor work are already charged by the caller; avoid the redundant
     * serialized payload load. The caller supplies the current stable rank.
     * Located range references carry only a partial key and keep cow_decode. */
    if (node->reserved != PGWT_A_SNAPSHOT || !node->value || !node->height || node->key[3]) return -3;
    memset(item, 0, sizeof(*item));item->tag = PGWT_A_SNAPSHOT;
    item->value.snapshot.stamp = node->key[0];item->value.snapshot.p = node->key[1];item->value.snapshot.s = node->key[2];
    return 0;
}
/* Initial AVL nodes were written as sorted contiguous arrays. An immutable
 * initial subtree is a run; only replacement nodes need the traversal stack. */
static int cow_reader_descend(cow_reader *reader, uint64_t root, uint64_t rank)
{
    life_tape *t = reader->tape, *base = tape_physical(t);
    while (root) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        cow_node node;LTRY(cow_read(t, root, &node));
        if (root >= base->manifest.cow_begin[reader->tag] &&
            root < base->manifest.cow_end[reader->tag]) {
            if (rank >= node.count || node.left_count > root / sizeof(node)) return -3;
            uint64_t begin = root - node.left_count * sizeof(node);
            LTRY(offset_at(begin, rank, sizeof(node), &reader->base_next));
            LTRY(offset_at(begin, node.count, sizeof(node), &reader->base_end));
            reader->base_node = node;reader->base_offset = root;
            return 0;
        }
        if (rank <= node.left_count) {
            if (reader->depth == 64) return -4;
            reader->path[reader->depth++] = node;
            if (rank == node.left_count) return 0;
            root = node.left;
        } else { rank -= node.left_count + 1;root = node.right; }
    }
    return 0;
}
static int cow_reader_seek(cow_reader *reader, life_tape *t, unsigned tag, uint64_t rank)
{
    memset(reader, 0, sizeof(*reader));reader->tape = t;reader->tag = tag;
    reader->rank = rank;reader->ready = true;
    life_tape *base = tape_physical(t);
    if (t->roots[tag] == base->roots[tag] && base->manifest.cow_end[tag]) {
        LTRY(offset_at(base->manifest.cow_begin[tag], rank, sizeof(cow_node), &reader->base_next));
        reader->base_end = base->manifest.cow_end[tag];
        return 0;
    }
    return cow_reader_descend(reader, t->roots[tag], rank);
}
static int cow_reader_item(cow_reader *reader, pgwt_a_item *item)
{
    if (reader->base_next < reader->base_end) {
        cow_node node;
        if (reader->base_next == reader->base_offset) node = reader->base_node;
        else LTRY(cow_read(reader->tape, reader->base_next, &node));
        reader->base_next += sizeof(node);
        reader->last_value = node.value;reader->last_key = node.key[0];
        LTRY(cow_indexed_item(reader->tape, cow_tag(reader->tag), &node, item));
        item->id = reader->rank++;
        return 0;
    }
    if (!reader->depth) return -4;
    cow_node node = reader->path[--reader->depth];
    reader->last_value = node.value;reader->last_key = node.key[0];
    LTRY(cow_indexed_item(reader->tape, cow_tag(reader->tag), &node, item));item->id = reader->rank++;
    return cow_reader_descend(reader, node.right, 0);
}

static int ordered_item(life_tape *t, unsigned tag, uint64_t index, cow_reader *reader, pgwt_a_item *item)
{
    if (!t->cow_active) return tape_item(t,tag,index,item);
    if (!reader->ready || reader->tag!=tag || reader->rank!=index) LTRY(cow_reader_seek(reader,t,tag,index));
    return cow_reader_item(reader,item);
}
int pgwt_life_observations(const pgwt_life *life, uint64_t after_id, size_t limit,
                            const pgwt_waits_sink *sink, pgwt_waits_optional *last_id, bool *more)
{
    if (last_id) *last_id = (pgwt_waits_optional){false, 0};
    if (more) *more = false;
    if (!life || !sink || !sink->emit || !last_id || !more) return -4;
    life_tape *t = life_accounting(life);
    uint64_t position;
    /* Strict lower bound on the existing W-id index, including UINT64_MAX.
     * The same index and ordered cursor cover initial and COW generations. */
    LTRY(index_lower(t, PGWT_A_OBSERVATION, after_id, false, true, &position));
    uint64_t end = t->manifest.counts[PGWT_A_OBSERVATION];
    pgwt_waits_optional last = {false, 0};
    cow_reader reader;
    memset(&reader, 0, sizeof(reader));
    for (size_t emitted = 0; emitted < limit && position < end; ++emitted, ++position) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        pgwt_a_item item;
        LTRY(ordered_item(t, PGWT_A_OBSERVATION, position, &reader, &item));
        LTRY(sink->emit(sink->ctx, PGWT_WAITS_UPSERT, &item.value.observation));
        last = (pgwt_waits_optional){true, item.value.observation.id};
        PGWT_LIFE_WORK(L_OUTPUT, 1);
    }
    *last_id = last;
    *more = position < end;
    return 0;
}
static int cow_store(life_tape *t, const pgwt_a_item *item, uint64_t *value)
{
    life_disk_item d;
    memset(&d, 0, sizeof(d));
    d.item = *item;
    switch (item->tag) {
    case PGWT_A_SUPPORT:
        LTRY(disk_word_code(item->value.support.cause, &d.strings[0]));
        d.item.value.support.cause = NULL;
        break;
    case PGWT_A_SEGMENT:
        LTRY(disk_word_code(item->value.segment.row.class_name, &d.strings[0]));
        LTRY(disk_word_code(item->value.segment.row.cause, &d.strings[1]));
        d.item.value.segment.row.class_name = d.item.value.segment.row.cause = NULL;
        break;
    case PGWT_A_COUNT:
        LTRY(disk_word_code(item->value.count.category, &d.strings[0]));
        d.item.value.count.category = NULL;
        break;
    case PGWT_A_ROW:
        LTRY(disk_word_code(item->value.row.class_name, &d.strings[0]));
        LTRY(disk_word_code(item->value.row.cause, &d.strings[1]));
        d.item.value.row.class_name = d.item.value.row.cause = NULL;
        break;
    case PGWT_A_QUALIFICATION:
        LTRY(disk_word_code(item->value.qualification, &d.strings[0]));
        d.item.value.qualification = NULL;
        break;
    case PGWT_A_LIFE: d.item.value.life.input.source_token = NULL; break;
    default: break;
    }
    life_file *f = &tape_physical(t)->updates;
    *value = f->length + 1;
    LTRY(file_seek(f, f->length));
    return file_write(f, &d, sizeof(d));
}
static int cow_set_value(life_tape *t, unsigned tree, const pgwt_a_item *item, uint64_t weight,
                           bool remove, uint64_t reuse, uint64_t *stored)
{
    cow_node node;
    memset(&node, 0, sizeof(node));
    LTRY(cow_key(t, item, tree, node.key));
    node.weight = weight;
    node.reserved = tree;
    if (item->tag == PGWT_A_SUPPORT) {
        node.s = item->value.support.s;
        node.e = item->value.support.e;
    } else if (item->tag == PGWT_A_MASK) {
        node.s = item->value.mask.s;
        node.e = item->value.mask.e;
    } else if (item->tag == PGWT_A_SEGMENT) {
        node.s = item->value.segment.s;
        node.e = item->value.segment.e;
    }
    node.value = reuse;
    if (!remove && !reuse && item->tag == PGWT_A_OBSERVATION) {
        uint64_t offset;bool found;
        LTRY(node_find(machine_origin(t->waits), t->waits->observation_root,
            item->value.observation.id, &offset, &found));
        if (!found || offset == UINT64_MAX) return -3;
        node.value = offset + 1;
    }
    if (!remove && !reuse && item->tag != PGWT_A_OBSERVATION) LTRY(cow_store(t, item, &node.value));
    if (stored) *stored = node.value;
    LTRY(cow_change(t, t->roots[tree], &node, remove, &t->roots[tree]));
    if (tree < LIFE_TAGS) {
        uint64_t count;
        /* Path copying just produced this root and its cardinality. Carry
         * that result to the manifest; unchanged/removal roots still read
         * their immutable metadata through the normal accessor. */
        if (t->written_ready && t->written_root == t->roots[tree]) count = t->written_count;
        else {
            cow_node root;
            LTRY(cow_read(t, t->roots[tree], &root));count = root.count;
        }
        t->manifest.counts[tree] = count;
        if (tree == PGWT_A_COUNT) t->manifest.count_view_count = count;
    }
    return 0;
}
static int cow_set(life_tape *t, unsigned tree, const pgwt_a_item *item, uint64_t weight, bool remove)
{ return cow_set_value(t, tree, item, weight, remove, 0, NULL); }
static int cow_item(life_tape *t, unsigned tag, uint64_t index, pgwt_a_item *item)
{
    if (tag == PGWT_A_LIFE) {
        if (index || !t->manifest.counts[PGWT_A_LIFE]) return -4;
        memset(item, 0, sizeof(*item));item->tag = PGWT_A_LIFE;
        item->value.life.input = t->waits->input;item->value.life.a = t->envelope_start;
        item->value.life.b = t->waits->cut.b;item->value.life.ends_at_exit = life_closed(t->waits);
        PGWT_LIFE_WORK(L_DATA, 1);return 0;
    }
    cow_node node;
    LTRY(cow_select(t, tag, index, &node));
    LTRY(cow_indexed_item(t, tag, &node, item));
    item->id = index;
    if (tag == PGWT_A_LIFE) {
        item->value.life.input = t->waits->input;
        item->value.life.b = t->waits->cut.b;
        item->value.life.ends_at_exit = life_closed(t->waits);
    }
    return 0;
}
static int cow_manifest(life_tape *t)
{
    struct {
        uint64_t magic, roots[COW_TREES], counts[LIFE_TAGS], qualifications[7], waits;
        pgwt_life_cut cut;life_pair previous, last;uint64_t pending_masks;
    } manifest;
    memset(&manifest, 0, sizeof(manifest));
    manifest.magic = UINT64_C(0x5047575441434f57);
    manifest.previous = t->previous_pair;manifest.last = t->last_pair;manifest.pending_masks = t->pending_masks;
    memcpy(manifest.roots, t->roots, sizeof(manifest.roots));
    memcpy(manifest.counts, t->manifest.counts, sizeof(manifest.counts));
    memcpy(manifest.qualifications, t->qual_counts, sizeof(manifest.qualifications));
    manifest.cut = t->waits->cut;manifest.waits = t->waits->generation_offset;
    life_file *file = &tape_physical(t)->cow;
    t->generation_offset = file->length;
    LTRY(file_seek(file, file->length));
    LTRY(file_write(file, &manifest, sizeof(manifest)));
    return file_flush(file);
}
#define COW_RAW_KEY UINT32_C(0x80000000)
_Static_assert(COW_RAW_KEY == UINT32_C(0x80000000), "old private raw flag");
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
static int life_lb_cow_key(void *ctx, unsigned tree, const pgwt_a_item *item,
                            const pgwt_lb_raw *raw, uint64_t key[4])
{
    life_tape *t = ctx;
    bool joined = (item->tag == PGWT_A_SUPPORT || item->tag == PGWT_A_MASK) &&
        !item->observation_id.present;
    if (joined != (raw != NULL)) return -4;
    if (raw) {
        if (!item->raw_ordinal.present || item->raw_ordinal.value != raw->ordinal)
            return -4;
        t->key_ordinal = raw->ordinal;
        t->key_sequence = raw->record.seq;
        t->key_kind = raw->record.kind;
        t->key_ready = true;
    }
    return cow_key(t, item, tree, key);
}
static int life_lb_node_emit(void *ctx, unsigned tree, uint64_t offset,
                             const pgwt_lb_node *node)
{
    life_tape *t = ctx;
    (void)tree;
    cow_node copy;
    memset(&copy, 0, sizeof(copy));
    memcpy(copy.key, node->key, sizeof(copy.key));
    copy.value = node->value;
    copy.left = node->left;
    copy.right = node->right;
    copy.count = node->count;
    copy.weight = node->weight;
    copy.s = node->s;
    copy.e = node->e;
    copy.maximum = node->maximum;
    copy.left_count = node->left_count;
    copy.positive_maximum = node->positive_maximum;
    copy.height = node->height;
    copy.reserved = node->reserved;
    LTRY(file_seek(&t->cow, offset));
    return file_write(&t->cow, &copy, sizeof(copy));
}
static int life_lb_cow_layout(life_tape *t, const pgwt_lb_layout *layout)
{
    uint64_t ends[COW_TREES];
    for (unsigned tree = 0; tree < COW_TREES; ++tree) {
        LTRY(offset_at(layout->begin[tree], layout->count[tree],
                       sizeof(cow_node), &ends[tree]));
    }
    for (unsigned tree = 0; tree < COW_TREES; ++tree) {
        t->manifest.cow_begin[tree] = layout->begin[tree];
        t->manifest.cow_end[tree] = ends[tree];
        t->roots[tree] = layout->root[tree];
    }
    return 0;
}
/* The caller owns opening both files and reserving the null-link word. */
static int life_lb_cow_build(life_tape *t, uint64_t base)
{
    pgwt_b_env env = life_lb_env(&t->build_config);
    pgwt_lb_items items = {0};
    items.ctx = t;
    memcpy(items.counts, t->manifest.counts, sizeof(items.counts));
    items.read = life_lb_item;
    items.word_code = life_lb_word_code;
    items.cow_key = life_lb_cow_key;
    life_lb_cursor c = {t->waits ? &t->waits->ordinals : NULL,
                        0, t->waits ? t->waits->raw_count : 0, 0};
    pgwt_waits_cursor cursor = {&c, life_lb_cursor_rewind, life_lb_cursor_next};
    pgwt_lb_sink sink = {t, NULL, NULL, life_lb_node_emit};
    pgwt_lb_layout layout;
    LTRY(pgwt_life_build_cow(&env, &items, &cursor, base, &sink, &layout));
    LTRY(file_flush(&t->cow));
    return life_lb_cow_layout(t, &layout);
}
static int cow_build(life_tape *t)
{
    LTRY(file_open(&t->cow, &t->build_config));
    LTRY(file_open(&t->updates, &t->build_config));
    uint64_t reserved = 0;
    LTRY(file_write(&t->cow, &reserved, sizeof(reserved)));
    return life_lb_cow_build(t, t->cow.position);
}
#else
static int cow_node_cmp(const void *av, const void *bv)
{
    const cow_node *a = av, *b = bv;
    PGWT_LIFE_WORK(L_CONTROL, 1);
    bool ar = (a->reserved & COW_RAW_KEY) != 0, br = (b->reserved & COW_RAW_KEY) != 0;
    if (ar != br) return ar ? -1 : 1;
    return cow_cmp(a->key, b->key);
}
static void cow_sift(cow_node *v, size_t root, size_t count)
{
    while (root < count / 2) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        size_t child = root * 2 + 1;
        if (child + 1 < count && cow_node_cmp(&v[child], &v[child + 1]) < 0) ++child;
        if (cow_node_cmp(&v[root], &v[child]) >= 0) break;
        cow_node swap = v[root];v[root] = v[child];v[child] = swap;root = child;
    }
}
static void cow_sort(cow_node *v, size_t count)
{
    PGWT_REBUILD_SORT("life.cow", count, sizeof(*v), count ? 1 : 0, 0);
    bool ordered = true;
    for (size_t i = 1; i < count; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (cow_node_cmp(&v[i - 1], &v[i]) >= 0) { ordered = false;break; }
    }
    if (ordered || count < 2) return;
    for (size_t i = count / 2; i--;) cow_sift(v, i, count);
    for (size_t end = count; --end;) {
        cow_node swap = v[0];v[0] = v[end];v[end] = swap;cow_sift(v, 0, end);
    }
}
static uint64_t cow_build_nodes(cow_node *v, size_t begin, size_t end, uint64_t offset)
{
    if (begin == end) return 0;
    PGWT_LIFE_WORK(L_CONTROL, 1);
    size_t mid = begin + (end - begin) / 2;
    cow_node *node = &v[mid];
    node->left = cow_build_nodes(v, begin, mid, offset);
    node->right = cow_build_nodes(v, mid + 1, end, offset);
    node->count = end - begin;node->left_count = mid - begin;
    uint32_t lh = begin < mid ? v[begin + (mid - begin) / 2].height : 0;
    uint32_t rh = mid + 1 < end ? v[mid + 1 + (end - mid - 1) / 2].height : 0;
    node->height = (lh > rh ? lh : rh) + 1;
    node->maximum = node->e;
    if (begin < mid && v[begin + (mid - begin) / 2].maximum > node->maximum)
        node->maximum = v[begin + (mid - begin) / 2].maximum;
    if (mid + 1 < end && v[mid + 1 + (end - mid - 1) / 2].maximum > node->maximum)
        node->maximum = v[mid + 1 + (end - mid - 1) / 2].maximum;
    node->positive_maximum = node->s < node->e ? node->e : 0;
    if (begin < mid && v[begin + (mid - begin) / 2].positive_maximum > node->positive_maximum)
        node->positive_maximum = v[begin + (mid - begin) / 2].positive_maximum;
    if (mid + 1 < end && v[mid + 1 + (end - mid - 1) / 2].positive_maximum > node->positive_maximum)
        node->positive_maximum = v[mid + 1 + (end - mid - 1) / 2].positive_maximum;
    return offset + mid * sizeof(*v);
}
/* The capped build already owns this charged node array. Resolve raw-backed
 * keys as a merge against the ordinal tape, rather than doing a binary search
 * for each support/mask. The temporary flag never reaches the on-disk index.
 * Both the ordinal walk and its page I/O remain charged. */
static int cow_build_raw_keys(life_tape *t, unsigned tree, cow_node *nodes, size_t count)
{
    cow_sort(nodes, count);
    pgwt_waits_machine *m = t->waits;
    uint64_t at = 0;
    life_raw raw;
    bool have = false;
    for (size_t i = 0; i < count && (nodes[i].reserved & COW_RAW_KEY); ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        uint64_t ordinal = nodes[i].key[0];
        while (!have || raw.ordinal < ordinal) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            if (at == m->raw_count) return -3;
            uint64_t offset;
            LTRY(offset_at(0, at++, sizeof(raw), &offset));
            LTRY(file_read_at(&m->ordinals, offset, &raw, sizeof(raw)));
            PGWT_LIFE_WORK(L_RAW, 1);
            have = true;
        }
        if (raw.ordinal != ordinal) return -3;
        t->key_ordinal = raw.ordinal;t->key_sequence = raw.record.seq;
        t->key_kind = raw.record.kind;t->key_ready = true;
        pgwt_a_item item;
        memset(&item, 0, sizeof(item));
        item.tag = (pgwt_a_tag)cow_tag(tree);
        item.raw_ordinal = (pgwt_waits_optional){true, ordinal};
        if (item.tag == PGWT_A_SUPPORT) {
            item.value.support.s = nodes[i].s;item.value.support.e = nodes[i].e;
        } else {
            item.value.mask.s = nodes[i].s;item.value.mask.e = nodes[i].e;
        }
        LTRY(cow_key(t, &item, tree, nodes[i].key));
        nodes[i].reserved = tree;
    }
    return 0;
}
static int cow_build(life_tape *t)
{
    LTRY(file_open(&t->cow, &t->waits->config));
    LTRY(file_open(&t->updates, &t->waits->config));
    uint64_t reserved = 0;
    LTRY(file_write(&t->cow, &reserved, sizeof(reserved)));
    for (unsigned tree = 0; tree < COW_TREES; ++tree) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        unsigned tag = cow_tag(tree);
        uint64_t count = t->manifest.counts[tag];
        PGWT_REBUILD_PHASE("cow_build", tree, 1);
        if (!count) {
            PGWT_REBUILD_PHASE("cow_build", tree, 0);
            continue;
        }
        if (count > SIZE_MAX / sizeof(cow_node)) return -4;
        cow_node *nodes = NULL;
        LTRY(lalloc(t->data.memory, (size_t)count * sizeof(*nodes), (void **)&nodes));
        memset(nodes, 0, (size_t)count * sizeof(*nodes));
        int rc = 0;
        for (uint64_t i = 0; i < count && !rc; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            pgwt_a_item item;
            rc = tape_item(t, tag, i, &item);
            if (rc) break;
            bool raw_key = !rc && (tag == PGWT_A_SUPPORT || tag == PGWT_A_MASK) &&
                !item.observation_id.present;
            if (!rc && !raw_key) rc = cow_key(t, &item, tree, nodes[i].key);
            nodes[i].value = COW_BASE | (i + 1);
            nodes[i].weight = 1;
            nodes[i].reserved = tree;
            if (raw_key) {
                nodes[i].reserved |= COW_RAW_KEY;
                nodes[i].key[0] = item.raw_ordinal.value;
            }
            if (tag == PGWT_A_SUPPORT) { nodes[i].s = item.value.support.s;nodes[i].e = item.value.support.e; }
            else if (tag == PGWT_A_MASK) { nodes[i].s = item.value.mask.s;nodes[i].e = item.value.mask.e; }
            else if (tag == PGWT_A_SEGMENT) { nodes[i].s = item.value.segment.s;nodes[i].e = item.value.segment.e; }
        }
        if (!rc && (tag == PGWT_A_SUPPORT || tag == PGWT_A_MASK))
            rc = cow_build_raw_keys(t, tree, nodes, (size_t)count);
        if (!rc) {
            cow_sort(nodes, (size_t)count);
            uint64_t offset = t->cow.length;
            t->manifest.cow_begin[tree] = offset;
            t->manifest.cow_end[tree] = offset + count * sizeof(*nodes);
            t->roots[tree] = cow_build_nodes(nodes, 0, (size_t)count, offset);
            rc = file_seek(&t->cow, offset);
            if (!rc) rc = file_write(&t->cow, nodes, (size_t)count * sizeof(*nodes));
        }
        t->data.memory.release(t->data.memory.ctx, nodes, (size_t)count * sizeof(*nodes));
        PGWT_REBUILD_PHASE("cow_build", tree, 0);
        if (rc) return rc;
    }
    return file_flush(&t->cow);
}
#endif

static bool stamp_final(const pgwt_waits_machine *m, uint64_t stamp)
{
    if (m->cut.finished) return true;
    if (life_closed(m)) return stamp <= m->cut.b;
    return m->cut.h.present && stamp < m->cut.h.value;
}
static int hook4_contains(pgwt_waits_machine *m, uint64_t stamp, bool *found)
{
    uint64_t value;
    LTRY(node_find(machine_origin(m), m->hook4_root, stamp, &value, found));
    if (*found) return 0;
    m = machine_origin(m);
    uint64_t lo = 0, hi = m->hook4_count;
    *found = false;
    while (lo < hi) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        uint64_t mid = lo + (hi - lo) / 2, offset, value;
        LTRY(offset_at(0, mid, sizeof(value), &offset));
        PGWT_LIFE_WORK(L_SEEK, 1);
        LTRY(file_seek(&m->hook4, offset));
        LTRY(file_read(&m->hook4, &value, sizeof(value)));
        if (value == stamp) {
            *found = true;
            return 0;
        }
        if (value < stamp) lo = mid + 1;
        else hi = mid;
    }
    return 0;
}
static int horizon_pair_contains(life_tape *t, uint64_t begin, uint64_t end,
                                  uint64_t p, uint64_t s, bool *found)
{
    *found = false;
    while (begin < end) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        uint64_t mid = begin + (end - begin) / 2;
        pgwt_a_item item;
        LTRY(tape_item(t, PGWT_A_SNAPSHOT, mid, &item));
        uint64_t ip = item.value.snapshot.p, is = item.value.snapshot.s;
        if (ip == p && is == s) {
            *found = true;
            return 0;
        }
        if (ip < p || (ip == p && is < s)) begin = mid + 1;
        else end = mid;
    }
    return 0;
}
static int direct_record(pgwt_waits_machine *old, life_tape *a, const life_raw *raw,
                          uint64_t hb, uint64_t he, bool *violation)
{
    *violation = false;
    if (!old->cut.h.present) return 0;
    const pgwt_stream_record *r = &raw->record;
    uint64_t h = old->cut.h.value;
    if (r->ts < h) {
        bool exception = false;
        if (r->kind == 61) LTRY(hook4_contains(old, r->ts, &exception));
        if (!exception) *violation = true;
    }
    if (hb == he) return 0;
    bool first = false, second = false;
    uint64_t fp = 0, fs = 0, sp = 0, ss = 0;
    switch (r->kind) {
    case 20: case 22: case 53: case 54: case 62: case 63: case 66:
        first = r->ts == h;
        second = r->end == h;
        fp = r->pre0;
        fs = r->slp0;
        sp = r->pre1;
        ss = r->slp1;
        break;
    case 1: case 30: case 31: case 32: case 50: case 67:
        first = r->ts == h;
        fp = r->pre0;
        fs = r->slp0;
        break;
    case 68:
        first = (r->val == 1 || r->val == 2) && r->end == h;
        fp = r->pre0;
        fs = r->slp0;
        break;
    default:
        break;
    }
    if (first) {
        bool found;
        LTRY(horizon_pair_contains(a, hb, he, fp, fs, &found));
        if (!found) *violation = true;
    }
    if (second) {
        bool found;
        LTRY(horizon_pair_contains(a, hb, he, sp, ss, &found));
        if (!found) *violation = true;
    }
    return 0;
}
typedef struct {
    pgwt_waits_machine *machine;
    node_iterator future;
    uint64_t index;
    life_raw base,changed;
    bool have_base,have_changed,finished;
} raw_order_cursor;
static void raw_order_open(raw_order_cursor *c,pgwt_waits_machine *m)
{
    memset(c,0,sizeof(*c));c->machine=m;c->future.origin=machine_origin(m);c->future.next=m->ordinal_root;
}
static int raw_order_next(raw_order_cursor *c,life_raw *raw,bool *eof)
{
    pgwt_waits_machine *origin=machine_origin(c->machine);
    if (!c->have_base && c->index<origin->raw_count) {
        uint64_t offset;LTRY(offset_at(0,c->index++,sizeof(*raw),&offset));
        LTRY(file_seek(&origin->ordinals,offset));LTRY(file_read(&origin->ordinals,&c->base,sizeof(c->base)));
        PGWT_LIFE_WORK(L_RAW,1);c->have_base=true;
    }
    if (!c->have_changed && !c->finished) {
        life_node node;LTRY(node_next(&c->future,&node,&c->finished));
        if (!c->finished) {
            LTRY(file_seek(&origin->future_raw,node.value));LTRY(file_read(&origin->future_raw,&c->changed,sizeof(c->changed)));
            PGWT_LIFE_WORK(L_RAW,1);c->have_changed=true;
        }
    }
    *eof=!c->have_base && !c->have_changed;
    if (*eof) return 0;
    if (c->have_base && (!c->have_changed || c->base.ordinal<c->changed.ordinal)) {
        *raw=c->base;c->have_base=false;
    } else { *raw=c->changed;c->have_changed=false; }
    return 0;
}
static int compare_raw(pgwt_life *trusted, pgwt_life *candidate, pgwt_life_comparison *out)
{
    pgwt_waits_machine *old=trusted->waits,*now=candidate->waits;
    uint64_t hb=0,he=0;
    if (old->cut.h.present) {
        LTRY(index_lower(life_accounting(trusted),PGWT_A_SNAPSHOT,old->cut.h.value,false,false,&hb));
        LTRY(index_lower(life_accounting(trusted),PGWT_A_SNAPSHOT,old->cut.h.value,false,true,&he));
    }
    raw_order_cursor a,b;raw_order_open(&a,old);raw_order_open(&b,now);
    life_raw before,after;bool ae,be;
    LTRY(raw_order_next(&a,&before,&ae));LTRY(raw_order_next(&b,&after,&be));
    while (!be) {
        PGWT_LIFE_WORK(L_CONTROL,1);
        while (!ae && before.ordinal<after.ordinal) {
            PGWT_LIFE_WORK(L_CONTROL,1);out->identity_equal=out->preserved=false;
            LTRY(raw_order_next(&a,&before,&ae));
        }
        if (!ae && before.ordinal==after.ordinal) {
            if (memcmp(&before.record,&after.record,sizeof(before.record))) out->preserved=false;
            LTRY(raw_order_next(&a,&before,&ae));
        } else {
            bool violation;
            LTRY(direct_record(old,life_accounting(trusted),&after,hb,he,&violation));
            if (violation && (!out->first_direct_ordinal.present || after.ordinal<out->first_direct_ordinal.value))
                out->first_direct_ordinal=(pgwt_waits_optional){true,after.ordinal};
        }
        LTRY(raw_order_next(&b,&after,&be));
    }
    if (!ae) out->identity_equal=out->preserved=false;
    return 0;
}

typedef struct {
    const pgwt_life *life;
    uint64_t index;
    pgwt_a_item original;
    bool remainder;
    cow_reader reader;
} preservation_cursor;
typedef struct {
    uint64_t s, e;
    const char *class_name;
    pgwt_a_word word;
    bool final;
} preservation_cell;
static int preservation_next(preservation_cursor *c, preservation_cell *cell, bool *eof)
{
    const pgwt_waits_machine *m = c->life->waits;
    life_tape *t = life_accounting(c->life);
    if (!c->remainder) {
        if (c->index == t->manifest.counts[PGWT_A_SEGMENT]) {
            *eof = true;
            return 0;
        }
        LTRY(ordered_item(t, PGWT_A_SEGMENT, c->index++, &c->reader, &c->original));
    }
    *eof = false;
    uint64_t s = c->remainder ? m->cut.h.value : c->original.value.segment.s;
    uint64_t e = c->original.value.segment.e;
    c->remainder = false;
    if (!m->cut.finished && !life_closed(m) && m->cut.h.present && s < m->cut.h.value && m->cut.h.value < e) {
        e = m->cut.h.value;
        c->remainder = true;
    }
    cell->s = s;
    cell->e = e;
    cell->class_name = c->original.value.segment.row.class_name;
    cell->word = c->original.value.segment.row.word;
    bool pending = false;
    if (!m->cut.finished && !life_closed(m) && strcmp(cell->class_name, "uncovered")) {
        if (m->open_store_start.present && s >= m->open_store_start.value) pending = true;
        if (!m->cut.h.present || s >= m->cut.h.value) pending = true;
    }
    if (pending) {
        cell->class_name = "pending";
        cell->word = (pgwt_a_word){false, 0};
    }
    cell->final = m->cut.finished || life_closed(m) ||
        (!pending && m->cut.h.present && e <= m->cut.h.value);
    return 0;
}
static bool preserved_class(preservation_cell a, preservation_cell b)
{
    if (strcmp(a.class_name, b.class_name)) return false;
    if (strcmp(a.class_name, "named_wait")) return true;
    return a.word.known == b.word.known && (!a.word.known || a.word.value == b.word.value);
}
static bool scheduler_published(const pgwt_waits_machine *, const pgwt_a_item *);
static bool scheduler_equal(const pgwt_a_item *left, const pgwt_a_item *right)
{
    return right->value.segment.s == left->value.segment.s && right->value.segment.e == left->value.segment.e &&
        string_equal(right->value.segment.row.class_name, left->value.segment.row.class_name) &&
        (!left->value.segment.row.word.known || (right->value.segment.row.word.known &&
            right->value.segment.row.word.value == left->value.segment.row.word.value)) &&
        !right->value.segment.reasons && right->value.segment.cpu == left->value.segment.cpu &&
        right->value.segment.rq == left->value.segment.rq && right->value.segment.asleep == left->value.segment.asleep;
}
static int compare_partition(pgwt_life *old, pgwt_life *now, bool *preserved)
{
    preservation_cursor a, b;
    memset(&a, 0, sizeof(a));
    memset(&b, 0, sizeof(b));
    a.life = old;
    b.life = now;
    preservation_cell left, right;
    bool ae = false, be = false, have_right = false;
    for (;;) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        LTRY(preservation_next(&a, &left, &ae));
        if (ae) break;
        if (!left.final) continue;
        uint64_t position = left.s;
        while (position < left.e) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            if (!have_right) {
                LTRY(preservation_next(&b, &right, &be));
                have_right = !be;
            }
            if (be) {
                *preserved = false;
                break;
            }
            if (right.e <= position) {
                have_right = false;
                continue;
            }
            if (right.s > position) {
                *preserved = false;
                position = right.s < left.e ? right.s : left.e;
                continue;
            }
            if (!preserved_class(left, right)) *preserved = false;
            /* Scheduler preservation requires the whole original segment,
             * while class preservation uses the union of both partitions.
             * Check both here, with no second full segment traversal. */
            if (position == left.s && scheduler_published(old->waits, &a.original) &&
                (!scheduler_published(now->waits, &b.original) || !scheduler_equal(&a.original, &b.original)))
                *preserved = false;
            position = right.e < left.e ? right.e : left.e;
            if (position == right.e) have_right = false;
        }
    }
    return 0;
}
static int count_view(life_tape *t, uint64_t index, life_index *value)
{
    if (t->cow_active) return cow_count_view(t, index, value);
    life_file *file = &tape_physical(t)->indexes;
    uint64_t offset;
    LTRY(offset_at(t->manifest.count_view_begin, index, sizeof(*value), &offset));
    LTRY(file_seek(file, offset));
    LTRY(file_read(file, value, sizeof(*value)));
    if (t->base && value->id < sizeof(life_words) / sizeof(*life_words) &&
        !strcmp(life_words[value->id], "open_at_stop")) value->e = t->view_cut.W;
    PGWT_LIFE_WORK(L_DATA, 1);
    return 0;
}
static int ordered_count(life_tape *t,uint64_t index,cow_reader *reader,life_index *value)
{
    if (!t->cow_active) return count_view(t,index,value);
    pgwt_a_item item;LTRY(ordered_item(t,COW_COUNT,index,reader,&item));
    uint32_t category;LTRY(word_code(item.value.count.category,&category));
    *value=(life_index){item.observation_id.value,item.value.count.stamp,category,
        item.value.count.word.value | ((uint64_t)item.value.count.word.known<<32)};
    return 0;
}
static int compare_counts(pgwt_life *old, pgwt_life *now, bool *preserved)
{
    life_tape *a = life_accounting(old), *b = life_accounting(now);
    uint64_t bi = 0;
    cow_reader ar={0},br={0};
    life_index right;
    bool have_right = false;
    for (uint64_t ai = 0; ai < a->manifest.count_view_count; ++ai) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        life_index left;
        LTRY(ordered_count(a, ai, &ar, &left));
        if (left.e > old->waits->cut.b || !stamp_final(old->waits, left.e)) continue;
        if (!old->waits->cut.finished && !strcmp(life_words[left.id], "open_at_stop")) continue;
        while (!have_right || right.s < left.s) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            if (bi == b->manifest.count_view_count) {
                have_right = false;
                break;
            }
            LTRY(ordered_count(b, bi++, &br, &right));
            have_right = true;
        }
        if (!have_right || right.s != left.s || right.e != left.e || right.id != left.id || right.maximum != left.maximum) {
            *preserved = false;
        }
    }
    return 0;
}
static bool string_equal(const char *a, const char *b)
{
    return a == b || (a && b && !strcmp(a, b));
}
static bool endpoint_facts_equal(const pgwt_waits_machine *m, const pgwt_waits_observation *old,
                                 const pgwt_waits_observation *now)
{
    pgwt_waits_optional left[] = {old->start, old->end, old->end_upper};
    pgwt_waits_optional right[] = {now->start, now->end, now->end_upper};
    for (unsigned i = 0; i < 3; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (left[i].present && stamp_final(m, left[i].value) && !option_equal(left[i], right[i])) return false;
    }
    if (old->duration_ns.present && old->start.present && old->end.present &&
        stamp_final(m, old->start.value) && stamp_final(m, old->end.value) &&
        !option_equal(old->duration_ns, now->duration_ns)) return false;
    return true;
}
static int annotations_equal(const pgwt_waits_observation *a, const pgwt_waits_observation *b, bool *equal)
{
    *equal = a->episode == b->episode && a->note_count == b->note_count &&
        a->source_seqs.count == b->source_seqs.count;
    if (a->note_count == b->note_count) {
        for (size_t i = 0; i < a->note_count; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            if (!string_equal(a->notes[i], b->notes[i])) *equal = false;
        }
    }
    if (a->source_seqs.count == b->source_seqs.count) {
        uint32_t av[256], bv[256];
        for (uint64_t at = 0; at < a->source_seqs.count;) {
            size_t an = 0, bn = 0;
            LTRY(a->source_seqs.read(a->source_seqs.ctx, at, av, 256, &an));
            LTRY(b->source_seqs.read(b->source_seqs.ctx, at, bv, 256, &bn));
            if (!an || an > 256 || an > a->source_seqs.count - at || !bn || bn > 256 || bn > b->source_seqs.count - at) return -3;
            size_t n = an < bn ? an : bn;
            PGWT_LIFE_WORK(L_CONTROL, n);
            if (memcmp(av, bv, n * sizeof(*av))) *equal = false;
            at += n;
        }
    }
    return 0;
}
static int compare_observations(pgwt_life *old, pgwt_life *now, bool *preserved)
{
    life_tape *a = life_accounting(old), *b = life_accounting(now);
    uint64_t bi = 0;
    cow_reader ar={0},br={0};
    pgwt_a_item right;
    bool have_right = false;
    for (uint64_t ai = 0; ai < a->manifest.counts[PGWT_A_OBSERVATION]; ++ai) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        pgwt_a_item left;
        LTRY(ordered_item(a, PGWT_A_OBSERVATION, ai, &ar, &left));
        const pgwt_waits_observation *lo = &left.value.observation;
        while (!have_right || right.value.observation.id < lo->id) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            if (bi == b->manifest.counts[PGWT_A_OBSERVATION]) {
                have_right = false;
                break;
            }
            LTRY(ordered_item(b, PGWT_A_OBSERVATION, bi++, &br, &right));
            have_right = true;
        }
        pgwt_waits_observation absent;
        memset(&absent, 0, sizeof(absent));
        const pgwt_waits_observation *ro = have_right && right.value.observation.id == lo->id ? &right.value.observation : &absent;
        if (!endpoint_facts_equal(old->waits, lo, ro)) *preserved = false;
        if (old->waits->cut.finished || life_closed(old->waits)) {
            if (ro == &absent) *preserved = false;
            else {
                bool equal;
                LTRY(annotations_equal(lo, ro, &equal));
                if (!equal) *preserved = false;
            }
        }
    }
    return 0;
}
static bool scheduler_published(const pgwt_waits_machine *m, const pgwt_a_item *item)
{
    if (item->value.segment.reasons) return false;
    if (m->cut.finished) return true;
    if (!m->cut.Sc.present || item->value.segment.e >= m->cut.Sc.value) return false;
    if (life_closed(m)) return true;
    if (!m->cut.h.present || item->value.segment.e >= m->cut.h.value) return false;
    return !m->open_store_start.present || item->value.segment.e <= m->open_store_start.value;
}
/* Shared session files give immutable node addresses meaning across
 * generations. A lookup can recognize a whole unchanged subtree even when
 * rotations moved its parent. Changed partition cells still use the union
 * of both generations' boundaries, without restricting a query window. */
static int node_location(pgwt_waits_machine *origin, uint64_t root, uint64_t key,
                         uint64_t *location, life_node *node)
{
    *location=0;
    while (root) {
        PGWT_LIFE_WORK(L_CONTROL,1);LTRY(node_read(origin,root,node));
        if (key==node->key) { *location=root;return 0; }
        root=key<node->key ? node->left:node->right;
    }
    return 0;
}
static int cow_location(life_tape *t, unsigned tag, const uint64_t key[4],
                        uint64_t *location, cow_node *node)
{
    uint64_t root=t->roots[tag];*location=0;
    while (root) {
        PGWT_LIFE_WORK(L_CONTROL,1);LTRY(cow_read(t,root,node));
        int order=cow_cmp(key,node->key);
        if (!order) { *location=root;return 0; }
        root=order<0 ? node->left:node->right;
    }
    return 0;
}
static int compare_raw_blocks(pgwt_life *old, pgwt_life *now, uint64_t root,
                               uint64_t hb, uint64_t he, uint64_t *matched,
                               pgwt_life_comparison *result)
{
    PGWT_LIFE_WORK(L_CONTROL,1);
    if (!root) return 0;
    pgwt_waits_machine *origin=machine_origin(now->waits);
    life_node node,other;uint64_t location;
    LTRY(node_read(origin,root,&node));
    LTRY(node_location(origin,old->waits->raw_root,node.key,&location,&other));
    if (location==root) { *matched+=node.count;return 0; }
    LTRY(compare_raw_blocks(old,now,node.left,hb,he,matched,result));
    life_raw raw,previous;bool found;
    LTRY(file_seek(&origin->future_raw,node.value));
    LTRY(file_read(&origin->future_raw,&raw,sizeof(raw)));PGWT_LIFE_WORK(L_RAW,1);
    LTRY(raw_by_ordinal(old->waits,raw.ordinal,&previous,&found));
    if (found) {
        ++*matched;
        if (memcmp(&raw.record,&previous.record,sizeof(raw.record))) result->preserved=false;
    } else {
        bool violation;
        LTRY(direct_record(old->waits,life_accounting(old),&raw,hb,he,&violation));
        if (violation && (!result->first_direct_ordinal.present || raw.ordinal<result->first_direct_ordinal.value))
            result->first_direct_ordinal=(pgwt_waits_optional){true,raw.ordinal};
    }
    return compare_raw_blocks(old,now,node.right,hb,he,matched,result);
}
static int compare_one_segment(pgwt_life *old, pgwt_life *now, const cow_node *node, bool *preserved)
{
    life_tape *a=life_accounting(old), *b=life_accounting(now);
    pgwt_a_item item;LTRY(cow_decode(a,PGWT_A_SEGMENT,node,&item));
    uint64_t rank;bool found;cow_node located;
    LTRY(cow_find_rank(a,PGWT_A_SEGMENT,node->key,&located,&rank,&found));
    if (!found) return -3;
    preservation_cursor left={0},right={0};left.life=old;left.index=rank;right.life=now;
    LTRY(index_lower(b,PGWT_A_SEGMENT,item.value.segment.s,true,true,&right.index));
    preservation_cell lc,rc;bool le=false,re=false,have_right=false;
    do {
        LTRY(preservation_next(&left,&lc,&le));if (le) return -3;
        if (!lc.final) continue;
        uint64_t position=lc.s;
        while (position<lc.e) {
            PGWT_LIFE_WORK(L_CONTROL,1);
            if (!have_right) { LTRY(preservation_next(&right,&rc,&re));have_right=!re; }
            if (re) { *preserved=false;break; }
            if (rc.e<=position) { have_right=false;continue; }
            if (rc.s>position) { *preserved=false;position=rc.s<lc.e ? rc.s:lc.e;continue; }
            if (!preserved_class(lc,rc)) *preserved=false;
            position=rc.e<lc.e ? rc.e:lc.e;
            if (position==rc.e) have_right=false;
        }
    } while (left.remainder);
    if (scheduler_published(old->waits,&item)) {
        cow_node other;bool present;LTRY(cow_find(b,PGWT_A_SEGMENT,node->key,&other,&present));
        if (!present) *preserved=false;
        else {
            pgwt_a_item candidate;LTRY(cow_decode(b,PGWT_A_SEGMENT,&other,&candidate));
            if (candidate.value.segment.s!=item.value.segment.s || candidate.value.segment.e!=item.value.segment.e ||
                !string_equal(candidate.value.segment.row.class_name,item.value.segment.row.class_name) ||
                (item.value.segment.row.word.known && (!candidate.value.segment.row.word.known ||
                    candidate.value.segment.row.word.value!=item.value.segment.row.word.value)) ||
                candidate.value.segment.reasons || candidate.value.segment.cpu!=item.value.segment.cpu ||
                candidate.value.segment.rq!=item.value.segment.rq || candidate.value.segment.asleep!=item.value.segment.asleep)
                *preserved=false;
        }
    }
    return 0;
}
static int compare_one_count(pgwt_life *old, pgwt_life *now, const cow_node *node, bool *preserved)
{
    pgwt_a_item item;LTRY(cow_decode(life_accounting(old),PGWT_A_COUNT,node,&item));
    if (item.value.count.stamp>old->waits->cut.b || !stamp_final(old->waits,item.value.count.stamp) ||
        !strcmp(item.value.count.category,"open_at_stop")) return 0;
    cow_node other;bool found;
    LTRY(cow_find(life_accounting(now),PGWT_A_COUNT,node->key,&other,&found));
    if (!found) { *preserved=false;return 0; }
    pgwt_a_item candidate;LTRY(cow_decode(life_accounting(now),PGWT_A_COUNT,&other,&candidate));
    if (candidate.value.count.stamp!=item.value.count.stamp ||
        !string_equal(candidate.value.count.category,item.value.count.category) ||
        candidate.value.count.word.known!=item.value.count.word.known ||
        candidate.value.count.word.value!=item.value.count.word.value) *preserved=false;
    return 0;
}
static int compare_a_blocks(pgwt_life *old, pgwt_life *now, unsigned tag, uint64_t root, bool *preserved)
{
    PGWT_LIFE_WORK(L_CONTROL,1);
    if (!root) return 0;
    life_tape *a=life_accounting(old), *b=life_accounting(now);
    cow_node node,other;uint64_t location;
    LTRY(cow_read(a,root,&node));LTRY(cow_location(b,tag,node.key,&location,&other));
    if (location==root) return 0;
    LTRY(compare_a_blocks(old,now,tag,node.left,preserved));
    if (!location || node.value!=other.value) {
        if (tag==PGWT_A_SEGMENT) LTRY(compare_one_segment(old,now,&node,preserved));
        else LTRY(compare_one_count(old,now,&node,preserved));
    }
    return compare_a_blocks(old,now,tag,node.right,preserved);
}
static int get_observation(pgwt_waits_machine *, uint64_t, pgwt_waits_observation *, const char **, uint64_t *);
static int compare_one_observation(pgwt_life *old, pgwt_life *now, uint64_t id, bool *preserved)
{
    uint64_t key[4]={id,0,0,0};cow_node node;bool before,after;
    LTRY(cow_find(life_accounting(old),PGWT_A_OBSERVATION,key,&node,&before));
    if (!before) return 0;
    LTRY(cow_find(life_accounting(now),PGWT_A_OBSERVATION,key,&node,&after));
    pgwt_waits_observation a,b;const char *an[LIFE_NOTES],*bn[LIFE_NOTES];uint64_t root;
    LTRY(get_observation(old->waits,id,&a,an,&root));memset(&b,0,sizeof(b));
    if (after) LTRY(get_observation(now->waits,id,&b,bn,&root));
    if (!endpoint_facts_equal(old->waits,&a,&b)) *preserved=false;
    return 0;
}
static int compare_observation_blocks(pgwt_life *old, pgwt_life *now, uint64_t root, bool reverse, bool *preserved)
{
    PGWT_LIFE_WORK(L_CONTROL,1);
    if (!root) return 0;
    pgwt_waits_machine *origin=machine_origin(old->waits);
    life_node node,other;uint64_t location;
    LTRY(node_read(origin,root,&node));
    LTRY(node_location(origin,reverse ? now->waits->observation_root:old->waits->observation_root,
                       node.key,&location,&other));
    if (location==root) return 0;
    LTRY(compare_observation_blocks(old,now,node.left,reverse,preserved));
    if ((!reverse && (!location || node.value!=other.value)) || (reverse && !location))
        LTRY(compare_one_observation(old,now,node.key,preserved));
    return compare_observation_blocks(old,now,node.right,reverse,preserved);
}
static bool shared_comparison_context(const pgwt_life *old, const pgwt_life *now)
{
    const pgwt_waits_machine *a=old->waits,*b=now->waits;
    const pgwt_life *aroot=old->origin ? old->origin:old;
    const pgwt_life *broot=now->origin ? now->origin:now;
    /* A newly selected exit is at/after the old cut. It adds finality and
     * cannot retract an old final class, count, endpoint or scheduler split.
     * Changed fragments still traverse the ordinary changed-block checks;
     * conflicts have already taken W R19's B route. */
    bool added_exit=!a->cut.exit_stamp.present && b->cut.exit_stamp.present &&
        b->cut.exit_stamp.value>=a->cut.W && b->cut.exit_stamp.value<=b->cut.W;
    if (aroot!=broot || (old->accounting.base && !old->accounting.cow_active) ||
        (now->accounting.base && !now->accounting.cow_active) ||
        a->cut.finished || b->cut.finished || life_closed(a) || (life_closed(b) && !added_exit) || b->cut.W<a->cut.W ||
        (!option_equal(a->cut.exit_stamp,b->cut.exit_stamp) && !added_exit) ||
        (a->cut.h.present && (!b->cut.h.present || b->cut.h.value<a->cut.h.value)) ||
        (a->cut.Sc.present && (!b->cut.Sc.present || b->cut.Sc.value<a->cut.Sc.value))) return false;
    if (b->open_store_start.present &&
        !(a->open_store_start.present && b->open_store_start.value>=a->open_store_start.value) &&
        !(a->cut.h.present && b->open_store_start.value>=a->cut.h.value)) return false;
    return true;
}
static int compare_shared_blocks(pgwt_life *old, pgwt_life *now, pgwt_life_comparison *result)
{
    uint64_t hb=0,he=0,matched=machine_origin(old->waits)->raw_count;
    if (old->waits->cut.h.present) {
        LTRY(index_lower(life_accounting(old),PGWT_A_SNAPSHOT,old->waits->cut.h.value,false,false,&hb));
        LTRY(index_lower(life_accounting(old),PGWT_A_SNAPSHOT,old->waits->cut.h.value,false,true,&he));
    }
    LTRY(compare_raw_blocks(old,now,now->waits->raw_root,hb,he,&matched,result));
    if (matched!=old->waits->raw_count) result->identity_equal=result->preserved=false;
    LTRY(compare_a_blocks(old,now,PGWT_A_SEGMENT,life_accounting(old)->roots[PGWT_A_SEGMENT],&result->preserved));
    LTRY(compare_a_blocks(old,now,PGWT_A_COUNT,life_accounting(old)->roots[PGWT_A_COUNT],&result->preserved));
    LTRY(compare_observation_blocks(old,now,now->waits->observation_root,false,&result->preserved));
    return compare_observation_blocks(old,now,old->waits->observation_root,true,&result->preserved);
}
static int life_compare_inner(const pgwt_life *trusted, const pgwt_life *candidate,
                               pgwt_life_comparison *out, bool audit)
{
    if (!out) return -4;
    memset(out, 0, sizeof(*out));
    if (!trusted || !candidate) return -4;
    const pgwt_waits_input *a = &trusted->waits->input, *b = &candidate->waits->input;
    pgwt_life_comparison result = {true, true, {false, 0}};
    result.identity_equal = a->source_token == b->source_token && a->pid == b->pid && a->lifetime_index == b->lifetime_index &&
        a->has_lifetime == b->has_lifetime && a->upstream == b->upstream;
    if (!result.identity_equal) {
        result.preserved = false;
        *out = result;
        return 0;
    }
    if (trusted == candidate) {
        *out = result;
        return 0;
    }
    PGWT_LIFE_WORK(L_CONTROL, 1);
    const pgwt_life *aroot = trusted->origin ? trusted->origin : trusted;
    const pgwt_life *broot = candidate->origin ? candidate->origin : candidate;
    const pgwt_waits_machine *am = trusted->waits, *bm = candidate->waits;
    /* A shared immutable input with fixed h and exit changes only the
     * synthetic trailing boundary. No previously final interval/count/fact
     * or published whole scheduler segment reaches that boundary. Advancing
     * Sc adds eligibility; it cannot retract an old triple. */
    if (!audit && aroot == broot && am->raw_count == bm->raw_count &&
        am->raw_root == bm->raw_root && am->observation_root == bm->observation_root &&
        !am->cut.finished && !bm->cut.finished && bm->cut.W >= am->cut.W &&
        option_equal(am->cut.h, bm->cut.h) && option_equal(am->cut.exit_stamp, bm->cut.exit_stamp) &&
        life_closed(am) == life_closed(bm) &&
        (!am->cut.Sc.present || (bm->cut.Sc.present && bm->cut.Sc.value >= am->cut.Sc.value))) {
        *out = result;
        return 0;
    }
    pgwt_life *old = (pgwt_life *)trusted, *now = (pgwt_life *)candidate;
    if (!audit && shared_comparison_context(trusted,candidate)) {
        LTRY(compare_shared_blocks(old,now,&result));*out=result;return 0;
    }
    LTRY(compare_raw(old, now, &result));
    LTRY(compare_partition(old, now, &result.preserved));
    LTRY(compare_counts(old, now, &result.preserved));
    LTRY(compare_observations(old, now, &result.preserved));
    *out = result;
    return 0;
}
int pgwt_life_compare(const pgwt_life *trusted, const pgwt_life *candidate, pgwt_life_comparison *out)
{
    return life_compare_inner(trusted, candidate, out, false);
}
/* Private qualification entry: never chooses a preservation witness. */
int pgwt_life_compare_audit(const pgwt_life *trusted, const pgwt_life *candidate, pgwt_life_comparison *out)
{
    return life_compare_inner(trusted, candidate, out, true);
}

/* W resume's private append log. The base's source/observation tapes are never
 * overwritten. A root owns exactly its reachable immutable replacements. */
static int future_observation(pgwt_waits_machine *m, const pgwt_waits_observation *o, uint64_t source_root)
{
    pgwt_waits_machine *origin = machine_origin(m);
    uint64_t rank = 0, prior;
    bool found;
    LTRY(node_find(origin, m->observation_root, o->id, &prior, &found));
    if (o->id > origin->positive_count) {
        if (!found) {
            if (m->observation_count == UINT64_MAX) return -4;
            rank = m->observation_count++;
            LTRY(node_insert(origin, m->observation_ranks, rank, o->id, &m->observation_ranks));
            LTRY(node_insert(origin, m->qid_ranks, o->id, rank, &m->qid_ranks));
        } else {
            LTRY(node_find(origin, m->qid_ranks, o->id, &rank, &found));
            if (!found) return -3;
        }
    } else LTRY(index_lower(&origin->observations, PGWT_A_OBSERVATION, o->id, false, false, &rank));
    life_disk_item d;
    memset(&d, 0, sizeof(d));
    d.item.tag = PGWT_A_OBSERVATION;
    d.item.id = rank;
    d.item.observation_id = (pgwt_waits_optional){true, o->id};
    d.item.value.observation = *o;
    d.source_offset = source_root;
    const char *strings[] = {o->kind, o->word_status, o->timing_source, o->call_family,
                            o->start_status, o->end_status, o->ownership};
    for (unsigned i = 0; i < 7; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        LTRY(disk_word_code(strings[i], &d.strings[i]));
    }
    if (o->note_count > LIFE_NOTES) return -4;
    for (size_t i = 0; i < o->note_count; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        LTRY(disk_word_code(o->notes[i], &d.strings[7 + i]));
    }
    pgwt_waits_observation *copy = &d.item.value.observation;
    copy->kind = copy->word_status = copy->timing_source = copy->call_family = NULL;
    copy->start_status = copy->end_status = copy->ownership = NULL;
    copy->notes = NULL;
    copy->source_seqs.ctx = NULL;
    copy->source_seqs.read = NULL;
    uint64_t offset = origin->future_observations.length;
    LTRY(file_seek(&origin->future_observations, offset));
    LTRY(file_write(&origin->future_observations, &d, sizeof(d)));
    LTRY(node_insert(origin, m->observation_root, o->id, offset, &m->observation_root));
    return node_insert(origin, m->change_root, o->id, offset, &m->change_root);
}
static int future_read_observation(pgwt_waits_machine *origin, uint64_t offset, uint64_t id,
                                     pgwt_waits_observation *out, const char **notes, uint64_t *source_root)
{
    life_disk_item d;
    LTRY(file_read_at(&origin->future_observations, offset, &d, sizeof(d)));
    PGWT_LIFE_WORK(L_OBSERVATION, 1);
    if (d.item.tag != PGWT_A_OBSERVATION || d.item.value.observation.id != id) return -3;
    *out = d.item.value.observation;
    if (out->note_count > LIFE_NOTES) return -3;
    LTRY(disk_codes_valid(d.strings, 7 + (unsigned)out->note_count));
    out->kind = life_words[d.strings[0]];
    out->word_status = life_words[d.strings[1]];
    out->timing_source = life_words[d.strings[2]];
    out->call_family = life_words[d.strings[3]];
    out->start_status = life_words[d.strings[4]];
    out->end_status = life_words[d.strings[5]];
    out->ownership = life_words[d.strings[6]];
    for (size_t i = 0; i < out->note_count; ++i) notes[i] = life_words[d.strings[7 + i]];
    out->notes = notes;
    *source_root = d.source_offset;
    return 0;
}

static int get_observation(pgwt_waits_machine *m, uint64_t id, pgwt_waits_observation *out,
                            const char **notes, uint64_t *source_root)
{
    pgwt_waits_machine *origin = machine_origin(m);
    uint64_t offset;
    bool found;
    LTRY(node_find(origin, m->observation_root, id, &offset, &found));
    if (!found) {
        uint64_t position;
        LTRY(index_lower(&origin->observations, PGWT_A_OBSERVATION, id, false, false, &position));
        if (position == origin->observations.manifest.counts[PGWT_A_OBSERVATION]) return -3;
        pgwt_a_item item;
        LTRY(tape_item(&origin->observations, PGWT_A_OBSERVATION, position, &item));
        if (item.value.observation.id != id) return -3;
        *out = item.value.observation;
        for (size_t i = 0; i < out->note_count; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            notes[i] = out->notes[i];
        }
        out->notes = notes;
        return machine_base_root(origin, position, source_root);
    }
    return future_read_observation(origin, offset, id, out, notes, source_root);
}

static int raw_by_sequence(pgwt_waits_machine *m, uint32_t sequence, life_raw *raw)
{
    pgwt_waits_machine *origin = machine_origin(m);
    uint64_t index = 0, offset;
    bool found = false;
    if (m->origin) LTRY(node_find(origin, m->sequence_root, sequence, &index, &found));
    if (!found) {
        if (!sequence || sequence > origin->positive_count) return -3;
        LTRY(offset_at(0, sequence - 1, sizeof(index), &offset));
        LTRY(file_seek(&origin->sequence, offset));
        LTRY(file_read(&origin->sequence, &index, sizeof(index)));
    }
    if (index < origin->raw_count) {
        LTRY(offset_at(sizeof(life_raw_manifest), index, sizeof(*raw), &offset));
        LTRY(file_seek(&origin->raw, offset));
        LTRY(file_read(&origin->raw, raw, sizeof(*raw)));
    } else {
        LTRY(node_find(origin, m->raw_root, index, &offset, &found));
        if (!found) return -3;
        LTRY(file_seek(&origin->future_raw, offset));
        LTRY(file_read(&origin->future_raw, raw, sizeof(*raw)));
    }
    PGWT_LIFE_WORK(L_RAW, 1);
    return raw->record.seq == sequence ? 0 : -3;
}
static int raw_by_ordinal(pgwt_waits_machine *m, uint64_t ordinal, life_raw *raw, bool *found)
{
    pgwt_waits_machine *origin = machine_origin(m);
    uint64_t offset = 0; /* Silence GCC's false positive across node_find's found guard. */
    LTRY(node_find(origin, m->ordinal_root, ordinal, &offset, found));
    if (*found) {
        LTRY(file_seek(&origin->future_raw, offset));
        LTRY(file_read(&origin->future_raw, raw, sizeof(*raw)));
    } else {
        uint64_t lo = 0, hi = origin->raw_count;
        while (lo < hi) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            uint64_t mid = lo + (hi - lo) / 2;
            LTRY(offset_at(0, mid, sizeof(*raw), &offset));
            LTRY(file_seek(&origin->ordinals, offset));
            LTRY(file_read(&origin->ordinals, raw, sizeof(*raw)));
            if (raw->ordinal == ordinal) { *found = true;break; }
            if (raw->ordinal < ordinal) lo = mid + 1;
            else hi = mid;
        }
    }
    PGWT_LIFE_WORK(L_RAW, 1);
    return 0;
}
static int cow_key(life_tape *t, const pgwt_a_item *item, unsigned tree, uint64_t key[4])
{
    memset(key, 0, 4 * sizeof(*key));
    PGWT_LIFE_WORK(L_CONTROL, 1);
    switch (item->tag) {
    case PGWT_A_LIFE: break;
    case PGWT_A_OBSERVATION: key[0] = item->value.observation.id;break;
    case PGWT_A_SUPPORT: case PGWT_A_MASK: {
        if (item->observation_id.present) key[1] = item->observation_id.value;
        else {
            /* A replacement constructs both its identity and spatial keys,
             * often several times. Raw ordinals name immutable input within
             * this generation; one charged lookaside avoids repeating the
             * same raw-index walk. New generations start with an empty cache. */
            if (!t->key_ready || t->key_ordinal != item->raw_ordinal.value) {
                life_raw raw;
                bool found;
                LTRY(raw_by_ordinal(t->waits, item->raw_ordinal.value, &raw, &found));
                if (!found) return -3;
                t->key_ordinal = raw.ordinal;t->key_sequence = raw.record.seq;
                t->key_kind = raw.record.kind;t->key_ready = true;
            }
            key[0] = item->tag == PGWT_A_SUPPORT ? (t->key_kind == 67 ? 2 : 1) :
                (t->key_kind == 60 ? 1 : 0);
            key[1] = t->key_sequence;
            key[2] = t->key_ordinal;
        }
        if (tree == COW_SUPPORT || tree == COW_MASK) {
            uint64_t group = key[0], id = key[1], ordinal = key[2];
            key[0] = item->tag == PGWT_A_SUPPORT ? item->value.support.s : item->value.mask.s;
            key[1] = group;
            key[2] = id;
            key[3] = ordinal;
        }
        break;
    }
    case PGWT_A_BOUNDARY: key[0] = item->value.boundary.stamp;break;
    case PGWT_A_SNAPSHOT:
        key[0] = item->value.snapshot.stamp;key[1] = item->value.snapshot.p;key[2] = item->value.snapshot.s;
        break;
    case PGWT_A_SEGMENT: key[0] = item->value.segment.s;break;
    case PGWT_A_COUNT:
        key[0] = tree == COW_COUNT ? item->observation_id.value : item->value.count.stamp;
        key[1] = tree == COW_COUNT ? item->value.count.stamp : item->observation_id.value;
        break;
    case PGWT_A_ROW: {
        static const char *const classes[] = {"named_wait", "unclassified_kernel_call", "ownership_not_established", "outside_wait", "uncovered"};
        static const char *const causes[] = {NULL, "end_bounded", "end_unobserved", "open_at_stop", "ownership_conflict", "start_unknown"};
        unsigned i;
        for (i = 0; i < 5; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            if (!strcmp(item->value.row.class_name, classes[i])) break;
        }
        if (i == 5) return -4;
        key[0] = i;
        for (i = 0; i < 6; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            if (string_equal(item->value.row.cause, causes[i])) break;
        }
        if (i == 6) return -4;
        key[1] = i;key[2] = item->value.row.word.known;key[3] = item->value.row.word.value;
        break;
    }
    case PGWT_A_QUALIFICATION: {
        uint32_t code;
        LTRY(word_code(item->value.qualification, &code));key[0] = code;
        break;
    }
    }
    return 0;
}
static int cow_graph_read(void *ctx, uint64_t index, uint32_t *out, size_t capacity, size_t *got)
{
    life_tape *t = ctx;
    if (!got || index > t->graph_count || (capacity && !out)) return -4;
    *got = 0;
    if (!index) {
        memset(&t->graph_cursor, 0, sizeof(t->graph_cursor));
        t->graph_cursor.origin = machine_origin(t->waits);
        t->graph_cursor.next = t->graph_root;
        t->graph_index = 0;t->graph_ready = true;
    }
    if (!t->graph_ready || index != t->graph_index) {
        graph_sources source = {machine_origin(t->waits), t->graph_root, t->graph_count};
        return graph_read(&source, index, out, capacity, got);
    }
    if (t->graph_count - index < capacity) capacity = (size_t)(t->graph_count - index);
    while (*got < capacity) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        life_node node;bool eof;
        LTRY(node_next(&t->graph_cursor, &node, &eof));
        if (eof || node.key > UINT32_MAX) return -3;
        out[(*got)++] = (uint32_t)node.key;
        ++t->graph_index;
        PGWT_LIFE_WORK(L_SOURCE, 1);
    }
    return 0;
}
static int cow_a_observation(life_tape *t, uint64_t id, uint64_t hint, pgwt_a_item *item)
{
    memset(item, 0, sizeof(*item));
    item->tag = PGWT_A_OBSERVATION;
    item->observation_id = (pgwt_waits_optional){true, id};
    if (!hint || (hint & COW_BASE)) return -3;
    LTRY(future_read_observation(machine_origin(t->waits), hint - 1, id,
        &item->value.observation, t->notes, &t->graph_root));
    t->graph_count = item->value.observation.source_seqs.count;
    t->graph_ready = false;
    item->value.observation.source_seqs.ctx = t;
    item->value.observation.source_seqs.read = cow_graph_read;
    return 0;
}
static int cow_index(life_tape *t, unsigned tag, uint64_t position, life_index *entry)
{
    cow_node node;
    LTRY(cow_select(t, tag, position, &node));
    *entry = (life_index){node.s, node.e, position, node.maximum};
    if (tag == PGWT_A_BOUNDARY || tag == PGWT_A_SNAPSHOT || tag == PGWT_A_OBSERVATION || tag == PGWT_A_COUNT)
        entry->s = entry->e = node.key[0];
    return 0;
}
static int cow_row_change(life_tape *t, pgwt_a_row row, bool insert)
{
    pgwt_a_item item;
    memset(&item, 0, sizeof(item));item.tag = PGWT_A_ROW;item.value.row = row;
    uint64_t key[4];
    LTRY(cow_key(t, &item, PGWT_A_ROW, key));
    cow_node node;
    bool found;
    LTRY(cow_find(t, PGWT_A_ROW, key, &node, &found));
    uint64_t weight = found ? node.weight : 0;
    if ((insert && weight == UINT64_MAX) || (!insert && !weight)) return -4;
    weight = insert ? weight + 1 : weight - 1;
    if (found) {
        /* The catalog payload is immutable; only its reference multiplicity
         * changes. Reuse its key and payload instead of encoding and finding
         * the same row again. Removing its last reference removes one key. */
        node.weight = weight;
        LTRY(cow_change(t, t->roots[PGWT_A_ROW], &node, !weight, &t->roots[PGWT_A_ROW]));
        if (!weight) {
            if (!t->manifest.counts[PGWT_A_ROW]) return -3;
            --t->manifest.counts[PGWT_A_ROW];
        }
        return 0;
    }
    return cow_set(t, PGWT_A_ROW, &item, weight, !weight);
}
static int cow_catalog_item(life_tape *t, const pgwt_a_item *item, bool insert)
{
    if (item->tag == PGWT_A_SUPPORT && item->observation_id.present && item->value.support.word.known)
        return cow_row_change(t, (pgwt_a_row){"named_wait", NULL, item->value.support.word}, insert);
    if (item->tag == PGWT_A_SEGMENT && item->value.segment.row.cause)
        return cow_row_change(t, item->value.segment.row, insert);
    return 0;
}
static int cow_initialize_catalog(life_tape *t)
{
    /* Only the row cardinality is resident during B. Ordinary append changes
     * reference multiplicities in the disk catalog instead. */
    uint64_t count = t->manifest.counts[PGWT_A_ROW];
    if (count > SIZE_MAX / sizeof(cow_node)) return -4;
    cow_node *rows = NULL;
    if (count) LTRY(lalloc(t->data.memory, (size_t)count * sizeof(*rows), (void **)&rows));
    int rc = 0;
    /* This tree is still private and has just been built as a sorted,
     * contiguous node array. Load it as one run, then write the final weights
     * back before publication. Per-row rank searches/path copies needlessly
     * thrash the bounded cache even though the complete charged array exists. */
    if (count) {
        rc = file_seek(&t->cow, t->manifest.cow_begin[PGWT_A_ROW]);
        if (!rc) rc = file_read(&t->cow, rows, (size_t)count * sizeof(*rows));
    }
    for (uint64_t i = 0; i < count && !rc; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        rows[i].weight = rows[i].key[0] && !rows[i].key[1] ? 1 : 0;
    }
    for (unsigned tag = PGWT_A_SUPPORT; tag <= PGWT_A_SEGMENT && !rc; ++tag) {
        if (tag != PGWT_A_SUPPORT && tag != PGWT_A_SEGMENT) continue;
        for (uint64_t i = 0; i < t->manifest.counts[tag] && !rc; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            pgwt_a_item item, row;
            rc = tape_item(t, tag, i, &item);
            if (rc) break;
            memset(&row, 0, sizeof(row));row.tag = PGWT_A_ROW;
            if (tag == PGWT_A_SUPPORT && item.observation_id.present && item.value.support.word.known)
                row.value.row = (pgwt_a_row){"named_wait", NULL, item.value.support.word};
            else if (tag == PGWT_A_SEGMENT && item.value.segment.row.cause) row.value.row = item.value.segment.row;
            else continue;
            uint64_t key[4];
            rc = cow_key(t, &row, PGWT_A_ROW, key);
            uint64_t lo = 0, hi = count;
            while (lo < hi && !rc) {
                PGWT_LIFE_WORK(L_CONTROL, 1);
                uint64_t mid = lo + (hi - lo) / 2;
                if (cow_cmp(rows[mid].key, key) < 0) lo = mid + 1;
                else hi = mid;
            }
            if (!rc && (lo == count || cow_cmp(rows[lo].key, key))) rc = -4;
            if (!rc) ++rows[lo].weight;
        }
    }
    for (uint64_t i = 0; i < count && !rc; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!rows[i].weight) rc = -4;
    }
    if (!rc && count) {
        rc = file_seek(&t->cow, t->manifest.cow_begin[PGWT_A_ROW]);
        if (!rc) rc = file_write(&t->cow, rows, (size_t)count * sizeof(*rows));
    }
    if (rows) t->data.memory.release(t->data.memory.ctx, rows, (size_t)count * sizeof(*rows));
    return rc;
}

static int cow_replace(life_tape *t, const pgwt_a_item *item, bool remove)
{
    if (!remove) accounting_reached(item);
    uint64_t key[4];
    unsigned tag = (unsigned)item->tag;
    unsigned lookup = tag == PGWT_A_COUNT ? COW_COUNT : tag;
    LTRY(cow_key(t, item, lookup, key));
    cow_node old;
    bool found;
    if (tag == PGWT_A_COUNT) {
        uint64_t rank;
        key[1] = 0;
        LTRY(cow_lower(t, COW_COUNT, key, &rank));
        found = rank < t->manifest.counts[PGWT_A_COUNT];
        if (found) {
            LTRY(cow_select(t, COW_COUNT, rank, &old));
            found = old.key[0] == item->observation_id.value;
        }
    } else LTRY(cow_find(t, tag, key, &old, &found));
    bool catalog_same = false;
    if (found) {
        pgwt_a_item previous;
        LTRY(cow_decode(t, tag, &old, &previous));
        /* A view can extend a base record without changing its stored bytes.
         * Equality to that decoded view does not mean the overlay already
         * owns the replacement: cow_resume retires the virtual interpretation.
         * Materialize equal replacements before sharing them thereafter. */
        bool durable = !t->cow_virtual || !(old.value & COW_BASE);
        if (durable && !remove && tag == PGWT_A_COUNT && previous.value.count.stamp == item->value.count.stamp &&
            previous.value.count.word.known == item->value.count.word.known &&
            previous.value.count.word.value == item->value.count.word.value &&
            string_equal(previous.value.count.category, item->value.count.category)) return 0;
        if (durable && !remove && tag == PGWT_A_BOUNDARY && previous.value.boundary.stamp == item->value.boundary.stamp &&
            previous.value.boundary.roles == item->value.boundary.roles) return 0;
        if (durable && !remove && tag == PGWT_A_SEGMENT && previous.value.segment.s == item->value.segment.s &&
            previous.value.segment.e == item->value.segment.e && previous.value.segment.reasons == item->value.segment.reasons &&
            previous.value.segment.cpu == item->value.segment.cpu && previous.value.segment.rq == item->value.segment.rq &&
            previous.value.segment.asleep == item->value.segment.asleep &&
            string_equal(previous.value.segment.row.class_name, item->value.segment.row.class_name) &&
            string_equal(previous.value.segment.row.cause, item->value.segment.row.cause) &&
            previous.value.segment.row.word.known == item->value.segment.row.word.known &&
            previous.value.segment.row.word.value == item->value.segment.row.word.value) return 0;
        catalog_same = !remove && ((tag == PGWT_A_SUPPORT && previous.observation_id.present && item->observation_id.present &&
            previous.value.support.word.known == item->value.support.word.known && previous.value.support.word.value == item->value.support.word.value) ||
            (tag == PGWT_A_SEGMENT && string_equal(previous.value.segment.row.class_name, item->value.segment.row.class_name) &&
             string_equal(previous.value.segment.row.cause, item->value.segment.row.cause) &&
             previous.value.segment.row.word.known == item->value.segment.row.word.known &&
             previous.value.segment.row.word.value == item->value.segment.row.word.value));
        if (!catalog_same) LTRY(cow_catalog_item(t, &previous, false));
        uint64_t previous_key[4], next_key[4];
        if (tag == PGWT_A_SUPPORT || tag == PGWT_A_MASK || tag == PGWT_A_COUNT) {
            unsigned extra = tag == PGWT_A_SUPPORT ? COW_SUPPORT : tag == PGWT_A_MASK ? COW_MASK : COW_COUNT;
            LTRY(cow_key(t, &previous, extra, previous_key));
            LTRY(cow_key(t, item, extra, next_key));
            if (remove || cow_cmp(previous_key, next_key)) LTRY(cow_set(t, extra, &previous, 1, true));
        }
        LTRY(cow_key(t, &previous, tag, previous_key));
        LTRY(cow_key(t, item, tag, next_key));
        if (remove || cow_cmp(previous_key, next_key)) LTRY(cow_set(t, tag, &previous, 1, true));
    }
    if (remove) return 0;
    uint64_t stored;
    LTRY(cow_set_value(t, tag, item, 1, false, 0, &stored));
    if (tag == PGWT_A_SUPPORT || tag == PGWT_A_MASK || tag == PGWT_A_COUNT) {
        unsigned extra = tag == PGWT_A_SUPPORT ? COW_SUPPORT : tag == PGWT_A_MASK ? COW_MASK : COW_COUNT;
        LTRY(cow_set_value(t, extra, item, 1, false, stored, NULL));
    }
    return catalog_same ? 0 : cow_catalog_item(t, item, true);
}
typedef struct {
    pgwt_waits_memory memory;
    pgwt_a_item *items;
    size_t count, capacity, at;
} cow_items;
static void cow_items_close(cow_items *items)
{
    if (items->items) items->memory.release(items->memory.ctx, items->items, items->capacity * sizeof(*items->items));
    items->items = NULL;
    items->count = items->capacity = 0;
}
static int cow_items_add(void *ctx, const pgwt_a_item *item)
{
    cow_items *v = ctx;
    if (v->count == v->capacity) {
        if (v->capacity > SIZE_MAX / 2 / sizeof(*v->items)) return -4;
        size_t capacity = v->capacity ? v->capacity * 2 : 16;
        pgwt_a_item *copy = NULL;
        LTRY(lalloc(v->memory, capacity * sizeof(*copy), (void **)&copy));
        if (v->count) memcpy(copy, v->items, v->count * sizeof(*copy));
        if (v->items) v->memory.release(v->memory.ctx, v->items, v->capacity * sizeof(*copy));
        v->items = copy;v->capacity = capacity;
    }
    PGWT_LIFE_WORK(L_CONTROL, 1);
    v->items[v->count++] = *item;
    return 0;
}
static int cow_items_rewind(void *ctx)
{
    ((cow_items *)ctx)->at = 0;
    return 0;
}
static int cow_items_next(void *ctx, pgwt_a_item *item, bool *eof)
{
    cow_items *v = ctx;
    *eof = v->at == v->count;
    if (!*eof) { PGWT_LIFE_WORK(L_DATA, 1);*item = v->items[v->at++]; }
    return 0;
}
/* Include touching/zero extents when rebuilding boundary roles. Numerical
 * range replay still applies strict positive intersection to its output. */
static int cow_intersections(life_tape *t, unsigned tree, uint64_t root,
                              pgwt_a_window window, bool touching, cow_items *items)
{
    /* A half-open empty window has no positive intersection, even when its
     * stamp lies strictly inside a support. Touching queries also serve
     * boundary-role reconstruction and deliberately retain point extents. */
    if (!root || (!touching && window.l >= window.r)) return 0;
    PGWT_LIFE_WORK(L_CONTROL, 1);
    cow_node node;
    LTRY(cow_read(t, root, &node));
    if (touching ? node.maximum < window.l : node.positive_maximum <= window.l) return 0;
    LTRY(cow_intersections(t, tree, node.left, window, touching, items));
    if (touching ? node.s > window.r : node.s >= window.r) return 0;
    if (touching ? node.e >= window.l : (node.s < node.e && node.e > window.l)) {
        pgwt_a_item item;
        LTRY(cow_decode(t, cow_tag(tree), &node, &item));
        LTRY(cow_items_add(items, &item));
    }
    return cow_intersections(t, tree, node.right, window, touching, items);
}
static int cow_linked_refs(life_tape *t, bool observation, uint64_t id, range_refs *refs)
{
    uint64_t key[4] = {0, id, 0, 0};
    if (!observation) {
        life_raw raw;bool found;
        LTRY(raw_by_ordinal(t->waits, id, &raw, &found));
        if (!found) return -3;
        key[0] = raw.record.kind == 67 ? 2 : 1;key[1] = raw.record.seq;key[2] = raw.ordinal;
    }
    cow_node node;bool found;uint64_t rank;
    LTRY(cow_find_rank(t, PGWT_A_SUPPORT, key, &node, &rank, &found));
    return found ? refs_add_located(refs, PGWT_A_SUPPORT, rank, node.value, node.key[0]) : 0;
}
static int cow_report_refs(life_tape *t, unsigned tree, uint64_t root, pgwt_a_window window, range_refs *refs)
{
    if (!root) return 0;
    PGWT_LIFE_WORK(L_CONTROL, 1);cow_node node;LTRY(cow_read(t, root, &node));
    if (node.positive_maximum <= window.l) return 0;
    LTRY(cow_report_refs(t, tree, node.left, window, refs));
    if (node.s >= window.r) return 0;
    if (node.s < node.e && node.e > window.l) {
        uint64_t key[4] = {node.key[1], node.key[2], node.key[3], 0}, rank;
        unsigned tag = cow_tag(tree);
        LTRY(cow_lower(t, tag, key, &rank));
        LTRY(refs_add_located(refs, tag, rank, node.value, 0));
    }
    return cow_report_refs(t, tree, node.right, window, refs);
}
static int cow_range_refs(life_tape *t, unsigned tag, pgwt_a_window window, range_refs *refs)
{
    unsigned tree = tag == PGWT_A_SUPPORT ? COW_SUPPORT : COW_MASK;
    return cow_report_refs(t, tree, t->roots[tree], window, refs);
}
static int refs_add_located(range_refs *refs, unsigned tag, uint64_t rank, uint64_t value, uint64_t key)
{
    LTRY(refs_add(refs, tag, rank));
    size_t slot = ref_slot(refs->items, refs->slots, refs->capacity, tag, rank);
    life_index *entry = &refs->items[refs->slots[slot] - 1];
    entry->maximum = value;if (tag == PGWT_A_OBSERVATION) entry->id = key;
    return 0;
}
static int range_ref_item(life_tape *t, const life_index *ref, pgwt_a_item *item)
{
    unsigned tag = (unsigned)ref->s;
    if (t->cow_active && (tag == PGWT_A_OBSERVATION || ref->maximum)) {
        cow_node node;memset(&node, 0, sizeof(node));node.value = ref->maximum;node.key[0] = ref->id;
        LTRY(cow_decode(t, tag, &node, item));item->id = ref->e;return 0;
    }
    return tape_item(t, tag, ref->e, item);
}
static int cow_observation_ref(life_tape *t, uint64_t id, range_refs *refs)
{
    uint64_t key[4] = {id, 0, 0, 0}, rank;cow_node node;bool found;
    LTRY(cow_find_rank(t, PGWT_A_OBSERVATION, key, &node, &rank, &found));
    return found ? refs_add_located(refs, PGWT_A_OBSERVATION, rank, node.value, id) : 0;
}
static int cow_endpoint_refs(life_tape *t, uint64_t stamp, range_refs *refs)
{
    for (unsigned tag = PGWT_A_BOUNDARY; tag <= PGWT_A_SNAPSHOT; ++tag) {
        uint64_t rank;LTRY(cow_stamp_lower(t, tag, stamp, false, false, &rank));
        cow_reader reader;LTRY(cow_reader_seek(&reader, t, tag, rank));
        while (rank < t->manifest.counts[tag]) {
            PGWT_LIFE_WORK(L_CONTROL, 1);pgwt_a_item item;LTRY(cow_reader_item(&reader, &item));
            uint64_t at = tag == PGWT_A_BOUNDARY ? item.value.boundary.stamp : item.value.snapshot.stamp;
            if (at != stamp) break;
            LTRY(refs_add_located(refs, tag, rank++, reader.last_value, reader.last_key));
        }
    }
    return 0;
}
static int cow_count_view(life_tape *t, uint64_t index, life_index *value)
{
    cow_node node;pgwt_a_item item;
    LTRY(cow_select(t, COW_COUNT, index, &node));
    LTRY(cow_decode(t, PGWT_A_COUNT, &node, &item));
    uint32_t category;
    LTRY(word_code(item.value.count.category, &category));
    *value = (life_index){item.observation_id.value, item.value.count.stamp, category,
        item.value.count.word.value | ((uint64_t)item.value.count.word.known << 32)};
    return 0;
}
static int cow_floor_segment(life_tape *t, uint64_t stamp, uint64_t *start)
{
    uint64_t position;
    if (t->cow_active) {
        cow_node first = {0};
        LTRY(cow_stamp_bound(t, PGWT_A_SEGMENT, stamp, true, false, &position, &first));
        if (position < t->manifest.counts[PGWT_A_SEGMENT] && first.s < *start) *start = first.s;
        return 0;
    }
    LTRY(index_lower(t, PGWT_A_SEGMENT, stamp, true, false, &position));
    if (position < t->manifest.counts[PGWT_A_SEGMENT]) {
        pgwt_a_item item;
        LTRY(tape_item(t, PGWT_A_SEGMENT, position, &item));
        if (item.value.segment.s < *start) *start = item.value.segment.s;
    }
    return 0;
}
static int cow_qual_band(life_tape *t, uint64_t start, uint64_t counts[7])
{
    PGWT_LIFE_ROW(25);
    memset(counts, 0, 7 * sizeof(*counts));
    uint64_t begin;
    LTRY(index_lower(t, PGWT_A_SNAPSHOT, start, false, false, &begin));
    if (begin) {
        pgwt_a_item previous;
        LTRY(tape_item(t, PGWT_A_SNAPSHOT, begin - 1, &previous));
        LTRY(index_lower(t, PGWT_A_SNAPSHOT, previous.value.snapshot.stamp, false, false, &begin));
    }
    bool have = false, previous_conflict = false;
    uint64_t previous_stamp = 0, previous_p = 0, previous_s = 0;
    for (uint64_t at = begin; at < t->manifest.counts[PGWT_A_SNAPSHOT];) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        pgwt_a_item first;
        LTRY(tape_item(t, PGWT_A_SNAPSHOT, at++, &first));
        uint64_t stamp = first.value.snapshot.stamp, count = 1;
        while (at < t->manifest.counts[PGWT_A_SNAPSHOT]) {
            pgwt_a_item next;
            LTRY(tape_item(t, PGWT_A_SNAPSHOT, at, &next));
            if (next.value.snapshot.stamp != stamp) break;
            PGWT_LIFE_WORK(L_CONTROL, 1);
            ++count;++at;
        }
        bool conflict = count > 1;
        if (stamp >= start && conflict) ++counts[4];
        if (have && stamp >= start) {
            uint64_t cpu = 0, rq = 0, asleep = 0;
            uint32_t bits = pgwt_accounting_live_arithmetic(true, previous_conflict, previous_p, previous_s,
                true, conflict, first.value.snapshot.p, first.value.snapshot.s, stamp - previous_stamp, &cpu, &rq, &asleep);
            if (bits & (1u << 4)) ++counts[6];
            if (bits & (1u << 5)) ++counts[3];
        }
        if (!start) {
            t->previous_pair = t->last_pair;
            t->last_pair = (life_pair){stamp, first.value.snapshot.p, first.value.snapshot.s, count, true};
        }
        have = true;previous_conflict = conflict;previous_stamp = stamp;
        previous_p = first.value.snapshot.p;previous_s = first.value.snapshot.s;
    }
    return 0;
}
static int cow_publish_quals(life_tape *t)
{
    static const char *const names[] = {"AFTER_STORE_DURING_ADDRESS_LOSS", "CALL_OVERLAP", "EVIDENCE_AFTER_BOUNDARY",
        "OFFCPU_EXCEEDS_SEGMENT", "SNAPSHOT_CONFLICT", "STORE_CALL_OVERLAP", "TOTAL_REGRESSION"};
    for (unsigned i = 0; i < 7; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        pgwt_a_item item;
        memset(&item, 0, sizeof(item));item.tag = PGWT_A_QUALIFICATION;item.value.qualification = names[i];
        uint64_t key[4];cow_node node;bool found;
        LTRY(cow_key(t, &item, PGWT_A_QUALIFICATION, key));
        LTRY(cow_find(t, PGWT_A_QUALIFICATION, key, &node, &found));
        if (found != (t->qual_counts[i] != 0))
            LTRY(cow_set(t, PGWT_A_QUALIFICATION, &item, 1, !t->qual_counts[i]));
    }
    return 0;
}
static int cow_initial_quals(life_tape *t)
{
    static const char *const names[] = {"AFTER_STORE_DURING_ADDRESS_LOSS", "CALL_OVERLAP", "EVIDENCE_AFTER_BOUNDARY",
        "OFFCPU_EXCEEDS_SEGMENT", "SNAPSHOT_CONFLICT", "STORE_CALL_OVERLAP", "TOTAL_REGRESSION"};
    for (uint64_t i = 0; i < t->manifest.counts[PGWT_A_QUALIFICATION]; ++i) {
        pgwt_a_item item;
        LTRY(tape_item(t, PGWT_A_QUALIFICATION, i, &item));
        for (unsigned j = 0; j < 7; ++j) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            if (!strcmp(item.value.qualification, names[j])) t->qual_counts[j] = 1;
        }
    }
    uint64_t counts[7];
    LTRY(cow_qual_band(t, 0, counts));
    t->qual_counts[3] = counts[3];t->qual_counts[4] = counts[4];t->qual_counts[6] = counts[6];
    for (uint64_t i = 0; i < t->manifest.counts[PGWT_A_MASK]; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        pgwt_a_item item;LTRY(tape_item(t, PGWT_A_MASK, i, &item));
        if (item.value.mask.e != t->waits->cut.b) continue;
        life_raw raw;bool found;LTRY(raw_by_ordinal(t->waits, item.raw_ordinal.value, &raw, &found));
        if (found && raw.record.kind == 60) ++t->pending_masks;
    }
    return 0;
}
static uint32_t cow_pair_bits(life_pair a, life_pair b)
{
    uint64_t cpu = 0, rq = 0, asleep = 0;
    if (!a.present || !b.present) return 0;
    return pgwt_accounting_live_arithmetic(true, a.count > 1, a.p, a.s, true, b.count > 1, b.p, b.s,
        b.stamp - a.stamp, &cpu, &rq, &asleep);
}
static int cow_snapshot(life_tape *t, uint64_t stamp, uint64_t p, uint64_t s, uint64_t *start)
{
    if (!t->envelope_start.present || stamp < t->envelope_start.value || stamp > t->waits->cut.b) return 0;
    pgwt_a_item item;
    memset(&item, 0, sizeof(item));item.tag = PGWT_A_SNAPSHOT;
    item.value.snapshot.stamp = stamp;item.value.snapshot.p = p;item.value.snapshot.s = s;
    uint64_t key[4];
    LTRY(cow_key(t, &item, PGWT_A_SNAPSHOT, key));
    cow_node node;bool found = false;
    life_pair *last = &t->last_pair;
    if (last->present && stamp < last->stamp) return -4;
    if (last->present && stamp == last->stamp) {
        if (last->count == 1 && last->p == p && last->s == s) return 0;
        LTRY(cow_find(t, PGWT_A_SNAPSHOT, key, &node, &found));
        if (found) return 0;
        if (last->count == UINT64_MAX) return -4;
        uint32_t previous = cow_pair_bits(t->previous_pair, *last);
        if (previous & (1u << 4)) --t->qual_counts[6];
        if (previous & (1u << 5)) --t->qual_counts[3];
        if (last->count == 1) ++t->qual_counts[4];
        ++last->count;
    } else {
        life_pair next = {stamp, p, s, 1, true};
        uint32_t bits = cow_pair_bits(*last, next);
        if (bits & (1u << 4)) ++t->qual_counts[6];
        if (bits & (1u << 5)) ++t->qual_counts[3];
        t->previous_pair = *last;*last = next;
    }
    PGWT_LIFE_ROW(25);accounting_reached(&item);
    LTRY(cow_floor_segment(t, stamp, start));
    return cow_set(t, PGWT_A_SNAPSHOT, &item, 1, false);
}
static int cow_delta_snapshots(life_tape *t, const pgwt_stream_record *r, uint64_t *start)
{
    unsigned k = r->kind;
    if (raw_call_kind((uint16_t)k)) {
        LTRY(cow_snapshot(t, r->ts, r->pre0, r->slp0, start));
        return cow_snapshot(t, r->end, r->pre1, r->slp1, start);
    }
    if (k == 1 || k == 30 || k == 31 || k == 32 || k == 50 || k == 67)
        return cow_snapshot(t, r->ts, r->pre0, r->slp0, start);
    if (k == 68 && (r->val == 1 || r->val == 2)) return cow_snapshot(t, r->end, r->pre0, r->slp0, start);
    return 0;
}
static bool cow_support_equal(const pgwt_a_item *a, const pgwt_a_item *b, bool extent)
{
    return a->value.support.s == b->value.support.s && (!extent || a->value.support.e == b->value.support.e) &&
        a->value.support.named == b->value.support.named && a->value.support.uncertain == b->value.support.uncertain &&
        a->value.support.unclassified == b->value.support.unclassified &&
        a->value.support.word.known == b->value.support.word.known && a->value.support.word.value == b->value.support.word.value &&
        string_equal(a->value.support.cause, b->value.support.cause);
}
static int cow_count_masks(life_tape *t, const pgwt_a_item *support, pgwt_a_item *count)
{
    if (strcmp(count->value.count.category, "completed_waits")) return 0;
    cow_items masks;
    memset(&masks, 0, sizeof(masks));masks.memory = t->waits->config.memory;
    pgwt_a_window window = {true, support->value.support.s, support->value.support.e};
    int rc = cow_intersections(t, COW_MASK, t->roots[COW_MASK], window, false, &masks);
    if (!rc && masks.count) count->value.count.category = "unattributed_completions";
    cow_items_close(&masks);
    return rc;
}
static int cow_region(life_tape *t, uint64_t start, uint64_t old_b, cow_items *new_boundaries)
{
    if (!t->envelope_start.present || start >= t->waits->cut.b) return 0;
    if (start < t->envelope_start.value) start = t->envelope_start.value;
    pgwt_a_window region = {true, start, t->waits->cut.b};
    cow_items evidence, result;
    memset(&evidence, 0, sizeof(evidence));memset(&result, 0, sizeof(result));
    evidence.memory = result.memory = t->waits->config.memory;
    int rc = cow_intersections(t, COW_SUPPORT, t->roots[COW_SUPPORT], region, false, &evidence);
    if (!rc) rc = cow_intersections(t, COW_MASK, t->roots[COW_MASK], region, false, &evidence);
    for (size_t i = 0; i < new_boundaries->count && !rc; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);rc = cow_items_add(&evidence, &new_boundaries->items[i]);
    }
    uint32_t start_roles = start == t->envelope_start.value ? 1u : 0u;
    for (unsigned tag = PGWT_A_BOUNDARY; tag <= PGWT_A_SNAPSHOT && !rc; ++tag) {
        uint64_t at;
        cow_reader reader = {0};
        rc = index_lower(t, tag, start, false, false, &at);
        while (!rc && at < t->manifest.counts[tag]) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            pgwt_a_item item;
            rc = ordered_item(t, tag, at++, &reader, &item);
            if (!rc && tag == PGWT_A_BOUNDARY && old_b != t->waits->cut.b && item.value.boundary.stamp == old_b) continue;
            if (!rc) rc = cow_items_add(&evidence, &item);
        }
    }
    pgwt_a_cursor cursor = {&evidence, cow_items_rewind, cow_items_next};
    pgwt_a_sink sink = {&result, cow_items_add};
    if (!rc) rc = pgwt_accounting_retained_region(&cursor, region, start_roles, &t->waits->config.memory, &sink);
    for (unsigned tag = PGWT_A_BOUNDARY; tag <= PGWT_A_SEGMENT && !rc; ++tag) {
        if (tag == PGWT_A_SNAPSHOT) continue;
        uint64_t at;
        cow_reader reader = {0};
        size_t next = 0;
        rc = index_lower(t, tag, start, false, false, &at);
        /* The reader retains the immutable old walk while removals update
         * the candidate root. Merge against the sorted replacement, rather
         * than repeating a rank seek and binary search for every old item. */
        uint64_t end = t->manifest.counts[tag];
        while (!rc && at < end) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            pgwt_a_item item;
            rc = ordered_item(t, tag, at++, &reader, &item);
            if (!rc) {
                uint64_t stamp = tag == PGWT_A_BOUNDARY ? item.value.boundary.stamp : item.value.segment.s;
                while (next < result.count) {
                    PGWT_LIFE_WORK(L_CONTROL, 1);
                    pgwt_a_item *following = &result.items[next];
                    uint64_t next_stamp = following->tag == PGWT_A_BOUNDARY ? following->value.boundary.stamp : following->value.segment.s;
                    if ((unsigned)following->tag < tag || ((unsigned)following->tag == tag && next_stamp < stamp)) ++next;
                    else break;
                }
                bool replaced = next < result.count && (unsigned)result.items[next].tag == tag &&
                    (tag == PGWT_A_BOUNDARY ? result.items[next].value.boundary.stamp : result.items[next].value.segment.s) == stamp;
                if (!replaced) rc = cow_replace(t, &item, true);
            }
        }
    }
    for (size_t i = 0; i < result.count && !rc; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        rc = cow_replace(t, &result.items[i], false);
    }
    cow_items_close(&evidence);cow_items_close(&result);
    return rc;
}

static int observation_source(pgwt_waits_machine *m, pgwt_waits_observation *o, uint64_t *root, uint32_t seq)
{
    pgwt_waits_machine *origin = machine_origin(m);
    LTRY(node_insert(origin, *root, seq, seq, root));
    life_node node;
    LTRY(node_read(origin, *root, &node));
    o->source_seqs.count = node.count;
    return 0;
}
static int observation_note(pgwt_waits_observation *o, const char **notes, const char *note)
{
    size_t position = 0;
    while (position < o->note_count && strcmp(notes[position], note) < 0) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        ++position;
    }
    if (position < o->note_count && !strcmp(notes[position], note)) return 0;
    if (o->note_count == LIFE_NOTES) return -4;
    for (size_t i = o->note_count; i > position; --i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        notes[i] = notes[i - 1];
    }
    notes[position] = note;
    ++o->note_count;
    o->notes = notes;
    return 0;
}
static void observation_remove_note(pgwt_waits_observation *o, const char **notes, const char *note)
{
    size_t used = 0;
    for (size_t i = 0; i < o->note_count; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (strcmp(notes[i], note)) notes[used++] = notes[i];
    }
    o->note_count = used;
    o->notes = notes;
}
static int annotate_observation(pgwt_waits_machine *m, uint64_t id, uint32_t sequence, const char *note)
{
    pgwt_waits_observation o;
    const char *notes[LIFE_NOTES];
    uint64_t root;
    LTRY(get_observation(m, id, &o, notes, &root));
    LTRY(observation_source(m, &o, &root, sequence));
    LTRY(observation_note(&o, notes, note));
    return future_observation(m, &o, root);
}
static bool narrow_continuation(const pgwt_stream_record *a, const pgwt_stream_record *b,
                                 const pgwt_stream_record *c)
{
    unsigned high = a->val >> 24;
    return a->kind == 66 && a->seq <= UINT32_MAX - 2 && b->seq == a->seq + 1 && c->seq == a->seq + 2 &&
        (high == 5 || high == 6 || high == 8 || high == 9) && (a->flags & 32) && !(a->flags & ~(8u | 16u | 32u)) &&
        b->kind == 30 && b->flags == 16 && b->ts == a->end && b->end == a->end &&
        c->kind == 32 && c->flags == 16 && c->val == a->val && c->ts == c->end && c->ts >= b->ts;
}
static int interrupt_fragment(pgwt_waits_machine *m, const pgwt_stream_record *r, bool exit)
{
    PGWT_LIFE_ROW(11);
    m->store_zero = false;
    uint64_t id;
    if (m->open_store_start.present) id = m->open_store_id;
    else if (!exit && m->has_barrier_fragment && m->last_barrier_stamp == r->ts) id = m->last_barrier_fragment;
    else return 0;
    pgwt_waits_observation o;
    const char *notes[LIFE_NOTES];
    uint64_t root;
    LTRY(get_observation(m, id, &o, notes, &root));
    LTRY(observation_source(m, &o, &root, r->seq));
    observation_remove_note(&o, notes, "may_still_be_open");
    o.kind = "diagnostic";
    o.end.present = false;
    o.duration_ns.present = false;
    o.end_upper = (pgwt_waits_optional){exit, exit ? r->ts : 0};
    o.end_status = exit ? "unobserved_bounded" : "unobserved";
    o.ownership = "unknown";
    if (exit) {
        bool conflict = false;
        for (size_t i = 0; i < o.note_count; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            if (!strcmp(notes[i], "store_call_overlap")) conflict = true;
        }
        if (!conflict) o.ownership = "none";
        LTRY(observation_note(&o, notes, "terminated"));
        LTRY(observation_note(&o, notes, "trailing_store_at_exit"));
    } else LTRY(observation_note(&o, notes, r->kind == 68 ? "address_coverage_lost" : "store_coverage_lost"));
    LTRY(future_observation(m, &o, root));
    m->open_store_start.present = false;
    m->has_barrier_fragment = !exit;
    m->last_barrier_stamp = r->ts;
    m->last_barrier_fragment = id;
    if (!exit) LTRY(node_insert(machine_origin(m),m->interruption_root,id,r->ts,&m->interruption_root));
    return 0;
}
static int close_store(pgwt_waits_machine *m, const pgwt_stream_record *r)
{
    PGWT_LIFE_ROW(10);
    pgwt_waits_observation o;
    const char *notes[LIFE_NOTES];
    uint64_t root;
    LTRY(get_observation(m, m->open_store_id, &o, notes, &root));
    LTRY(observation_source(m, &o, &root, r->seq));
    observation_remove_note(&o, notes, "may_still_be_open");
    o.kind = "store_wait";
    o.end = (pgwt_waits_optional){true, r->ts};
    o.end_status = "observed";
    o.end_upper = (pgwt_waits_optional){false, 0};
    bool owned = o.start.present && !m->open_store_conflict;
    if (o.start.present && o.start.value > r->ts) return -4;
    o.ownership = owned ? "store" : "unknown";
    o.duration_ns = (pgwt_waits_optional){owned, owned ? r->ts - o.start.value : 0};
    LTRY(future_observation(m, &o, root));
    m->open_store_start.present = false;
    m->open_store_conflict = false;
    m->store_zero = true;
    return 0;
}
static int resume_store(pgwt_waits_machine *m, const pgwt_stream_record *r)
{
    PGWT_LIFE_ROW(9);
    bool first = !m->first_store_seen;
    if (m->open_store_start.present) {
        if (m->open_store_word.value == r->val) {
            pgwt_waits_observation o;
            const char *notes[LIFE_NOTES];
            uint64_t root;
            LTRY(get_observation(m, m->open_store_id, &o, notes, &root));
            LTRY(observation_source(m, &o, &root, r->seq));
            return future_observation(m, &o, root);
        }
        LTRY(close_store(m, r));
    }
    if (!r->val) {
        m->store_zero = true;
        return 0;
    }
    bool known = m->store_zero;
    uint64_t root = 0;
    if (first && !known) {
        const life_read_group *anchor = NULL;
        if (m->latest_read.present && m->latest_read.stamp < r->ts) anchor = &m->latest_read;
        else if (m->previous_read.present && m->previous_read.stamp < r->ts) anchor = &m->previous_read;
        if (anchor && anchor->agrees && anchor->word != r->val &&
            (!m->read_barrier.present || m->read_barrier.value < anchor->stamp) &&
            (!m->loss_end.present || m->loss_end.value < anchor->stamp)) {
            known = true;
            root = anchor->root;
        }
    }
    pgwt_waits_observation o;
    memset(&o, 0, sizeof(o));
    const char *notes[LIFE_NOTES];
    o.id = o.episode = r->seq;
    o.observed_at = r->ts;
    o.word = r->val;
    o.kind = "open_at_stop";
    o.word_status = "store";
    o.timing_source = "store_probe";
    o.call_family = "none";
    o.start = (pgwt_waits_optional){known, known ? r->ts : 0};
    o.start_status = known ? "observed" : "unobserved";
    o.end_status = "unknown_at_stop";
    o.ownership = "unknown";
    o.notes = notes;
    if (!known) LTRY(observation_note(&o, notes, "first_store_start_unknown"));
    LTRY(observation_note(&o, notes, "may_still_be_open"));
    LTRY(observation_source(m, &o, &root, r->seq));
    LTRY(future_observation(m, &o, root));
    m->open_store_start = (pgwt_waits_optional){true, r->ts};
    m->open_store_word = (pgwt_a_word){true, r->val};
    m->open_store_id = r->seq;
    m->open_store_conflict = false;
    m->store_zero = false;
    return 0;
}

/* Only the maximum raw-start group can receive another ordered outcome.
 * First-failure degrees and user multiplicity are sufficient to resolve the
 * complete bipartite matching relation; no same-stamp history scan is needed. */
static int invalidate_failure_call(pgwt_waits_machine *m, const life_failure_hook *hook)
{
    if (!hook->unique_call) return 0;
    pgwt_waits_observation old, descriptor;const char *oldnotes[LIFE_NOTES], *notes[LIFE_NOTES];
    uint64_t root;life_raw raw;
    LTRY(get_observation(m,hook->unique_call,&old,oldnotes,&root));
    LTRY(raw_by_sequence(m,(uint32_t)hook->unique_call,&raw));
    LTRY(pgwt_waits_retained_call(&raw.record,NULL,1,&descriptor,notes,LIFE_NOTES));
    old.call_family=descriptor.call_family;old.syscall=descriptor.syscall;
    for (size_t i=0;i<descriptor.note_count;++i) LTRY(observation_note(&old,oldnotes,descriptor.notes[i]));
    LTRY(node_remove(machine_origin(m),root,hook->first.seq,&root));
    life_node node;LTRY(node_read(machine_origin(m),root,&node));old.source_seqs.count=node.count;
    return future_observation(m,&old,root);
}
static int retain_failures(pgwt_waits_machine *m, const pgwt_stream_record *r, bool rewrite,
                           pgwt_stream_record *failure, bool *matched, uint64_t *degree)
{
    *matched=false;*degree=0;
    if (!r->seq) return 0;
    if (!m->failure_stamp_present || r->ts>m->failure_stamp) {
        m->failure_stamp_present=true;m->failure_stamp=r->ts;
        memset(m->failure_hooks,0,sizeof(m->failure_hooks));
    }
    if (r->ts<m->failure_stamp) return 0; /* B may contain raw-start disorder. */
    unsigned hook=r->val&255;
    if (r->kind==60 && ((r->val>>8)&255)==2 && (hook==1 || hook==2)) {
        life_failure_hook *group=&m->failure_hooks[hook-1];
        if (group->failures==UINT64_MAX) return -4;
        if (!group->failures) group->first=*r;
        ++group->failures;return 0;
    }
    bool compatible[2]={false,false};
    for (unsigned i=0;i<2;++i) {
        PGWT_LIFE_WORK(L_CONTROL,1);
        life_failure_hook *group=&m->failure_hooks[i];
        compatible[i]=group->failures && pgwt_waits_retained_candidate(&group->first,r);
        if (compatible[i]) {
            if (group->failures>UINT64_MAX-*degree) return -4;
            *degree+=group->failures;
        }
    }
    for (unsigned i=0;i<2;++i) if (compatible[i]) {
        life_failure_hook *group=&m->failure_hooks[i];
        if (group->users==UINT64_MAX) return -4;
        if (rewrite && group->users==1) LTRY(invalidate_failure_call(m,group));
        ++group->users;group->unique_call=0;
        if (*degree==1 && group->users==1) {
            *matched=true;*failure=group->first;
            if (r->kind!=62 && r->kind!=63) group->unique_call=r->seq;
        }
    }
    return 0;
}
static int resume_record(pgwt_waits_machine *m, const pgwt_stream_record *r, bool barriers_prepared)
{
    if (!r->seq) {
        PGWT_LIFE_ROW(16);
        retain_sequence(m, r);
        return 0;
    }
    pgwt_stream_record failure;bool matched;uint64_t degree;
    LTRY(retain_failures(m,r,true,&failure,&matched,&degree));
    if (r->kind == 1) {
        LTRY(resume_store(m, r));
        retain_sequence(m, r);
        return 0;
    }
    if (r->kind == 30 || r->kind == 31) {
        PGWT_LIFE_ROW(6);PGWT_LIFE_ROW(5);
        if (m->pending_id.present) LTRY(annotate_observation(m, m->pending_id.value, r->seq,
                                                           r->kind == 30 ? "retry" : "timeout_completion"));
    } else if (r->kind == 32) {
        PGWT_LIFE_ROW(7);PGWT_LIFE_ROW(8);
        if (m->last_count == 2 && narrow_continuation(&m->last_two[0], &m->last_two[1], r)) {
            uint64_t id = m->last_two[0].seq;
            LTRY(annotate_observation(m, id, m->last_two[1].seq, "retry"));
            LTRY(annotate_observation(m, id, r->seq, "latch_completion"));
            retain_sequence(m, r);
            return 0;
        }
        bool retry = m->has_predecessor && m->predecessor.kind == 30;
        if (retry && m->retry_target.present) {
            LTRY(annotate_observation(m, m->retry_target.value, r->seq, "latch_completion"));
            retain_sequence(m, r);
            return 0;
        }
        if (!r->val) {
            retain_sequence(m, r);
            return 0;
        }
    } else if (r->kind == 50 || r->kind == 68 || (r->kind == 60 && (r->val & 255) == 4)) {
        if (!barriers_prepared || r->kind==50) LTRY(interrupt_fragment(m, r, r->kind == 50));
    }
    if (r->kind == 20 || r->kind == 22 || r->kind == 66 || r->kind == 32) {
        PGWT_LIFE_ROW(0);
        if (r->kind == 66) PGWT_LIFE_ROW(3);
        pgwt_waits_observation o;
        memset(&o, 0, sizeof(o));
        const char *notes[LIFE_NOTES];
        o.notes = notes;
        o.id = o.episode = r->seq;
        o.observed_at = r->ts;
        o.word = r->val;
        o.start = (pgwt_waits_optional){true, r->ts};
        o.start_status = "observed";
        bool point = r->kind == 32, bounded = r->kind == 66;
        if (point) {
            o.kind="point";o.word_status="latch";o.timing_source="point";
            o.end_status="observed";o.end=(pgwt_waits_optional){true,r->ts};
            o.ownership="none";o.call_family="none";
        } else LTRY(pgwt_waits_retained_call(r,matched ? &failure:NULL,degree,&o,notes,LIFE_NOTES));
        uint64_t root = 0;
        LTRY(observation_source(m, &o, &root, r->seq));
        if (matched) LTRY(observation_source(m,&o,&root,failure.seq));
        if (point) {
            bool retry = m->has_predecessor && m->predecessor.kind == 30;
            o.no_kernel_wait = !retry;
            if (retry) {
                LTRY(observation_source(m, &o, &root, m->predecessor.seq));
                LTRY(observation_note(&o, notes, "retry_without_observed_call"));
            }
        } else {
            if (r->flags & 512) LTRY(observation_note(&o, notes, "ownership_unknown"));
            if (bounded && (r->flags & 1024)) LTRY(observation_note(&o, notes, "terminated"));
            if (r->kind == 20 && m->pending_id.present && m->armed && m->pending_word.known &&
                m->pending_word.value == r->val && !o.word_unknown && m->pending_kernel && !strcmp(o.ownership, "kernel")) o.episode = m->pending_episode;
        }
        LTRY(future_observation(m, &o, root));
        retain_sequence(m, r);
        if (r->kind == 20) {
            m->pending_episode = o.episode;
            m->pending_word = (pgwt_a_word){!o.word_unknown, o.word};
            m->pending_kernel = !strcmp(o.ownership, "kernel");
        }
        return 0;
    }
    retain_sequence(m, r);
    return 0;
}

static int project_resumed(pgwt_waits_machine *m, const pgwt_waits_sink *sink)
{
    pgwt_waits_machine *origin = machine_origin(m);
    uint64_t base_index = 0;
    pgwt_a_item base;
    life_node changed;
    bool have_base = false, have_changed = false, eof = false;
    node_iterator it;
    memset(&it, 0, sizeof(it));
    it.origin = origin;
    it.next = m->observation_root;
    for (;;) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (!have_base && base_index < origin->observations.manifest.counts[PGWT_A_OBSERVATION]) {
            LTRY(tape_item(&origin->observations, PGWT_A_OBSERVATION, base_index++, &base));
            have_base = true;
        }
        if (!have_changed && !eof) {
            LTRY(node_next(&it, &changed, &eof));
            have_changed = !eof;
        }
        if (!have_base && !have_changed) return 0;
        if (have_base && (!have_changed || base.value.observation.id < changed.key)) {
            LTRY(sink->emit(sink->ctx, PGWT_WAITS_UPSERT, &base.value.observation));
            have_base = false;
        } else {
            pgwt_waits_observation observation;
            const char *notes[LIFE_NOTES];
            uint64_t root;
            LTRY(future_read_observation(origin, changed.value, changed.key, &observation, notes, &root));
            graph_sources sources = {origin, root, observation.source_seqs.count};
            observation.source_seqs.ctx = &sources;
            observation.source_seqs.read = graph_read;
            LTRY(sink->emit(sink->ctx, PGWT_WAITS_UPSERT, &observation));
            if (have_base && base.value.observation.id == changed.key) have_base = false;
            have_changed = false;
        }
    }
}
static bool raw_call_kind(uint16_t kind)
{
    return kind == 20 || kind == 22 || kind == 53 || kind == 54 || kind == 62 || kind == 63 || kind == 66;
}
static uint64_t observation_stamp(const pgwt_stream_record *r)
{
    return raw_call_kind(r->kind) || r->kind == 61 || r->kind == 68 ? r->end : r->ts;
}
static int delta_grow(pgwt_waits_memory memory, life_raw **records, size_t count, size_t *capacity)
{
    if (*capacity > SIZE_MAX / 2) return -4;
    size_t next = *capacity ? *capacity * 2 : 16;
    if (next > SIZE_MAX / sizeof(**records)) return -4;
    life_raw *copy = NULL;
    LTRY(lalloc(memory, next * sizeof(*copy), (void **)&copy));
    if (count) memcpy(copy, *records, count * sizeof(*copy));
    if (*records) memory.release(memory.ctx, *records, *capacity * sizeof(*copy));
    *records = copy;
    *capacity = next;
    return 0;
}
int pgwt_waits_machine_resume(const pgwt_waits_machine *trusted, pgwt_waits_cursor *delta,
                              const pgwt_life_cut *cut, pgwt_waits_machine **out, pgwt_life_step *step)
{
    if (out) *out = NULL;
    if (step) *step = PGWT_LIFE_NEEDS_BATCH;
    if (!trusted || !out || !step || !delta || !delta->rewind || !delta->next || !cut_ok(cut)) return -4;
    pgwt_waits_memory memory = trusted->config.memory;
    life_raw *records = NULL;
    size_t count = 0, capacity = 0;
    bool needs_batch = false;
    if (cut->finished || trusted->cut.finished) needs_batch = life_departure("actual_finish");
    if (cut->W < trusted->cut.W) needs_batch = life_departure("backwards_W");
    /* P7 supplies a resolved, unchanged lifetime identity. An established
     * exit cannot be replaced or removed through this lifetime-local API. A
     * newly selected exit is ordinary retained state (W R17, A R20). */
    if (trusted->input.exit_stamp.present && !option_equal(trusted->input.exit_stamp, cut->exit_stamp)) return -4;
    PGWT_LIFE_ROW(16);
    uint64_t raw_max = trusted->raw_start_max;
    uint64_t sequence = trusted->positive_count;
    bool exit_seen = false;
    int rc = delta->rewind(delta->ctx);
    while (!rc) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        life_raw item;
        memset(&item, 0, sizeof(item));
        bool eof = false;
        rc = delta->next(delta->ctx, &item.record, &item.ordinal, &eof);
        if (rc || eof) break;
        const pgwt_stream_record *r = &item.record;
        if (r->pid != trusted->input.pid || (r->seq && (r->seq != ++sequence || ((r->flags & 8) != 0) != (r->seq == 1)))) {
            rc = -4;
            break;
        }
        if (r->ts < raw_max) needs_batch = life_departure("raw_start_disorder");
        if (r->ts > raw_max) raw_max = r->ts;
        uint64_t stamp = observation_stamp(r);
        if (stamp < trusted->cut.W || stamp >= cut->W) needs_batch = life_departure("outside_append_cut");
        if (r->kind == 61) { PGWT_LIFE_ROW(12);needs_batch = life_departure("kind61"); }
        if (r->kind == 53 || r->kind == 54) needs_batch = life_departure("actual_open_call");
        if (r->kind == 62 || r->kind == 63) PGWT_LIFE_ROW(2);
        if (raw_call_kind(r->kind) && (r->flags & (128 | 256))) PGWT_LIFE_ROW(1);
        if (r->kind == 68 && trusted->cut.h.present && r->ts <= trusted->cut.h.value) needs_batch = life_departure("address_loss_at_h");
        if (r->kind == 50) {
            if (!cut->exit_stamp.present || cut->exit_stamp.value != r->ts) { rc = -4;break; }
            exit_seen = true;
        }
        if (count == capacity) rc = delta_grow(memory, &records, count, &capacity);
        if (!rc) records[count++] = item;
    }
    /* Store events order barriers before stores at equal raw starts, whereas
     * retries and call identity retain positive sequence order. Validate the
     * complete delta group before installing either private root. */
    uint64_t support_end=trusted->cut.h.present ? trusted->cut.h.value:0,loss_end=support_end;
    bool active=trusted->open_store_start.present,conflict=trusted->open_store_conflict;
    for (size_t begin=0;begin<count;) {
        size_t end=begin+1;
        while (end<count && records[end].record.ts==records[begin].record.ts) { PGWT_LIFE_WORK(L_CONTROL,1);++end; }
        for (size_t i=begin;i<end;++i) {
            PGWT_LIFE_WORK(L_CONTROL,1);const pgwt_stream_record *r=&records[i].record;
            if (r->kind==68 || (r->kind==60 && (r->val&255)==4)) {
                if (active && conflict) needs_batch=life_departure("active_store_conflict");
                active=conflict=false;
            }
        }
        for (size_t i=begin;i<end;++i) {
            PGWT_LIFE_WORK(L_CONTROL,1);const pgwt_stream_record *r=&records[i].record;
            if (raw_call_kind(r->kind) && r->ts<r->end) {
                if (r->ts<support_end || r->ts<loss_end || active) {
                    PGWT_LIFE_ROW(13);PGWT_LIFE_ROW(14);needs_batch=life_departure("strict_support_overlap");
                }
                if (r->end>support_end) support_end=r->end;
            }
            if (r->kind==68 && r->ts<r->end) {
                if (r->ts<support_end) { PGWT_LIFE_ROW(14);needs_batch=life_departure("strict_call_loss_overlap"); }
                if (r->end>loss_end) loss_end=r->end;
            }
            if (r->kind==1) {
                if (active && conflict) needs_batch=life_departure("active_store_conflict");
                if (r->val && r->ts<support_end) { PGWT_LIFE_ROW(13);needs_batch=life_departure("strict_support_overlap"); }
                active=r->val!=0;conflict=false;
            }
            if (r->kind==50) {
                /* W R19 sends a changed conflicted fragment and its dependent
                 * call annotations to B. Exit adds a source to that relation
                 * just as a closing store or barrier does. */
                if (active && conflict) {
                    PGWT_LIFE_ROW(13);needs_batch=life_departure("active_store_conflict");
                }
                active=false;conflict=false;
            }
        }
        begin=end;
    }
    if (count && ((!trusted->cut.h.present && sequence) || life_closed(trusted)))
        needs_batch = life_departure(!trusted->cut.h.present ? "null_h_initialization" : "closed_lifetime");
    if (!option_equal(trusted->input.exit_stamp, cut->exit_stamp) && !exit_seen && !rc) rc = -4;
    if (count > UINT64_MAX - trusted->raw_count) rc = -4;
    pgwt_waits_machine *candidate = NULL;
    if (!rc && !needs_batch) {
        pgwt_waits_machine *origin = machine_origin((pgwt_waits_machine *)trusted);
        if (origin->leases == SIZE_MAX) rc = -4;
        if (!rc) rc = lalloc(memory, sizeof(*candidate) + LIFE_FIXED, (void **)&candidate);
        if (!rc) {
            *candidate = *trusted;
            candidate->origin = origin;
            candidate->leases = 0;
            candidate->change_root = 0;
            ++origin->leases;
            candidate->cut = *cut;
            candidate->input.stop = cut->W;
            candidate->input.exit_stamp = cut->exit_stamp;
            size_t prepared_end=0;
            for (size_t i = 0; i < count && !rc; ++i) {
                PGWT_LIFE_WORK(L_CONTROL, 1);
                if (i==prepared_end) {
                    prepared_end=i+1;
                    while (prepared_end<count && records[prepared_end].record.ts==records[i].record.ts) {
                        PGWT_LIFE_WORK(L_CONTROL,1);++prepared_end;
                    }
                    for (size_t j=i;j<prepared_end && !rc;++j) {
                        PGWT_LIFE_WORK(L_CONTROL,1);const pgwt_stream_record *r=&records[j].record;
                        if (r->kind==68 || (r->kind==60 && (r->val&255)==4)) rc=interrupt_fragment(candidate,r,false);
                        if ((r->kind==60 && (r->val&255)>=1 && (r->val&255)<=5) || r->kind==67 ||
                            (raw_call_kind(r->kind) && (r->flags&(128|256|512)))) keep_max(&candidate->read_barrier,r->ts);
                        if (r->kind==68) keep_max(&candidate->loss_end,r->end);
                    }
                }
                uint64_t offset = origin->future_raw.length;
                if (!rc) rc = file_seek(&origin->future_raw, offset);
                if (!rc) rc = file_write(&origin->future_raw, &records[i], sizeof(records[i]));
                if (!rc) rc = node_insert(origin, candidate->raw_root, candidate->raw_count, offset, &candidate->raw_root);
                if (!rc) rc = node_insert(origin, candidate->ordinal_root, records[i].ordinal, offset, &candidate->ordinal_root);
                if (!rc && records[i].record.kind == 60 && (records[i].record.val & 255) == 4)
                    rc = node_insert(origin, candidate->hook4_root, records[i].record.ts, 1, &candidate->hook4_root);
                if (!rc && records[i].record.seq) rc = node_insert(origin, candidate->sequence_root, records[i].record.seq,
                                                                  candidate->raw_count, &candidate->sequence_root);
                if (!rc) ++candidate->raw_count;
                if (!rc && records[i].record.seq) ++candidate->positive_count;
                if (!rc) rc = resume_record(candidate, &records[i].record, true);
                if (!rc) rc = retain_reads(candidate, &records[i].record, true);
            }
            if (!rc) rc = file_flush(&origin->future_raw);
            if (!rc) rc = file_flush(&origin->future_observations);
            if (!rc) rc = file_flush(&origin->nodes);
            if (!rc) rc = machine_manifest(candidate);
        }
    }
    if (records) memory.release(memory.ctx, records, capacity * sizeof(*records));
    if (rc) {
        if (candidate) (void)pgwt_waits_machine_close(candidate);
        return rc;
    }
    if (needs_batch) return 0;
    *step = PGWT_LIFE_READY;
    *out = candidate;
    return 0;
}

static int cow_interruption(pgwt_waits_machine *m, const pgwt_waits_observation *o, uint64_t root,
                             pgwt_waits_optional *stamp)
{
    *stamp = (pgwt_waits_optional){false, 0};
    if (strcmp(o->end_status, "unobserved")) return 0;
    uint64_t retained;bool found;
    LTRY(node_find(machine_origin(m),m->interruption_root,o->id,&retained,&found));
    if (found) { if (retained<o->observed_at) return -3;*stamp=(pgwt_waits_optional){true,retained};return 0; }
    graph_sources source = {machine_origin(m), root, o->source_seqs.count};
    uint32_t values[256];
    for (uint64_t at = 0; at < source.count;) {
        size_t got;
        LTRY(graph_read(&source, at, values, 256, &got));
        if (!got) return -3;
        for (size_t i = 0; i < got; ++i) {
            PGWT_LIFE_WORK(L_CONTROL, 1);
            life_raw raw;
            LTRY(raw_by_sequence(m, values[i], &raw));
            const pgwt_stream_record *r = &raw.record;
            if ((r->kind == 61 || r->kind == 68 || (r->kind == 60 && (r->val & 255) == 4)) &&
                r->ts >= o->observed_at && (!stamp->present || r->ts < stamp->value))
                *stamp = (pgwt_waits_optional){true, r->ts};
        }
        at += got;
    }
    return stamp->present ? 0 : -4;
}
static int cow_advance_live(pgwt_life *life, const pgwt_life *trusted, uint64_t start, cow_items *catalogs)
{
    PGWT_LIFE_ROW(27);
    const pgwt_life *cache = trusted;
    if (!cache->cumulative && cache->origin && same_live_cut(&cache->waits->cut, &cache->origin->waits->cut)) cache = cache->origin;
    if (!cache->cumulative) return life_init_live(life);
    uint64_t oldW = trusted->waits->cut.W, W = life->waits->cut.W;
    bool equivalent = !life->accounting.envelope_start.present || W <= UINT64_C(60000000000) ||
        W - UINT64_C(60000000000) <= life->accounting.envelope_start.value;
    pgwt_a_cursor catalog_cursor = {catalogs, cow_items_rewind, cow_items_next};
    pgwt_a_item context;
    LTRY(tape_item(life_accounting(life), PGWT_A_LIFE, 0, &context));
    for (unsigned mode = 0; mode < 2; ++mode) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if (mode && W <= UINT64_C(60000000000)) { life->trailing = life->cumulative;break; }
        if (mode && equivalent) break;
        pgwt_a_window before = {true, 0, oldW}, after = {true, 0, W};
        void *source = cache->cumulative;
        void **destination = &life->cumulative;
        if (mode) {
            if (oldW > UINT64_C(60000000000)) before.l = oldW - UINT64_C(60000000000);
            after.l = W - UINT64_C(60000000000);source = cache->trailing;destination = &life->trailing;
        }
        LTRY(pgwt_accounting_live_clone(source, after, &life->waits->config.memory, destination));
        LTRY(pgwt_accounting_live_catalog(*destination, &catalog_cursor));
        LTRY(pgwt_accounting_live_context(*destination, &context));
        if (before.l < after.l) {
            pgwt_a_window region = {true, before.l, after.l};
            live_cursor leaving;live_cursor_init(&leaving, trusted, region);leaving.range.no_catalogs = true;
            pgwt_a_cursor cursor = {&leaving, live_rewind, live_next};
            LTRY(pgwt_accounting_live_reclip(*destination, &cursor, before, after));
        }
    }
    LTRY(life_advance_split(life,&trusted->waits->cut,start));
    pgwt_a_window changed = {true, start, W}, cumulative = {true, 0, W}, trailing = {true, 0, W};
    if (W > UINT64_C(60000000000)) trailing.l = W - UINT64_C(60000000000);
    for (unsigned insert = 0; insert < 2; ++insert) {
        live_cursor state;live_cursor_init(&state, insert ? life : trusted, changed);
        state.range.no_catalogs = true;
        pgwt_a_cursor cursor = {&state, live_rewind, live_next};
        LTRY(pgwt_accounting_live_adjust_pair(life->cumulative, life->trailing, &cursor, cumulative, trailing, insert != 0));
    }
    if (W > UINT64_C(60000000000) && equivalent)
        LTRY(pgwt_accounting_live_clone(life->cumulative, trailing, &life->waits->config.memory, &life->trailing));
    return life_checkpoint_live(life);
}
static int cow_resume(pgwt_life *life, const pgwt_life *trusted, pgwt_waits_cursor *delta)
{
    life_tape *t = &life->accounting, *old = life_accounting(trusted);
    pgwt_waits_machine *m = life->waits;
    uint64_t oldb = trusted->waits->cut.b, start = trusted->waits->cut.W;
    /* The left edge includes an adjacent old segment: adding an endpoint pair
     * at h can repair that whole segment's scheduler facts. */
    LTRY(cow_floor_segment(old, oldb, &start));
    /* Open-fragment pending status applies from its original opening, even
     * where a closed fragment has exactly the same geometric support. Closing
     * or replacing it must refresh those old contributions once. */
    if (trusted->waits->open_store_start.present &&
        (!option_equal(trusted->waits->open_store_start, m->open_store_start) ||
         trusted->waits->open_store_id != m->open_store_id) &&
        trusted->waits->open_store_start.value < start)
        start = trusted->waits->open_store_start.value;
    const pgwt_life_cut *before = &trusted->waits->cut, *after = &m->cut;
    if (!option_equal(before->h, after->h)) {
        if (!before->h.present) start = 0;
        else if (!old->envelope_start.present || before->h.value != old->envelope_start.value)
            LTRY(cow_floor_segment(old, before->h.value, &start));
    }
    PGWT_LIFE_ROW(17);
    uint64_t oldquals[7];memcpy(oldquals, t->qual_counts, sizeof(oldquals));
    cow_items tails, records, catalogs, new_boundaries;
    memset(&tails, 0, sizeof(tails));memset(&records, 0, sizeof(records));memset(&catalogs, 0, sizeof(catalogs));
    memset(&new_boundaries, 0, sizeof(new_boundaries));
    tails.memory = records.memory = catalogs.memory = new_boundaries.memory = m->config.memory;
    pgwt_a_window edge = {true, oldb, oldb};
    int rc = 0;
    if (trusted->waits->open_store_start.present) rc = cow_intersections(t, COW_SUPPORT, t->roots[COW_SUPPORT], edge, true, &tails);
    if (!rc && t->pending_masks) rc = cow_intersections(t, COW_MASK, t->roots[COW_MASK], edge, true, &tails);
    /* Retain original delta ordinals as A raw keys; no prefix replay. */
    if (!rc) rc = delta->rewind(delta->ctx);
    while (!rc) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        pgwt_stream_record r;uint64_t ordinal;bool eof;
        rc = delta->next(delta->ctx, &r, &ordinal, &eof);
        if (rc || eof) break;
        pgwt_a_item raw;
        memset(&raw, 0, sizeof(raw));raw.raw_ordinal = (pgwt_waits_optional){true, ordinal};
        /* The temporary item carries no pointers and is never published. */
        memcpy(&raw.value, &r, sizeof(r));
        rc = cow_items_add(&records, &raw);
    }
    size_t next_store = SIZE_MAX;
    for (size_t end=records.count;end;) {
        pgwt_stream_record r;memcpy(&r,&records.items[end-1].value,sizeof(r));
        size_t begin=end-1;
        while (begin) {
            pgwt_stream_record previous;memcpy(&previous,&records.items[begin-1].value,sizeof(previous));
            PGWT_LIFE_WORK(L_CONTROL,1);if (previous.ts!=r.ts) break;--begin;
        }
        for (size_t i=begin;i<end;++i) {
            PGWT_LIFE_WORK(L_CONTROL,1);memcpy(&r,&records.items[i].value,sizeof(r));
            if (r.kind==1) { next_store=i;break; }
        }
        for (size_t i=begin;i<end;++i) { PGWT_LIFE_WORK(L_CONTROL,1);records.items[i].id=next_store; }
        end=begin;
    }
    for (size_t i = 0; i < tails.count && !rc; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        pgwt_a_item item = tails.items[i];
        if (item.tag == PGWT_A_SUPPORT && item.value.support.e == oldb && item.observation_id.present) {
            pgwt_waits_observation o;const char *notes[LIFE_NOTES];uint64_t root;
            rc = get_observation(trusted->waits, item.observation_id.value, &o, notes, &root);
            if (!rc && !strcmp(o.end_status, "unknown_at_stop")) {
                item.value.support.e = after->b;
                rc = cow_replace(t, &item, false);
            }
        } else if (item.tag == PGWT_A_MASK && item.value.mask.e == oldb) {
            life_raw raw;bool found;
            rc = raw_by_ordinal(m, item.raw_ordinal.value, &raw, &found);
            if (!rc && found && raw.record.kind == 60) {
                item.value.mask.e = after->b;
                if (next_store != SIZE_MAX) {
                    pgwt_stream_record record;memcpy(&record, &records.items[next_store].value, sizeof(record));
                    if (record.ts < item.value.mask.e) item.value.mask.e = record.ts;
                }
                if (item.value.mask.e != after->b) --t->pending_masks;
                rc = cow_replace(t, &item, false);
            }
        }
    }
    for (size_t i = 0; i < records.count && !rc; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        pgwt_stream_record r;
        memcpy(&r, &records.items[i].value, sizeof(r));
        uint64_t ordinal = records.items[i].raw_ordinal.value;
        if (r.kind == 68 || (r.kind == 60 && (r.val & 255) == 4)) {
            pgwt_a_item mask;
            memset(&mask, 0, sizeof(mask));mask.tag = PGWT_A_MASK;
            mask.raw_ordinal = (pgwt_waits_optional){true, ordinal};mask.value.mask.s = r.ts;
            mask.value.mask.e = r.kind == 68 ? r.end : after->b;
            if (r.kind == 60 && records.items[i].id != SIZE_MAX) {
                pgwt_stream_record record;memcpy(&record, &records.items[records.items[i].id].value, sizeof(record));
                if (record.ts < mask.value.mask.e) mask.value.mask.e = record.ts;
            }
            if (r.kind == 60 && mask.value.mask.e == after->b) ++t->pending_masks;
            rc = cow_replace(t, &mask, false);
            if (!rc) rc = cow_floor_segment(old, r.ts, &start);
            pgwt_a_item boundary;
            memset(&boundary, 0, sizeof(boundary));boundary.tag = PGWT_A_BOUNDARY;
            boundary.value.boundary.stamp = r.ts;boundary.value.boundary.roles = 8;
            if (!rc) rc = cow_items_add(&new_boundaries, &boundary);
            if (!rc && mask.value.mask.s == mask.value.mask.e) rc = cow_items_add(&new_boundaries, &mask);
        }
        if (!rc && (r.kind==62 || r.kind==63)) {
            pgwt_a_item support;memset(&support,0,sizeof(support));support.tag=PGWT_A_SUPPORT;
            support.raw_ordinal=(pgwt_waits_optional){true,ordinal};support.value.support.s=r.ts;support.value.support.e=r.end;
            rc=cow_replace(t,&support,false);
            if (!rc && r.ts==r.end) rc=cow_items_add(&new_boundaries,&support);
            if (!rc) rc=cow_floor_segment(old,r.ts,&start);
        }
        if (!rc && r.kind == 67) {
            pgwt_a_item support;
            memset(&support, 0, sizeof(support));support.tag = PGWT_A_SUPPORT;
            support.raw_ordinal = (pgwt_waits_optional){true, ordinal};
            support.value.support.s = support.value.support.e = r.ts;
            support.value.support.uncertain = true;support.value.support.cause = "start_unknown";
            if (r.seq > 1) {
                life_raw previous;
                rc = raw_by_sequence(m, r.seq - 1, &previous);
                if (!rc) support.value.support.s = observation_stamp(&previous.record);
            }
            if (!rc) rc = cow_replace(t, &support, false);
            if (!rc && support.value.support.s == support.value.support.e) rc = cow_items_add(&new_boundaries, &support);
            if (!rc) rc = cow_floor_segment(old, support.value.support.s, &start);
        }
        if (!rc) rc = cow_delta_snapshots(t, &r, &start);
    }
    /* W records exactly which observations changed during this append. A
     * annotation/provenance-only change shares its support and count. */
    node_iterator changed;
    memset(&changed, 0, sizeof(changed));changed.origin = machine_origin(m);changed.next = m->change_root;
    while (!rc) {
        life_node node;bool eof;
        rc = node_next(&changed, &node, &eof);if (rc || eof) break;
        pgwt_waits_observation o;const char *notes[LIFE_NOTES];uint64_t root;
        /* The generation's change tree already carries the latest immutable
         * observation locator. Do not search the observation tree again. */
        rc = future_read_observation(machine_origin(m), node.value, node.key, &o, notes, &root);
        pgwt_waits_optional interruption;
        if (!rc) rc = cow_interruption(m, &o, root, &interruption);
        pgwt_a_item support, count;bool has_count = false;
        if (!rc) rc = pgwt_accounting_retained_observation(&m->input, &o, interruption, &m->config.memory, &support, &count, &has_count);
        uint64_t key[4];cow_node prior;bool found = false;
        if (!rc) rc = cow_key(t, &support, PGWT_A_SUPPORT, key);
        if (!rc) rc = cow_find(t, PGWT_A_SUPPORT, key, &prior, &found);
        bool same = false;
        if (!rc && found) {
            pgwt_a_item previous;
            rc = cow_decode(t, PGWT_A_SUPPORT, &prior, &previous);
            same = !rc && cow_support_equal(&support, &previous, true);
            if (!rc && !cow_support_equal(&support, &previous, false) && previous.value.support.s < start)
                start = previous.value.support.s;
        }
        if (!rc && !same && support.value.support.word.known) {
            pgwt_a_item row;memset(&row, 0, sizeof(row));row.tag = PGWT_A_ROW;
            row.value.row = (pgwt_a_row){"named_wait", NULL, support.value.support.word};
            uint64_t row_key[4];cow_node existing;bool have_row;
            rc = cow_key(t, &row, PGWT_A_ROW, row_key);
            if (!rc) rc = cow_find(t, PGWT_A_ROW, row_key, &existing, &have_row);
            if (!rc && !have_row) rc = cow_items_add(&catalogs, &row);
        }
        if (!rc && !same) {
            if (support.value.support.s < start) start = support.value.support.s;
            rc = cow_replace(t, &support, false);
            if (!rc && support.value.support.s == support.value.support.e) rc = cow_items_add(&new_boundaries, &support);
        }
        if (!rc && has_count) rc = cow_count_masks(t, &support, &count);
        if (!rc && has_count) rc = cow_replace(t, &count, false);
        pgwt_a_item observation;
        memset(&observation, 0, sizeof(observation));observation.tag = PGWT_A_OBSERVATION;
        observation.value.observation.id = node.key;
        if (!rc && node.value == UINT64_MAX) rc = -4;
        if (!rc) rc = cow_set_value(t, PGWT_A_OBSERVATION, &observation, 1, false, node.value + 1, NULL);
    }
    /* Synthetic open counts move with W, even when only provenance changed. */
    uint64_t count_at = 0;
    if (!rc) rc = index_lower(t, PGWT_A_COUNT, before->W, false, false, &count_at);
    while (!rc && count_at < t->manifest.counts[PGWT_A_COUNT]) {
        pgwt_a_item item;
        rc = tape_item(t, PGWT_A_COUNT, count_at, &item);
        if (rc || item.value.count.stamp != before->W) break;
        if (!strcmp(item.value.count.category, "open_at_stop") && before->W != after->W) {
            item.value.count.stamp = after->W;rc = cow_replace(t, &item, false);
        } else ++count_at;
    }
    if (!rc) rc = cow_region(t, start, oldb, &new_boundaries);
    if (!rc) t->cow_virtual = false;
    bool qualifications_changed = false;
    PGWT_LIFE_ROW(34);
    for (unsigned i = 0; i < 7 && !rc; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        if ((oldquals[i] != 0) != (t->qual_counts[i] != 0)) qualifications_changed = true;
    }
    if (!rc && qualifications_changed) rc = cow_publish_quals(t);
    if (!rc) rc = cow_advance_live(life, trusted, start, &catalogs);
    if (!rc) rc = cow_manifest(t);
    if (!rc) rc = file_flush(&tape_physical(t)->cow);
    if (!rc) rc = file_flush(&tape_physical(t)->updates);
    cow_items_close(&tails);cow_items_close(&records);cow_items_close(&catalogs);cow_items_close(&new_boundaries);
    return rc;
}

/* Private layout qualification: sparse session files exercise real offsets
 * above 2^32 without materializing a multi-gigabyte lifetime in memory. */
static int sparse_sources(void *ctx, uint64_t index, uint32_t *out, size_t capacity, size_t *got)
{
    (void)ctx;
    if (!got || index > 2 || (capacity && !out)) return -4;
    *got = 0;
    while (index < 2 && *got < capacity) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        out[(*got)++] = index ? UINT32_MAX : 1;
        ++index;
    }
    return 0;
}
int pgwt_life_sparse_check(const pgwt_life_config *config, uint64_t *checked_offset)
{
    if (checked_offset) *checked_offset = 0;
    pgwt_life_config normalized;
    if (!checked_offset || life_config_normalize(config, &normalized, true)) return -4;
    config = &normalized;
    life_tape *t = NULL;
    LTRY(lalloc(config->memory, sizeof(*t) + LIFE_FIXED, (void **)&t));
    memset(t, 0, sizeof(*t));
    int token = 0;
    uint64_t offset = (UINT64_C(1) << 32) + 65536;
    int rc = tape_open(t, config, &token);
    if (!rc) rc = file_seek(&t->data, offset);
    if (!rc) rc = file_seek(&t->sources, offset);
    if (!rc) rc = file_seek(&t->indexes, offset);
    pgwt_a_item item;
    memset(&item, 0, sizeof(item));
    item.tag = PGWT_A_OBSERVATION;
    item.raw_ordinal = (pgwt_waits_optional){true, (UINT64_C(1) << 40) + 7};
    pgwt_waits_observation *o = &item.value.observation;
    o->id = o->episode = UINT32_MAX;
    o->observed_at = UINT64_MAX - 1;
    o->kind = "open_at_stop";
    o->word_status = "store";
    o->timing_source = "store_probe";
    o->call_family = "none";
    o->start_status = "unobserved";
    o->end_status = "unknown_at_stop";
    o->ownership = "unknown";
    o->source_seqs = (pgwt_waits_sources){2, NULL, sparse_sources};
    if (!rc) rc = tape_emit(t, &item);
    if (!rc) rc = tape_seal(t);
    /* Evict the last source page, forcing a real wide seek/read below. */
    uint32_t zero = UINT32_MAX;
    if (!rc) rc = file_seek(&t->sources, 0);
    if (!rc) rc = file_read(&t->sources, &zero, sizeof(zero));
    if (!rc && zero) rc = -4;
    if (!rc) rc = tape_item(t, PGWT_A_OBSERVATION, 0, &item);
    uint32_t sources[2] = {0, 0};
    size_t got = 0;
    if (!rc) rc = item.value.observation.source_seqs.read(item.value.observation.source_seqs.ctx,
                                                         0, sources, 2, &got);
    if (!rc && (got != 2 || sources[0] != 1 || sources[1] != UINT32_MAX ||
        item.raw_ordinal.value != (UINT64_C(1) << 40) + 7 || item.value.observation.id != UINT32_MAX)) rc = -4;
    life_index entry;
    if (!rc) rc = index_read(t, PGWT_A_OBSERVATION, 0, &entry);
    if (!rc && (entry.s != UINT32_MAX || entry.id || t->manifest.begin[PGWT_A_OBSERVATION] != offset ||
        t->manifest.index_begin[PGWT_A_OBSERVATION] != offset)) rc = -4;
    int closed = tape_close(t);
    if (!rc) rc = closed;
    config->memory.release(config->memory.ctx, t, sizeof(*t) + LIFE_FIXED);
    if (!rc) *checked_offset = offset;
    return rc;
}

/* Public boundaries share one working set with their internal calls. Keep
 * the reducers above unchanged and drain touched files once at the boundary. */
#undef pgwt_waits_machine_close
#undef pgwt_waits_machine_open
#undef pgwt_waits_machine_rebuild
#undef pgwt_waits_machine_project
#undef pgwt_life_close
#undef pgwt_life_open
#undef pgwt_life_rebuild
#undef pgwt_life_replay
#undef pgwt_life_resume
#undef pgwt_life_live_project
#undef pgwt_life_project
#undef pgwt_life_replay_range
#undef pgwt_life_compare
#undef pgwt_life_compare_audit
#undef pgwt_waits_machine_resume
#undef pgwt_life_observations

#define LIFE_CHECKED_CALL(name, parameters, arguments, shortcut, on_error) \
int name parameters { \
    shortcut; \
    life_call call;life_call_begin(&call); \
    int rc = name##_impl arguments; \
    rc = life_call_end(&call, rc); \
    if (rc) { on_error; } \
    return rc; \
}
#define LIFE_CALL(name, parameters, arguments) \
    LIFE_CHECKED_CALL(name, parameters, arguments, (void)0, (void)0)
#define LIFE_OUTPUT_CALL(name, parameters, arguments, close_output, reset_step) \
int name parameters { \
    life_call call;life_call_begin(&call); \
    int rc = name##_impl arguments; \
    int released = life_call_end(&call, rc); \
    if (!rc && released && out && *out) { \
        (void)close_output(*out);*out = NULL;reset_step; \
    } \
    return released; \
}
LIFE_CALL(pgwt_waits_machine_close, (pgwt_waits_machine *m),
    (m))
LIFE_OUTPUT_CALL(pgwt_waits_machine_open, (const pgwt_life_config *c, const pgwt_waits_input *in, pgwt_waits_machine **out),
    (c, in, out), pgwt_waits_machine_close, (void)0)
LIFE_OUTPUT_CALL(pgwt_waits_machine_rebuild, (const pgwt_life_config *c, const pgwt_waits_input *in, pgwt_waits_cursor *complete, const pgwt_life_cut *cut, pgwt_waits_machine **out),
    (c, in, complete, cut, out), pgwt_waits_machine_close, (void)0)
LIFE_CHECKED_CALL(pgwt_waits_machine_project, (const pgwt_waits_machine *machine, const pgwt_waits_sink *sink, pgwt_waits_result *result),
    (machine, sink, result),
    if (!sink) return pgwt_waits_machine_project_impl(machine, sink, result),
    if (result) { result->verdict = PGWT_STREAM_INTERNAL_ERROR;result->source_token = NULL; })
LIFE_CALL(pgwt_life_close, (pgwt_life *life),
    (life))
LIFE_OUTPUT_CALL(pgwt_life_open, (const pgwt_life_config *c, const pgwt_waits_input *in, pgwt_life **out),
    (c, in, out), pgwt_life_close, (void)0)
LIFE_OUTPUT_CALL(pgwt_life_rebuild, (const pgwt_life *trusted, pgwt_waits_cursor *complete, const pgwt_life_cut *cut, pgwt_life **out),
    (trusted, complete, cut, out), pgwt_life_close, (void)0)
LIFE_CALL(pgwt_life_replay, (const pgwt_life *life, const pgwt_a_sink *sink),
    (life, sink))
LIFE_OUTPUT_CALL(pgwt_life_resume, (const pgwt_life *trusted, pgwt_waits_cursor *delta, const pgwt_life_cut *cut, pgwt_life **out, pgwt_life_step *step),
    (trusted, delta, cut, out, step), pgwt_life_close, *step = PGWT_LIFE_NEEDS_BATCH)
LIFE_CALL(pgwt_life_live_project, (const pgwt_life *life, const pgwt_life_query *q, const pgwt_a_json *summary, const pgwt_a_json *segments),
    (life, q, summary, segments))
LIFE_CALL(pgwt_life_project, (const pgwt_life *life, const pgwt_life_query *q, const pgwt_waits_sink *waits, const pgwt_a_json *json),
    (life, q, waits, json))
LIFE_CALL(pgwt_life_replay_range, (const pgwt_life *life, pgwt_a_window window, const pgwt_a_sink *sink),
    (life, window, sink))
LIFE_CHECKED_CALL(pgwt_life_compare, (const pgwt_life *trusted, const pgwt_life *candidate, pgwt_life_comparison *out),
    (trusted, candidate, out), (void)0, if (out) memset(out, 0, sizeof(*out)))
LIFE_CHECKED_CALL(pgwt_life_compare_audit, (const pgwt_life *trusted, const pgwt_life *candidate, pgwt_life_comparison *out),
    (trusted, candidate, out), (void)0, if (out) memset(out, 0, sizeof(*out)))
LIFE_OUTPUT_CALL(pgwt_waits_machine_resume, (const pgwt_waits_machine *trusted, pgwt_waits_cursor *delta, const pgwt_life_cut *cut, pgwt_waits_machine **out, pgwt_life_step *step),
    (trusted, delta, cut, out, step), pgwt_waits_machine_close, *step = PGWT_LIFE_NEEDS_BATCH)
/* The as-of coordinator's indexed observation page: the files it pages are
 * drained at this boundary like every other public read. A release failure
 * still reports no page (the impl's own error contract). */
LIFE_CHECKED_CALL(pgwt_life_observations, (const pgwt_life *life, uint64_t after_id, size_t limit, const pgwt_waits_sink *sink, pgwt_waits_optional *last_id, bool *more),
    (life, after_id, limit, sink, last_id, more), (void)0,
    if (last_id) *last_id = ((pgwt_waits_optional){false, 0}); if (more) *more = false)
#undef LIFE_CALL
#undef LIFE_CHECKED_CALL
#undef LIFE_OUTPUT_CALL
