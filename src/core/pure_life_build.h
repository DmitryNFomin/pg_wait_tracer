#ifndef PGWT_PURE_LIFE_BUILD_H
#define PGWT_PURE_LIFE_BUILD_H
#include "pure_accounting.h"
#ifndef PGWT_P6_EXTERNAL_BUILD
#define PGWT_P6_EXTERNAL_BUILD 0
#endif
#define PGWT_LB_MIN_BUFFER 512u
#define PGWT_LB_FITS(type) (2 * (sizeof(type) + 8) <= PGWT_LB_MIN_BUFFER)
typedef void (*pgwt_b_disk_report)(void *, const char *, int);
typedef struct {
    const pgwt_life_config *config;
    void *diagnostic_ctx;
    pgwt_b_disk_report disk_error;
} pgwt_b_env;
extern void pgwt_sort_build_disk_scope(void *, pgwt_b_disk_report,
                                      void **, pgwt_b_disk_report *);
enum { PGWT_LB_TAGS = 10, PGWT_LB_TREES = 13,
       PGWT_LB_COW_SUPPORT = 10, PGWT_LB_COW_MASK = 11,
       PGWT_LB_COW_COUNT = 12, PGWT_LB_COUNT_CATEGORIES = 6 };
#define PGWT_LB_COW_BASE (UINT64_C(1) << 63)
static inline pgwt_a_tag pgwt_lb_tree_tag(unsigned tree)
{
    return tree == PGWT_LB_COW_SUPPORT ? PGWT_A_SUPPORT :
           tree == PGWT_LB_COW_MASK ? PGWT_A_MASK :
           tree == PGWT_LB_COW_COUNT ? PGWT_A_COUNT : (pgwt_a_tag)tree;
}
static inline const char *pgwt_lb_count_category(unsigned rank)
{
    static const char *const names[PGWT_LB_COUNT_CATEGORIES] = {
        "completed_waits", "ends_not_observed", "open_at_stop",
        "point_events", "unattributed_completions", "unclassified_calls"
    };
    return rank < PGWT_LB_COUNT_CATEGORIES ? names[rank] : NULL;
}
typedef struct { pgwt_stream_record record; uint64_t ordinal; } pgwt_lb_raw;
typedef struct { uint64_t s, e, id, maximum; } pgwt_lb_index;
typedef struct {
    uint64_t key[4], value, left, right, count, weight, s, e;
    uint64_t maximum, left_count, positive_maximum;
    uint32_t height, reserved;
} pgwt_lb_node;
typedef struct {
    void *ctx;
    uint64_t counts[PGWT_LB_TAGS];
    int (*read)(void *, pgwt_a_tag, uint64_t, pgwt_a_item *);
    int (*word_code)(void *, const char *, uint32_t *);
    int (*cow_key)(void *, unsigned, const pgwt_a_item *,
                   const pgwt_lb_raw *, uint64_t [4]);
} pgwt_lb_items;
typedef struct {
    void *ctx;
    int (*raw)(void *, const pgwt_lb_raw *);
    int (*index)(void *, unsigned, uint64_t, const pgwt_lb_index *);
    int (*node)(void *, unsigned, uint64_t, const pgwt_lb_node *);
} pgwt_lb_sink;
typedef struct {
    uint64_t begin[PGWT_LB_TREES], count[PGWT_LB_TREES];
    uint64_t root[PGWT_LB_TREES], end;
} pgwt_lb_layout;
/* Synchronous borrowed inputs/config/contexts; retain no pointer after return.
 * read(tag,rank) uses original per-tag order; borrowed fields last until next read.
 * Sink/key arguments and provenance readers are callback-scoped.
 * All owned workspace, paths and resize overlap use config->memory.
 * Return 0,-1 LIMIT,-2 OOM,-3 IO,-4 ARGUMENT/OVERFLOW,-5 CANCELLED;
 * callback errors propagate. Preserve first error; always release owned charges.
 * Required count/layout outputs are zero on error; emitted output stays private.
 * Spill through pure_sort or mkstemp + stdio fwrite + remove; no direct
 * write/pwrite/unlink spill path. Local reports use P6.<call> and saved errno.
 * A null disk_error leaves sorter scope untouched; otherwise save/install,
 * include cleanup in that scope, then restore it. There is no poll channel.
 * index/node offsets are absolute bytes. Streams 1..7 are A tags;
 * 10=raw-support, 11=observation-support, 12=count-view, emitted in that order.
 * Streams 10/11 set begin at current position whenever SUPPORT count is >0,
 * even with zero links. Other empty entries and all index roots are zero. */
int pgwt_life_build_ordinals(const pgwt_b_env *, pgwt_waits_cursor *,
                            const pgwt_lb_sink *, uint64_t *count);
int pgwt_life_build_indexes(const pgwt_b_env *, const pgwt_lb_items *,
                           bool accounting, uint64_t base,
                           const pgwt_lb_sink *, pgwt_lb_layout *);
int pgwt_life_build_cow(const pgwt_b_env *, const pgwt_lb_items *,
                       pgwt_waits_cursor *sorted_ordinals, uint64_t base,
                       const pgwt_lb_sink *, pgwt_lb_layout *);
#endif
