#ifndef PGWT_PURE_CHECKPOINT_H
#define PGWT_PURE_CHECKPOINT_H
#include "pure_normalize.h"

typedef pgwt_waits_memory pgwt_checkpoint_memory;
typedef struct pgwt_checkpoint pgwt_checkpoint;
typedef struct pgwt_checkpoint_view pgwt_checkpoint_view;
typedef struct { pgwt_checkpoint_memory memory; const char *scratch_dir; size_t buffer_bytes; unsigned fan_in; const void *source_token; } pgwt_checkpoint_config;
typedef struct { void *ctx; int (*write)(void *, const unsigned char *, size_t); } pgwt_checkpoint_json;
typedef struct { bool header_accepted,final_present; uint64_t accepted_end,blocks,records,attempts;
 const char *stop,*certificate_reason; pgwt_waits_optional error_offset,last_clean,split_checked_through,first_invalid,witness_record;
 pgwt_stream_writer writer; pgwt_stream_reason stream_verdict; } pgwt_checkpoint_info;
typedef struct { uint64_t checkpoint,block,B,E; pgwt_waits_optional W; bool clean_claim,schema_valid,evidence_valid,usable,split_eligible;
 const char *class_name,*reader_reason; uint32_t writer_reasons; pgwt_waits_optional witness_record; } pgwt_checkpoint_attempt;
typedef enum { PGWT_CHECKPOINT_ACTUAL, PGWT_CHECKPOINT_PRE_B, PGWT_CHECKPOINT_CUT } pgwt_checkpoint_selection;
/* Execution codes: 0, -1 LIMIT, -2 OOM, -3 IO, -4 ARGUMENT/OVERFLOW,
 * -5 CANCELLED. No operational error is a contract verdict. After a failed
 * feed only old views and close are allowed. A failed snapshot returns NULL.
 * Views lease immutable ranges of the reader, and must close before it.
 * Sources and strings live until their view closes; memory/token are borrowed.
 * Render callbacks stage output privately and publish only on success. */
int pgwt_checkpoint_open(const pgwt_checkpoint_config *, pgwt_checkpoint **);
int pgwt_checkpoint_feed(pgwt_checkpoint *, const unsigned char *, size_t);
int pgwt_checkpoint_snapshot(pgwt_checkpoint *, pgwt_checkpoint_view **);
int pgwt_checkpoint_info_get(const pgwt_checkpoint_view *, pgwt_checkpoint_info *);
int pgwt_checkpoint_attempt_get(const pgwt_checkpoint_view *, uint64_t ordinal, pgwt_checkpoint_attempt *);
int pgwt_checkpoint_source(const pgwt_checkpoint_view *, pgwt_checkpoint_selection, uint64_t attempt, pgwt_normalize_source *);
int pgwt_checkpoint_render(const pgwt_checkpoint_view *, const pgwt_checkpoint_json *);
int pgwt_checkpoint_view_close(pgwt_checkpoint_view *);
int pgwt_checkpoint_close(pgwt_checkpoint *);
#endif
