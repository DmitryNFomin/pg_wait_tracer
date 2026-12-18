#ifndef PGWT_PURE_WAITS_EXTERNAL_H
#define PGWT_PURE_WAITS_EXTERNAL_H
#include "pure_life_build.h"
/* Common ownership/error/spill rules apply. Required outputs reset on error:
 * result=INTERNAL_ERROR/null, store_zero=false. Preserve refusal short circuits. */
int pgwt_waits_evaluate_external(const pgwt_b_env *,
    const pgwt_waits_input *, pgwt_waits_cursor *,
    const pgwt_waits_sink *, pgwt_waits_result *, bool *store_zero);
#endif
