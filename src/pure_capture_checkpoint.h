#ifndef PGWT_PURE_CAPTURE_CHECKPOINT_H
#define PGWT_PURE_CAPTURE_CHECKPOINT_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include "core/pure_waits.h"

typedef struct pgwt_cp_writer pgwt_cp_writer;
typedef enum { PGWT_CP_CLOCK, PGWT_CP_AUDIT, PGWT_CP_CPU, PGWT_CP_SKIP,
    PGWT_CP_SETTING, PGWT_CP_READER_ERRORS, PGWT_CP_PRODUCER, PGWT_CP_REACHED
} pgwt_cp_sample_kind;
typedef enum { PGWT_CP_BARRIER, PGWT_CP_DRAIN_LOCK, PGWT_CP_WAIT_WRITES,
    PGWT_CP_DRAIN_UNLOCK, PGWT_CP_FLUSH, PGWT_CP_SYNC_CHECKPOINT,
    PGWT_CP_SYNC_DIRECTORY, PGWT_CP_CLOSE_STREAM, PGWT_CP_REOPEN_VERIFY,
    PGWT_CP_SYNC_FINAL, PGWT_CP_CLOSE_FINAL
} pgwt_cp_operation;
typedef struct {
    void *ctx;
    int (*sample)(void *, pgwt_cp_sample_kind, uint32_t id, unsigned component,
                  pgwt_waits_optional *);
    int (*operation)(void *, pgwt_cp_operation);
    int (*inventory)(void *, unsigned *status);
    int (*write)(void *, const unsigned char *, size_t, size_t *written);
    int (*drain)(void *, const pgwt_waits_optional *targets, size_t, pgwt_cp_writer *);
    int (*synced)(void *, uint64_t checkpoint, uint64_t B, uint64_t E, uint64_t W);
} pgwt_cp_io;
typedef struct {
    pgwt_waits_memory memory;
    const unsigned char *descriptor;
    size_t descriptor_bytes, buffer_bytes;
    pgwt_cp_io io;
} pgwt_cp_config;
/* Return 0, or -1 LIMIT, -2 OOM, -3 IO, -4 ARGUMENT/OVERFLOW, -5 CANCELLED.
 * All callbacks are mandatory, borrowed through close. Check-only callback
 * failures become unavailable evidence; CLOCK failure stops scheduling. A
 * post-W clock failure ends incomplete without further appends/FINAL. Clock
 * components 0..7 mark W and the seven R06 intervals; 8/9 time the sync.
 * A failed ordinary operation is encoded, rather than returned as execution
 * failure. Storage/clock failure that prevents a complete frame returns IO.
 * REOPEN_VERIFY must verify the same inode, exact length and complete chain;
 * CLOSE_STREAM/CLOSE_FINAL close their handle even when reporting failure.
 * drain retries BUSY below every known target, includes copied pending batches,
 * and may reenter writer_data. A nonzero drain return makes reached unavailable.
 * The caller serializes attempts/finish, stops workers before finish, and must
 * not call close concurrently. DATA appends are internally serialized. Workers
 * may append DATA during sync. synced is a persistence receipt, not a byte-reader
 * verdict; a publisher must separately require a usable reader result (R17).
 * No append is permitted after an unrecovered partial write or finish. close
 * releases memory only; it neither invents FINAL nor owns callback handles. */
int pgwt_cp_writer_open(const pgwt_cp_config *, pgwt_cp_writer **);
int pgwt_cp_writer_data(pgwt_cp_writer *, const unsigned char *, size_t record_count);
int pgwt_cp_writer_attempt(pgwt_cp_writer *);
int pgwt_cp_writer_finish(pgwt_cp_writer *);
int pgwt_cp_writer_close(pgwt_cp_writer *);
#endif
