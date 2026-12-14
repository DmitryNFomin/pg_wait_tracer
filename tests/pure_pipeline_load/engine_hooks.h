/* Forced include for the replay driver: count pure_life route reasons and
 * observe scratch syscalls without changing production behaviour. */
void engine_route(const char *reason);
#define PGWT_LIFE_ROUTE(reason) engine_route(reason)

/* Use the existing syscall seams to retain the first error before cleanup.
 * These hooks affect only this driver, never a production library build. */
#define PGWT_NORMALIZE_TEST 1
#define PGWT_SORT_TEST 1
/* This driver needs syscalls and phase boundaries, not per-record counters.
 * Inline these no-ops so comparison/visit loops keep their normal cost. */
static inline void pgwt_normalize_test_visit(void) { }
static inline void pgwt_normalize_test_compare(void) { }
static inline void pgwt_normalize_test_sorted(void) { }
