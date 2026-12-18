#ifndef PGWT_PURE_ACCOUNTING_EXTERNAL_H
#define PGWT_PURE_ACCOUNTING_EXTERNAL_H
#include "pure_life_build.h"
/* Common ownership/error/spill rules apply; consume the unchanged W replay feed.
 * Required result resets to INTERNAL_ERROR/null. Preserve refusal short circuits. */
int pgwt_accounting_prepare_external(const pgwt_b_env *,
    const pgwt_waits_input *, pgwt_waits_cursor *, const pgwt_a_waits *,
    const pgwt_a_sink *, pgwt_waits_result *);
#endif
