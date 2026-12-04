/* Test transport only: the unchanged P2 serializer receives W observations
 * projected from P6's stored machine after a no-delta generation handoff.
 * No numerical answer or mutation decision lives in this adapter. */
#include "pure_accounting.h"

static int p6_contract_empty_rewind(void *ctx)
{
    (void)ctx;
    return 0;
}
static int p6_contract_empty_next(void *ctx, pgwt_stream_record *record,
                                   uint64_t *ordinal, bool *eof)
{
    (void)ctx;
    (void)record;
    (void)ordinal;
    *eof = true;
    return 0;
}
static int p6_contract_waits_evaluate(const pgwt_waits_input *input,
                                      pgwt_waits_cursor *complete,
                                      const pgwt_waits_memory *memory,
                                      const pgwt_waits_sink *sink,
                                      pgwt_waits_result *result)
{
    /* No admitted lifetime exists on these composition requests. Preserve
     * the original upstream/empty projection; do not claim retained depth. */
    if (input->upstream != PGWT_STREAM_VALID || !input->has_lifetime)
        return pgwt_waits_evaluate(input, complete, memory, sink, result);
    *result = (pgwt_waits_result){PGWT_STREAM_INTERNAL_ERROR, NULL};
    pgwt_life_config config = {*memory, ".", 65536, 8};
    uint64_t b = input->exit_stamp.present && input->exit_stamp.value < input->stop ?
        input->exit_stamp.value : input->stop;
    pgwt_life_cut cut = {input->stop, b, {false, 0}, {false, 0}, input->exit_stamp, false};
    pgwt_waits_machine *built = NULL, *shared = NULL;
    int rc = pgwt_waits_machine_rebuild(&config, input, complete, &cut, &built);
    pgwt_waits_cursor empty = {NULL, p6_contract_empty_rewind, p6_contract_empty_next};
    pgwt_life_step step = PGWT_LIFE_NEEDS_BATCH;
    if (!rc) rc = pgwt_waits_machine_resume(built, &empty, &cut, &shared, &step);
    if (!rc && (step != PGWT_LIFE_READY || !shared)) rc = -4;
    int closed = pgwt_waits_machine_close(built);
    if (!rc) rc = closed;
    if (!rc) rc = pgwt_waits_machine_project(shared, sink, result);
    closed = pgwt_waits_machine_close(shared);
    if (!rc) rc = closed;
    if (rc) *result = (pgwt_waits_result){PGWT_STREAM_INTERNAL_ERROR, NULL};
    return rc;
}
