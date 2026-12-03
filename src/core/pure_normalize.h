#ifndef PGWT_PURE_NORMALIZE_H
#define PGWT_PURE_NORMALIZE_H
#include "pure_sort.h"
#include "pure_waits.h"

typedef pgwt_waits_memory pgwt_normalize_memory;
typedef struct pgwt_normalize pgwt_normalize;
typedef struct pgwt_normalize_cursor pgwt_normalize_cursor;
typedef struct {
    void *ctx;
    uint64_t size;
    int (*read)(void *, uint64_t offset, unsigned char *, size_t capacity, size_t *count);
    int (*origin)(void *, uint64_t record_index, uint64_t *ordinal, uint64_t *physical_offset);
} pgwt_normalize_source;
typedef enum { PGWT_NORMALIZE_WHOLE, PGWT_NORMALIZE_K_PREFIX } pgwt_normalize_mode;
typedef struct {
    pgwt_normalize_memory memory;
    const char *scratch_dir;
    size_t buffer_bytes;
    unsigned fan_in;
} pgwt_normalize_config;
typedef struct {
    const void *source_token;
    pgwt_stream_writer writer;
    pgwt_normalize_mode mode;
    uint64_t W;
} pgwt_normalize_input;
typedef struct {
    pgwt_stream_reason verdict;
    const void *source_token;
    pgwt_stream_writer writer;
    bool nice_opt_in, test_only_kinds_present;
    uint64_t lifetime_count;
    pgwt_waits_optional stop;
} pgwt_normalize_result;

/* Execution: 0 success (including a contract refusal), -1 LIMIT, -2 OOM,
 * -3 IO, -4 ARGUMENT/OVERFLOW, -5 CANCELLED; callback codes propagate.
 * On execution failure *session is NULL and result is INTERNAL_ERROR/null.
 * On a contract refusal *session is NULL; only verdict/token are meaningful.
 * WHOLE implements S r3. K_PREFIX checks all local/text grammar before strict
 * stamp<W selection, ignores external writer evidence and omits exactly the
 * three whole-run completion/close requirements. VALID in this mode is only
 * a prefix verdict, never a successful whole-run certificate.
 * Config, source and input are borrowed for build; sessions own copied records.
 * Accountants and their contexts outlive the session and its cursor leases.
 * Buffers default in callers to 8 MiB / fan-in 16 (explicit config required).
 * Every lease must close before its session; independent leases can rewind.
 */
int pgwt_normalize_record(const unsigned char raw[64], pgwt_stream_record *, bool *process,
                         bool *run, uint64_t *stamp, uint32_t *local_faults);
int pgwt_normalize_build(const pgwt_normalize_config *, const pgwt_normalize_input *,
                        const pgwt_normalize_source *, pgwt_normalize **, pgwt_normalize_result *);
int pgwt_normalize_lifetime(pgwt_normalize *, uint64_t index, pgwt_waits_input *);
int pgwt_normalize_cursor_open(pgwt_normalize *, bool run, uint64_t index,
                              pgwt_normalize_cursor **, pgwt_waits_cursor *);
int pgwt_normalize_cursor_close(pgwt_normalize_cursor *);
int pgwt_normalize_close(pgwt_normalize *);
#endif
