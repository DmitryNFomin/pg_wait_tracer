/* P6 A0: in-process, pinned-S ordinary accounting comparison.
 * Canonical field encoding and immutable W tape follow U4 external_accounting.c.
 * No struct padding or addresses participate in the output digest. */
#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#include "pure_accounting_external.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#define REQUIRE(x)                                                                                 \
    do {                                                                                           \
        if (!(x)) {                                                                                \
            fprintf(stderr, "ASSERT %s:%d: %s\n", __FILE__, __LINE__, #x);                         \
            exit(2);                                                                               \
        }                                                                                          \
    } while (0)
#define CHECK(x)                                                                                   \
    do {                                                                                           \
        int rc_ = (x);                                                                             \
        if (rc_)                                                                                   \
            return rc_;                                                                            \
    } while (0)
int oracle_pgwt_waits_evaluate(const pgwt_waits_input *, pgwt_waits_cursor *,
                               const pgwt_waits_memory *, const pgwt_waits_sink *,
                               pgwt_waits_result *);
int oracle_pgwt_accounting_prepare(const pgwt_waits_input *, pgwt_waits_cursor *,
                                   const pgwt_a_waits *, const pgwt_accounting_memory *,
                                   const pgwt_a_sink *, pgwt_waits_result *);
#define OBS_ARGS                                                                                   \
    const pgwt_waits_input *, const pgwt_waits_observation *, pgwt_waits_optional,                 \
        const pgwt_accounting_memory *, pgwt_a_item *, pgwt_a_item *, bool *
int oracle_pgwt_accounting_retained_observation(OBS_ARGS);
int pgwt_accounting_retained_observation(OBS_ARGS);
#define REGION_ARGS                                                                                \
    pgwt_a_cursor *, pgwt_a_window, uint32_t, const pgwt_accounting_memory *, const pgwt_a_sink *
int oracle_pgwt_accounting_retained_region(REGION_ARGS);
int pgwt_accounting_retained_region(REGION_ARGS);
static uint64_t mutant_hits;
static bool input_unchanged = true;
int oracle_pgwt_stream_validate(const unsigned char *, size_t, pgwt_stream_writer,
                                pgwt_stream_result *);
void oracle_pgwt_stream_result_free(pgwt_stream_result *);
void pgwt_a_mutant_reached(void) {
    ++mutant_hits;
}
void pgwt_p2_mutant_reached(void) {
    ++mutant_hits;
}
void pgwt_p6_migration_control_reached(void) {
    ++mutant_hits;
}
void pgwt_a_external_mutant_reached(void) {
    ++mutant_hits;
}
void pgwt_a_test_visit(unsigned n) {
    (void)n;
}
static int allocate(void *ctx, size_t n, void **out) {
    (void)ctx;
    *out = malloc(n);
    return *out ? 0 : -2;
}
static void deallocate(void *ctx, void *p, size_t n) {
    (void)ctx;
    (void)n;
    free(p);
}
typedef struct {
    pgwt_waits_observation o;
    char strings[7][64], notes[32][64];
} saved_observation;
typedef struct feed_tape {
    struct feed_tape *tail;
    FILE *file;
    uint64_t count, source_offset;
    uint64_t repeat, stamp_stride, seq_stride, id_stride;
    uint64_t episode, ordinal_base;
    const pgwt_waits_input *in;
    const char *note_pointers[32];
    saved_observation current;
} feed_tape;
static const char *const *observation_strings(const pgwt_waits_observation *o, const char **out) {
    out[0] = o->kind;
    out[1] = o->word_status;
    out[2] = o->timing_source;
    out[3] = o->call_family;
    out[4] = o->start_status;
    out[5] = o->end_status;
    out[6] = o->ownership;
    return out;
}
static int save_wait(void *ctx, pgwt_waits_action action, const pgwt_waits_observation *o) {
    feed_tape *t = ctx;
    REQUIRE(action == PGWT_WAITS_UPSERT);
    saved_observation s = {0};
    s.o = *o;
    const char *strings[7];
    observation_strings(o, strings);
    for (unsigned i = 0; i < 7; ++i) {
        REQUIRE(!strings[i] || strlen(strings[i]) < 64);
        if (strings[i])
            strcpy(s.strings[i], strings[i]);
    }
    REQUIRE(o->note_count <= 32);
    for (size_t i = 0; i < o->note_count; ++i) {
        REQUIRE(strlen(o->notes[i]) < 64);
        strcpy(s.notes[i], o->notes[i]);
    }
    REQUIRE(fwrite(&s, sizeof(s), 1, t->file) == 1);
    for (uint64_t at = 0; at < o->source_seqs.count;) {
        uint32_t values[64];
        size_t got = 0;
        CHECK(o->source_seqs.read(o->source_seqs.ctx, at, values, 64, &got));
        REQUIRE(got && got <= 64 && got <= o->source_seqs.count - at);
        REQUIRE(fwrite(values, sizeof(*values), got, t->file) == got);
        at += got;
    }
    ++t->count;
    return 0;
}
static int replay_sources(void *ctx, uint64_t index, uint32_t *values, size_t capacity,
                          size_t *got) {
    feed_tape *t = ctx;
    *got = 0;
    if (index > t->current.o.source_seqs.count)
        return -4;
    uint64_t n = t->current.o.source_seqs.count - index;
    if (n > capacity)
        n = capacity;
    off_t saved = ftello(t->file);
    REQUIRE(saved >= 0);
    REQUIRE(!fseeko(t->file, (off_t)(t->source_offset + index * 4), SEEK_SET));
    REQUIRE(fread(values, sizeof(*values), (size_t)n, t->file) == n);
    REQUIRE(!fseeko(t->file, saved, SEEK_SET));
    for (size_t i = 0; i < n; ++i)
        values[i] += (uint32_t)(t->episode * t->seq_stride);
    *got = (size_t)n;
    return 0;
}
static int replay_waits(void *ctx, const pgwt_waits_sink *sink, pgwt_waits_result *out) {
    feed_tape *t = ctx;
    for (uint64_t episode = 0; episode < t->repeat; ++episode) {
        t->episode = episode;
        REQUIRE(!fseeko(t->file, 0, SEEK_SET));
        for (uint64_t i = 0; i < t->count; ++i) {
            saved_observation *s = &t->current;
            REQUIRE(fread(s, sizeof(*s), 1, t->file) == 1);
            t->source_offset = (uint64_t)ftello(t->file);
            pgwt_waits_observation o = s->o;
            o.kind = s->strings[0][0] ? s->strings[0] : NULL;
            o.word_status = s->strings[1][0] ? s->strings[1] : NULL;
            o.timing_source = s->strings[2][0] ? s->strings[2] : NULL;
            o.call_family = s->strings[3][0] ? s->strings[3] : NULL;
            o.start_status = s->strings[4][0] ? s->strings[4] : NULL;
            o.end_status = s->strings[5][0] ? s->strings[5] : NULL;
            o.ownership = s->strings[6][0] ? s->strings[6] : NULL;
            for (size_t j = 0; j < o.note_count; ++j)
                t->note_pointers[j] = s->notes[j];
            o.notes = t->note_pointers;
            o.source_seqs.ctx = t;
            o.source_seqs.read = replay_sources;
            uint64_t shift = episode * t->stamp_stride;
            o.id += episode * t->id_stride;
            o.observed_at += shift;
            if (o.episode)
                o.episode += episode * t->seq_stride;
            if (o.start.present)
                o.start.value += shift;
            if (o.end.present)
                o.end.value += shift;
            if (o.end_upper.present)
                o.end_upper.value += shift;
            if (o.call_seq.present)
                o.call_seq.value += episode * t->seq_stride;
            pgwt_waits_observation original = o;
            saved_observation saved = *s;
            CHECK(sink->emit(sink->ctx, PGWT_WAITS_UPSERT, &o));
            if (memcmp(&original, &o, sizeof(o)) || memcmp(&saved, s, sizeof(saved)))
                input_unchanged = false;
            REQUIRE(
                !fseeko(t->file, (off_t)(t->source_offset + s->o.source_seqs.count * 4), SEEK_SET));
        }
    }
    if (t->tail)
        return replay_waits(t->tail, sink, out);
    *out = (pgwt_waits_result){t->in->upstream, t->in->source_token};
    return 0;
}
typedef struct {
    const pgwt_stream_record *records;
    uint64_t n, at, ordinal_base;
    bool generated;
    unsigned shape;
    uint64_t seed, origin, terminal;
} raw_input;
/* Repeated closed, bounded episodes keep catalog and active-dependency
 * cardinality fixed. Separate seeds perturb snapshots, overlaps and order. */
static void rich_record(uint64_t index, unsigned shape, uint64_t seed, pgwt_stream_record *r) {
    static const unsigned kinds[32] = {1,  1, 62, 20, 22, 1,  61, 1, 68, 1,  60, 1,  63, 62, 67, 30,
                                       32, 1, 66, 66, 66, 31, 1,  1, 20, 20, 22, 20, 1,  61, 68, 1};
    uint64_t episode = index / 32, j = index % 32, base = episode * 1000;
    memset(r, 0, sizeof(*r));
    r->pid = 7;
    r->seq = (uint32_t)(index + 1);
    r->flags = index ? 16 : 24;
    r->kind = (uint16_t)kinds[j];
    r->ts = base + 10 + j * 20;
    r->end = r->ts;
    r->val = UINT32_C(0x05000001) + (uint32_t)((j + seed) % 2);
    if (r->kind == 1) {
        r->end = 4096;
        r->flags |= 64;
        if (j == 0 || j == 5 || j == 17 || j == 23 || j == 31)
            r->val = 0;
    } else if (r->kind == 20 || r->kind == 22 || r->kind == 53 || r->kind == 54 || r->kind == 61 ||
               r->kind == 62 || r->kind == 63 || r->kind == 66 || r->kind == 68)
        r->end = r->ts + 12;
    if (j == 13)
        r->ts -= 15;
    if (j == 8) {
        r->ts = base + 140;
        r->end = base + 182;
    }
    if (j == 7 && shape == 1)
        r->flags &= (uint16_t)~64u;
    if (r->kind == 61)
        r->val = 1;
    if (r->kind == 68)
        r->val = 1;
    if (r->kind == 60)
        r->val = 4;
    if (r->kind == 32)
        r->val = UINT32_C(0x05000001);
    if (r->kind == 30 || r->kind == 31 || r->kind == 62 || r->kind == 63)
        r->val = 0;
    if (shape == 1) {
        r->pre0 = r->ts / 3;
        r->pre1 = r->end / 3;
        r->slp0 = r->ts / 4;
        r->slp1 = r->end / 4;
        if (j == 25) {
            r->ts = base + 490;
            r->end = base + 505;
            r->pre0 = 3;
            r->pre1 = 1;
        }
    }
    if (r->kind == 1 || r->kind == 30 || r->kind == 31 || r->kind == 32 || r->kind == 67 ||
        r->kind == 68) {
        r->pre1 = r->pre0;
        r->slp1 = r->slp0;
    }
    if (r->kind == 61)
        r->slp1 = 0;
    if (r->kind == 67)
        r->val = 232;
    if (r->kind == 22 || r->kind == 54)
        r->val = UINT32_C(0x0a000011);
    if (j == 26) {
        r->flags |= 256;
        r->val = 0;
    }
    if (r->kind == 53 || r->kind == 54)
        r->flags |= 32 | 2048;
    if (r->kind == 66)
        r->flags |= 32;
    if (r->kind == 60) {
        r->val = 0x404;
        r->pre0 = UINT64_C(1) << 63;
        r->pre1 = 1;
        r->slp0 = 0;
        r->slp1 = r->end;
    }
    if ((seed & (UINT64_C(1) << 63)) && r->val && (r->kind == 1 || r->kind == 20 || r->kind == 66))
        r->val += (uint32_t)(index * 2);
}
static void tail_record(uint64_t index, unsigned shape, uint64_t stop, pgwt_stream_record *r) {
    uint64_t j = index % 32;
    if (j == 30) {
        r->kind = (uint16_t)(shape ? 54 : 53);
        r->flags = 16 | 32 | 2048;
        r->end = stop;
        r->val = shape ? UINT32_C(0x0a000011) : UINT32_C(0x05000001);
    } else if (j == 31) {
        r->kind = 20;
        r->flags = 16;
        r->ts = stop + 5;
        r->end = stop + 17;
        r->val = UINT32_C(0x05000001);
    }
}
static int raw_rewind_external(void *ctx) {
    raw_input *r = ctx;
    r->at = 0;
    return 0;
}
static int raw_next_external(void *ctx, pgwt_stream_record *out, uint64_t *ordinal, bool *eof) {
    raw_input *r = ctx;
    *eof = r->at == r->n;
    if (!*eof) {
        if (r->generated) {
            uint64_t index = r->origin + r->at;
            rich_record(index, r->shape, r->seed, out);
            if (r->terminal && index >= (r->terminal / 1000) * 32 - 32)
                tail_record(index, r->shape, r->terminal, out);
        } else
            *out = r->records[r->at];
        *ordinal = r->ordinal_base + r->at++;
    }
    return 0;
}
static int build_feed(feed_tape *t, raw_input *raw, const pgwt_waits_input *in) {
    memset(t, 0, sizeof(*t));
    t->file = tmpfile();
    REQUIRE(t->file);
    t->in = in;
    t->repeat = 1;
    pgwt_waits_cursor cursor = {raw, raw_rewind_external, raw_next_external};
    pgwt_waits_sink sink = {t, save_wait};
    pgwt_waits_memory memory = {NULL, allocate, deallocate};
    pgwt_waits_result out;
    int rc = oracle_pgwt_waits_evaluate(in, &cursor, &memory, &sink, &out);
    REQUIRE(!rc);
    REQUIRE(out.verdict == in->upstream && out.source_token == in->source_token);
    REQUIRE(!fflush(t->file));
    t->id_stride = t->count;
    return 0;
}
typedef struct {
    FILE *file;
    uint64_t count, tag_counts[10];
    bool token_bad;
    const void *token;
} canonical;
static void word64(FILE *f, uint64_t value) {
    unsigned char bytes[8];
    for (unsigned i = 0; i < 8; ++i)
        bytes[i] = (unsigned char)(value >> (i * 8));
    REQUIRE(fwrite(bytes, 1, 8, f) == 8);
}
static void text_field(FILE *f, const char *s) {
    word64(f, s ? strlen(s) + 1 : 0);
    if (s)
        REQUIRE(fwrite(s, 1, strlen(s) + 1, f) == strlen(s) + 1);
}
static void optional_field(FILE *f, pgwt_waits_optional value) {
    word64(f, value.present);
    word64(f, value.value);
}
static void word_field(FILE *f, pgwt_a_word value) {
    word64(f, value.known);
    word64(f, value.value);
}
static void row_field(FILE *f, pgwt_a_row row) {
    text_field(f, row.class_name);
    text_field(f, row.cause);
    word_field(f, row.word);
}
static int canonical_emit(void *ctx, const pgwt_a_item *item) {
    canonical *c = ctx;
    REQUIRE(item->tag >= 0 && item->tag < 10);
    ++c->count;
    ++c->tag_counts[item->tag];
    FILE *f = c->file;
    if (item->tag == PGWT_A_LIFE && item->value.life.input.source_token != c->token)
        c->token_bad = true;
    word64(f, item->tag);
    word64(f, item->id);
    optional_field(f, item->observation_id);
    optional_field(f, item->raw_ordinal);
    switch (item->tag) {
    case PGWT_A_LIFE: {
        const pgwt_waits_input *in = &item->value.life.input;
        word64(f, in->upstream);
        word64(f, in->has_lifetime);
        word64(f, in->pid);
        word64(f, in->lifetime_index);
        word64(f, in->stop);
        optional_field(f, in->exit_stamp);
        optional_field(f, item->value.life.a);
        word64(f, item->value.life.b);
        word64(f, item->value.life.ends_at_exit);
        break;
    }
    case PGWT_A_OBSERVATION: {
        const pgwt_waits_observation *o = &item->value.observation;
        const char *strings[7];
        observation_strings(o, strings);
        word64(f, o->id);
        word64(f, o->observed_at);
        word64(f, o->episode);
        word64(f, o->word);
        word64(f, o->word_unknown);
        word64(f, o->no_kernel_wait);
        for (unsigned i = 0; i < 7; ++i)
            text_field(f, strings[i]);
        optional_field(f, o->syscall);
        optional_field(f, o->start);
        optional_field(f, o->end);
        optional_field(f, o->end_upper);
        optional_field(f, o->duration_ns);
        optional_field(f, o->call_seq);
        word64(f, o->note_count);
        for (size_t i = 0; i < o->note_count; ++i)
            text_field(f, o->notes[i]);
        word64(f, o->source_seqs.count);
        for (uint64_t at = 0; at < o->source_seqs.count;) {
            uint32_t values[64];
            size_t got = 0;
            CHECK(o->source_seqs.read(o->source_seqs.ctx, at, values, 64, &got));
            REQUIRE(got && got <= 64 && got <= o->source_seqs.count - at);
            for (size_t i = 0; i < got; ++i)
                word64(f, values[i]);
            at += got;
        }
        break;
    }
    case PGWT_A_SUPPORT:
        word64(f, item->value.support.s);
        word64(f, item->value.support.e);
        word_field(f, item->value.support.word);
        text_field(f, item->value.support.cause);
        word64(f, item->value.support.named);
        word64(f, item->value.support.uncertain);
        word64(f, item->value.support.unclassified);
        break;
    case PGWT_A_MASK:
        word64(f, item->value.mask.s);
        word64(f, item->value.mask.e);
        break;
    case PGWT_A_BOUNDARY:
        word64(f, item->value.boundary.stamp);
        word64(f, item->value.boundary.roles);
        break;
    case PGWT_A_SNAPSHOT:
        word64(f, item->value.snapshot.stamp);
        word64(f, item->value.snapshot.p);
        word64(f, item->value.snapshot.s);
        break;
    case PGWT_A_SEGMENT:
        word64(f, item->value.segment.s);
        word64(f, item->value.segment.e);
        row_field(f, item->value.segment.row);
        word64(f, item->value.segment.reasons);
        word64(f, item->value.segment.cpu);
        word64(f, item->value.segment.rq);
        word64(f, item->value.segment.asleep);
        break;
    case PGWT_A_COUNT:
        word64(f, item->value.count.stamp);
        text_field(f, item->value.count.category);
        word_field(f, item->value.count.word);
        break;
    case PGWT_A_ROW:
        row_field(f, item->value.row);
        break;
    case PGWT_A_QUALIFICATION:
        text_field(f, item->value.qualification);
        break;
    }
    return 0;
}
/* SHA-256 utility from evidence_codec.c; it is not an expected-value authority. */
typedef struct {
    uint32_t h[8];
    uint64_t bytes;
    unsigned char b[64];
    size_t used;
} sha;
static uint32_t rotr(uint32_t x, unsigned n) {
    return (x >> n) | (x << (32 - n));
}
static void sha_block(sha *s, const unsigned char *p) {
    static const uint32_t k[64] = {
        0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4,
        0xab1c5ed5, 0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe,
        0x9bdc06a7, 0xc19bf174, 0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f,
        0x4a7484aa, 0x5cb0a9dc, 0x76f988da, 0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7,
        0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967, 0x27b70a85, 0x2e1b2138, 0x4d2c6dfc,
        0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85, 0xa2bfe8a1, 0xa81a664b,
        0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070, 0x19a4c116,
        0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
        0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7,
        0xc67178f2};
    uint32_t w[64];
    for (unsigned i = 0; i < 16; ++i)
        w[i] = (uint32_t)p[4 * i] << 24 | (uint32_t)p[4 * i + 1] << 16 |
               (uint32_t)p[4 * i + 2] << 8 | p[4 * i + 3];
    for (unsigned i = 16; i < 64; ++i) {
        uint32_t a = w[i - 15], b = w[i - 2];
        w[i] = w[i - 16] + (rotr(a, 7) ^ rotr(a, 18) ^ (a >> 3)) + w[i - 7] +
               (rotr(b, 17) ^ rotr(b, 19) ^ (b >> 10));
    }
    uint32_t a = s->h[0], b = s->h[1], c = s->h[2], d = s->h[3], e = s->h[4], f = s->h[5],
             g = s->h[6], h = s->h[7];
    for (unsigned i = 0; i < 64; ++i) {
        uint32_t t =
            h + (rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)) + ((e & f) ^ (~e & g)) + k[i] + w[i];
        uint32_t u = (rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)) + ((a & b) ^ (a & c) ^ (b & c));
        h = g;
        g = f;
        f = e;
        e = d + t;
        d = c;
        c = b;
        b = a;
        a = t + u;
    }
    s->h[0] += a;
    s->h[1] += b;
    s->h[2] += c;
    s->h[3] += d;
    s->h[4] += e;
    s->h[5] += f;
    s->h[6] += g;
    s->h[7] += h;
}
static sha sha_init(void) {
    sha s = {{0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab,
              0x5be0cd19},
             0,
             {0},
             0};
    return s;
}
static void sha_update(sha *s, const unsigned char *p, size_t n) {
    s->bytes += n;
    while (n) {
        size_t take = n < 64 - s->used ? n : 64 - s->used;
        memcpy(s->b + s->used, p, take);
        p += take;
        n -= take;
        s->used += take;
        if (s->used == 64) {
            sha_block(s, s->b);
            s->used = 0;
        }
    }
}
static void sha_end(sha *s, unsigned char out[32]) {
    uint64_t bits = s->bytes * 8;
    s->b[s->used++] = 0x80;
    if (s->used > 56) {
        memset(s->b + s->used, 0, 64 - s->used);
        sha_block(s, s->b);
        s->used = 0;
    }
    memset(s->b + s->used, 0, 56 - s->used);
    for (unsigned i = 0; i < 8; ++i)
        s->b[63 - i] = (unsigned char)(bits >> (8 * i));
    sha_block(s, s->b);
    for (unsigned i = 0; i < 32; ++i)
        out[i] = (unsigned char)(s->h[i / 4] >> (24 - 8 * (i % 4)));
}
static void finish_canonical(canonical *c, pgwt_waits_result result, int execution,
                             const pgwt_waits_input *in, unsigned char digest[32]) {
    word64(c->file, c->count);
    for (unsigned i = 0; i < 10; ++i)
        word64(c->file, c->tag_counts[i]);
    word64(c->file, (uint64_t)execution);
    word64(c->file, result.verdict);
    (void)in;
    REQUIRE(!fflush(c->file));
    REQUIRE(!fseeko(c->file, 0, SEEK_SET));
    sha h = sha_init();
    unsigned char buffer[4096];
    size_t n;
    while ((n = fread(buffer, 1, sizeof(buffer), c->file)) != 0)
        sha_update(&h, buffer, n);
    REQUIRE(!ferror(c->file));
    sha_end(&h, digest);
}
/* Only self-contained S evidence items are retained; W observations stay on the
 * immutable tape, whose source reads restore its file position. */
typedef struct {
    pgwt_a_item *items;
    size_t count, capacity, at;
    pgwt_waits_optional a;
    uint64_t b;
} evidence;
static int evidence_emit(void *ctx, const pgwt_a_item *item) {
    evidence *e = ctx;
    if (item->tag == PGWT_A_LIFE) {
        e->a = item->value.life.a;
        e->b = item->value.life.b;
    }
    if (item->tag != PGWT_A_SUPPORT && item->tag != PGWT_A_MASK && item->tag != PGWT_A_BOUNDARY &&
        item->tag != PGWT_A_SNAPSHOT)
        return 0;
    if (e->count == e->capacity) {
        size_t next = e->capacity ? e->capacity * 2 : 32;
        REQUIRE(next > e->capacity && next <= SIZE_MAX / sizeof(*e->items));
        void *p = realloc(e->items, next * sizeof(*e->items));
        REQUIRE(p);
        e->items = p;
        e->capacity = next;
    }
    e->items[e->count++] = *item;
    return 0;
}
static int evidence_rewind(void *ctx) {
    ((evidence *)ctx)->at = 0;
    return 0;
}
static int evidence_next(void *ctx, pgwt_a_item *item, bool *eof) {
    evidence *e = ctx;
    *eof = e->at == e->count;
    if (!*eof)
        *item = e->items[e->at++];
    return 0;
}
static canonical canonical_open(const void *token) {
    canonical c = {0};
    c.file = tmpfile();
    REQUIRE(c.file);
    c.token = token;
    return c;
}
static void hex_digest(const unsigned char digest[32]) {
    for (unsigned i = 0; i < 32; ++i)
        printf("%02x", digest[i]);
}
static uint64_t total_differences;
static bool execution_gap;
static void compare(canonical *old, canonical *current, int old_rc, int new_rc,
                    pgwt_waits_result old_result, pgwt_waits_result new_result,
                    const pgwt_waits_input *in, const char *route) {
    unsigned char old_sha[32], new_sha[32];
    finish_canonical(old, old_result, old_rc, in, old_sha);
    finish_canonical(current, new_result, new_rc, in, new_sha);
    rewind(old->file);
    rewind(current->file);
    uint64_t differences = 0;
    for (;;) {
        unsigned char a[4096], b[4096];
        size_t na = fread(a, 1, sizeof(a), old->file), nb = fread(b, 1, sizeof(b), current->file),
               n = na < nb ? na : nb;
        for (size_t i = 0; i < n; ++i)
            if (a[i] != b[i])
                ++differences;
        differences += na > nb ? na - nb : nb - na;
        if (!na && !nb)
            break;
    }
    REQUIRE(!ferror(old->file) && !ferror(current->file));
    bool old_token = old_result.source_token == in->source_token && !old->token_bad;
    bool new_token = new_result.source_token == in->source_token && !current->token_bad;
    printf("O_A route=%s old_sha256=", route);
    hex_digest(old_sha);
    printf(" new_sha256=");
    hex_digest(new_sha);
    printf(" old_items=%" PRIu64 " new_items=%" PRIu64
           " old_execution=%d new_execution=%d differences=%" PRIu64
           " source_token_old=%u source_token_new=%u input_unchanged=%u hits=%" PRIu64 "\n",
           old->count, current->count, old_rc, new_rc, differences, old_token, new_token,
           input_unchanged, mutant_hits);
    REQUIRE((differences == 0) == (memcmp(old_sha, new_sha, 32) == 0));
    total_differences += differences + (old_token != new_token);
    total_differences += !input_unchanged;
    if (!old_token || !new_token)
        ++total_differences;
    execution_gap |= old_rc != 0 || new_rc != 0;
    REQUIRE(!fclose(old->file) && !fclose(current->file));
}
/* External W-order control: copy callback-scoped observation fields and
 * provenance, then emit the second and first in that order. */
static pgwt_a_item held;
static saved_observation held_copy;
static uint32_t *held_source_values;
static const char **held_note_values;
static bool have_held;
static int held_read(void *ctx, uint64_t at, uint32_t *out, size_t cap, size_t *got) {
    (void)ctx;
    REQUIRE(at <= held_copy.o.source_seqs.count);
    uint64_t n = held_copy.o.source_seqs.count - at;
    if (n > cap)
        n = cap;
    memcpy(out, held_source_values + at, (size_t)n * sizeof(*out));
    *got = (size_t)n;
    return 0;
}
int pgwt_a_external_reorder(const void *, const void *);
int pgwt_a_external_reorder(const void *sp, const void *ip) {
    const pgwt_a_sink *sink = sp;
    const pgwt_a_item *item = ip;
    if (have_held) {
        have_held = false;
        pgwt_a_external_mutant_reached();
        CHECK(sink->emit(sink->ctx, item));
        int rc = sink->emit(sink->ctx, &held);
        free(held_source_values);
        free(held_note_values);
        return rc;
    }
    held = *item;
    held_copy.o = item->value.observation;
    pgwt_waits_observation *o = &held.value.observation;
    const char *strings[7];
    observation_strings(o, strings);
    for (unsigned i = 0; i < 7; ++i) {
        REQUIRE(!strings[i] || strlen(strings[i]) < 64);
        if (strings[i])
            strcpy(held_copy.strings[i], strings[i]);
    }
    o->kind = strings[0] ? held_copy.strings[0] : NULL;
    o->word_status = strings[1] ? held_copy.strings[1] : NULL;
    o->timing_source = strings[2] ? held_copy.strings[2] : NULL;
    o->call_family = strings[3] ? held_copy.strings[3] : NULL;
    o->start_status = strings[4] ? held_copy.strings[4] : NULL;
    o->end_status = strings[5] ? held_copy.strings[5] : NULL;
    o->ownership = strings[6] ? held_copy.strings[6] : NULL;
    REQUIRE(o->note_count <= 32);
    held_note_values = calloc(o->note_count + 1, sizeof(*held_note_values));
    REQUIRE(held_note_values);
    for (size_t i = 0; i < o->note_count; ++i) {
        REQUIRE(strlen(o->notes[i]) < 64);
        strcpy(held_copy.notes[i], o->notes[i]);
        held_note_values[i] = held_copy.notes[i];
    }
    REQUIRE(o->source_seqs.count < SIZE_MAX / sizeof(*held_source_values));
    held_source_values = calloc((size_t)o->source_seqs.count + 1, sizeof(*held_source_values));
    REQUIRE(held_source_values);
    for (uint64_t at = 0; at < o->source_seqs.count;) {
        size_t got = 0;
        CHECK(o->source_seqs.read(o->source_seqs.ctx, at, held_source_values + at,
                                  (size_t)(o->source_seqs.count - at), &got));
        REQUIRE(got && got <= o->source_seqs.count - at);
        at += got;
    }
    o->notes = held_note_values;
    o->source_seqs.ctx = NULL;
    o->source_seqs.read = held_read;
    have_held = true;
    return 0;
}
static void report(void *ctx, const char *operation, int rc) {
    (void)ctx;
    fprintf(stderr, "A_IO operation=%s execution=%d\n", operation, rc);
}
typedef struct {
    const pgwt_waits_input *in;
    raw_input *raw;
    const pgwt_accounting_memory *memory;
    canonical *old, *current;
    int old_rc, new_rc;
} observation_context;
static pgwt_waits_optional interruption(raw_input *raw, const pgwt_waits_observation *o) {
    pgwt_waits_optional result = {false, 0};
    if (strcmp(o->end_status, "unobserved"))
        return result;
    for (uint64_t at = 0; at < o->source_seqs.count;) {
        uint32_t values[64];
        size_t got = 0;
        REQUIRE(!o->source_seqs.read(o->source_seqs.ctx, at, values, 64, &got) && got);
        for (size_t j = 0; j < got; ++j)
            for (uint64_t i = 0; i < raw->n; ++i) {
                pgwt_stream_record r;
                if (raw->generated) {
                    uint64_t index = raw->origin + i;
                    rich_record(index, raw->shape, raw->seed, &r);
                    if (raw->terminal && index >= (raw->terminal / 1000) * 32 - 32)
                        tail_record(index, raw->shape, raw->terminal, &r);
                } else
                    r = raw->records[i];
                if (r.seq == values[j] &&
                    (r.kind == 61 || r.kind == 68 || (r.kind == 60 && (r.val & 255) == 4)) &&
                    r.ts >= o->observed_at && (!result.present || r.ts < result.value))
                    result = (pgwt_waits_optional){true, r.ts};
            }
        at += got;
    }
    return result;
}
static int observation_pair(void *ctx, pgwt_waits_action action, const pgwt_waits_observation *o) {
    observation_context *c = ctx;
    REQUIRE(action == PGWT_WAITS_UPSERT);
    pgwt_waits_optional stop = interruption(c->raw, o);
    pgwt_a_item old_support = {0}, old_count = {0}, new_support = {0}, new_count = {0};
    bool old_has = false, new_has = false;
    int a = oracle_pgwt_accounting_retained_observation(c->in, o, stop, c->memory, &old_support,
                                                        &old_count, &old_has);
    int b = pgwt_accounting_retained_observation(c->in, o, stop, c->memory, &new_support,
                                                 &new_count, &new_has);
    if (a)
        c->old_rc = a;
    if (b)
        c->new_rc = b;
    word64(c->old->file, (uint64_t)a);
    word64(c->current->file, (uint64_t)b);
    word64(c->old->file, old_has);
    word64(c->current->file, new_has);
    if (!a) {
        CHECK(canonical_emit(c->old, &old_support));
        if (old_has)
            CHECK(canonical_emit(c->old, &old_count));
    }
    if (!b) {
        CHECK(canonical_emit(c->current, &new_support));
        if (new_has)
            CHECK(canonical_emit(c->current, &new_count));
    }
    return 0;
}
static int measure(const pgwt_waits_input *in, raw_input *raw, const char *directory,
                   const char *route) {
    feed_tape tape;
    CHECK(build_feed(&tape, raw, in));
    pgwt_waits_cursor cursor = {raw, raw_rewind_external, raw_next_external};
    pgwt_a_waits feed = {&tape, replay_waits};
    pgwt_accounting_memory memory = {NULL, allocate, deallocate};
    canonical old = canonical_open(in->source_token), current = canonical_open(in->source_token);
    pgwt_a_sink old_sink = {&old, canonical_emit}, new_sink = {&current, canonical_emit};
    pgwt_waits_result a = {PGWT_STREAM_INTERNAL_ERROR, NULL}, b = a;
    int old_rc = 0, new_rc = 0;
    mutant_hits = 0;
    input_unchanged = true;
    if (!strcmp(route, "batch")) {
        old_rc = oracle_pgwt_accounting_prepare(in, &cursor, &feed, &memory, &old_sink, &a);
        new_rc = pgwt_accounting_prepare(in, &cursor, &feed, &memory, &new_sink, &b);
    } else if (!strcmp(route, "retained_observation")) {
        observation_context c = {in, raw, &memory, &old, &current, 0, 0};
        pgwt_waits_sink pairs = {&c, observation_pair};
        CHECK(replay_waits(&tape, &pairs, &a));
        b = a;
        old_rc = c.old_rc;
        new_rc = c.new_rc;
    } else if (!strcmp(route, "retained_region")) {
        evidence e = {0};
        pgwt_a_sink sink = {&e, evidence_emit};
        REQUIRE(!oracle_pgwt_accounting_prepare(in, &cursor, &feed, &memory, &sink, &a));
        b = a;
        if (e.a.present && e.a.value < e.b) {
            pgwt_a_cursor input = {&e, evidence_rewind, evidence_next};
            pgwt_a_window window = {true, e.a.value, e.b};
            old_rc = oracle_pgwt_accounting_retained_region(&input, window, 1, &memory, &old_sink);
            new_rc = pgwt_accounting_retained_region(&input, window, 1, &memory, &new_sink);
        }
        free(e.items);
    } else {
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD && defined(P6_A_REACH)
        pgwt_life_config config = {memory, directory, 4096, 2};
        pgwt_b_env env = {&config, NULL, report};
        old_rc = oracle_pgwt_accounting_prepare(in, &cursor, &feed, &memory, &old_sink, &a);
        new_rc = pgwt_accounting_prepare_external(&env, in, &cursor, &feed, &new_sink, &b);
#else
        (void)directory;
        (void)&report;
        REQUIRE(!"external route unavailable");
#endif
    }
    compare(&old, &current, old_rc, new_rc, a, b, in, route);
    REQUIRE(!fclose(tape.file));
    if (have_held) {
        free(held_source_values);
        free(held_note_values);
        have_held = false;
    }
    return 0;
}
static uint64_t get64(const unsigned char *p) {
    uint64_t value = 0;
    for (unsigned i = 0; i < 8; ++i)
        value |= (uint64_t)p[i] << (8 * i);
    return value;
}
int main(int argc, char **argv) {
    REQUIRE(argc == 4 || argc == 7);
    const char *route = argv[2], *directory = argv[3];
    REQUIRE(!strcmp(route, "batch") || !strcmp(route, "retained_region") ||
            !strcmp(route, "retained_observation") || !strcmp(route, "external"));
    if (!strcmp(argv[1], "--family") || !strcmp(argv[1], "--family-tail")) {
        REQUIRE(argc == 7);
        uint64_t n = strtoull(argv[4], NULL, 10), seed = strtoull(argv[6], NULL, 10);
        raw_input raw = {.n = n,
                         .ordinal_base = UINT64_C(1) << 33,
                         .generated = true,
                         .shape = (unsigned)strtoul(argv[5], NULL, 10),
                         .seed = seed};
        pgwt_waits_input in = {PGWT_STREAM_VALID,   &raw,      true, 7, 0,
                               (n / 32 + 1) * 1000, {false, 0}};
        if (!strcmp(argv[1], "--family-tail")) {
            REQUIRE(n >= 32 && n % 32 == 0);
            raw.terminal = n / 32 * 1000;
            in.stop = raw.terminal;
        }
        CHECK(measure(&in, &raw, directory, route));
    } else {
        REQUIRE(!strcmp(argv[1], "--batch") && argc == 4);
        unsigned char header[24];
        for (;;) {
            size_t got = fread(header, 1, sizeof(header), stdin);
            if (!got)
                break;
            REQUIRE(got == sizeof(header));
            uint64_t length = get64(header), close = get64(header + 8), errors = get64(header + 16);
            REQUIRE(length <= SIZE_MAX);
            unsigned char *bytes = malloc((size_t)length);
            REQUIRE(bytes || !length);
            REQUIRE(fread(bytes, 1, (size_t)length, stdin) == length);
            pgwt_stream_result stream;
            pgwt_stream_writer writer = {(pgwt_stream_close)close, errors != UINT64_MAX, errors};
            REQUIRE(!oracle_pgwt_stream_validate(bytes, (size_t)length, writer, &stream));
            free(bytes);
            size_t n = stream.reason == PGWT_STREAM_VALID && stream.lifetime_count
                           ? stream.lifetime_count
                           : 1;
            for (size_t i = 0; i < n; ++i) {
                pgwt_waits_input in = {stream.reason, &stream, false, 0, 0, 0, {false, 0}};
                raw_input raw = {0};
                if (stream.reason == PGWT_STREAM_VALID && stream.lifetime_count) {
                    pgwt_stream_lifetime *life = &stream.lifetimes[i];
                    in.has_lifetime = true;
                    in.pid = life->pid;
                    in.lifetime_index = life->lifetime_index;
                    in.exit_stamp = (pgwt_waits_optional){life->has_exit, life->exit_stamp};
                    for (size_t j = 0; j < stream.run_record_count; ++j)
                        if (stream.run_records[j].kind == 78)
                            in.stop = stream.run_records[j].ts;
                    raw.records = life->observations;
                    raw.n = life->observation_count;
                    raw.ordinal_base = UINT64_C(1) << 33;
                }
                CHECK(measure(&in, &raw, directory, route));
            }
            oracle_pgwt_stream_result_free(&stream);
        }
        REQUIRE(feof(stdin));
    }
    printf("O_A_DONE differences=%" PRIu64 " execution_gap=%u\n", total_differences, execution_gap);
    return execution_gap ? 3 : total_differences ? 1 : 0;
}
