#ifndef PGWT_PURE_STREAM_H
#define PGWT_PURE_STREAM_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* pure-stream-v1 r3. Writer evidence is external to the record stream. An
 * unavailable count is represented by errors_known=false, not by zero. */
typedef enum {
    PGWT_STREAM_CLOSE_OK, PGWT_STREAM_CLOSE_ERROR, PGWT_STREAM_CLOSE_UNKNOWN
} pgwt_stream_close;
typedef struct {
    pgwt_stream_close close_status;
    bool errors_known;
    uint64_t write_errors;
} pgwt_stream_writer;

/* Numeric order is the contract's closed refusal priority. */
typedef enum {
    PGWT_STREAM_VALID,
    PGWT_STREAM_MALFORMED_INPUT, PGWT_STREAM_UNKNOWN_KIND,
    PGWT_STREAM_RESERVED_FLAG, PGWT_STREAM_FIELD_COMBINATION,
    PGWT_STREAM_UNFINISHED, PGWT_STREAM_TERMINAL_DUPLICATE,
    PGWT_STREAM_TERMINAL_NOT_LAST, PGWT_STREAM_WRITER_STATUS_UNKNOWN,
    PGWT_STREAM_WRITER_CLOSE_FAILED, PGWT_STREAM_WRITE_ERROR,
    PGWT_STREAM_RUN_INVALID_RECORD, PGWT_STREAM_ADMISSION_REFUSED,
    PGWT_STREAM_PROGRAM_SKIPPED, PGWT_STREAM_SETTINGS_CHANGED,
    PGWT_STREAM_SETTING_UNSAFE, PGWT_STREAM_TERMINAL_FAILED,
    PGWT_STREAM_LIFETIME_AMBIGUOUS, PGWT_STREAM_LIFETIME_STRUCTURE,
    PGWT_STREAM_SEQUENCE_DUPLICATE, PGWT_STREAM_SEQUENCE_REGRESSION,
    PGWT_STREAM_SEQUENCE_GAP, PGWT_STREAM_FIRST_FLAG,
    /* Internal API failure, outside the contract refusal reasons. */
    PGWT_STREAM_INTERNAL_ERROR
} pgwt_stream_reason;

typedef struct {
    uint64_t ts, end, pre0, pre1, slp0, slp1;
    uint32_t pid, val, seq;
    uint16_t kind, flags;
} pgwt_stream_record;
typedef struct {
    uint32_t pid;
    size_t lifetime_index;
    bool has_exit;
    uint64_t exit_stamp;
    pgwt_stream_record *observations;
    size_t observation_count;
} pgwt_stream_lifetime;
typedef struct {
    pgwt_stream_reason reason;
    pgwt_stream_lifetime *lifetimes;
    size_t lifetime_count;
    pgwt_stream_writer writer;
    bool nice_opt_in, test_only_kinds_present;
    pgwt_stream_record *run_records;
    size_t run_record_count;
} pgwt_stream_result;

/* No IO or platform dependencies. Returns 0 for a contract result (including
 * INVALID), -1 for allocation failure or a null output. On INVALID only reason
 * is populated: no provisional projection escapes. All output arrays are owned
 * by out, independently of bytes. Free them with pgwt_stream_result_free.
 * NULL bytes is accepted only with size=0. Invalid writer enums are malformed.
 * On -1 with non-NULL out, reason is PGWT_STREAM_INTERNAL_ERROR.
 * Initialize out by this call, then free before reusing it. */
int pgwt_stream_validate(const unsigned char *bytes, size_t size,
                         pgwt_stream_writer writer, pgwt_stream_result *out);
void pgwt_stream_result_free(pgwt_stream_result *out);
const char *pgwt_stream_reason_name(pgwt_stream_reason reason);
#endif
