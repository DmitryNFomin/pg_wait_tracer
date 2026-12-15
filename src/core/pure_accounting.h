#ifndef PGWT_PURE_ACCOUNTING_H
#define PGWT_PURE_ACCOUNTING_H
#include "pure_waits.h"

typedef pgwt_waits_memory pgwt_accounting_memory;
typedef struct { bool known; uint32_t value; } pgwt_a_word;
typedef struct { const char *class_name, *cause; pgwt_a_word word; } pgwt_a_row;
typedef struct { const char *state; pgwt_waits_optional value; bool downward_bias; } pgwt_a_wake;
typedef struct { bool valid; uint64_t l, r; } pgwt_a_window;
typedef enum { PGWT_A_LIFE, PGWT_A_OBSERVATION, PGWT_A_SUPPORT, PGWT_A_MASK,
 PGWT_A_BOUNDARY, PGWT_A_SNAPSHOT, PGWT_A_SEGMENT, PGWT_A_COUNT, PGWT_A_ROW,
 PGWT_A_QUALIFICATION } pgwt_a_tag;
typedef struct {
    pgwt_a_tag tag; uint64_t id; pgwt_waits_optional observation_id, raw_ordinal;
    union {
        struct { pgwt_waits_input input; pgwt_waits_optional a; uint64_t b; bool ends_at_exit; } life;
        pgwt_waits_observation observation;
        struct { uint64_t s,e; pgwt_a_word word; const char *cause; bool named,uncertain,unclassified; } support;
        struct { uint64_t s,e; } mask;
        struct { uint64_t stamp; uint32_t roles; } boundary;
        struct { uint64_t stamp,p,s; } snapshot;
        struct { uint64_t s,e; pgwt_a_row row; uint32_t reasons; uint64_t cpu,rq,asleep; } segment;
        struct { uint64_t stamp; const char *category; pgwt_a_word word; } count;
        pgwt_a_row row; const char *qualification;
    } value;
} pgwt_a_item;
typedef struct { void *ctx; int (*emit)(void *, const pgwt_a_item *); } pgwt_a_sink;
typedef struct { void *ctx; int (*rewind)(void *); int (*next)(void *, pgwt_a_item *, bool *eof); } pgwt_a_cursor;
typedef struct { void *ctx; int (*replay)(void *, const pgwt_waits_sink *, pgwt_waits_result *); } pgwt_a_waits;
typedef struct { void *ctx; int (*write)(void *, const unsigned char *, size_t); } pgwt_a_json;

/* All workspace, including fixed control/format/source buffers, is charged to
 * memory. Inputs/cursors/feed/sinks are borrowed. Item pointers live only in
 * emit; prepare consumes W pointers before returning from its callback.
 * Stage all records/JSON privately and commit only after execution success.
 * Execution codes: 0, -1 LIMIT, -2 OOM, -3 IO, -4 ARGUMENT/OVERFLOW,
 * -5 CANCELLED. Callback failures propagate. Failure resets result to
 * INTERNAL_ERROR/null; an upstream refusal touches no callbacks.
 * Query accepts complete lifetime groups in numeric (pid,index) order.
 * At most three cursor passes; arbitrary windows never reconstruct raw W.
 */
int pgwt_accounting_wake(pgwt_waits_cursor *, const pgwt_accounting_memory *, pgwt_a_wake *);
int pgwt_accounting_prepare(const pgwt_waits_input *, pgwt_waits_cursor *, const pgwt_a_waits *,
 const pgwt_accounting_memory *, const pgwt_a_sink *, pgwt_waits_result *);
int pgwt_accounting_query(pgwt_stream_reason, const pgwt_a_wake *, pgwt_a_cursor *,
 pgwt_a_window, const char *scenario, uint64_t window_index, const pgwt_accounting_memory *, const pgwt_a_json *);

typedef struct pgwt_life pgwt_life;
typedef struct {
    pgwt_a_window window;
    pgwt_a_wake wake;
    const char *scenario;
    uint64_t window_index;
} pgwt_life_query;
typedef struct {
    bool identity_equal, preserved;
    pgwt_waits_optional first_direct_ordinal;
} pgwt_life_comparison;
int pgwt_life_open(const pgwt_life_config *, const pgwt_waits_input *, pgwt_life **);
int pgwt_life_resume(const pgwt_life *, pgwt_waits_cursor *, const pgwt_life_cut *, pgwt_life **, pgwt_life_step *);
int pgwt_life_rebuild(const pgwt_life *, pgwt_waits_cursor *, const pgwt_life_cut *, pgwt_life **);
int pgwt_life_project(const pgwt_life *, const pgwt_life_query *, const pgwt_waits_sink *, const pgwt_a_json *);
int pgwt_life_replay(const pgwt_life *, const pgwt_a_sink *);
/* Whole original records, canonical tag/id order, plus indexed dependencies.
 * Invalid helper windows return -4; public invalid-window objects use project. */
int pgwt_life_replay_range(const pgwt_life *, pgwt_a_window, const pgwt_a_sink *);
int pgwt_life_live_project(const pgwt_life *, const pgwt_life_query *, const pgwt_a_json *, const pgwt_a_json *);
/* Exclusive ascending W-id page. Observations, notes and source readers are
 * callback-scoped; copy them during emit. No observations at/before after_id
 * are replayed. A zero limit probes for more without emitting. Stage callbacks
 * privately; last_id/more are committed only on success (null/false on error). */
int pgwt_life_observations(const pgwt_life *, uint64_t after_id, size_t limit,
 const pgwt_waits_sink *, pgwt_waits_optional *last_id, bool *more);
int pgwt_life_compare(const pgwt_life *, const pgwt_life *, pgwt_life_comparison *);
int pgwt_life_close(pgwt_life *);
#endif
