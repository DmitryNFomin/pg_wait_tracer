/* Finished-mode engine driver for the kept-recording replay (Refs #1007).
 *
 * Reads one legacy k22/k22sync capture stream on stdin (64-byte records with
 * interleaved legacy kind-90 checkpoints, each consumed whole by its declared
 * length and never forwarded), and evaluates it through the production
 * engine with diagnostic syscall seams: pgwt_normalize_build (WHOLE mode, actual writer close evidence),
 * pgwt_accounting_wake, then for every lifetime pgwt_life_open,
 * pgwt_life_rebuild with an actual-finish cut and pgwt_life_project of one
 * finished window. Ordinary records keep their original 0-based record
 * ordinal (kind-90 checkpoints count as records) and physical byte offset.
 * Every allocation is charged to one accountant capped at --allowance.
 * The legacy kind-90 records are not production K containers; checkpoint
 * mode is not implemented here.
 *
 * Build (replay.py --build-engine does the same):
 *   cc -std=c11 -O2 -Wall -Wextra -Werror -pedantic -Isrc/core \
 *      -include tests/pure_pipeline_load/engine_hooks.h tests/pure_pipeline_load/engine.c \
 *      src/core/pure_stream.c src/core/pure_sort.c src/core/pure_normalize.c \
 *      src/core/pure_waits.c src/core/pure_accounting.c src/core/pure_life.c -o engine
 *
 * Usage: engine --allowance BYTES --scratch DIR --ordinary-bytes N [--raw-bytes N]
 *               --writer-close OK|ERROR|UNKNOWN --writer-errors N|unknown
 *               [--dump FILE]
 * --dump writes each lifetime's projected answer object (the exact bytes the
 * output digest covers) followed by one newline, in evaluation order.
 * Output: key=value lines; the last line is ENGINE_OUTCOME. Exit 0 for every
 * explicit outcome (COMPLETED, RESOURCE_LIMIT, REFUSED), 2 otherwise.
 */
#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _XOPEN_SOURCE 700
#define _DEFAULT_SOURCE
#include "pure_accounting.h"
#include "pure_normalize.h"
#include <errno.h>
#include <ftw.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/statvfs.h>
#include <time.h>
#include <unistd.h>

#define CHECKPOINT_KIND 90u
#define MAX_CHECKPOINT_BYTES (64u + ((34u + 512u + 4u * 4096u) * 8u + 324u + 63u) / 64u * 64u)
#ifndef ENGINE_NORMALIZE_BUFFER_BYTES
#define ENGINE_NORMALIZE_BUFFER_BYTES 8388608
#endif

/* ---- route counters (engine_hooks.h routes PGWT_LIFE_ROUTE here) ---- */
#define ROUTES 32u
static const char *route_name[ROUTES];
static uint64_t route_count[ROUTES];
static uint64_t route_other;
void engine_route(const char *reason)
{
    for (unsigned i = 0; i < ROUTES; ++i) {
        if (route_name[i] && !strcmp(route_name[i], reason)) { ++route_count[i];return; }
        if (!route_name[i]) { route_name[i] = reason;route_count[i] = 1;return; }
    }
    ++route_other;
}

/* ---- accountant ---- */
typedef struct {
    uint64_t limit, used, peak, refused_used, refused_request;
    bool limited;
} accountant;
static int account_alloc(void *ctx, size_t n, void **out)
{
    accountant *a = ctx;
    *out = NULL;
    if (n > a->limit - a->used) {
        if (!a->limited) { a->limited = true;a->refused_used = a->used;a->refused_request = n; }
        return -1;
    }
    void *p = malloc(n ? n : 1);
    if (!p) return -2;
    a->used += n;
    if (a->used > a->peak) a->peak = a->used;
    *out = p;
    return 0;
}
static void account_release(void *ctx, void *p, size_t n)
{
    accountant *a = ctx;
    if (!p) return;
    a->used -= n;
    free(p);
}

/* ---- scratch disk usage ---- */
static uint64_t walk_total;
static int walk_add(const char *path, const struct stat *st, int flag, struct FTW *ftw)
{
    (void)path;(void)ftw;
    if (flag == FTW_F) walk_total += (uint64_t)st->st_size;
    return 0;
}
static uint64_t disk_peak;
static const char *disk_dir;
static uint64_t disk_free_start, disk_free_min, disk_free_end;
static bool have_disk_free, disk_sampled, disk_free_start_known, disk_free_end_known;
static void sample_disk(const char *dir)
{
    int saved = errno;
    walk_total = 0;
    if (nftw(dir, walk_add, 16, FTW_PHYS) == 0 && walk_total > disk_peak) disk_peak = walk_total;
    bool first = !disk_sampled;
    disk_sampled = true;
    disk_free_end_known = false;
    struct statvfs space;
    if (!statvfs(dir, &space)) {
        uint64_t free_bytes = (uint64_t)space.f_bavail * space.f_frsize;
        if (first) { disk_free_start = free_bytes;disk_free_start_known = true; }
        if (!have_disk_free || free_bytes < disk_free_min) disk_free_min = free_bytes;
        disk_free_end = free_bytes;
        disk_free_end_known = true;
        have_disk_free = true;
    }
    errno = saved;
}
static const char *free_text(uint64_t bytes, bool known, char text[32])
{
    if (!known) return "unknown";
    (void)snprintf(text, 32, "%llu", (unsigned long long)bytes);
    return text;
}

/* Two sort tapes need 224 bytes/record. Completed P6 sessions dominate:
 * the seven short kept recordings measured up to ceil(peak/raw_records)=2462
 * bytes/record. Add 25% (ceil(2462*1.25)=3078) and 64 MiB. This empirical
 * admission estimate is not a reservation or a bound on all possible inputs.
 * Saturate on overflow so an enormous declaration cannot wrap to admission. */
static uint64_t scratch_need(uint64_t raw)
{
    uint64_t records = raw / 64 + (raw % 64 != 0);
    uint64_t margin = UINT64_C(64) << 20;
    return records > (UINT64_MAX - margin) / 3078 ? UINT64_MAX : records * 3078 + margin;
}

#include "engine_io.h"

/* ---- sequential stdin source that strips whole kind-90 checkpoints ---- */
typedef struct {
    FILE *in;
    uint64_t declared;          /* ordinary bytes promised by the caller */
    uint64_t logical;           /* ordinary bytes served */
    uint64_t physical;          /* original stream bytes consumed */
    uint64_t ordinal;           /* original records consumed (incl. kind 90) */
    uint64_t checkpoints, checkpoint_bytes, ordinary;
    unsigned char record[64];
    size_t served;              /* bytes of record already served; 64 = none pending */
    uint64_t index, record_ordinal, record_offset;
    bool have_index;
    const char *framing;
} source;
static unsigned char skip_buffer[65536];
static int framing_error(source *s, const char *reason)
{
    s->framing = reason;
    io_failure("input.framing", 0);
    return -3;
}
static int read_exact(source *s, unsigned char *p, size_t n, size_t *got)
{
    *got = fread(p, 1, n, s->in);
    if (*got != n && ferror(s->in)) { io_failure("stdin.fread", errno);return -3; }
    return 0;
}
/* Advance to the next ordinary record. Returns 0 and sets *eof at a clean end. */
static int next_ordinary(source *s, bool *eof)
{
    for (;;) {
        size_t got = 0;
        int rc = read_exact(s, s->record, 64, &got);
        if (rc) return rc;
        if (!got) { *eof = true;return 0; }
        if (got != 64) return framing_error(s, "incomplete ordinary header");
        uint16_t kind = (uint16_t)(s->record[60] | s->record[61] << 8);
        if (kind != CHECKPOINT_KIND) {
            s->record_ordinal = s->ordinal++;
            s->record_offset = s->physical;
            s->physical += 64;
            ++s->ordinary;
            s->served = 0;
            /* Scratch disk is sampled during the build too (every 65,536
             * ordinary records), not only after it: sort runs can peak there. */
            if (disk_dir && !(s->ordinary & 65535u)) sample_disk(disk_dir);
            *eof = false;
            return 0;
        }
        uint32_t size = (uint32_t)s->record[56] | (uint32_t)s->record[57] << 8 |
                        (uint32_t)s->record[58] << 16 | (uint32_t)s->record[59] << 24;
        if (size < 64 || size % 64 || size > MAX_CHECKPOINT_BYTES) return framing_error(s, "invalid checkpoint size");
        size_t left = size - 64;
        while (left) {
            size_t n = left < sizeof(skip_buffer) ? left : sizeof(skip_buffer);
            rc = read_exact(s, skip_buffer, n, &got);
            if (rc) return rc;
            if (got != n) return framing_error(s, "incomplete checkpoint body");
            left -= n;
        }
        ++s->ordinal;
        ++s->checkpoints;
        s->checkpoint_bytes += size;
        s->physical += size;
    }
}
static int source_read(void *ctx, uint64_t offset, unsigned char *out, size_t capacity, size_t *count)
{
    source *s = ctx;
    *count = 0;
    if (offset != s->logical || offset >= s->declared || !capacity) return -4;
    if (s->served == 64) {
        bool eof = false;
        int rc = next_ordinary(s, &eof);
        if (rc) return rc;
        if (eof) return framing_error(s, "fewer ordinary records than declared");
        s->index = offset / 64;
        s->have_index = true;
    }
    size_t n = 64 - s->served;
    if (n > capacity) n = capacity;
    memcpy(out, s->record + s->served, n);
    s->served += n;
    s->logical += n;
    *count = n;
    return 0;
}
static int source_origin(void *ctx, uint64_t index, uint64_t *ordinal, uint64_t *offset)
{
    source *s = ctx;
    if (!s->have_index || index != s->index) return -4;
    *ordinal = s->record_ordinal;
    *offset = s->record_offset;
    return 0;
}

/* ---- counting cursor: records delivered and reread ---- */
typedef struct {
    pgwt_waits_cursor inner;
    uint64_t delivered, pass, max_pass, rewinds;
} counting_cursor;
static int counting_rewind(void *ctx)
{
    counting_cursor *c = ctx;
    if (c->pass > c->max_pass) c->max_pass = c->pass;
    c->pass = 0;
    ++c->rewinds;
    return c->inner.rewind(c->inner.ctx);
}
static int counting_next(void *ctx, pgwt_stream_record *r, uint64_t *ordinal, bool *eof)
{
    counting_cursor *c = ctx;
    int rc = c->inner.next(c->inner.ctx, r, ordinal, eof);
    if (!rc && !*eof) { ++c->delivered;++c->pass; }
    return rc;
}

/* ---- output digest (FNV-1a 64), optionally dumped ---- */
typedef struct { uint64_t hash, bytes; FILE *dump; } digest;
static int digest_write(void *ctx, const unsigned char *p, size_t n)
{
    digest *d = ctx;
    for (size_t i = 0; i < n; ++i) d->hash = (d->hash ^ p[i]) * UINT64_C(1099511628211);
    d->bytes += n;
    if (d->dump && n && fwrite(p, 1, n, d->dump) != n) { io_failure("dump.fwrite", errno);return -3; }
    return 0;
}

static double now(void)
{
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (double)t.tv_sec + (double)t.tv_nsec / 1e9;
}
static uint64_t peak_rss_bytes(void)
{
    struct rusage u;
    if (getrusage(RUSAGE_SELF, &u)) return 0;
#ifdef __APPLE__
    return (uint64_t)u.ru_maxrss;
#else
    return (uint64_t)u.ru_maxrss * 1024u;
#endif
}
static const char *exec_name(int rc)
{
    switch (rc) {
    case 0: return "OK";
    case -1: return "LIMIT";
    case -2: return "OOM";
    case -3: return "IO";
    case -4: return "ARGUMENT";
    case -5: return "CANCELLED";
    default: return "CALLBACK";
    }
}
static bool parse_u64(const char *text, uint64_t *out)
{
    if (!text || !*text || *text == '-') return false;
    char *end = NULL;
    errno = 0;
    unsigned long long v = strtoull(text, &end, 10);
    if (!end || *end || errno == ERANGE) return false;
    *out = (uint64_t)v;
    return true;
}

int main(int argc, char **argv)
{
    uint64_t allowance = 0, declared = 0, raw = 0, write_errors = 0;
    const char *scratch = NULL, *close_text = NULL, *errors_text = NULL, *dump_path = NULL;
    bool have_allowance = false, have_declared = false, have_raw = false;
    for (int i = 1; i + 1 < argc; i += 2) {
        if (!strcmp(argv[i], "--allowance")) have_allowance = parse_u64(argv[i + 1], &allowance);
        else if (!strcmp(argv[i], "--ordinary-bytes")) have_declared = parse_u64(argv[i + 1], &declared);
        else if (!strcmp(argv[i], "--raw-bytes")) {
            if (!parse_u64(argv[i + 1], &raw)) return 2;
            have_raw = true;
        }
        else if (!strcmp(argv[i], "--scratch")) scratch = argv[i + 1];
        else if (!strcmp(argv[i], "--writer-close")) close_text = argv[i + 1];
        else if (!strcmp(argv[i], "--writer-errors")) errors_text = argv[i + 1];
        else if (!strcmp(argv[i], "--dump")) dump_path = argv[i + 1];
        else { fprintf(stderr, "engine: unknown argument %s\n", argv[i]);return 2; }
    }
    pgwt_stream_writer writer = {PGWT_STREAM_CLOSE_UNKNOWN, false, 0};
    if (close_text && !strcmp(close_text, "OK")) writer.close_status = PGWT_STREAM_CLOSE_OK;
    else if (close_text && !strcmp(close_text, "ERROR")) writer.close_status = PGWT_STREAM_CLOSE_ERROR;
    else if (!close_text || strcmp(close_text, "UNKNOWN")) { fprintf(stderr, "engine: --writer-close\n");return 2; }
    if (errors_text && !strcmp(errors_text, "unknown")) writer.errors_known = false;
    else if (parse_u64(errors_text, &write_errors)) { writer.errors_known = true;writer.write_errors = write_errors; }
    else { fprintf(stderr, "engine: --writer-errors\n");return 2; }
    if (!have_allowance || !have_declared || !scratch || argc % 2 == 0 || declared % 64) {
        fprintf(stderr, "usage: engine --allowance BYTES --scratch DIR --ordinary-bytes N "
                        "--writer-close OK|ERROR|UNKNOWN --writer-errors N|unknown [--dump FILE] < capture.stream\n");
        return 2;
    }
    if (!have_raw) raw = declared; /* compatibility for direct driver callers */
    if (raw < declared) return 2;
    uint64_t need = scratch_need(raw);
    struct statvfs space;
    if (statvfs(scratch, &space)) {
        int error = errno;
        printf("ENGINE_OUTCOME outcome=ERROR execution=IO rc=-3 operation=scratch.statvfs errno=%d error=%s\n",
               error, io_error_name(error));
        return 2;
    }
    uint64_t free_bytes = space.f_frsize && (uint64_t)space.f_bavail > UINT64_MAX / space.f_frsize ?
                          UINT64_MAX : (uint64_t)space.f_bavail * space.f_frsize;
    if (free_bytes < need) {
        printf("ENGINE_OUTCOME outcome=REFUSED verdict=DISK_INSUFFICIENT scratch_need=%llu scratch_free=%llu\n",
               (unsigned long long)need, (unsigned long long)free_bytes);
        return 0;
    }
    FILE *dump = NULL;
    if (dump_path && !(dump = fopen(dump_path, "wb"))) {
        int error = errno;
        printf("ENGINE_OUTCOME outcome=ERROR execution=IO rc=-3 operation=dump.fopen errno=%d error=%s\n",
               error, io_error_name(error));
        return 2;
    }
    disk_dir = scratch;
    static char input_buffer[1 << 20];
    setvbuf(stdin, input_buffer, _IOFBF, sizeof(input_buffer));
    accountant account = {.limit = allowance};
    pgwt_waits_memory memory = {&account, account_alloc, account_release};
    source src = {.in = stdin, .declared = declared, .served = 64};
    pgwt_normalize_source nsource = {&src, declared, source_read, source_origin};
    pgwt_normalize_config nconfig = {memory, scratch, ENGINE_NORMALIZE_BUFFER_BYTES, 16};
    pgwt_normalize_input ninput = {&src, writer, PGWT_NORMALIZE_WHOLE, 0};
    pgwt_life_config lconfig = {memory, scratch, 65536, 8};
    pgwt_normalize *session = NULL;
    pgwt_normalize_result result;
    sample_disk(scratch);
    double t0 = now();
    int rc = ENGINE_CALL(pgwt_normalize_build, &nconfig, &ninput, &nsource, &session, &result);
    sample_disk(scratch);
    /* Consume the rest of the input (whole kind-90 checkpoints, and any
     * ordinary records a refusal left unread) so that ENGINE_INPUT always
     * describes the complete stream; its ordinary count must equal the
     * declared size. */
    if (!rc && src.served == 64) {
        bool eof = false;
        int drain = 0;
        while (!drain) {
            drain = next_ordinary(&src, &eof);
            if (!drain && eof) break;
        }
        if (!drain && src.ordinary * 64 != declared) drain = framing_error(&src, "ordinary records differ from declared");
        if (drain) rc = drain;
    } else if (!rc) {
        rc = framing_error(&src, "build stopped inside a record");
    }
    pgwt_a_wake wake = {0};
    if (!rc && session) {
        pgwt_normalize_cursor *run = NULL;
        pgwt_waits_cursor run_cursor;
        rc = ENGINE_CALL(pgwt_normalize_cursor_open, session, true, 0, &run, &run_cursor);
        if (!rc) rc = ENGINE_CALL(pgwt_accounting_wake, &run_cursor, &memory, &wake);
        if (run) { int closed = ENGINE_CALL(pgwt_normalize_cursor_close, run);if (!rc) rc = closed; }
    }
    double t1 = now();
    uint64_t disk_peak_build = disk_peak;
    printf("ENGINE_INPUT raw_bytes=%llu records=%llu checkpoints=%llu checkpoint_bytes=%llu ordinary_records=%llu"
           " container=legacy-k22sync-kind90\n",
           (unsigned long long)src.physical, (unsigned long long)src.ordinal,
           (unsigned long long)src.checkpoints, (unsigned long long)src.checkpoint_bytes,
           (unsigned long long)src.ordinary);
    uint64_t lifetimes = 0, evaluated = 0, delivered = 0, reread = 0, rewinds = 0;
    digest out = {UINT64_C(14695981039346656037), 0, dump};
    if (!rc && session) {
        lifetimes = result.lifetime_count;
        uint64_t stop = result.stop.present ? result.stop.value : 0;
        for (uint64_t i = 0; i < lifetimes && !rc; ++i) {
            pgwt_waits_input in = {0};
            rc = ENGINE_CALL(pgwt_normalize_lifetime, session, i, &in);
            pgwt_normalize_cursor *lease = NULL;
            counting_cursor counted = {{0}, 0, 0, 0, 0};
            if (!rc) rc = ENGINE_CALL(pgwt_normalize_cursor_open, session, false, i, &lease, &counted.inner);
            pgwt_waits_cursor cursor = {&counted, counting_rewind, counting_next};
            uint64_t b = in.exit_stamp.present && in.exit_stamp.value < stop ? in.exit_stamp.value : stop;
            pgwt_life_cut cut = {stop, b, {false, 0}, {false, 0}, in.exit_stamp, true};
            pgwt_life *opened = NULL, *built = NULL;
            if (!rc) rc = ENGINE_CALL(pgwt_life_open, &lconfig, &in, &opened);
            if (!rc) rc = ENGINE_CALL(pgwt_life_rebuild, opened, &cursor, &cut, &built);
            if (!rc) {
                pgwt_life_query q = {{true, 0, stop}, wake, "replay-finished", 0};
                pgwt_a_json json = {&out, digest_write};
                rc = ENGINE_CALL(pgwt_life_project, built, &q, NULL, &json);
                if (!rc && dump && fputc('\n', dump) == EOF) { io_failure("dump.fputc", errno);rc = -3; }
            }
            if (counted.pass > counted.max_pass) counted.max_pass = counted.pass;
            delivered += counted.delivered;
            reread += counted.delivered - counted.max_pass;
            rewinds += counted.rewinds;
            sample_disk(scratch);
            if (built) { int closed = ENGINE_CALL(pgwt_life_close, built);if (!rc) rc = closed; }
            if (opened) { int closed = ENGINE_CALL(pgwt_life_close, opened);if (!rc) rc = closed; }
            if (lease) { int closed = ENGINE_CALL(pgwt_normalize_cursor_close, lease);if (!rc) rc = closed; }
            if (!rc) ++evaluated;
        }
    }
    double t2 = now();
    if (dump && fclose(dump)) { io_failure("dump.fclose", errno);if (!rc) rc = -3; }
    sample_disk(scratch);
    if (session) { int closed = ENGINE_CALL(pgwt_normalize_close, session);if (!rc) rc = closed; }
    sample_disk(scratch);
    double t3 = now();
    double amplification = declared ? (double)disk_peak / (double)declared : 0.0;
    char start_text[32], min_text[32], end_text[32], error_text[32];
    printf("ENGINE_COST peak_charged=%llu residual_charged=%llu peak_rss=%llu disk_peak=%llu disk_amplification=%.4f"
           " disk_peak_build=%llu scratch_need=%llu"
           " disk_free_start=%s disk_free_min_sampled=%s disk_free_end=%s"
           " io_diagnostics=normalizer_sorter build_s=%.3f query_s=%.3f finish_s=%.3f\n",
           (unsigned long long)account.peak, (unsigned long long)account.used,
           (unsigned long long)peak_rss_bytes(), (unsigned long long)disk_peak, amplification,
           (unsigned long long)disk_peak_build, (unsigned long long)need,
           free_text(disk_free_start, disk_free_start_known, start_text),
           free_text(disk_free_min, have_disk_free, min_text), free_text(disk_free_end, disk_free_end_known, end_text),
           t1 - t0, t2 - t1, t3 - t2);
    printf("ENGINE_B count=%llu reasons=finished_rebuild:%llu", (unsigned long long)evaluated,
           (unsigned long long)evaluated);
    for (unsigned i = 0; i < ROUTES && route_name[i]; ++i)
        printf(",%s:%llu", route_name[i], (unsigned long long)route_count[i]);
    if (route_other) printf(",other:%llu", (unsigned long long)route_other);
    printf(" records_delivered=%llu records_reread=%llu rewinds=%llu\n", (unsigned long long)delivered,
           (unsigned long long)reread, (unsigned long long)rewinds);
    if (rc == -1 || account.limited) {
        printf("RESOURCE_LIMIT limit=%llu used=%llu requested=%llu\n", (unsigned long long)account.limit,
               (unsigned long long)account.refused_used, (unsigned long long)account.refused_request);
        printf("ENGINE_OUTCOME outcome=RESOURCE_LIMIT lifetimes=%llu evaluated=%llu\n",
               (unsigned long long)lifetimes, (unsigned long long)evaluated);
        return 0;
    }
    if (rc) {
        printf("ENGINE_OUTCOME outcome=ERROR execution=%s rc=%d framing=%s"
               " operation=%s errno=%d error=%s normalize_phase=%u disk_free_at_error=%s\n", exec_name(rc), rc,
               src.framing ? src.framing : "none", failed_operation ? failed_operation : "unknown",
               failed_errno, io_error_name(failed_errno), failed_normalize_phase,
               free_text(disk_free_at_error, disk_free_at_error_known, error_text));
        return 2;
    }
    if (result.verdict != PGWT_STREAM_VALID) {
        printf("ENGINE_OUTCOME outcome=REFUSED verdict=%s\n", pgwt_stream_reason_name(result.verdict));
        return 0;
    }
    if (account.used) {
        printf("ENGINE_OUTCOME outcome=ERROR execution=LEAK residual_charged=%llu\n", (unsigned long long)account.used);
        return 2;
    }
    printf("ENGINE_OUTCOME outcome=COMPLETED verdict=VALID lifetimes=%llu evaluated=%llu stop=%llu"
           " output_bytes=%llu output_fnv=%016llx\n",
           (unsigned long long)lifetimes, (unsigned long long)evaluated,
           (unsigned long long)(result.stop.present ? result.stop.value : 0),
           (unsigned long long)out.bytes, (unsigned long long)out.hash);
    return 0;
}
