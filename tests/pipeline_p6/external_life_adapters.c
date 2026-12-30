/* L2 qualification uses separate executables. Only the oracle can generate
 * archives; both routes read the same pointer-free native tape payloads. */
#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L

#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
#include <string.h>
/* Observers are shared by the two candidate translation units. They only
 * observe when disarmed; the unit's arguments and return codes pass through. */
void l_phase(const char *, unsigned, int);
int l_io(unsigned);
#define PGWT_REBUILD_PHASE(name, detail, begin) l_phase(name, detail, begin)
#define PGWT_LIFE_IO(kind) l_io(kind)
#ifdef L_U2_SOURCE
#define pgwt_life_build_ordinals l_real_ordinals
#define pgwt_life_build_indexes l_real_indexes
#define pgwt_life_build_cow l_real_cow
#include L_U2_SOURCE
#undef pgwt_life_build_ordinals
#undef pgwt_life_build_indexes
#undef pgwt_life_build_cow
/* Each proxy retains the original callback context and delegates unchanged
 * unless its named fault is armed. Faults enter U through a lifetime adapter. */
int l_hit(const char *);
void l_emission(unsigned);
void l_site(const char *);
extern unsigned l_invalid;
typedef struct {
    pgwt_waits_cursor cursor;
    pgwt_lb_items items;
    pgwt_lb_sink sink;
    uint64_t cursor_steps, previous;
} l_proxy;
static int l_rewind(void *ctx)
{
    l_proxy *p = ctx;l_site("cursor.rewind");int rc = l_hit("rewind");
    if (!rc) rc = p->cursor.rewind(p->cursor.ctx);
    p->cursor_steps = p->previous = 0;
    l_site("after_callback");return rc;
}
static int l_next(void *ctx, pgwt_stream_record *r, uint64_t *n, bool *eof)
{
    l_proxy *p = ctx;l_site("cursor.next");int rc = l_hit("next");
    if (!rc) rc = p->cursor.next(p->cursor.ctx, r, n, eof);
    if (!rc && !*eof) {
        ++p->cursor_steps;
        if (l_invalid == 3 && p->cursor_steps > 1) *n = p->previous;
        if (l_invalid == 4 && p->cursor_steps > 1) *eof = true;
        p->previous = *n;
    }
    l_site("after_callback");return rc;
}
static int l_item(void *ctx, pgwt_a_tag tag, uint64_t n, pgwt_a_item *item)
{
    l_proxy *p = ctx;l_site("items.read");int rc = l_hit("item");
    if (!rc) rc = p->items.read(p->items.ctx, tag, n, item);
    if (!rc && l_invalid == 1 && tag == PGWT_A_COUNT) item->value.count.category = NULL;
    if (!rc && l_invalid == 2 && (tag == PGWT_A_SUPPORT || tag == PGWT_A_MASK))
        item->observation_id.present = item->raw_ordinal.present = false;
    l_site("after_callback");return rc;
}
static int l_word(void *ctx, const char *name, uint32_t *code)
{
    l_proxy *p = ctx;l_site("items.word_code");int rc = l_hit("word");
    if (!rc) rc = p->items.word_code(p->items.ctx, name, code);
    l_site("after_callback");return rc;
}
static int l_key(void *ctx, unsigned tree, const pgwt_a_item *item,
                 const pgwt_lb_raw *raw, uint64_t key[4])
{
    l_proxy *p = ctx;l_site("items.cow_key");int rc = l_hit("key");
    if (!rc) rc = p->items.cow_key(p->items.ctx, tree, item, raw, key);
    l_site("after_callback");return rc;
}
static int l_raw(void *ctx, const pgwt_lb_raw *raw)
{
    l_proxy *p = ctx;l_site("sink.raw");l_emission(0);int rc = l_hit("raw_sink");
    if (!rc) rc = p->sink.raw(p->sink.ctx, raw);
    l_site("after_callback");return rc;
}
static int l_index(void *ctx, unsigned stream, uint64_t at, const pgwt_lb_index *v)
{
    l_proxy *p = ctx;l_site("sink.index");l_emission(1);int rc = l_hit("index_sink");
    if (!rc) rc = p->sink.index(p->sink.ctx, stream, at, v);
    l_site("after_callback");return rc;
}
static int l_node(void *ctx, unsigned tree, uint64_t at, const pgwt_lb_node *v)
{
    l_proxy *p = ctx;l_site("sink.node");l_emission(2);int rc = l_hit("node_sink");
    if (!rc) rc = p->sink.node(p->sink.ctx, tree, at, v);
    l_site("after_callback");return rc;
}
extern unsigned l_invalid;
extern uint64_t l_u2_calls[3], l_u2_success[3];
static void l_result(unsigned n, int rc) { if (!rc) ++l_u2_success[n]; }
int pgwt_life_build_ordinals(const pgwt_b_env *e, pgwt_waits_cursor *c,
                            const pgwt_lb_sink *s, uint64_t *n)
{
    ++l_u2_calls[0];l_proxy p = {0};p.cursor = *c;p.sink = *s;
    pgwt_waits_cursor cursor = {&p, l_rewind, l_next};
    pgwt_lb_sink sink = {&p, l_raw, NULL, NULL};
    int rc = l_real_ordinals(e, &cursor, &sink, n);
    l_site("after_builder_return");l_result(0, rc);return rc;
}
int pgwt_life_build_indexes(const pgwt_b_env *e, const pgwt_lb_items *i,
                           bool a, uint64_t b, const pgwt_lb_sink *s, pgwt_lb_layout *l)
{
    ++l_u2_calls[1];l_proxy p = {0};p.items = *i;p.sink = *s;
    pgwt_lb_items items = *i;items.ctx = &p;items.read = l_item;items.word_code = l_word;
    pgwt_lb_sink sink = {&p, NULL, l_index, NULL};
    int rc = l_real_indexes(e, &items, a, b, &sink, l);
    l_site("after_builder_return");l_result(1, rc);return rc;
}
int pgwt_life_build_cow(const pgwt_b_env *e, const pgwt_lb_items *i,
                       pgwt_waits_cursor *c, uint64_t b, const pgwt_lb_sink *s, pgwt_lb_layout *l)
{
    ++l_u2_calls[2];l_proxy p = {0};p.items = *i;p.cursor = *c;p.sink = *s;
    pgwt_lb_items items = *i;items.ctx = &p;items.read = l_item;items.cow_key = l_key;
    pgwt_waits_cursor cursor = {&p, l_rewind, l_next};
    pgwt_lb_sink sink = {&p, NULL, NULL, l_node};
    int rc = l_real_cow(e, &items, &cursor, b, &sink, l);
    l_site("after_builder_return");l_result(2, rc);return rc;
}
uint32_t l_u2_raw_flag(void) { return LB_RAW_KEY; }
#else
#ifndef L_LIFE_SOURCE
#define L_LIFE_SOURCE "../../src/core/pure_life.c"
#endif
#include L_LIFE_SOURCE
#include "pure_life_build.h"
#include <inttypes.h>
#include <stddef.h>
#include <sys/stat.h>

unsigned l_invalid;
uint64_t l_u2_calls[3], l_u2_success[3], l_raw_emit_hits, l_injection_hits;
uint64_t l_word_window, l_word_armed, l_word_hits, l_word_outside, l_key_raw, l_key_null, l_cache_hits, l_cow_key_calls;
uint64_t l_measured_tree_base, l_measured_index_base;
static uint64_t l_expected[3], l_success[3], l_entries[3], l_phase_detail[2];
static uint64_t l_index_base = 4096, l_tree_base;
static bool l_named_run;
void l_phase(const char *name, unsigned detail, int begin)
{
    if (begin && !strcmp(name, "tape_build_indexes") && detail < 2) ++l_phase_detail[detail];
}
/* The two faults have independent occurrence and firing counts, including
 * both unlink attempts of a persistent failure. */
typedef struct {
    const char *name;
    uint64_t at, seen, fired, emission_at;
    int code;
    bool persistent, enabled;
    const char *site;
} l_fault;
static l_fault l_faults[2];
static bool l_armed, l_failed;
static uint64_t l_emissions[3], l_after[3];
static const char *l_current_site = "after_builder_return";
void l_site(const char *name) { l_current_site = name; }
void l_emission(unsigned stage)
{
    if (!l_armed) return;
    ++l_emissions[stage];if (l_failed) ++l_after[stage];
}
int l_hit(const char *name)
{
    if (!l_armed) return 0;
    for (unsigned i = 0; i < 2; ++i) {
        l_fault *f = &l_faults[i];
        if (!f->name || strcmp(name, f->name)) continue;
        if (i == 1 && l_faults[0].seen < l_faults[0].at) continue;
        ++f->seen;
        if (f->seen == f->at) f->emission_at = l_emissions[0]+l_emissions[1]+l_emissions[2];
        if (f->enabled && (f->persistent || f->seen == f->at)) {
            ++f->fired;f->site = l_current_site;l_failed = true;return f->code;
        }
    }
    return 0;
}
int l_io(unsigned kind)
{
    return kind == I_READ ? l_hit("read") : kind == I_WRITE ? l_hit("write") :
           kind == I_FLUSH ? l_hit("flush") : 0;
}
int pgwt_sort_test_mkstemp(char *path)
{ if (l_hit("create")) { errno = EIO;return -1; }return mkstemp(path); }
ssize_t pgwt_sort_test_read(int fd, void *p, size_t n)
{ if (l_hit("sort_read")) { errno = EIO;return -1; }return read(fd, p, n); }
ssize_t pgwt_sort_test_write(int fd, const void *p, size_t n)
{ if (l_hit("sort_write")) { errno = EIO;return -1; }return write(fd, p, n); }
int pgwt_sort_test_close(int fd) { return close(fd); }
int pgwt_sort_test_unlink(const char *path)
{
    l_site("sorter.unlink");int rc = l_hit("unlink");l_site("after_builder_return");
    if (l_armed) fprintf(stderr, "L_UNLINK path=%s injected=%u\n", path, (unsigned)(rc != 0));
    if (rc) { errno = EIO;return -1; }return unlink(path);
}
off_t pgwt_sort_test_seek(int fd, off_t at, int whence) { return lseek(fd, at, whence); }

static void l_entry(unsigned stage, int rc)
{ ++l_entries[stage];if (!rc) ++l_success[stage]; }
static void l_plan(uint64_t first, uint64_t last, const char *state)
{
    fprintf(stderr, "L_PLAN %s=", state);
    for (uint64_t i = first; i < last; ++i) fprintf(stderr, "%s%" PRIu64, i == first ? "" : ",", i);
    fprintf(stderr, "\n");
}
static uint64_t l_wa_entries, l_tokens, l_immutable, l_cases;
#ifdef L_ORACLE
uint32_t l_u2_raw_flag(void) { return COW_RAW_KEY; }
#else
uint32_t l_u2_raw_flag(void);
#endif
/* Only W/A objects receive -finstrument-functions. Any entry, including a
 * private helper, makes their accidental use during comparison observable. */
void __cyg_profile_func_enter(void *function, void *caller)
{ (void)function;(void)caller;++l_wa_entries; }
void __cyg_profile_func_exit(void *function, void *caller)
{ (void)function;(void)caller; }

static void l_check(bool condition, const char *assertion)
{
    if (!condition) { fprintf(stderr, "L_ASSERT %s\n", assertion);exit(1); }
}
static void l_ok(int rc, const char *assertion) { l_check(rc == 0, assertion); }
typedef struct l_allocation { max_align_t alignment;size_t bytes;struct l_allocation *next; } l_allocation;
static l_allocation *l_allocations;
static size_t l_live;
static int l_alloc(void *ctx, size_t n, void **out)
{
    (void)ctx;*out = NULL;int fault = l_hit("alloc");if (fault) return fault;
    if (n > SIZE_MAX - sizeof(l_allocation)) return -4;
    l_allocation *p = malloc(sizeof(*p) + n);
    if (!p) return -2;
    p->next = l_allocations;l_allocations = p;
    p->bytes = n;l_live += n;*out = p + 1;return 0;
}
static void l_release(void *ctx, void *p, size_t n)
{
    (void)ctx;
    if (!p) return;
    l_allocation *a = (l_allocation *)p - 1;
    l_check(a->bytes == n && l_live >= n, "ACCOUNTANT_RELEASE");
    l_allocation **link = &l_allocations;
    while (*link && *link != a) link = &(*link)->next;
    l_check(*link == a, "ALLOCATION_LEDGER");*link = a->next;
    l_live -= n;free(a);
}
static unsigned char l_token;
static pgwt_life_config l_config(const char *scratch)
{
    pgwt_life_config c = {{NULL, l_alloc, l_release}, scratch, 4096, 4};
    return c;
}
typedef struct {
    uint64_t raw_count, data_bytes, source_bytes;
    life_manifest manifest;
} l_fixture;
static void l_read(FILE *f, void *p, size_t n)
{ l_check(fread(p, 1, n, f) == n, "ARCHIVE_READ"); }
#ifdef L_ORACLE
static void l_write(FILE *f, const void *p, size_t n)
{ l_check(fwrite(p, 1, n, f) == n, "ARCHIVE_WRITE"); }
#endif
static void l_file_in(FILE *from, life_file *to, uint64_t n)
{
    unsigned char bytes[4096];
    l_ok(file_seek(to, 0), "INPUT_SEEK");
    while (n) {
        size_t take = n < sizeof(bytes) ? (size_t)n : sizeof(bytes);
        l_read(from, bytes, take);l_ok(file_write(to, bytes, take), "INPUT_WRITE");n -= take;
    }
}
static uint64_t l_hash_file(life_file *f)
{
    uint64_t hash = UINT64_C(14695981039346656037);
    unsigned char bytes[4096];
    for (uint64_t at = 0; at < f->length;) {
        size_t n = f->length - at < sizeof(bytes) ? (size_t)(f->length - at) : sizeof(bytes);
        l_ok(file_read_at(f, at, bytes, n), "IMMUTABLE_READ");
        for (size_t i = 0; i < n; ++i) hash = (hash ^ bytes[i]) * UINT64_C(1099511628211);
        at += n;
    }
    return hash;
}
static uint64_t l_sources(life_tape *t)
{
    uint64_t hash = 0;
    for (unsigned tag = 0; tag < LIFE_TAGS; ++tag) {
        for (uint64_t i = 0; i < t->manifest.counts[tag]; ++i) {
            pgwt_a_item item;l_ok(tape_item(t, tag, i, &item), "INPUT_ITEM");
            if (tag == PGWT_A_LIFE) {
                l_check(item.value.life.input.source_token == &l_token, "SOURCE_TOKEN");++l_tokens;
            }
            if (tag != PGWT_A_OBSERVATION) continue;
            pgwt_waits_sources *s = &item.value.observation.source_seqs;
            l_check(s->ctx == t && s->read != NULL, "BORROWED_SOURCE_READER");
            for (uint64_t at = 0; at < s->count;) {
                uint32_t values[64];size_t got = 0;
                l_ok(s->read(s->ctx, at, values, 64, &got), "BORROWED_SOURCE_READ");
                l_check(got && got <= 64 && got <= s->count - at, "BORROWED_SOURCE_COUNT");
                for (size_t j = 0; j < got; ++j) hash = hash * 65599 + values[j];
                at += got;
            }
        }
    }
    return hash;
}
static void l_raw_dump(FILE *out, uint64_t rank, const life_raw *r)
{
    fprintf(out, "RAW %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
        " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
        " %" PRIu32 " %" PRIu32 " %" PRIu32 " %u %u\n",
        rank, r->ordinal, r->record.ts, r->record.end, r->record.pre0,
        r->record.pre1, r->record.slp0, r->record.slp1, r->record.pid,
        r->record.val, r->record.seq, (unsigned)r->record.kind, (unsigned)r->record.flags);
}
static void l_index_layout(life_tape *t, unsigned mode, FILE *out, bool probe)
{
    /* Layout precedes every read through its offsets. The offset control uses
     * this same producer with dereferences disabled on both sides. */
    for (unsigned stream = 0; stream < COW_TREES; ++stream) {
        uint64_t count = 0, begin = 0;
        if (stream >= PGWT_A_OBSERVATION && stream <= PGWT_A_COUNT) {
            count = t->manifest.counts[stream];begin = t->manifest.index_begin[stream];
        } else if (stream == COW_SUPPORT) {
            count = t->manifest.raw_support_count;begin = t->manifest.raw_support_begin;
        } else if (stream == COW_MASK) {
            count = t->manifest.observation_support_count;begin = t->manifest.observation_support_begin;
        } else if (stream == COW_COUNT) {
            count = t->manifest.count_view_count;begin = t->manifest.count_view_begin;
        }
        fprintf(out, "IL %u %u %" PRIu64 " %" PRIu64 " 0 %" PRIu64 "\n",
                mode, stream, begin, count, t->indexes.position);
    }
    if (probe) return;
    for (unsigned stream = 0; stream < COW_TREES; ++stream) {
        uint64_t count = 0, begin = 0;
        if (stream >= PGWT_A_OBSERVATION && stream <= PGWT_A_COUNT) {
            count = t->manifest.counts[stream];begin = t->manifest.index_begin[stream];
        } else if (stream == COW_SUPPORT) {
            count = t->manifest.raw_support_count;begin = t->manifest.raw_support_begin;
        } else if (stream == COW_MASK) {
            count = t->manifest.observation_support_count;begin = t->manifest.observation_support_begin;
        } else if (stream == COW_COUNT) {
            count = t->manifest.count_view_count;begin = t->manifest.count_view_begin;
        }
        for (uint64_t i = 0; i < count; ++i) {
            uint64_t offset;life_index index;
            l_ok(offset_at(begin, i, sizeof(index), &offset), "INDEX_OFFSET");
            l_ok(file_read_at(&t->indexes, offset, &index, sizeof(index)), "INDEX_READ");
            fprintf(out, "INDEX %u %u %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
                mode, stream, offset, index.s, index.e, index.id, index.maximum);
        }
    }
}
static void l_cow_dump(life_tape *t, FILE *out)
{
    for (unsigned tree = 0; tree < COW_TREES; ++tree) {
        uint64_t begin = t->manifest.cow_begin[tree], end = t->manifest.cow_end[tree];
        uint64_t count = t->manifest.counts[cow_tag(tree)];
        fprintf(out, "CL %u %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
                tree, begin, count, t->roots[tree], t->cow.length);
        l_check(end >= begin && end - begin == count * sizeof(cow_node), "COW_END");
        for (uint64_t i = 0; i < count; ++i) {
            uint64_t offset;cow_node n;
            l_ok(offset_at(begin, i, sizeof(n), &offset), "NODE_OFFSET");
            l_ok(file_read_at(&t->cow, offset, &n, sizeof(n)), "NODE_READ");
            l_check(n.reserved == tree, "NODE_RESERVED");
            fprintf(out, "NODE %u %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
                " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
                " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu32 " %" PRIu32 "\n",
                tree, offset, n.key[0], n.key[1], n.key[2], n.key[3], n.value, n.left, n.right,
                n.count, n.weight, n.s, n.e, n.maximum, n.left_count, n.positive_maximum, n.height, n.reserved);
        }
    }
}
static void l_constants(life_tape *t, FILE *out)
{
    fprintf(out, "PRIVATE %" PRIu32 " %" PRIu32 "\n", COW_RAW_KEY, l_u2_raw_flag());
    fprintf(out, "STRIDE %zu %zu %zu\n", sizeof(life_raw), sizeof(life_index), sizeof(cow_node));
    for (unsigned tree = 0; tree < COW_TREES; ++tree)
        fprintf(out, "TAG %u %u %u\n", tree, cow_tag(tree), (unsigned)pgwt_lb_tree_tag(tree));
    for (unsigned rank = 0; rank < PGWT_LB_COUNT_CATEGORIES; ++rank) {
        pgwt_a_item item;uint32_t code;
        l_ok(tape_item(t, PGWT_A_COUNT, rank, &item), "CATEGORY_ITEM");
        l_ok(word_code(item.value.count.category, &code), "CATEGORY_CODE");
        fprintf(out, "CATEGORY %u %s %s %" PRIu32 "\n", rank,
                item.value.count.category, pgwt_lb_count_category(rank), code);
    }
    l_check(pgwt_lb_count_category(6) == NULL && pgwt_lb_count_category(UINT_MAX) == NULL,
            "CATEGORY_OUT_OF_RANGE");
    fprintf(out, "CATEGORY_NULL 6 %u\n", UINT_MAX);
}
static void l_dump_case(FILE *input, const l_fixture *h, const pgwt_life_config *config,
                        FILE *out, uint64_t number, bool constants, unsigned probe)
{
    pgwt_waits_machine m;life_tape t;
    memset(&m, 0, sizeof(m));memset(&t, 0, sizeof(t));m.config = *config;
    l_ok(file_open(&m.raw, config), "RAW_OPEN");
    l_ok(file_open(&m.ordinals, config), "ORDINAL_OPEN");
    life_raw_manifest raw_header;memset(&raw_header, 0, sizeof(raw_header));
    l_ok(file_write(&m.raw, &raw_header, sizeof(raw_header)), "RAW_HEADER");
    for (uint64_t i = 0; i < h->raw_count; ++i) {
        life_raw raw;l_read(input, &raw, sizeof(raw));
        l_ok(file_write(&m.raw, &raw, sizeof(raw)), "RAW_INPUT");
    }
    m.raw_count = h->raw_count;
    l_ok(tape_open(&t, config, &l_token), "TAPE_OPEN");
    l_file_in(input, &t.data, h->data_bytes);l_file_in(input, &t.sources, h->source_bytes);
    t.manifest = h->manifest;t.sealed = true;t.waits = &m;
    uint64_t before[4] = {l_hash_file(&m.raw), l_hash_file(&t.data), l_hash_file(&t.sources), l_sources(&t)};
    fprintf(out, "CASE %" PRIu64 "\n", number);
    int raw_rc = raw_ordinal_index(&m);l_entry(0, raw_rc);
    fprintf(out, "RESULT ordinals %d\n", raw_rc);
    if (!raw_rc) {
        for (uint64_t i = 0; i < m.raw_count; ++i) {
            life_raw raw;l_ok(file_read_at(&m.ordinals, i * sizeof(raw), &raw, sizeof(raw)), "RAW_OUTPUT");
            l_raw_dump(out, i, &raw);
        }
        if (probe != 2) {
        for (unsigned mode = 0; mode < 2; ++mode) {
            t.waits = mode ? &m : NULL;
            l_ok(file_seek(&t.indexes, l_index_base), "INDEX_BASE");
            l_measured_index_base = t.indexes.position;
            if (l_named_run) fprintf(out, "BASE index %u %" PRIu64 "\n", mode, t.indexes.position);
            l_word_window = 1;l_word_armed = 1;
            int rc = tape_build_indexes(&t);l_word_armed = 0;l_word_window = 0;l_entry(1, rc);
            fprintf(out, "RESULT indexes %u %d\n", mode, rc);
            if (!rc) l_index_layout(&t, mode, out, probe == 1);
            if (rc) goto finish;
        }
        t.waits = &m;
        if (probe == 3) goto finish;
        int rc;
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
        if (l_tree_base) {
            l_ok(file_open(&t.cow, config), "COW_OPEN");
            l_ok(file_open(&t.updates, config), "UPDATES_OPEN");
            uint64_t zero = 0;l_ok(file_write(&t.cow, &zero, sizeof(zero)), "COW_ZERO");
            l_ok(file_seek(&t.cow, l_tree_base), "COW_SEEK");
            if (l_named_run) fprintf(out, "BASE tree %" PRIu64 "\n", t.cow.position);
            l_measured_tree_base = t.cow.position;
            rc = life_lb_cow_build(&t, t.cow.position);
        } else
#endif
        {
            rc = cow_build(&t);
        }
        l_entry(2, rc);fprintf(out, "RESULT cow %d\n", rc);
        if (l_named_run) fprintf(out, "BASE tree %" PRIu64 "\n", l_measured_tree_base);
        if (!rc) l_cow_dump(&t, out);
        if (rc) goto finish;
        }
    }
finish:
    if (constants) l_constants(&t, out);
    if (l_named_run) {
        l_ok(file_flush(&t.indexes), "NAMED_INDEX_FLUSH");
        l_ok(file_flush(&t.cow), "NAMED_COW_FLUSH");
        fprintf(out, "PHASE %" PRIu64 " %" PRIu64 "\n", l_phase_detail[0], l_phase_detail[1]);
        struct stat st;
        if (t.cow.handle && !fstat(fileno(t.cow.handle), &st))
            fprintf(stderr, "L_SPARSE cow_length=%" PRIu64 " allocated_blocks=%" PRIu64 "\n", t.cow.length, (uint64_t)st.st_blocks);
        if (t.indexes.handle && !fstat(fileno(t.indexes.handle), &st))
            fprintf(stderr, "L_SPARSE index_length=%" PRIu64 " allocated_blocks=%" PRIu64 "\n", t.indexes.length, (uint64_t)st.st_blocks);
    }
    l_check(before[0] == l_hash_file(&m.raw) && before[1] == l_hash_file(&t.data) &&
            before[2] == l_hash_file(&t.sources) && before[3] == l_sources(&t), "INPUT_IMMUTABLE");
    ++l_immutable;++l_cases;
    fprintf(out, "INPUT sources=%" PRIu64 "\n", before[3]);
    l_ok(tape_close(&t), "TAPE_CLOSE");l_ok(file_close(&m.raw), "RAW_CLOSE");
    l_ok(file_close(&m.ordinals), "ORDINAL_CLOSE");l_check(l_live == 0, "ACCOUNTANT_BALANCED");
}

#ifdef L_ORACLE
static void l_file_out(life_file *from, FILE *to)
{
    unsigned char bytes[4096];
    for (uint64_t at = 0; at < from->length;) {
        size_t n = from->length - at < sizeof(bytes) ? (size_t)(from->length - at) : sizeof(bytes);
        l_ok(file_read_at(from, at, bytes, n), "ARCHIVE_SOURCE");l_write(to, bytes, n);at += n;
    }
}
typedef struct { life_raw raw[512];uint64_t count, next; } l_seed;
static int l_seed_rewind(void *ctx) { ((l_seed *)ctx)->next = 0;return 0; }
static int l_seed_next(void *ctx, pgwt_stream_record *r, uint64_t *ordinal, bool *eof)
{
    l_seed *seed = ctx;*eof = seed->next == seed->count;
    if (!*eof) { *r = seed->raw[seed->next].record;*ordinal = seed->raw[seed->next++].ordinal; }
    return 0;
}
typedef struct { const pgwt_waits_input *in;pgwt_waits_cursor *cursor;pgwt_waits_memory memory; } l_feed;
static int l_replay(void *ctx, const pgwt_waits_sink *sink, pgwt_waits_result *result)
{
    l_feed *feed = ctx;bool zero;
    return pgwt_waits_evaluate_retained(feed->in, feed->cursor, &feed->memory, sink, result, &zero);
}
static uint64_t l_random(uint64_t *state)
{
    *state ^= *state << 13;*state ^= *state >> 7;*state ^= *state << 17;return *state;
}
static int l_source_read(void *ctx, uint64_t at, uint32_t *out, size_t capacity, size_t *got)
{
    const uint32_t *source = ctx;
    if (at > 2) return -4;
    size_t n = 2 - (size_t)at;if (n > capacity) n = capacity;
    memcpy(out, source + at, n * sizeof(*out));*got = n;return 0;
}
static void l_smoke(l_seed *seed, life_tape *t)
{
    seed->count = 2;
    for (unsigned i = 0; i < 2; ++i) {
        life_raw *raw = &seed->raw[i];
        raw->ordinal = i ? 17 : 29;raw->record.kind = i ? 60 : 67;
        raw->record.seq = i ? 37 : 91;raw->record.pid = 123;
        raw->record.ts = 2 + i;raw->record.end = 6 + i;raw->record.val = 232 + i;
        raw->record.pre0 = 11 + i;raw->record.pre1 = 19 + i;
        raw->record.slp0 = 23 + i;raw->record.slp1 = 31 + i;raw->record.flags = 16;
    }
    static const char *const categories[6] = {"completed_waits", "ends_not_observed", "open_at_stop",
        "point_events", "unattributed_completions", "unclassified_calls"};
    for (unsigned tag = 0; tag < LIFE_TAGS; ++tag) {
        unsigned count = tag == PGWT_A_COUNT ? 6 : tag == PGWT_A_LIFE || tag == PGWT_A_QUALIFICATION ? 1 : tag == PGWT_A_MASK ? 2 : 3;
        for (unsigned i = 0; i < count; ++i) {
            pgwt_a_item item;memset(&item, 0, sizeof(item));item.tag = (pgwt_a_tag)tag;item.id = i;
            uint32_t sources[2] = {37, 91};
            const char *notes[1] = {"retry"};
            switch (item.tag) {
            case PGWT_A_LIFE:
                item.value.life.input = (pgwt_waits_input){PGWT_STREAM_VALID, &l_token, true, 123, 0, 64, {false, 0}};
                item.value.life.a = (pgwt_waits_optional){true, 0};item.value.life.b = 64;break;
            case PGWT_A_OBSERVATION: {
                pgwt_waits_observation *o = &item.value.observation;
                o->id = 7 + i;o->observed_at = 3 + i;o->episode = 7 + i;o->word = 42 + i;
                o->kind = "store_wait";o->word_status = "store";o->timing_source = "store_probe";
                o->call_family = "none";o->start_status = o->end_status = "observed";o->ownership = "store";
                o->source_seqs = (pgwt_waits_sources){2, sources, l_source_read};o->notes = notes;o->note_count = 1;break;
            }
            case PGWT_A_SUPPORT:
                item.observation_id = (pgwt_waits_optional){true, 7 + i};
                item.value.support.s = 3 + 6*i;item.value.support.e = 8 + 6*i;
                item.value.support.word = (pgwt_a_word){true, 42+i};item.value.support.cause = "end_bounded";break;
            case PGWT_A_MASK:
                item.raw_ordinal = (pgwt_waits_optional){true, i % 2 ? 17 : 29};
                item.value.mask.s = 2 + i;item.value.mask.e = 4 + i;break;
            case PGWT_A_BOUNDARY: item.value.boundary.stamp = 3 + 6*i;item.value.boundary.roles = 1u << i;break;
            case PGWT_A_SNAPSHOT:
                item.value.snapshot.stamp = 3 + 6*i;item.value.snapshot.p = 2*i;item.value.snapshot.s = 3*i;break;
            case PGWT_A_SEGMENT:
                item.value.segment.s = 3 + 6*i;item.value.segment.e = 8 + 6*i;
                item.value.segment.row = (pgwt_a_row){"named_wait", "end_bounded", {true, 42+i}};break;
            case PGWT_A_COUNT:
                item.observation_id = (pgwt_waits_optional){true, 7+i};item.value.count.stamp = 3 + i;
                item.value.count.category = categories[i];item.value.count.word = (pgwt_a_word){(i & 1u) != 0, 42+i};break;
            case PGWT_A_ROW:
                item.value.row = (pgwt_a_row){"named_wait", "end_bounded", {true, 42+i}};break;
            case PGWT_A_QUALIFICATION: item.value.qualification = "CALL_OVERLAP";break;
            }
            l_ok(tape_emit(t, &item), "SMOKE_EMIT");
        }
    }
}

/* All named inputs are serialized by S's tape_emit, including rejections.
 * Names describe construction rules; none is inferred from corpus census. */
static void l_named(l_seed *seed, life_tape *t, const char *name)
{
    /* Retain the smoke's source tokens but omit a raw record its masks join. */
    if (!strcmp(name, "history_rejection")) { l_smoke(seed, t);--seed->count;return; }
    if (!strcmp(name, "all_tags")) { l_smoke(seed, t);return; }
    if (!strcmp(name, "empty")) return;
    if (!strcmp(name, "spill")) {
        seed->count = 128;
        for (unsigned i = 0; i < 128; ++i) {
            seed->raw[i].ordinal = 128-i;seed->raw[i].record.seq = i+1;seed->raw[i].record.kind = 67;
        }
        return;
    }
    if (!strcmp(name, "permuted_high") || !strcmp(name, "duplicate")) {
        seed->count = 3;
        for (unsigned i = 0; i < 3; ++i) {
            seed->raw[i].ordinal = UINT64_C(0x100000000) + (3-i)*7;
            seed->raw[i].record.seq = 13+i;seed->raw[i].record.kind = 67;
        }
        if (!strcmp(name, "duplicate")) seed->raw[2].ordinal = seed->raw[0].ordinal;
        return;
    }
    if (!strcmp(name, "raw_join") || !strcmp(name, "zero11")) {
        seed->count = 2;
        seed->raw[0].ordinal = 17;seed->raw[0].record.seq = 37;seed->raw[0].record.kind = 67;
        seed->raw[1].ordinal = 29;seed->raw[1].record.seq = 91;seed->raw[1].record.kind = 60;
        pgwt_a_item a = {0};a.tag = PGWT_A_SUPPORT;
        a.raw_ordinal = (pgwt_waits_optional){true, 17};a.value.support.s = 1;a.value.support.e = 5;
        a.value.support.cause = "end_bounded";l_ok(tape_emit(t, &a), "NAMED_RAW_SUPPORT");
        if (!strcmp(name, "zero11")) return;
        memset(&a, 0, sizeof(a));a.tag = PGWT_A_SUPPORT;a.id = 1;
        a.observation_id = (pgwt_waits_optional){true, 7};a.value.support.s = 3;a.value.support.e = 7;
        a.value.support.cause = "end_bounded";l_ok(tape_emit(t, &a), "NAMED_NULL_RAW");
        memset(&a, 0, sizeof(a));a.tag = PGWT_A_MASK;
        a.raw_ordinal = (pgwt_waits_optional){true, 29};a.value.mask.s = 2;a.value.mask.e = 6;
        l_ok(tape_emit(t, &a), "NAMED_RAW_MASK");return;
    }
    if (!strcmp(name, "single_observation")) {
        pgwt_a_item a = {0};a.tag = PGWT_A_OBSERVATION;
        pgwt_waits_observation *o = &a.value.observation;
        o->id = 7;o->observed_at = 3;o->episode = 7;o->word = 42;
        o->kind = "store_wait";o->word_status = "store";o->timing_source = "store_probe";
        o->call_family = "none";o->start_status = o->end_status = "observed";o->ownership = "store";
        l_ok(tape_emit(t, &a), "NAMED_OBSERVATION");return;
    }
    if (!strcmp(name, "point_count") || !strcmp(name, "unknown_category")) {
        pgwt_a_item a = {0};a.tag = PGWT_A_COUNT;
        a.observation_id = (pgwt_waits_optional){true, 7};a.value.count.stamp = 3;
        a.value.count.word = (pgwt_a_word){true, 42};
        a.value.count.category = !strcmp(name, "point_count") ? "point_events" : "store_wait";
        l_ok(tape_emit(t, &a), "NAMED_COUNT");return;
    }
    if (!strcmp(name, "absent_join")) {
        pgwt_a_item a = {0};a.tag = PGWT_A_MASK;a.raw_ordinal = (pgwt_waits_optional){true, 999};
        a.value.mask.s = 2;a.value.mask.e = 4;l_ok(tape_emit(t, &a), "NAMED_ABSENT");return;
    }
    l_check(!strcmp(name, "zero10") || !strcmp(name, "both_links") || !strcmp(name, "intervals"), "NAMED_NAME");
    unsigned n = !strcmp(name, "intervals") ? 3 : 1;
    const uint64_t starts[3] = {1, 2, 99}, ends[3] = {50, 3, 99};
    for (unsigned i = 0; i < n; ++i) {
        pgwt_a_item a = {0};a.tag = PGWT_A_SUPPORT;a.id = i;
        a.observation_id = (pgwt_waits_optional){true, 29+i};
        if (!strcmp(name, "both_links")) a.raw_ordinal = (pgwt_waits_optional){true, 17};
        a.value.support.s = starts[i];a.value.support.e = ends[i];a.value.support.cause = "end_bounded";
        l_ok(tape_emit(t, &a), "NAMED_SUPPORT");
    }
}
static void l_generate(const char *path, uint64_t histories, uint64_t random, bool smoke, const char *named,
                       const pgwt_life_config *config)
{
    l_plan(0, histories, "scheduled");
    FILE *out = fopen(path, "wb");l_check(out != NULL, "ARCHIVE_OPEN");
    uint64_t header[2] = {UINT64_C(0x4c31415243484956), histories};l_write(out, header, sizeof(header));
    for (uint64_t h = 0; h < histories; ++h) {
        l_seed seed;memset(&seed, 0, sizeof(seed));life_tape tape;
        l_ok(tape_open(&tape, config, &l_token), "GENERATOR_TAPE");
        if (named) l_named(&seed, &tape, named);
        else if (smoke) l_smoke(&seed, &tape);
        else {
            seed.count = h % 31 == 0 ? 0 : 4 + l_random(&random) % 25;
            uint64_t time = l_random(&random) % 1000;
            static const uint16_t kinds[] = {1, 20, 22, 32, 60, 61, 62, 63, 67, 68};
            for (uint64_t i = 0; i < seed.count; ++i) {
                life_raw *raw = &seed.raw[i];pgwt_stream_record *r = &raw->record;
                raw->ordinal = ((h & 1u) ? UINT64_C(0x100000000) : 0) + (seed.count - i) * 3;
                r->kind = kinds[l_random(&random) % (sizeof(kinds)/sizeof(*kinds))];
                r->seq = (uint32_t)(3*i+1);r->pid = 123;r->ts = time + 16*i;
                r->end = r->ts + l_random(&random) % 13;r->flags = 16;
                r->val = (l_random(&random) & 1u) ? UINT32_C(0x05000001) : 0;
                r->pre0 = i;r->pre1 = i+2;r->slp0 = 2*i;r->slp1 = 2*i+1;
                if (r->kind == 1) r->end = 4096;
                if (r->kind == 60) r->val = 4;
                if (r->kind == 61 || r->kind == 68) r->val = 1;
                if (r->kind == 67) { r->end = r->ts;r->val = 232; }
            }
            pgwt_waits_input in = {PGWT_STREAM_VALID, &l_token, true, 123, h, time+16*seed.count+32, {false, 0}};
            pgwt_waits_cursor cursor = {&seed, l_seed_rewind, l_seed_next};
            l_feed feed = {&in, &cursor, config->memory};pgwt_a_waits waits = {&feed, l_replay};
            pgwt_a_sink sink = {&tape, tape_emit};pgwt_waits_result result;
            l_ok(pgwt_accounting_prepare(&in, &cursor, &waits, &config->memory, &sink, &result), "S_GENERATE");
            l_check(result.verdict == in.upstream && result.source_token == &l_token, "S_GENERATE_TOKEN");
        }
        l_fixture f = {seed.count, tape.data.length, tape.sources.length, tape.manifest};
        l_write(out, &f, sizeof(f));l_write(out, seed.raw, (size_t)seed.count * sizeof(*seed.raw));
        l_file_out(&tape.data, out);l_file_out(&tape.sources, out);
        l_ok(tape_close(&tape), "GENERATOR_CLOSE");l_check(l_live == 0, "GENERATOR_ACCOUNTANT");
    }
    l_check(fclose(out) == 0, "ARCHIVE_CLOSE");l_plan(0, histories, "completed");
}
#endif

static size_t l_arenas(life_tape *t, pgwt_waits_machine *m)
{
    life_file *files[] = {&m->raw, &m->ordinals, &t->data, &t->sources, &t->indexes, &t->cow, &t->updates};
    size_t bytes = 0;
    for (unsigned i = 0; i < sizeof(files)/sizeof(files[0]); ++i)
        if (files[i]->arena) bytes += files[i]->buffer_bytes * LIFE_PAGES;
    return bytes;
}
static void l_fault_run(const char *archive, pgwt_life_config *config, unsigned stage,
                         const char *fault, uint64_t at, int code, bool armed,
                         bool second, bool persistent)
{
    FILE *input = fopen(archive, "rb");l_check(input != NULL, "FAULT_ARCHIVE");
    uint64_t header[2];l_read(input, header, sizeof(header));l_check(header[1] == 1, "FAULT_SINGLE_CASE");
    l_fixture h;l_read(input, &h, sizeof(h));
    pgwt_waits_machine m;life_tape t;memset(&m, 0, sizeof(m));memset(&t, 0, sizeof(t));m.config = *config;
    l_ok(file_open(&m.raw, config), "FAULT_RAW_OPEN");l_ok(file_open(&m.ordinals, config), "FAULT_ORDINAL_OPEN");
    life_raw_manifest raw_header = {0};l_ok(file_write(&m.raw, &raw_header, sizeof(raw_header)), "FAULT_RAW_HEADER");
    for (uint64_t i = 0; i < h.raw_count; ++i) {
        life_raw raw;l_read(input, &raw, sizeof(raw));l_ok(file_write(&m.raw, &raw, sizeof(raw)), "FAULT_RAW_INPUT");
    }
    m.raw_count = h.raw_count;l_ok(tape_open(&t, config, &l_token), "FAULT_TAPE_OPEN");
    l_file_in(input, &t.data, h.data_bytes);l_file_in(input, &t.sources, h.source_bytes);
    t.manifest = h.manifest;t.sealed = true;t.waits = &m;l_check(!fclose(input), "FAULT_INPUT_CLOSE");
    l_expected[0] = 1;l_expected[1] = stage == 1 ? 1 : stage == 2 ? 2 : 0;l_expected[2] = stage == 2 ? 1 : 0;
    fprintf(stderr, "L_PLAN scheduled=fault:%s stage=%u entries=%" PRIu64 ",%" PRIu64 ",%" PRIu64 "\n",
            fault, stage, l_expected[0], l_expected[1], l_expected[2]);
    if (stage) { int rc = raw_ordinal_index(&m);l_entry(0, rc);l_ok(rc, "FAULT_PREREQUISITE_RAW"); }
    if (stage == 2) {
        for (unsigned mode = 0; mode < 2; ++mode) {
            t.waits = mode ? &m : NULL;l_ok(file_seek(&t.indexes, 4096), "FAULT_INDEX_BASE");
            int rc = tape_build_indexes(&t);l_entry(1, rc);l_ok(rc, "FAULT_PREREQUISITE_INDEX");
        }
        t.waits = &m;
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
        l_ok(file_open(&t.cow, config), "FAULT_COW_OPEN");l_ok(file_open(&t.updates, config), "FAULT_UPDATES_OPEN");
        uint64_t zero = 0;l_ok(file_write(&t.cow, &zero, sizeof(zero)), "FAULT_COW_ZERO");
#endif
    }
    if (stage == 1) l_ok(file_seek(&t.indexes, 4096), "FAULT_INDEX_BASE");
    size_t before = l_live, arena_before = l_arenas(&t, &m);
    l_faults[0] = (l_fault){fault, at, 0, 0, 0, code, persistent, armed, "unreached"};
    if (second) l_faults[1] = (l_fault){"unlink", 1, 0, 0, 0, -3, false, true, "unreached"};
    if (!strcmp(fault, "invalid_null")) l_invalid = 1;
    if (!strcmp(fault, "invalid_identity")) l_invalid = 2;
    if (!strcmp(fault, "invalid_order")) l_invalid = 3;
    if (!strcmp(fault, "invalid_count")) l_invalid = 4;
    l_armed = true;l_site("inside_builder");int rc;
    if (!stage) rc = raw_ordinal_index(&m);
    else if (stage == 1) rc = tape_build_indexes(&t);
    else {
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
        rc = life_lb_cow_build(&t, t.cow.position);
#else
        rc = cow_build(&t);
#endif
    }
    l_armed = false;l_entry(stage, rc);
    size_t after = l_live, arena_after = l_arenas(&t, &m);
    l_ok(tape_close(&t), "FAULT_TAPE_CLOSE");l_ok(file_close(&m.raw), "FAULT_RAW_CLOSE");
    l_ok(file_close(&m.ordinals), "FAULT_ORDINAL_CLOSE");
    fprintf(stderr, "L_FAULT {\"fault\":\"%s\",\"stage\":%u,\"armed\":%u,\"call\":%" PRIu64
            ",\"seen\":%" PRIu64 ",\"fired\":%" PRIu64 ",\"site\":\"%s\",\"rc\":%d,"
            "\"armed_code\":%d,\"persistent\":%u,\"second_site\":\"%s\",\"second_seen\":%" PRIu64 ",\"second_fired\":%" PRIu64 ",\"second_code\":%d,"
            "\"before\":%zu,\"after\":%zu,\"arena_delta\":%zu,\"after_close\":%zu,"
            "\"emissions\":[%" PRIu64 ",%" PRIu64 ",%" PRIu64 "],"
            "\"after_fault\":[%" PRIu64 ",%" PRIu64 ",%" PRIu64 "],\"emission_at\":%" PRIu64 "}\n",
            fault, stage, (unsigned)armed, at, l_faults[0].seen, l_faults[0].fired, l_faults[0].site, rc,
            code, (unsigned)persistent, l_faults[1].site ? l_faults[1].site : "unreached", l_faults[1].seen, l_faults[1].fired, l_faults[1].code, before, after, arena_after-arena_before, l_live,
            l_emissions[0], l_emissions[1], l_emissions[2], l_after[0], l_after[1], l_after[2], l_faults[0].emission_at);
    /* Assertion mutants deliberately skip a release. Retire their residual
     * allocations after measuring, so instrumented mutant processes also close. */
    while (l_allocations) l_release(NULL, l_allocations+1, l_allocations->bytes);
    fprintf(stderr, "L_PLAN completed=fault:%s\n", fault);
}

static uint64_t l_number(const char *s)
{
    char *end;errno = 0;unsigned long long n = strtoull(s, &end, 10);
    l_check(!errno && s[0] && s[0] != '-' && !*end, "NUMERIC_ARGUMENT");return (uint64_t)n;
}
int main(int argc, char **argv)
{
    l_check(argc >= 2, "DRIVER_ARGUMENTS");
    if (!strcmp(argv[1], "metadata")) {
        l_check(argc == 2, "METADATA_ARGUMENTS");
        fprintf(stderr, "L_PLAN scheduled=metadata entries=0,0,0\nL_PLAN completed=metadata\n");
    } else if (!strcmp(argv[1], "generate")) {
#ifdef L_ORACLE
        l_check(argc == 7 || argc == 8, "GENERATOR_ARGUMENTS");pgwt_life_config config = l_config(argv[6]);
        l_generate(argv[2], l_number(argv[3]), l_number(argv[4]), l_number(argv[5]) != 0, argc == 8 ? argv[7] : NULL, &config);
#else
        l_check(false, "CANDIDATE_CANNOT_GENERATE");
#endif
    } else if (!strcmp(argv[1], "mapping")) {
        l_check(argc == 3, "MAPPING_ARGUMENTS");FILE *out = fopen(argv[2], "wb");l_check(out != NULL, "MAPPING_OPEN");
        fprintf(stderr, "L_PLAN scheduled=mapping entries=0,0,0\n");
        for (unsigned tree = 0; tree < COW_TREES; ++tree)
            fprintf(out, "TAG %u %u %u\n", tree, cow_tag(tree), (unsigned)pgwt_lb_tree_tag(tree));
        l_check(!fclose(out), "MAPPING_CLOSE");fprintf(stderr, "L_PLAN completed=mapping\n");
    } else if (!strcmp(argv[1], "fault")) {
        l_check(argc == 11, "FAULT_ARGUMENTS");pgwt_life_config config = l_config(argv[3]);
        unsigned stage = (unsigned)l_number(argv[4]);l_check(stage < 3, "FAULT_STAGE");
        char *end;long code = strtol(argv[7], &end, 10);l_check(!*end && code < 0 && code >= -5, "FAULT_CODE");
        l_fault_run(argv[2], &config, stage, argv[5], l_number(argv[6]), (int)code,
                    l_number(argv[8]) != 0, l_number(argv[9]) != 0, l_number(argv[10]) != 0);
    } else {
        l_check(!strcmp(argv[1], "dump") && (argc == 9 || argc == 12), "DUMP_ARGUMENTS");
        l_named_run = argc == 12;
        if (l_named_run) { l_index_base = l_number(argv[9]);l_tree_base = l_number(argv[10]); }
        FILE *input = fopen(argv[2], "rb"), *out = fopen(argv[5], "wb");
        l_check(input && out, "DUMP_OPEN");uint64_t header[2];l_read(input, header, sizeof(header));
        l_check(header[0] == UINT64_C(0x4c31415243484956), "ARCHIVE_MAGIC");
        uint64_t first = l_number(argv[3]), last = l_number(argv[4]);
        l_check(first < last && last <= header[1], "DUMP_RANGE");
        pgwt_life_config config = l_config(argv[6]);
        bool constants = l_number(argv[7]) != 0;
        unsigned probe = (unsigned)l_number(argv[8]);
        l_check(probe <= 3, "PROBE_ARGUMENT");
        l_expected[0] = last-first;
        l_expected[1] = probe == 2 ? 0 : 2*(last-first);
        l_expected[2] = probe == 2 || probe == 3 ? 0 : last-first;
        if (l_named_run && !strcmp(argv[11], "duplicate")) l_expected[1] = l_expected[2] = 0;
        if (l_named_run && !strcmp(argv[11], "unknown_category")) { l_expected[1] = 1;l_expected[2] = 0; }
        l_plan(first, last, "scheduled");
        for (uint64_t h = 0; h < header[1]; ++h) {
            l_fixture f;l_read(input, &f, sizeof(f));
            if (h >= first && h < last) l_dump_case(input, &f, &config, out, h, constants, probe);
            else {
                uint64_t bytes = f.raw_count * sizeof(life_raw) + f.data_bytes + f.source_bytes;
                l_check(bytes <= INT64_MAX && !fseeko(input, (off_t)bytes, SEEK_CUR), "ARCHIVE_SKIP");
            }
        }
        l_plan(first, last, "completed");
        l_check(!fclose(input) && !fclose(out), "DUMP_CLOSE");
        l_check(l_wa_entries == 0, "CANDIDATE_WA_LINK_ONLY");
    }
#if defined(__SANITIZE_ADDRESS__)
    const unsigned sanitized = 1;
#elif defined(__has_feature)
#if __has_feature(address_sanitizer)
    const unsigned sanitized = 1;
#else
    const unsigned sanitized = 0;
#endif
#else
    const unsigned sanitized = 0;
#endif
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    const unsigned external = 1;
#else
    const unsigned external = 0;
#endif
    printf("{\"invalid\":%u,\"external\":%u,\"cow_key_hits\":%" PRIu64 ",",l_invalid,external,l_cow_key_calls);
    printf("\"index_base\":%" PRIu64 ",\"tree_base\":%" PRIu64
           ",\"entries\":[%" PRIu64 ",%" PRIu64 ",%" PRIu64 "],",
           l_measured_index_base, l_measured_tree_base, l_entries[0], l_entries[1], l_entries[2]);
    printf("\"sanitize\":%u,\"expected\":[%" PRIu64 ",%" PRIu64 ",%" PRIu64
           "],\"success\":[%" PRIu64 ",%" PRIu64 ",%" PRIu64
           "],\"u2_success\":[%" PRIu64 ",%" PRIu64 ",%" PRIu64
           "],\"word_hits\":%" PRIu64 ",\"word_outside\":%" PRIu64
           ",\"key_raw\":%" PRIu64 ",\"key_null\":%" PRIu64 ",\"cache_hits\":%" PRIu64 ",",
           sanitized, l_expected[0], l_expected[1], l_expected[2],
           l_success[0], l_success[1], l_success[2], l_u2_success[0], l_u2_success[1], l_u2_success[2],
           l_word_hits, l_word_outside, l_key_raw, l_key_null, l_cache_hits);
    printf("\"ordinals\":%" PRIu64 ",\"indexes\":%" PRIu64 ",\"cow\":%" PRIu64
           ",\"wa_entries\":%" PRIu64 ",\"tokens\":%" PRIu64 ",\"immutable\":%" PRIu64
           ",\"cases\":%" PRIu64 ",\"raw_emit_hits\":%" PRIu64 ",\"injection_hits\":%" PRIu64 "}\n",
           l_u2_calls[0], l_u2_calls[1], l_u2_calls[2], l_wa_entries, l_tokens, l_immutable,
           l_cases, l_raw_emit_hits, l_injection_hits);
    return 0;
}
#endif
