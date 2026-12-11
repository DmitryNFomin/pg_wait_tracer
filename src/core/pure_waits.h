#ifndef PGWT_PURE_WAITS_H
#define PGWT_PURE_WAITS_H
#include "pure_stream.h"

typedef struct { bool present; uint64_t value; } pgwt_waits_optional;
typedef struct {
    void *ctx;
    int (*alloc)(void *, size_t, void **);
    void (*release)(void *, void *, size_t);
} pgwt_waits_memory;
typedef struct {
    void *ctx;
    int (*rewind)(void *);
    int (*next)(void *, pgwt_stream_record *, uint64_t *ordinal, bool *eof);
} pgwt_waits_cursor;
typedef struct {
    uint64_t count;
    void *ctx;
    int (*read)(void *, uint64_t index, uint32_t *, size_t capacity, size_t *count);
} pgwt_waits_sources;
typedef struct {
    uint64_t id, observed_at, episode;
    uint32_t word;
    bool word_unknown, no_kernel_wait;
    const char *kind, *word_status, *timing_source, *call_family;
    const char *start_status, *end_status, *ownership;
    pgwt_waits_optional syscall, start, end, end_upper, duration_ns, call_seq;
    pgwt_waits_sources source_seqs;
    const char *const *notes;
    size_t note_count;
} pgwt_waits_observation;
typedef enum { PGWT_WAITS_UPSERT, PGWT_WAITS_DELETE } pgwt_waits_action;
typedef struct {
    void *ctx;
    int (*emit)(void *, pgwt_waits_action, const pgwt_waits_observation *);
} pgwt_waits_sink;
typedef struct {
    pgwt_stream_reason upstream;
    const void *source_token;
    bool has_lifetime;
    uint32_t pid;
    uint64_t lifetime_index, stop;
    pgwt_waits_optional exit_stamp;
} pgwt_waits_input;
typedef struct { pgwt_stream_reason verdict; const void *source_token; } pgwt_waits_result;

/* Complete S-resolved lifetime; no retained state. The cursor and input remain
 * borrowed. All workspace is allocated through memory, including fixed control
 * storage. Allocators charge capacity plus their own alignment/bookkeeping.
 * Returns 0, or -1 LIMIT, -2 OOM, -3 IO, -4 ARGUMENT/OVERFLOW, -5 CANCELLED.
 * Callback errors propagate unchanged. On failure result is INTERNAL_ERROR/null.
 * The caller stages emits and commits ONLY on success; a later callback failure
 * can follow earlier private emits. Sources/notes live only during emit.
 */
int pgwt_waits_evaluate(const pgwt_waits_input *, pgwt_waits_cursor *,
                       const pgwt_waits_memory *, const pgwt_waits_sink *,
                       pgwt_waits_result *);

/* Session-local retained state. The accountant is borrowed through close;
 * scratch_dir is copied. A candidate is private until its caller commits it.
 * NULL projection sinks suppress observation replay entirely. */
typedef struct pgwt_waits_machine pgwt_waits_machine;
typedef struct {
    pgwt_waits_memory memory;
    const char *scratch_dir;
    size_t buffer_bytes;
    unsigned fan_in;
} pgwt_life_config;
typedef struct {
    uint64_t W, b;
    pgwt_waits_optional h, Sc, exit_stamp;
    bool finished;
} pgwt_life_cut;
typedef enum { PGWT_LIFE_READY, PGWT_LIFE_NEEDS_BATCH } pgwt_life_step;
int pgwt_waits_machine_open(const pgwt_life_config *, const pgwt_waits_input *, pgwt_waits_machine **);
int pgwt_waits_machine_resume(const pgwt_waits_machine *, pgwt_waits_cursor *, const pgwt_life_cut *,
                            pgwt_waits_machine **, pgwt_life_step *);
int pgwt_waits_machine_rebuild(const pgwt_life_config *, const pgwt_waits_input *, pgwt_waits_cursor *,
                             const pgwt_life_cut *, pgwt_waits_machine **);
int pgwt_waits_machine_project(const pgwt_waits_machine *, const pgwt_waits_sink *, pgwt_waits_result *);
int pgwt_waits_machine_close(pgwt_waits_machine *);
#endif
