#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
#include "pure_life_build.h"
#include "pure_sort.h"
#include <limits.h>
#include <string.h>
#include <sys/types.h>

#ifndef PGWT_REBUILD_PHASE
#define PGWT_REBUILD_PHASE(name, detail, begin) ((void)0)
#endif
/* Test observers may retain a charged byte per reached family record. The
 * ordinary object has no observer and no extra allocation path. */
#ifndef PGWT_LB_FAMILY
#define PGWT_LB_FAMILY(env, name, tree, count, begin) ((void)0)
#endif

#define LB_RAW_KEY UINT32_C(0x80000000)
#define LB_DEPTH 65u
typedef struct {
    uint64_t rank;
    pgwt_lb_node node;
} lb_positioned;
typedef struct {
    uint64_t lo, hi;
    pgwt_lb_node node;
    uint64_t left_max, left_positive;
    uint32_t left_height;
    unsigned state;
} lb_frame;
/* Fixed traversal workspace, including callback and comparator temporaries,
 * is charged once. No frame or manifest grows with the number of records. */
typedef struct {
    lb_frame frames[LB_DEPTH];
    pgwt_a_item item;
    pgwt_lb_raw raw;
    pgwt_lb_node node;
    lb_positioned positioned;
    pgwt_lb_index index;
    pgwt_lb_layout layout;
    unsigned char scalar_reserve[2048];
} lb_work;
typedef struct {
    const pgwt_b_env *env;
    lb_work *work;
    void *previous;
    pgwt_b_disk_report reporter;
} lb_call;

static int lb_start(const pgwt_b_env *env, lb_call *call)
{
    memset(call, 0, sizeof(*call));
    if (!env || !env->config || !env->config->memory.alloc ||
        !env->config->memory.release || !env->config->scratch_dir ||
        !*env->config->scratch_dir) return -4;
    call->env = env;
    if (env->disk_error)
        pgwt_sort_build_disk_scope(env->diagnostic_ctx, env->disk_error,
                                  &call->previous, &call->reporter);
    void *p = NULL;
    int rc = env->config->memory.alloc(env->config->memory.ctx, sizeof(lb_work), &p);
    if (!rc && !p) rc = -2;
    if (!rc) { call->work = p;memset(p, 0, sizeof(lb_work)); }
    return rc;
}
static int lb_end(lb_call *call, int rc)
{
    if (!call->env) return rc;
    const pgwt_b_env *env = call->env;
    if (call->work)
        env->config->memory.release(env->config->memory.ctx, call->work, sizeof(lb_work));
    if (env->disk_error) {
        void *owner;
        pgwt_b_disk_report report;
        pgwt_sort_build_disk_scope(call->previous, call->reporter, &owner, &report);
    }
    return rc;
}
static int lb_close(pgwt_sort **sort, int rc)
{
    if (*sort) {
        int cleanup = pgwt_sort_close(*sort);
        *sort = NULL;
        if (!rc) rc = cleanup;
    }
    return rc;
}
static int lb_open(const pgwt_b_env *env, size_t width,
                   int (*compare)(const void *, const void *, void *), pgwt_sort **out)
{
    const pgwt_life_config *c = env->config;
    pgwt_sort_config config = {width, c->buffer_bytes ? c->buffer_bytes : 8388608,
        c->fan_in ? c->fan_in : 16, c->scratch_dir,
        {c->memory.ctx, c->memory.alloc, c->memory.release}, compare, NULL};
    return pgwt_sort_open(&config, out);
}
static int lb_cmp64(uint64_t a, uint64_t b) { return (a > b) - (a < b); }
static int lb_raw_order(const void *av, const void *bv, void *ctx)
{
    pgwt_lb_raw a, b;
    (void)ctx;memcpy(&a, av, sizeof(a));memcpy(&b, bv, sizeof(b));
    return lb_cmp64(a.ordinal, b.ordinal);
}
static int lb_node_order(const void *av, const void *bv, void *ctx)
{
    pgwt_lb_node a, b;
    (void)ctx;memcpy(&a, av, sizeof(a));memcpy(&b, bv, sizeof(b));
    bool ar = (a.reserved & LB_RAW_KEY) != 0, br = (b.reserved & LB_RAW_KEY) != 0;
    if (ar != br) return ar ? -1 : 1;
    for (unsigned i = 0; i < 4; ++i) {
        int rc = lb_cmp64(a.key[i], b.key[i]);
        if (rc) return rc;
    }
    return 0;
}
static int lb_position_order(const void *av, const void *bv, void *ctx)
{
    lb_positioned a, b;
    (void)ctx;memcpy(&a, av, sizeof(a));memcpy(&b, bv, sizeof(b));
    return lb_cmp64(a.rank, b.rank);
}
static int lb_index_order(const void *av, const void *bv, void *ctx)
{
    pgwt_lb_index a, b;
    (void)ctx;memcpy(&a, av, sizeof(a));memcpy(&b, bv, sizeof(b));
    int rc = lb_cmp64(a.s, b.s);
    if (!rc) rc = lb_cmp64(a.e, b.e);
    return rc ? rc : lb_cmp64(a.id, b.id);
}
/* Check the end as well as every emitted absolute offset, before callbacks. */
static int lb_offset(uint64_t base, uint64_t count, size_t width, uint64_t *out)
{
    if (count > (UINT64_MAX - base) / width) return -4;
    uint64_t end = base + count * width;
    off_t value = (off_t)end;
    if (value < 0 || (uint64_t)value != end) return -4;
    *out = end;
    return 0;
}

int pgwt_life_build_ordinals(const pgwt_b_env *env, pgwt_waits_cursor *cursor,
                            const pgwt_lb_sink *sink, uint64_t *count)
{
    if (!count) return -4;
    *count = 0;
    if (!cursor || !cursor->rewind || !cursor->next) return -4;
    PGWT_REBUILD_PHASE("raw_ordinal_index", 0, 1);
    lb_call call;
    int rc = lb_start(env, &call);
    pgwt_sort *sort = NULL;
    uint64_t used = 0, previous = 0;
    bool eof = false, have = false;
    if (!rc) rc = cursor->rewind(cursor->ctx);
    _Static_assert(PGWT_LB_FITS(pgwt_lb_raw), "external buffer must fit pgwt_lb_raw");
    if (!rc) rc = lb_open(env, sizeof(pgwt_lb_raw), lb_raw_order, &sort);
    while (!rc) {
        rc = cursor->next(cursor->ctx, &call.work->raw.record, &call.work->raw.ordinal, &eof);
        if (rc || eof) break;
        if (!sink || !sink->raw || used == UINT64_MAX) { rc = -4;break; }
        rc = pgwt_sort_push(sort, &call.work->raw);
        if (!rc) ++used;
    }
    PGWT_LB_FAMILY(env, "ordinal", 0, used, 1);
    if (!rc) rc = pgwt_sort_finish(sort);
    /* Check every duplicate before emitting even private output. */
    while (!rc) {
        rc = pgwt_sort_next(sort, &call.work->raw, &eof);
        if (rc || eof) break;
        if (have && call.work->raw.ordinal == previous) { rc = -4;break; }
        previous = call.work->raw.ordinal;have = true;
    }
    if (!rc) rc = pgwt_sort_rewind(sort);
    while (!rc) {
        rc = pgwt_sort_next(sort, &call.work->raw, &eof);
        if (rc || eof) break;
        rc = sink->raw(sink->ctx, &call.work->raw);
    }
    rc = lb_close(&sort, rc);
    PGWT_LB_FAMILY(env, "ordinal", 0, used, 0);
    rc = lb_end(&call, rc);
    PGWT_REBUILD_PHASE("raw_ordinal_index", 0, 0);
    if (!rc) *count = used;
    return rc;
}

static unsigned lb_category(const char *name)
{
    unsigned i = 0;
    if (name) {
        for (; i < PGWT_LB_COUNT_CATEGORIES; ++i)
            if (!strcmp(name, pgwt_lb_count_category(i))) break;
    } else i = PGWT_LB_COUNT_CATEGORIES;
    return i;
}
static int lb_index_item(const pgwt_lb_items *items, unsigned stream, uint64_t rank,
                         lb_work *w, bool *include)
{
    pgwt_a_tag tag = stream >= PGWT_LB_COW_SUPPORT ?
        (stream == PGWT_LB_COW_COUNT ? PGWT_A_COUNT : PGWT_A_SUPPORT) : (pgwt_a_tag)stream;
    int rc = items->read(items->ctx, tag, rank, &w->item);
    if (rc) return rc;
    pgwt_a_item *item = &w->item;
    w->index = (pgwt_lb_index){0, 0, rank, 0};
    *include = true;
    if (stream == PGWT_LB_COW_SUPPORT || stream == PGWT_LB_COW_MASK) {
        pgwt_waits_optional key = stream == PGWT_LB_COW_SUPPORT ? item->raw_ordinal : item->observation_id;
        *include = key.present;w->index.s = key.value;
        return 0;
    }
    if (stream == PGWT_LB_COW_COUNT) {
        if (!item->observation_id.present || !items->word_code) return -4;
        uint32_t code;
        rc = items->word_code(items->ctx, item->value.count.category, &code);
        if (rc) return rc;
        w->index = (pgwt_lb_index){item->observation_id.value, item->value.count.stamp, code,
            item->value.count.word.value | ((uint64_t)item->value.count.word.known << 32)};
        return 0;
    }
    switch (tag) {
    case PGWT_A_OBSERVATION: w->index.s = w->index.e = item->value.observation.id;break;
    case PGWT_A_SUPPORT: w->index.s = item->value.support.s;w->index.e = item->value.support.e;break;
    case PGWT_A_MASK: w->index.s = item->value.mask.s;w->index.e = item->value.mask.e;break;
    case PGWT_A_BOUNDARY: w->index.s = w->index.e = item->value.boundary.stamp;break;
    case PGWT_A_SNAPSHOT: w->index.s = w->index.e = item->value.snapshot.stamp;break;
    case PGWT_A_SEGMENT: w->index.s = item->value.segment.s;w->index.e = item->value.segment.e;break;
    case PGWT_A_COUNT: {
        unsigned category = lb_category(item->value.count.category);
        if (category == PGWT_LB_COUNT_CATEGORIES) return -4;
        w->index.s = item->value.count.stamp;
        w->index.e = ((uint64_t)category << 33) |
            ((uint64_t)item->value.count.word.known << 32) | item->value.count.word.value;
        break;
    }
    default: return -4;
    }
    return 0;
}

/* Inorder input, postorder aggregation, destination-order output. Both passes
 * have bounded buffers. The explicit median traversal needs at most 64 frames;
 * no on-disk random writes or history-sized maxima/payload array is needed. */
static int lb_reduce(lb_work *w, pgwt_sort *input, pgwt_sort *output,
                     uint64_t count, uint64_t base, bool cow)
{
    if (!count) return 0;
    unsigned depth = 1;
    w->frames[0] = (lb_frame){.lo = 0, .hi = count};
    uint64_t maximum = 0, positive = 0;
    uint32_t height = 0;
    int rc = 0;
    while (depth && !rc) {
        lb_frame *f = &w->frames[depth - 1];
        uint64_t mid = f->lo + (f->hi - f->lo) / 2;
        if (f->state == 0) {
            f->state = 1;
            maximum = positive = 0;height = 0;
            if (f->lo < mid) {
                if (depth == LB_DEPTH) return -4;
                w->frames[depth++] = (lb_frame){.lo = f->lo, .hi = mid};
                continue;
            }
        }
        if (f->state == 1) {
            f->left_max = maximum;f->left_positive = positive;f->left_height = height;
            bool eof = false;
            if (cow) rc = pgwt_sort_next(input, &f->node, &eof);
            else {
                rc = pgwt_sort_next(input, &w->index, &eof);
                memset(&f->node, 0, sizeof(f->node));
                f->node.key[0] = w->index.s;f->node.key[1] = w->index.e;f->node.key[2] = w->index.id;
                f->node.s = w->index.s;f->node.e = w->index.e;
            }
            if (rc) break;
            if (eof) return -3;
            f->state = 2;
            maximum = positive = 0;height = 0;
            if (mid + 1 < f->hi) {
                if (depth == LB_DEPTH) return -4;
                w->frames[depth++] = (lb_frame){.lo = mid + 1, .hi = f->hi};
                continue;
            }
        }
        pgwt_lb_node *node = &f->node;
        uint64_t own = cow ? node->e : (node->s < node->e ? node->e : 0);
        if (maximum < own) maximum = own;
        if (maximum < f->left_max) maximum = f->left_max;
        own = node->s < node->e ? node->e : 0;
        if (positive < own) positive = own;
        if (positive < f->left_positive) positive = f->left_positive;
        height = (height > f->left_height ? height : f->left_height) + 1;
        node->maximum = maximum;node->positive_maximum = positive;node->height = height;
        node->count = f->hi - f->lo;node->left_count = mid - f->lo;
        node->left = cow && f->lo < mid ? base + (f->lo + (mid - f->lo) / 2) * sizeof(*node) : 0;
        node->right = cow && mid + 1 < f->hi ? base + (mid + 1 + (f->hi - mid - 1) / 2) * sizeof(*node) : 0;
        w->positioned.rank = mid;w->positioned.node = *node;
        rc = pgwt_sort_push(output, &w->positioned);
        --depth;
    }
    return rc;
}

static int lb_indexes_stream(const pgwt_b_env *env, const pgwt_lb_items *items,
                             unsigned stream, uint64_t count, const pgwt_lb_sink *sink,
                             lb_work *w)
{
    pgwt_sort *input = NULL, *reduced = NULL;
    bool primary = stream <= PGWT_A_COUNT;
    uint64_t used = 0, end = 0, base = w->layout.end;
    if (!items->read || !sink || !sink->index) return -4;
    int rc = (primary || stream == PGWT_LB_COW_COUNT) ?
        lb_offset(base, count, sizeof(pgwt_lb_index), &end) : 0;
    _Static_assert(PGWT_LB_FITS(pgwt_lb_index), "external buffer must fit pgwt_lb_index");
    if (!rc) rc = lb_open(env, sizeof(pgwt_lb_index), lb_index_order, &input);
    for (uint64_t i = 0; i < count && !rc; ++i) {
        bool include;
        rc = lb_index_item(items, stream, i, w, &include);
        if (!rc && include) {
            rc = pgwt_sort_push(input, &w->index);
            if (!rc) ++used;
        }
    }
    const char *family = primary ? "index" : stream == PGWT_LB_COW_COUNT ? "count_view" : "link";
    PGWT_LB_FAMILY(env, family, stream, used, 1);
    (void)family;
    if (!rc) rc = lb_offset(base, used, sizeof(pgwt_lb_index), &end);
    if (!rc) rc = pgwt_sort_finish(input);
    if (!rc && primary) {
        _Static_assert(PGWT_LB_FITS(lb_positioned), "external buffer must fit lb_positioned");
        rc = lb_open(env, sizeof(lb_positioned), lb_position_order, &reduced);
        PGWT_LB_FAMILY(env, "index_reduction", stream, used, 1);
        if (!rc) rc = lb_reduce(w, input, reduced, used, base, false);
        if (!rc) rc = pgwt_sort_finish(reduced);
        rc = lb_close(&input, rc);
    }
    for (uint64_t i = 0; i < used && !rc; ++i) {
        bool eof;
        if (primary) {
            rc = pgwt_sort_next(reduced, &w->positioned, &eof);
            pgwt_lb_node *n = &w->positioned.node;
            w->index = (pgwt_lb_index){n->key[0], n->key[1], n->key[2], n->maximum};
        } else rc = pgwt_sort_next(input, &w->index, &eof);
        if (!rc && eof) rc = -3;
        if (!rc) rc = sink->index(sink->ctx, stream, base + i * sizeof(pgwt_lb_index), &w->index);
    }
    rc = lb_close(&input, rc);rc = lb_close(&reduced, rc);
    if (primary) PGWT_LB_FAMILY(env, "index_reduction", stream, used, 0);
    PGWT_LB_FAMILY(env, family, stream, used, 0);
    if (!rc) { w->layout.begin[stream] = base;w->layout.count[stream] = used;w->layout.end = end; }
    return rc;
}
int pgwt_life_build_indexes(const pgwt_b_env *env, const pgwt_lb_items *items,
                           bool accounting, uint64_t base,
                           const pgwt_lb_sink *sink, pgwt_lb_layout *layout)
{
    if (!layout) return -4;
    memset(layout, 0, sizeof(*layout));
    if (!items) return -4;
    (void)accounting;
    PGWT_REBUILD_PHASE("tape_build_indexes", accounting ? 1 : 0, 1);
    lb_call call;
    int rc = lb_start(env, &call);
    uint64_t checked;
    if (!rc) rc = lb_offset(base, 0, 1, &checked);
    if (!rc) call.work->layout.end = base;
    for (unsigned stream = 1; stream < PGWT_LB_TREES && !rc; ++stream) {
        if (stream == 8 || stream == 9) continue;
        unsigned tag = stream < 10 ? stream : stream == 12 ? PGWT_A_COUNT : PGWT_A_SUPPORT;
        uint64_t count = items->counts[tag];
        if (count) rc = lb_indexes_stream(env, items, stream, count, sink, call.work);
    }
    pgwt_lb_layout result;
    if (!rc) result = call.work->layout;
    rc = lb_end(&call, rc);
    PGWT_REBUILD_PHASE("tape_build_indexes", accounting ? 1 : 0, 0);
    if (!rc) *layout = result;
    return rc;
}

static int lb_join(const pgwt_b_env *env, const pgwt_lb_items *items,
                    pgwt_waits_cursor *ordinals, unsigned tree, uint64_t count,
                    lb_work *w, pgwt_sort **input)
{
    pgwt_sort *resolved = NULL;
    _Static_assert(PGWT_LB_FITS(pgwt_lb_node), "external buffer must fit pgwt_lb_node");
    int rc = lb_open(env, sizeof(pgwt_lb_node), lb_node_order, &resolved);
    bool have = false, rewound = false, eof = false;
    uint64_t previous = 0, joined = 0;
    for (uint64_t i = 0; i < count && !rc; ++i) {
        rc = pgwt_sort_next(*input, &w->node, &eof);
        if (rc) break;
        if (eof) { rc = -3;break; }
        if (w->node.reserved & LB_RAW_KEY) {
            uint64_t ordinal = w->node.key[0];
            if (!rewound) {
                if (!ordinals || !ordinals->rewind || !ordinals->next) { rc = -4;break; }
                rc = ordinals->rewind(ordinals->ctx);rewound = true;
            }
            while (!rc && (!have || w->raw.ordinal < ordinal)) {
                rc = ordinals->next(ordinals->ctx, &w->raw.record, &w->raw.ordinal, &eof);
                if (rc) break;
                if (eof) { rc = -3;break; }
                if (have && w->raw.ordinal <= previous) { rc = -4;break; }
                previous = w->raw.ordinal;have = true;
            }
            if (!rc && w->raw.ordinal != ordinal) rc = -3;
            uint64_t rank = (w->node.value & ~PGWT_LB_COW_BASE) - 1;
            if (!rc) rc = items->read(items->ctx, pgwt_lb_tree_tag(tree), rank, &w->item);
            if (!rc) rc = items->cow_key(items->ctx, tree, &w->item, &w->raw, w->node.key);
            w->node.reserved = tree;++joined;
        }
        if (!rc) rc = pgwt_sort_push(resolved, &w->node);
    }
    PGWT_LB_FAMILY(env, "join", tree, joined, 1);
    if (!rc) rc = pgwt_sort_finish(resolved);
    rc = lb_close(input, rc);
    if (rc) rc = lb_close(&resolved, rc);
    else { *input = resolved;resolved = NULL; }
    PGWT_LB_FAMILY(env, "join", tree, joined, 0);
    (void)joined;
    return rc;
}
static int lb_cow_tree(const pgwt_b_env *env, const pgwt_lb_items *items,
                       pgwt_waits_cursor *ordinals, unsigned tree, uint64_t count,
                       const pgwt_lb_sink *sink, lb_work *w)
{
    pgwt_sort *input = NULL, *output = NULL;
    uint64_t base = w->layout.end, end;
    if (count >= PGWT_LB_COW_BASE) return -4;
    int rc = lb_offset(base, count, sizeof(pgwt_lb_node), &end);
    if (rc) return rc;
    if (!items->read || !items->cow_key || !sink || !sink->node) return -4;
    _Static_assert(PGWT_LB_FITS(pgwt_lb_node), "external buffer must fit pgwt_lb_node");
    rc = lb_open(env, sizeof(pgwt_lb_node), lb_node_order, &input);
    unsigned tag = pgwt_lb_tree_tag(tree);
    for (uint64_t i = 0; i < count && !rc; ++i) {
        rc = items->read(items->ctx, (pgwt_a_tag)tag, i, &w->item);
        if (rc) break;
        memset(&w->node, 0, sizeof(w->node));
        bool raw = (tag == PGWT_A_SUPPORT || tag == PGWT_A_MASK) && !w->item.observation_id.present;
        if (raw && !w->item.raw_ordinal.present) { rc = -4;break; }
        if (!raw) rc = items->cow_key(items->ctx, tree, &w->item, NULL, w->node.key);
        w->node.value = PGWT_LB_COW_BASE | (i + 1);
        w->node.weight = 1;w->node.reserved = tree;
        if (raw) { w->node.reserved |= LB_RAW_KEY;w->node.key[0] = w->item.raw_ordinal.value; }
        if (tag == PGWT_A_SUPPORT) { w->node.s = w->item.value.support.s;w->node.e = w->item.value.support.e; }
        if (tag == PGWT_A_MASK) { w->node.s = w->item.value.mask.s;w->node.e = w->item.value.mask.e; }
        if (tag == PGWT_A_SEGMENT) { w->node.s = w->item.value.segment.s;w->node.e = w->item.value.segment.e; }
        if (!rc) rc = pgwt_sort_push(input, &w->node);
    }
    PGWT_LB_FAMILY(env, "key", tree, count, 1);
    PGWT_LB_FAMILY(env, "payload", tree, count, 1);
    if (!rc) rc = pgwt_sort_finish(input);
    if (!rc && (tag == PGWT_A_SUPPORT || tag == PGWT_A_MASK))
        rc = lb_join(env, items, ordinals, tree, count, w, &input);
    _Static_assert(PGWT_LB_FITS(lb_positioned), "external buffer must fit lb_positioned");
    if (!rc) rc = lb_open(env, sizeof(lb_positioned), lb_position_order, &output);
    PGWT_LB_FAMILY(env, "reduction", tree, count, 1);
    if (!rc) rc = lb_reduce(w, input, output, count, base, true);
    if (!rc) rc = pgwt_sort_finish(output);
    rc = lb_close(&input, rc);
    for (uint64_t i = 0; i < count && !rc; ++i) {
        bool eof;
        rc = pgwt_sort_next(output, &w->positioned, &eof);
        if (!rc && eof) rc = -3;
        if (!rc) rc = sink->node(sink->ctx, tree, base + i * sizeof(pgwt_lb_node), &w->positioned.node);
    }
    rc = lb_close(&output, rc);
    PGWT_LB_FAMILY(env, "reduction", tree, count, 0);
    PGWT_LB_FAMILY(env, "payload", tree, count, 0);
    PGWT_LB_FAMILY(env, "key", tree, count, 0);
    if (!rc) {
        w->layout.begin[tree] = base;w->layout.count[tree] = count;
        w->layout.root[tree] = base + count / 2 * sizeof(pgwt_lb_node);w->layout.end = end;
    }
    return rc;
}
int pgwt_life_build_cow(const pgwt_b_env *env, const pgwt_lb_items *items,
                       pgwt_waits_cursor *ordinals, uint64_t base,
                       const pgwt_lb_sink *sink, pgwt_lb_layout *layout)
{
    if (!layout) return -4;
    memset(layout, 0, sizeof(*layout));
    if (!items) return -4;
    lb_call call;
    int rc = lb_start(env, &call);
    uint64_t checked;
    if (!rc) rc = lb_offset(base, 0, 1, &checked);
    if (!rc) call.work->layout.end = base;
    for (unsigned tree = 0; tree < PGWT_LB_TREES && !rc; ++tree) {
        PGWT_REBUILD_PHASE("cow_build", tree, 1);
        uint64_t count = items->counts[pgwt_lb_tree_tag(tree)];
        if (count) rc = lb_cow_tree(env, items, ordinals, tree, count, sink, call.work);
        PGWT_REBUILD_PHASE("cow_build", tree, 0);
    }
    pgwt_lb_layout result;
    if (!rc) result = call.work->layout;
    rc = lb_end(&call, rc);
    if (!rc) *layout = result;
    return rc;
}
#else
typedef int pgwt_p6_external_build_disabled;
#endif
