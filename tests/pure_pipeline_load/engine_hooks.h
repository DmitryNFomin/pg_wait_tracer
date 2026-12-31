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

/* Replay-only phase observation, including the nested external W route. */
void engine_phase(const char *name, unsigned detail, int begin);
#define PGWT_REBUILD_PHASE(name, detail, begin) engine_phase(name, detail, begin)

/* Observe buffered lifetime operations too: they can complete an entire
 * stage without reaching stdio. A positive logical length witnesses material
 * even while its last page is buffered. Every LIFE_IO seam has its file f. */
extern unsigned engine_sample_pending;
void engine_stage_operation(unsigned kind);
int engine_stage_file(const char *path);
#define PGWT_LIFE_IO(kind) (engine_stage_operation(9u + (unsigned)(kind)), engine_sample_pending && f->length ? engine_stage_file(f->path) : 0)
