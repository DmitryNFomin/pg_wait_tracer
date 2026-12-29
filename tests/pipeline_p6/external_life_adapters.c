/* L1 qualification uses separate executables. Only the oracle can generate
 * archives; both routes read the same pointer-free native tape payloads. */
#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L

#ifdef L_U2_SOURCE
#define pgwt_life_build_ordinals l_real_ordinals
#define pgwt_life_build_indexes l_real_indexes
#define pgwt_life_build_cow l_real_cow
#include L_U2_SOURCE
#undef pgwt_life_build_ordinals
#undef pgwt_life_build_indexes
#undef pgwt_life_build_cow
extern uint64_t l_u2_calls[3];
int pgwt_life_build_ordinals(const pgwt_b_env *e, pgwt_waits_cursor *c,
                            const pgwt_lb_sink *s, uint64_t *n)
{ ++l_u2_calls[0];return l_real_ordinals(e, c, s, n); }
int pgwt_life_build_indexes(const pgwt_b_env *e, const pgwt_lb_items *i,
                           bool a, uint64_t b, const pgwt_lb_sink *s, pgwt_lb_layout *l)
{ ++l_u2_calls[1];return l_real_indexes(e, i, a, b, s, l); }
int pgwt_life_build_cow(const pgwt_b_env *e, const pgwt_lb_items *i,
                       pgwt_waits_cursor *c, uint64_t b, const pgwt_lb_sink *s, pgwt_lb_layout *l)
{ ++l_u2_calls[2];return l_real_cow(e, i, c, b, s, l); }
uint32_t l_u2_raw_flag(void) { return LB_RAW_KEY; }
#else
#ifndef L_LIFE_SOURCE
#define L_LIFE_SOURCE "../../src/core/pure_life.c"
#endif
#include L_LIFE_SOURCE
#include "pure_life_build.h"
#include <inttypes.h>
#include <stddef.h>

uint64_t l_u2_calls[3], l_raw_emit_hits, l_injection_hits;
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
typedef union { max_align_t alignment;size_t bytes; } l_allocation;
static size_t l_live;
static int l_alloc(void *ctx, size_t n, void **out)
{
    (void)ctx;*out = NULL;
    if (n > SIZE_MAX - sizeof(l_allocation)) return -4;
    l_allocation *p = malloc(sizeof(*p) + n);
    if (!p) return -2;
    p->bytes = n;l_live += n;*out = p + 1;return 0;
}
static void l_release(void *ctx, void *p, size_t n)
{
    (void)ctx;
    if (!p) return;
    l_allocation *a = (l_allocation *)p - 1;
    l_check(a->bytes == n && l_live >= n, "ACCOUNTANT_RELEASE");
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
    int raw_rc = raw_ordinal_index(&m);
    fprintf(out, "RESULT ordinals %d\n", raw_rc);
    if (!raw_rc) {
        for (uint64_t i = 0; i < m.raw_count; ++i) {
            life_raw raw;l_ok(file_read_at(&m.ordinals, i * sizeof(raw), &raw, sizeof(raw)), "RAW_OUTPUT");
            l_raw_dump(out, i, &raw);
        }
        if (probe != 2) {
        for (unsigned mode = 0; mode < 2; ++mode) {
            t.waits = mode ? &m : NULL;
            l_ok(file_seek(&t.indexes, 4096), "INDEX_BASE");
            int rc = tape_build_indexes(&t);fprintf(out, "RESULT indexes %u %d\n", mode, rc);
            if (!rc) l_index_layout(&t, mode, out, probe == 1);
            l_check(rc == 0, "INDEX_BUILD");
        }
        t.waits = &m;
        int rc = cow_build(&t);fprintf(out, "RESULT cow %d\n", rc);
        if (!rc) l_cow_dump(&t, out);
        l_check(rc == 0, "COW_BUILD");
        }
    }
    if (constants) l_constants(&t, out);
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
typedef struct { life_raw raw[64];uint64_t count, next; } l_seed;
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
static void l_generate(const char *path, uint64_t histories, uint64_t random, bool smoke,
                       const pgwt_life_config *config)
{
    FILE *out = fopen(path, "wb");l_check(out != NULL, "ARCHIVE_OPEN");
    uint64_t header[2] = {UINT64_C(0x4c31415243484956), histories};l_write(out, header, sizeof(header));
    for (uint64_t h = 0; h < histories; ++h) {
        l_seed seed;memset(&seed, 0, sizeof(seed));life_tape tape;
        l_ok(tape_open(&tape, config, &l_token), "GENERATOR_TAPE");
        if (smoke) l_smoke(&seed, &tape);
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
    l_check(fclose(out) == 0, "ARCHIVE_CLOSE");
}
#endif

static uint64_t l_number(const char *s)
{
    char *end;errno = 0;unsigned long long n = strtoull(s, &end, 10);
    l_check(!errno && s[0] && s[0] != '-' && !*end, "NUMERIC_ARGUMENT");return (uint64_t)n;
}
int main(int argc, char **argv)
{
    l_check(argc >= 2, "DRIVER_ARGUMENTS");
    if (!strcmp(argv[1], "generate")) {
#ifdef L_ORACLE
        l_check(argc == 7, "GENERATOR_ARGUMENTS");pgwt_life_config config = l_config(argv[6]);
        l_generate(argv[2], l_number(argv[3]), l_number(argv[4]), l_number(argv[5]) != 0, &config);
#else
        l_check(false, "CANDIDATE_CANNOT_GENERATE");
#endif
    } else {
        l_check(!strcmp(argv[1], "dump") && argc == 9, "DUMP_ARGUMENTS");
        FILE *input = fopen(argv[2], "rb"), *out = fopen(argv[5], "wb");
        l_check(input && out, "DUMP_OPEN");uint64_t header[2];l_read(input, header, sizeof(header));
        l_check(header[0] == UINT64_C(0x4c31415243484956), "ARCHIVE_MAGIC");
        uint64_t first = l_number(argv[3]), last = l_number(argv[4]);
        l_check(first < last && last <= header[1], "DUMP_RANGE");
        pgwt_life_config config = l_config(argv[6]);
        bool constants = l_number(argv[7]) != 0;
        unsigned probe = (unsigned)l_number(argv[8]);
        l_check(probe <= 2, "PROBE_ARGUMENT");
        for (uint64_t h = 0; h < header[1]; ++h) {
            l_fixture f;l_read(input, &f, sizeof(f));
            if (h >= first && h < last) l_dump_case(input, &f, &config, out, h, constants, probe);
            else {
                uint64_t bytes = f.raw_count * sizeof(life_raw) + f.data_bytes + f.source_bytes;
                l_check(bytes <= INT64_MAX && !fseeko(input, (off_t)bytes, SEEK_CUR), "ARCHIVE_SKIP");
            }
        }
        l_check(!fclose(input) && !fclose(out), "DUMP_CLOSE");
        l_check(l_wa_entries == 0, "CANDIDATE_WA_LINK_ONLY");
    }
    printf("{\"ordinals\":%" PRIu64 ",\"indexes\":%" PRIu64 ",\"cow\":%" PRIu64
           ",\"wa_entries\":%" PRIu64 ",\"tokens\":%" PRIu64 ",\"immutable\":%" PRIu64
           ",\"cases\":%" PRIu64 ",\"raw_emit_hits\":%" PRIu64 ",\"injection_hits\":%" PRIu64 "}\n",
           l_u2_calls[0], l_u2_calls[1], l_u2_calls[2], l_wa_entries, l_tokens, l_immutable,
           l_cases, l_raw_emit_hits, l_injection_hits);
    return 0;
}
#endif
