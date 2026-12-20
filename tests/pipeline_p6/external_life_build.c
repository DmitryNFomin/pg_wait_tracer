/* Standalone U2 driver. The other two compilation modes expose test-only
 * wrappers around the hash-pinned oracle and the unchanged U1 runtime. */
#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L

#if defined(P6_OLD_LIFE_WRAPPER)
#include P6_PINNED_LIFE
#include "pure_life_build.h"

int p6_old_word_code(void *ctx, const char *name, uint32_t *code)
{ (void)ctx;return word_code(name, code); }
int p6_old_key(void *ctx, unsigned tree, const pgwt_a_item *item,
               const pgwt_lb_raw *raw, uint64_t key[4])
{
    (void)ctx;
    life_tape tape;
    memset(&tape, 0, sizeof(tape));
    if (raw) {
        tape.key_ready = true;tape.key_ordinal = raw->ordinal;
        tape.key_sequence = raw->record.seq;tape.key_kind = raw->record.kind;
    }
    return cow_key(&tape, item, tree, key);
}
typedef struct {
    const pgwt_waits_input *in;
    pgwt_waits_cursor *cursor;
    const pgwt_waits_memory *memory;
} old_feed;
static int old_replay(void *ctx, const pgwt_waits_sink *sink, pgwt_waits_result *result)
{
    old_feed *feed = ctx;
    bool zero;
    return pgwt_waits_evaluate_retained(feed->in, feed->cursor, feed->memory, sink, result, &zero);
}
int p6_old_prepare(const pgwt_b_env *env, const pgwt_waits_input *in,
                   pgwt_waits_cursor *cursor, const pgwt_a_sink *sink)
{
    old_feed feed = {in, cursor, &env->config->memory};
    pgwt_a_waits waits = {&feed, old_replay};
    pgwt_waits_result result;
    int rc = pgwt_accounting_prepare(in, cursor, &waits, &env->config->memory, sink, &result);
    return rc ? rc : result.verdict == in->upstream && result.source_token == in->source_token ? 0 : -4;
}
int p6_old_tape_open(const pgwt_b_env *env, const pgwt_waits_input *in,
                      pgwt_waits_cursor *cursor, void **out, uint64_t counts[PGWT_LB_TAGS])
{
    *out = NULL;
    life_tape *tape = NULL;
    int rc = lalloc(env->config->memory, sizeof(*tape), (void **)&tape);
    if (rc) return rc;
    rc = tape_open(tape, env->config, in->source_token);
    pgwt_a_sink sink = {tape, tape_emit};
    if (!rc) rc = p6_old_prepare(env, in, cursor, &sink);
    if (!rc) rc = file_seek(&tape->data, 0);
    if (!rc) rc = file_write(&tape->data, &tape->manifest, sizeof(tape->manifest));
    if (!rc) rc = file_flush(&tape->data);
    if (!rc) rc = file_flush(&tape->sources);
    if (!rc) { tape->sealed = true;memcpy(counts, tape->manifest.counts, sizeof(tape->manifest.counts));*out = tape; }
    else { (void)tape_close(tape);env->config->memory.release(env->config->memory.ctx, tape, sizeof(*tape)); }
    return rc;
}
int p6_old_tape_read(void *ctx, pgwt_a_tag tag, uint64_t rank, pgwt_a_item *item)
{ return tape_item(ctx, tag, rank, item); }
int p6_old_tape_close(void *ctx)
{
    life_tape *tape = ctx;pgwt_waits_memory memory = tape->data.memory;
    int rc = tape_close(tape);memory.release(memory.ctx, tape, sizeof(*tape));return rc;
}
/* No oracle body is edited. Only adapters translate the caller-owned append
 * position (cow_build itself always owns its initial zero word at offset 0). */
int p6_old_build(const pgwt_b_env *env, pgwt_waits_cursor *cursor,
                  const pgwt_lb_items *items, uint64_t index_base, uint64_t cow_base,
                  const pgwt_lb_sink *sink, uint64_t *raw_count,
                  pgwt_lb_layout indexes[2], pgwt_lb_layout *cow)
{
    pgwt_waits_machine machine;
    life_tape tape;
    memset(&machine, 0, sizeof(machine));memset(&tape, 0, sizeof(tape));
    machine.config = *env->config;
    machine.config.buffer_bytes = 4096;
    int rc = file_open(&machine.raw, &machine.config);
    if (!rc) rc = file_open(&machine.ordinals, &machine.config);
    life_raw_manifest manifest;
    memset(&manifest, 0, sizeof(manifest));
    if (!rc) rc = file_write(&machine.raw, &manifest, sizeof(manifest));
    if (!rc) rc = cursor->rewind(cursor->ctx);
    while (!rc) {
        life_raw raw;bool eof;
        rc = cursor->next(cursor->ctx, &raw.record, &raw.ordinal, &eof);
        if (rc || eof) break;
        rc = file_write(&machine.raw, &raw, sizeof(raw));
        if (!rc) ++machine.raw_count;
    }
    if (!rc) rc = raw_ordinal_index(&machine);
    for (uint64_t i = 0; i < machine.raw_count && !rc; ++i) {
        pgwt_lb_raw raw;
        rc = file_read_at(&machine.ordinals, i * sizeof(raw), &raw, sizeof(raw));
        if (!rc) rc = sink->raw(sink->ctx, &raw);
    }
    if (!rc) *raw_count = machine.raw_count;
    if (!rc) rc = tape_open(&tape, &machine.config, NULL);
    tape.waits = &machine;
    for (unsigned tag = 0; tag < PGWT_LB_TAGS && !rc; ++tag) {
        for (uint64_t i = 0; i < items->counts[tag] && !rc; ++i) {
            pgwt_a_item item;
            rc = items->read(items->ctx, (pgwt_a_tag)tag, i, &item);
            if (!rc) rc = tape_emit(&tape, &item);
        }
    }
    tape.sealed = true;
    for (unsigned mode = 0; mode < 2 && !rc; ++mode) {
        rc = file_seek(&tape.indexes, index_base);
        /* The pointer selects marker detail only. No numerical branch uses it. */
        tape.waits = mode ? &machine : NULL;
        if (!rc) rc = tape_build_indexes(&tape);
        indexes[mode].end = tape.indexes.position;
        for (unsigned stream = 1; stream < PGWT_LB_TREES && !rc; ++stream) {
            uint64_t count, begin;
            if (stream < 8) { count = tape.manifest.counts[stream];begin = tape.manifest.index_begin[stream]; }
            else if (stream == 10) { count = tape.manifest.raw_support_count;begin = tape.manifest.raw_support_begin; }
            else if (stream == 11) { count = tape.manifest.observation_support_count;begin = tape.manifest.observation_support_begin; }
            else if (stream == 12) { count = tape.manifest.count_view_count;begin = tape.manifest.count_view_begin; }
            else continue;
            indexes[mode].begin[stream] = begin;indexes[mode].count[stream] = count;
            for (uint64_t i = 0; i < count && !rc; ++i) {
                pgwt_lb_index entry;
                rc = file_read_at(&tape.indexes, begin + i * sizeof(entry), &entry, sizeof(entry));
                if (!rc) rc = sink->index(sink->ctx, stream, begin + i * sizeof(entry), &entry);
            }
        }
    }
    tape.waits = &machine;
    if (!rc) rc = cow_build(&tape);
    if (!rc) cow->end = tape.cow.length + cow_base - 8;
    for (unsigned tree = 0; tree < PGWT_LB_TREES && !rc; ++tree) {
        uint64_t count = tape.manifest.counts[cow_tag(tree)], begin = tape.manifest.cow_begin[tree];
        if (count) {
            cow->begin[tree] = begin + cow_base - 8;cow->count[tree] = count;
            cow->root[tree] = tape.roots[tree] + cow_base - 8;
        }
        for (uint64_t i = 0; i < count && !rc; ++i) {
            pgwt_lb_node node;
            rc = file_read_at(&tape.cow, begin + i * sizeof(node), &node, sizeof(node));
            if (node.left) node.left += cow_base - 8;
            if (node.right) node.right += cow_base - 8;
            if (!rc) rc = sink->node(sink->ctx, tree, cow->begin[tree] + i * sizeof(node), &node);
        }
    }
    int cleanup = tape_close(&tape);
    if (!rc) rc = cleanup;
    cleanup = file_close(&machine.raw);if (!rc) rc = cleanup;
    cleanup = file_close(&machine.ordinals);if (!rc) rc = cleanup;
    return rc;
}

#elif defined(P6_RUNTIME_WRAPPER)
#include <stdarg.h>
#include <stdio.h>
extern int p6_runtime_verbose;
static int runtime_printf(const char *format, ...)
{
    if (!p6_runtime_verbose) return 0;
    va_list args;va_start(args, format);int rc = vprintf(format, args);va_end(args);return rc;
}
#define printf runtime_printf
#define pgwt_sort_test_mkstemp p6_real_mkstemp
#define pgwt_sort_test_read p6_real_read
#define pgwt_sort_test_write p6_real_write
#define pgwt_sort_test_close p6_real_close
#define pgwt_sort_test_unlink p6_real_unlink
#define pgwt_sort_test_seek p6_real_seek
#include P6_RUNTIME_SOURCE
int p6_test_balanced(void) { return !seam_bad && depth == 1; }

#else
#include "pure_life_build.h"
#include "pure_sort.h"
#include "rebuild_memory_runtime.h"
#include <dirent.h>
#include <errno.h>
#include <inttypes.h>
#include <stdarg.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

int p6_runtime_verbose;
int p6_test_balanced(void);
int p6_disk_remove(const char *);
int p6_real_mkstemp(char *);
ssize_t p6_real_read(int, void *, size_t);
ssize_t p6_real_write(int, const void *, size_t);
int p6_real_close(int);
int p6_real_unlink(const char *);
off_t p6_real_seek(int, off_t, int);
int p6_old_word_code(void *, const char *, uint32_t *);
int p6_old_key(void *, unsigned, const pgwt_a_item *, const pgwt_lb_raw *, uint64_t [4]);
int p6_old_prepare(const pgwt_b_env *, const pgwt_waits_input *, pgwt_waits_cursor *, const pgwt_a_sink *);
int p6_old_build(const pgwt_b_env *, pgwt_waits_cursor *, const pgwt_lb_items *,
                 uint64_t, uint64_t, const pgwt_lb_sink *, uint64_t *, pgwt_lb_layout [2], pgwt_lb_layout *);
int p6_old_tape_open(const pgwt_b_env *, const pgwt_waits_input *, pgwt_waits_cursor *, void **, uint64_t [PGWT_LB_TAGS]);
int p6_old_tape_read(void *, pgwt_a_tag, uint64_t, pgwt_a_item *);
int p6_old_tape_close(void *);

static void check(bool ok, const char *name)
{ if (!ok) { fprintf(stderr, "ASSERT %s\n", name);exit(1); } }
enum { OP_ALLOC, OP_REWIND, OP_NEXT, OP_ITEM, OP_KEY, OP_CODE, OP_RAW, OP_INDEX, OP_NODE,
       OP_CREATE, OP_READ, OP_WRITE, OP_SEEK, OP_CLOSE, OP_REMOVE, OPS };
static const char *const operations[OPS] = {"allocation", "cursor_rewind", "cursor_read", "item", "key", "code",
    "raw_sink", "index_sink", "node_sink", "spill_create", "spill_read", "spill_write", "spill_seek", "spill_close", "spill_remove"};
static uint64_t visits[OPS], target, fired, after_sink, sink_calls;
static int injected_op = -1, injected_code = -3;
static bool persistent, null_allocation, second_remove;
static unsigned reports, outer_reports, last_errno;
static const char *last_operation;
static int fail_at(unsigned op)
{
    ++visits[op];
    if (op == OP_RAW || op == OP_INDEX || op == OP_NODE) {
        ++sink_calls;
        if (fired) ++after_sink;
    }
    if (((int)op == injected_op && (visits[op] == target || (persistent && visits[op] >= target))) ||
        (second_remove && op == OP_REMOVE && fired)) {
        ++fired;
        return injected_code;
    }
    return 0;
}
static void reset_fault(void)
{
    memset(visits, 0, sizeof(visits));target = fired = after_sink = sink_calls = 0;
    injected_op = -1;injected_code = -3;persistent = null_allocation = second_remove = false;
    reports = outer_reports = last_errno = 0;last_operation = NULL;
}
int pgwt_sort_test_mkstemp(char *path)
{ if (fail_at(OP_CREATE)) { errno = EIO;return -1; }return p6_real_mkstemp(path); }
ssize_t pgwt_sort_test_read(int fd, void *p, size_t n)
{ if (fail_at(OP_READ)) { errno = EIO;return -1; }return p6_real_read(fd, p, n); }
ssize_t pgwt_sort_test_write(int fd, const void *p, size_t n)
{ if (fail_at(OP_WRITE)) { errno = EIO;return -1; }return p6_real_write(fd, p, n); }
off_t pgwt_sort_test_seek(int fd, off_t offset, int whence)
{ if (fail_at(OP_SEEK)) { errno = EIO;return -1; }return p6_real_seek(fd, offset, whence); }
int pgwt_sort_test_close(int fd)
{
    int injected = fail_at(OP_CLOSE), rc = p6_real_close(fd);
    if (injected) { errno = EIO;return -1; }return rc;
}
int pgwt_sort_test_unlink(const char *path)
{ if (fail_at(OP_REMOVE)) { errno = EIO;return -1; }return p6_real_unlink(path); }
static int allocate(void *ctx, size_t size, void **out)
{
    *out = NULL;
    int rc = fail_at(OP_ALLOC);
    if (rc) return null_allocation ? 0 : rc;
    rc = p6_memory_alloc(ctx, size, out);
    if (rc == -1) {
        p6_account *account = ctx;
        printf("RESOURCE_LIMIT limit=%" PRIu64 " used=%" PRIu64 " requested=%zu\n",
            account->limit, account->used, size);
    }
    return rc;
}
static void disk_report(void *ctx, const char *operation, int error)
{
    unsigned *count = ctx;++*count;last_operation = operation;last_errno = (unsigned)error;
    errno = EPERM; /* Verify the saved error, not callback-modified errno. */
}
static const char *control_family;
static unsigned control_tree;
static void *retained;
static size_t retained_size;
static uint64_t control_reached;
static bool inventory;
void p6_lb_family(const void *opaque, const char *name, unsigned tree, uint64_t count, int begin)
{
    const pgwt_b_env *env = opaque;
    if (begin && inventory)
        printf("FAMILY {\"name\":\"%s\",\"tree\":%u,\"count\":%" PRIu64 "}\n", name, tree, count);
    if (!control_family || strcmp(name, control_family) || tree != control_tree || !count) return;
    if (begin) {
        check(!retained && count <= SIZE_MAX, "control_capacity");
        retained_size = (size_t)count;
        check(!env->config->memory.alloc(env->config->memory.ctx, retained_size, &retained), "control_allocation");
        ++control_reached;
    } else if (retained) {
        env->config->memory.release(env->config->memory.ctx, retained, retained_size);retained = NULL;
    }
}
static uint64_t mutant_reached;
void p6_lb_mutant_reached(void) { ++mutant_reached; }

/* Canonical bytes: explicit little-endian fields, never padding or pointers. */
typedef struct { FILE *file;uint64_t count;FILE *ordinals; } staging;
static void word(staging *out, uint64_t value)
{
    unsigned char bytes[8];
    for (unsigned i = 0; i < 8; ++i) bytes[i] = (unsigned char)(value >> (8 * i));
    check(fwrite(bytes, 1, sizeof(bytes), out->file) == sizeof(bytes), "staging_write");
}
static int raw_sink(void *ctx, const pgwt_lb_raw *raw)
{
    int rc = fail_at(OP_RAW);if (rc) return rc;
    staging *out = ctx;if (!out) return 0;
    if (out->ordinals) check(fwrite(raw, sizeof(*raw), 1, out->ordinals) == 1, "ordinal_staging_write");
    word(out, 0);word(out, raw->ordinal);
    const pgwt_stream_record *r = &raw->record;
    word(out, r->ts);word(out, r->end);word(out, r->pre0);word(out, r->pre1);word(out, r->slp0);word(out, r->slp1);
    word(out, r->pid);word(out, r->val);word(out, r->seq);word(out, r->kind);word(out, r->flags);++out->count;
    return 0;
}
static int index_sink(void *ctx, unsigned stream, uint64_t offset, const pgwt_lb_index *index)
{
    int rc = fail_at(OP_INDEX);if (rc) return rc;
    staging *out = ctx;if (!out) return 0;
    word(out, 1);word(out, stream);word(out, offset);
    word(out, index->s);word(out, index->e);word(out, index->id);word(out, index->maximum);++out->count;return 0;
}
static int node_sink(void *ctx, unsigned tree, uint64_t offset, const pgwt_lb_node *node)
{
    int rc = fail_at(OP_NODE);if (rc) return rc;
    staging *out = ctx;if (!out) return 0;
    word(out, 2);word(out, tree);word(out, offset);
    for (unsigned i = 0; i < 4; ++i) word(out, node->key[i]);
    word(out, node->value);word(out, node->left);word(out, node->right);word(out, node->count);word(out, node->weight);
    word(out, node->s);word(out, node->e);word(out, node->maximum);word(out, node->left_count);
    word(out, node->positive_maximum);word(out, node->height);word(out, node->reserved);++out->count;return 0;
}
static void layout_words(staging *out, const pgwt_lb_layout *layout)
{
    for (unsigned i = 0; i < PGWT_LB_TREES; ++i) {
        word(out, layout->begin[i]);word(out, layout->count[i]);word(out, layout->root[i]);
    }
    word(out, layout->end);
}

/* SHA-256 over bounded disk staging; no platform crypto dependency. */
typedef struct { uint32_t h[8];unsigned char b[64];uint64_t bytes;size_t used; } sha256;
static uint32_t rotate(uint32_t x, unsigned n) { return (x >> n) | (x << (32 - n)); }
static void sha_block(sha256 *s)
{
    static const uint32_t k[64] = {
        0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
        0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
        0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
        0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
        0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
        0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
        0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
        0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
    uint32_t w[64];
    for (unsigned i = 0; i < 16; ++i)
        w[i] = ((uint32_t)s->b[4*i] << 24) | ((uint32_t)s->b[4*i+1] << 16) | ((uint32_t)s->b[4*i+2] << 8) | s->b[4*i+3];
    for (unsigned i = 16; i < 64; ++i) {
        uint32_t a = w[i-15], b = w[i-2];
        w[i] = w[i-16] + (rotate(a,7)^rotate(a,18)^(a>>3)) + w[i-7] + (rotate(b,17)^rotate(b,19)^(b>>10));
    }
    uint32_t a=s->h[0], b=s->h[1], c=s->h[2], d=s->h[3], e=s->h[4], f=s->h[5], g=s->h[6], h=s->h[7];
    for (unsigned i = 0; i < 64; ++i) {
        uint32_t t = h + (rotate(e,6)^rotate(e,11)^rotate(e,25)) + ((e&f)^(~e&g)) + k[i] + w[i];
        uint32_t u = (rotate(a,2)^rotate(a,13)^rotate(a,22)) + ((a&b)^(a&c)^(b&c));
        h=g;g=f;f=e;e=d+t;d=c;c=b;b=a;a=t+u;
    }
    s->h[0]+=a;s->h[1]+=b;s->h[2]+=c;s->h[3]+=d;s->h[4]+=e;s->h[5]+=f;s->h[6]+=g;s->h[7]+=h;
}
static void sha_init(sha256 *s)
{
    *s = (sha256){{0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19},{0},0,0};
}
static void sha_add(sha256 *s, const unsigned char *p, size_t n)
{
    s->bytes += n;
    while (n--) { s->b[s->used++] = *p++;if (s->used == 64) { sha_block(s);s->used = 0; } }
}
static void sha_end(sha256 *s, unsigned char digest[32])
{
    uint64_t bits = s->bytes * 8;
    unsigned char byte = 128;sha_add(s, &byte, 1);byte = 0;
    while (s->used != 56) sha_add(s, &byte, 1);
    unsigned char end[8];for (unsigned i = 0; i < 8; ++i) end[i] = (unsigned char)(bits >> (56 - 8*i));
    sha_add(s, end, 8);
    for (unsigned i = 0; i < 32; ++i) digest[i] = (unsigned char)(s->h[i/4] >> (24 - 8*(i%4)));
}
static void hash_file(FILE *file, unsigned char digest[32])
{
    check(!fflush(file) && !fseeko(file, 0, SEEK_SET), "staging_rewind");
    sha256 s;sha_init(&s);unsigned char block[4096];size_t n;
    while ((n = fread(block, 1, sizeof(block), file))) sha_add(&s, block, n);
    check(!ferror(file), "staging_read");sha_end(&s, digest);
}
static void hash_self_test(void)
{
    static const unsigned char expected[32] = {
        0xba,0x78,0x16,0xbf,0x8f,0x01,0xcf,0xea,0x41,0x41,0x40,0xde,0x5d,0xae,0x22,0x23,
        0xb0,0x03,0x61,0xa3,0x96,0x17,0x7a,0x9c,0xb4,0x10,0xff,0x61,0xf2,0x00,0x15,0xad};
    sha256 s;unsigned char digest[32];sha_init(&s);sha_add(&s, (const unsigned char *)"abc", 3);sha_end(&s, digest);
    check(!memcmp(expected, digest, sizeof(digest)), "sha256_known_answer");
}
typedef struct {
    unsigned char old_sha256[32], new_sha256[32];
    uint64_t old_items, new_items, differences;
    int old_execution, new_execution;
} p6_external_identity;
static int ordinal_rewind(void *ctx) { return fseeko(ctx, 0, SEEK_SET) ? -3 : 0; }
static int ordinal_next(void *ctx, pgwt_stream_record *record, uint64_t *ordinal, bool *eof)
{
    FILE *file = ctx;pgwt_lb_raw raw;size_t n = fread(&raw, sizeof(raw), 1, file);
    if (!n && ferror(file)) return -3;
    *eof = !n;
    if (n) { *record = raw.record;*ordinal = raw.ordinal; }return 0;
}
int p6_external_life_identity(const pgwt_b_env *env, pgwt_waits_cursor *cursor,
    const pgwt_lb_items *items, uint64_t index_base, uint64_t cow_base, p6_external_identity *result)
{
    memset(result, 0, sizeof(*result));
    staging old = {tmpfile(), 0, NULL}, fresh = {tmpfile(), 0, tmpfile()};
    check(old.file && fresh.file && fresh.ordinals, "staging_open");
    pgwt_lb_sink os = {&old, raw_sink, index_sink, node_sink}, ns = {&fresh, raw_sink, index_sink, node_sink};
    pgwt_lb_layout oi[2] = {0}, ni[2] = {0}, oc = {0}, nc = {0};
    uint64_t on = 0, nn = 0;
    result->old_execution = p6_old_build(env, cursor, items, index_base, cow_base, &os, &on, oi, &oc);
    int rc = pgwt_life_build_ordinals(env, cursor, &ns, &nn);
    if (!rc) rc = pgwt_life_build_indexes(env, items, false, index_base, &ns, &ni[0]);
    if (!rc) rc = pgwt_life_build_indexes(env, items, true, index_base, &ns, &ni[1]);
    pgwt_waits_cursor sorted = {fresh.ordinals, ordinal_rewind, ordinal_next};
    if (!rc && fflush(fresh.ordinals)) rc = -3;
    if (!rc) rc = pgwt_life_build_cow(env, items, &sorted, cow_base, &ns, &nc);
    result->new_execution = rc;
    word(&old, on);word(&fresh, nn);
    layout_words(&old, &oi[0]);layout_words(&old, &oi[1]);layout_words(&old, &oc);
    layout_words(&fresh, &ni[0]);layout_words(&fresh, &ni[1]);layout_words(&fresh, &nc);
    word(&old, (uint64_t)result->old_execution);word(&fresh, (uint64_t)rc);
    result->old_items = old.count;result->new_items = fresh.count;
    hash_file(old.file, result->old_sha256);hash_file(fresh.file, result->new_sha256);
    check(!fseeko(old.file, 0, SEEK_SET) && !fseeko(fresh.file, 0, SEEK_SET), "comparison_rewind");
    unsigned char a[4096], b[4096];
    uint64_t position = 0;
    for (;;) {
        size_t na = fread(a, 1, sizeof(a), old.file), nb = fread(b, 1, sizeof(b), fresh.file);
        if (!na && !nb) break;
        if (na != nb) ++result->differences;
        size_t n = na < nb ? na : nb;
        for (size_t i = 0; i < n; ++i) if (a[i] != b[i]) {
            if (result->differences < 8)
                fprintf(stderr, "CANONICAL_DIFFERENCE byte=%" PRIu64 " old=%u new=%u raw=%" PRIu64 "\n",
                    position + i, a[i], b[i], nn);
            ++result->differences;
        }
        position += n;
    }
    check(!ferror(old.file) && !ferror(fresh.file), "comparison_read");
    check(!fclose(old.file) && !fclose(fresh.file) && !fclose(fresh.ordinals), "staging_close");
    return 0;
}

/* The bounded immutable seed is produced by pinned W/A before measurement.
 * Tiling changes only episode-relative IDs/times. Catalogs remain fixed. */
#define SEED_CAPACITY 512u
typedef struct {
    pgwt_a_item seed[PGWT_LB_TAGS][SEED_CAPACITY];
    uint64_t seed_counts[PGWT_LB_TAGS];
    pgwt_lb_raw episode[16];
    uint64_t n, at, ordinal_base, time_base, multiplier, selected_tree;
    bool sorted, empty, zero_links, raw_only, observation_only, duplicate, missing, dense, dense_links;
    const pgwt_b_env *env;
} fixture;
static fixture data;
static FILE *recording_raw, *recording_ordinals;
static void *recording_tape;
static uint64_t recording_counts[PGWT_LB_TAGS];
static int seed_rewind(void *ctx) { ((fixture *)ctx)->at = 0;return 0; }
static int seed_next(void *ctx, pgwt_stream_record *record, uint64_t *ordinal, bool *eof)
{
    fixture *f = ctx;*eof = f->at == 16;
    if (!*eof) { *record = f->episode[f->at].record;*ordinal = f->episode[f->at++].ordinal; }return 0;
}
static int seed_emit(void *ctx, const pgwt_a_item *item)
{
    fixture *f = ctx;
    check(f->seed_counts[item->tag] < SEED_CAPACITY, "bounded_seed_capacity");
    pgwt_a_item copy = *item;
    if (copy.tag == PGWT_A_OBSERVATION) {
        copy.value.observation.source_seqs = (pgwt_waits_sources){0};
        copy.value.observation.notes = NULL;copy.value.observation.note_count = 0;
    }
    f->seed[item->tag][f->seed_counts[item->tag]++] = copy;return 0;
}
static void seed_init(const pgwt_b_env *env)
{
    memset(&data, 0, sizeof(data));data.selected_tree = UINT64_MAX;data.multiplier = 1;
    const uint16_t kinds[16] = {20,32,62,1,1,20,1,61,63,67,68,20,20,1,1,20};
    for (unsigned i = 0; i < 16; ++i) {
        pgwt_stream_record *r = &data.episode[i].record;
        r->kind = kinds[i];r->pid = 7;r->seq = i + 1;r->flags = i ? 16 : 24;
        r->ts = 8*i + 2;r->end = r->ts + 3;r->val = UINT32_C(0x05000001);
        if (r->kind == 1) { r->end = 4096;r->val = (i == 3 || i == 6 || i == 14) ? 0 : UINT32_C(0x05000001); }
        if (r->kind == 32 || r->kind == 67) r->end = r->ts;
        if (r->kind == 67) r->val = 232;
        if (r->kind == 62) r->val = 0;
        if (r->kind == 61 || r->kind == 68) r->val = 1;
        if (r->kind == 68) r->end = r->ts;
        if (i == 12) r->pre0 = r->pre1 = 1; /* A legitimate TOTAL_REGRESSION qualification. */
        data.episode[i].ordinal = i;
    }
    pgwt_waits_input input = {PGWT_STREAM_VALID, &data, true, 7, 0, 140, {false, 0}};
    pgwt_waits_cursor cursor = {&data, seed_rewind, seed_next};
    pgwt_a_sink sink = {&data, seed_emit};
    check(!p6_old_prepare(env, &input, &cursor, &sink), "pinned_seed_prepare");
    for (unsigned tag = 0; tag < PGWT_LB_TAGS; ++tag) check(data.seed_counts[tag] > 0, "pinned_seed_nonempty_tag");
}
static int input_rewind(void *ctx)
{
    int rc = fail_at(OP_REWIND);if (rc) return rc;((fixture *)ctx)->at = 0;
    if (recording_raw && (fseeko(recording_raw, 0, SEEK_SET) || fseeko(recording_ordinals, 0, SEEK_SET))) return -3;
    return 0;
}
static void raw_at(fixture *f, uint64_t rank, pgwt_lb_raw *raw)
{
    *raw = f->episode[rank % 16];
    uint64_t shift = (rank / 16) * 160 + f->time_base;
    raw->record.ts += shift;
    if (raw->record.kind != 1) raw->record.end += shift;
    raw->record.seq = (uint32_t)(rank + 1);raw->record.flags = rank ? 16 : 24;raw->ordinal = f->ordinal_base + rank;
}
static int input_next(void *ctx, pgwt_stream_record *record, uint64_t *ordinal, bool *eof)
{
    int rc = fail_at(OP_NEXT);if (rc) return rc;
    fixture *f = ctx;*eof = f->at == f->n;
    if (recording_raw) {
        if (!*eof) {
            pgwt_lb_raw raw;
            if (fread(&raw, sizeof(raw), 1, f->sorted ? recording_ordinals : recording_raw) != 1) return -3;
            *record = raw.record;*ordinal = raw.ordinal;++f->at;
        }
        return 0;
    }
    if (!*eof) {
        uint64_t rank = f->sorted ? f->at : f->n - 1 - f->at;
        pgwt_lb_raw raw;raw_at(f, rank, &raw);
        *record = raw.record;*ordinal = raw.ordinal;
        if (f->duplicate && f->at == 1) *ordinal = f->ordinal_base + f->n - 1;
        if (f->missing) *ordinal += f->n + 1;
        ++f->at;
    }
    return 0;
}
static uint64_t tag_count(fixture *f, unsigned tag)
{
    if (recording_tape) return recording_counts[tag];
    if (f->empty) return 0;
    if (tag == PGWT_A_LIFE || tag == PGWT_A_ROW || tag == PGWT_A_QUALIFICATION) return f->seed_counts[tag];
    if (f->selected_tree != UINT64_MAX && pgwt_lb_tree_tag((unsigned)f->selected_tree) != (pgwt_a_tag)tag) return 0;
    if (f->dense) return f->n;
    return (f->n / 16) * f->seed_counts[tag] * f->multiplier;
}
static int item_read(void *ctx, pgwt_a_tag tag, uint64_t rank, pgwt_a_item *item)
{
    int rc = fail_at(OP_ITEM);if (rc) return rc;
    fixture *f = ctx;
    if (rank >= tag_count(f, tag)) return -4;
    if (recording_tape) return p6_old_tape_read(recording_tape, tag, rank, item);
    uint64_t count = f->seed_counts[tag], episode = rank / count;
    *item = f->seed[tag][rank % count];item->id = rank;
    if (tag == PGWT_A_LIFE) {
        uint64_t episodes = f->n / 16;
        uint64_t end_shift = f->time_base + (episodes ? episodes - 1 : 0) * 160;
        item->value.life.input.stop += end_shift;item->value.life.b += end_shift;
        if (item->value.life.a.present) item->value.life.a.value += f->time_base;
        return 0;
    }
    if (tag == PGWT_A_ROW || tag == PGWT_A_QUALIFICATION) return 0;
    /* Multipliers are only used by sort-reach. Distinct episodes can share an
     * immutable raw record; the identity fixtures use multiplier=1. */
    uint64_t shift = episode * 160 + f->time_base;
    if (item->raw_ordinal.present) item->raw_ordinal.value += f->ordinal_base + (episode % (f->n/16)) * 16;
    if (item->observation_id.present) item->observation_id.value += episode * 16;
    switch (tag) {
    case PGWT_A_OBSERVATION: item->value.observation.id += episode * 16;item->value.observation.observed_at += shift;break;
    case PGWT_A_SUPPORT: item->value.support.s += shift;item->value.support.e += shift;break;
    case PGWT_A_MASK: item->value.mask.s += shift;item->value.mask.e += shift;break;
    case PGWT_A_BOUNDARY: item->value.boundary.stamp += shift;break;
    case PGWT_A_SNAPSHOT: item->value.snapshot.stamp += shift;break;
    case PGWT_A_SEGMENT: item->value.segment.s += shift;item->value.segment.e += shift;break;
    case PGWT_A_COUNT: item->value.count.stamp += shift;break;
    default: break;
    }
    if (f->zero_links && tag == PGWT_A_SUPPORT) item->raw_ordinal.present = item->observation_id.present = false;
    if (f->raw_only && (tag == PGWT_A_SUPPORT || tag == PGWT_A_MASK)) {
        item->observation_id.present = false;item->raw_ordinal = (pgwt_waits_optional){true, f->ordinal_base + rank % f->n};
    }
    if (f->observation_only && (tag == PGWT_A_SUPPORT || tag == PGWT_A_MASK)) {
        item->raw_ordinal.present = false;item->observation_id = (pgwt_waits_optional){true, rank};
    }
    if (f->dense && (tag == PGWT_A_SUPPORT || tag == PGWT_A_MASK)) {
        item->raw_ordinal = (pgwt_waits_optional){f->dense_links || rank % 2 == 0, f->ordinal_base + rank};
        item->observation_id = (pgwt_waits_optional){f->dense_links || rank % 2 != 0, rank + 1};
    }
    return 0;
}
static int key_read(void *ctx, unsigned tree, const pgwt_a_item *item, const pgwt_lb_raw *raw, uint64_t key[4])
{
    int rc = fail_at(OP_KEY);if (rc) return rc;
    bool needed = (item->tag == PGWT_A_SUPPORT || item->tag == PGWT_A_MASK) && !item->observation_id.present;
    check(needed == (raw != NULL), "raw_pointer_exactly_for_join");
    if (raw) check(raw->ordinal == item->raw_ordinal.value, "joined_ordinal");
    return p6_old_key(ctx, tree, item, raw, key);
}
static int code_read(void *ctx, const char *name, uint32_t *code)
{ int rc = fail_at(OP_CODE);return rc ? rc : p6_old_word_code(ctx, name, code); }
static pgwt_lb_items fixture_items(void)
{
    pgwt_lb_items items = {&data, {0}, item_read, code_read, key_read};
    for (unsigned tag = 0; tag < PGWT_LB_TAGS; ++tag) items.counts[tag] = tag_count(&data, tag);
    return items;
}
static pgwt_waits_cursor fixture_cursor(void)
{ return (pgwt_waits_cursor){&data, input_rewind, input_next}; }
static uint64_t random_word(uint64_t *state)
{ *state ^= *state << 13;*state ^= *state >> 7;*state ^= *state << 17;return *state; }
static bool identical(const p6_external_identity *result)
{
    return !result->old_execution && !result->new_execution && !result->differences &&
        result->old_items == result->new_items && !memcmp(result->old_sha256, result->new_sha256, 32);
}
static void hex_digest(const unsigned char digest[32])
{ for (unsigned i = 0; i < 32; ++i) printf("%02x", digest[i]); }
static int identities(const pgwt_b_env *env, uint64_t seed, uint64_t first, uint64_t count)
{
    sha256 old, fresh;sha_init(&old);sha_init(&fresh);uint64_t items = 0;
    for (uint64_t serial = first; serial < first + count; ++serial) {
        uint64_t rng = seed ^ ((serial + 1) * UINT64_C(0x9e3779b97f4a7c15));
        data.n = 16 * (1 + random_word(&rng) % 8);data.empty = serial % 16 == 0;
        data.ordinal_base = serial % 2 ? (UINT64_C(1) << 32) + random_word(&rng) % 1000 : 0;
        data.time_base = random_word(&rng) % 100000;
        data.observation_only = serial % 7 == 0;data.raw_only = serial % 7 == 1;
        uint64_t index_base = serial % 3 ? 0 : (UINT64_C(1) << 32) + 32;
        uint64_t cow_base = serial % 5 ? 8 : (UINT64_C(1) << 32) + 8;
        pgwt_lb_items input = fixture_items();pgwt_waits_cursor cursor = fixture_cursor();
        p6_external_identity result;
        check(!p6_external_life_identity(env, &cursor, &input, index_base, cow_base, &result), "identity_execution");
        if (!identical(&result)) {
            fprintf(stderr, "IDENTITY_DIFFERENCE serial=%" PRIu64 " old=%d new=%d differences=%" PRIu64
                    " mutant_reached=%" PRIu64 "\n", serial, result.old_execution, result.new_execution, result.differences, mutant_reached);
            check(false, "p6_external_life_identity");
        }
        sha_add(&old, result.old_sha256, 32);sha_add(&fresh, result.new_sha256, 32);items += result.old_items;
        printf("IDENTITY_HISTORY serial=%" PRIu64 " old_items=%" PRIu64 " new_items=%" PRIu64 " differences=0 old_sha256=",
            serial, result.old_items, result.new_items);hex_digest(result.old_sha256);
        fputs(" new_sha256=", stdout);hex_digest(result.new_sha256);putchar('\n');
    }
    unsigned char a[32], b[32];sha_end(&old, a);sha_end(&fresh, b);
    printf("IDENTITY_SHARD first=%" PRIu64 " histories=%" PRIu64 " items=%" PRIu64 " differences=0 old_sha256=", first, count, items);
    hex_digest(a);fputs(" new_sha256=", stdout);hex_digest(b);putchar('\n');return 0;
}

/* Stage adapters discard output and retain no pointer. */
static int stage(const pgwt_b_env *env, unsigned which, pgwt_lb_layout *layout, uint64_t *count)
{
    pgwt_lb_items items = fixture_items();pgwt_waits_cursor cursor = fixture_cursor();
    pgwt_lb_sink sink = {NULL, raw_sink, index_sink, node_sink};
    if (!which) return pgwt_life_build_ordinals(env, &cursor, &sink, count);
    if (which < 3) return pgwt_life_build_indexes(env, &items, which == 2, 0, &sink, layout);
    data.sorted = true;
    int rc = pgwt_life_build_cow(env, &items, &cursor, 8, &sink, layout);
    data.sorted = false;return rc;
}
static bool zero_layout(const pgwt_lb_layout *layout)
{
    pgwt_lb_layout zero;memset(&zero, 0, sizeof(zero));return !memcmp(layout, &zero, sizeof(zero));
}
static unsigned residuals(const char *directory, bool clean)
{
    DIR *d = opendir(directory);check(d != NULL, "scratch_listing");
    struct dirent *entry;unsigned count = 0;
    while ((entry = readdir(d))) {
        if (!strcmp(entry->d_name, ".") || !strcmp(entry->d_name, "..")) continue;
        ++count;char path[4096];
        int n = snprintf(path, sizeof(path), "%s/%s", directory, entry->d_name);
        check(n > 0 && (size_t)n < sizeof(path), "residual_path");
        if (clean) { printf("RESIDUAL path=%s\n", path);check(!p6_disk_remove(path), "residual_cleanup"); }
    }
    check(!closedir(d), "scratch_closedir");return count;
}
static int fault_run(const pgwt_b_env *env, unsigned which, int expected, bool allow_residual)
{
    p6_account *account = env->config->memory.ctx;uint64_t entry = account->used;
    pgwt_lb_layout layout;memset(&layout, 0xff, sizeof(layout));uint64_t count = UINT64_MAX;
    p6_memory_begin(account);
    int rc = stage(env, which, &layout, &count);
    check(p6_test_balanced(), "failure_balanced_markers");
    (void)p6_memory_end("injection", data.n, 7, rc);
    if (rc != expected) fprintf(stderr, "FAULT_MISMATCH stage=%u operation=%d target=%" PRIu64 " expected=%d got=%d fired=%" PRIu64 "\n",
        which, injected_op, target, expected, rc, fired);
    check(rc == expected, "first_error_propagation");
    check(account->used == entry, "failure_charge_balance");check(!after_sink, "callback_termination");
    if (rc) check(which ? zero_layout(&layout) : count == 0, "failure_output_reset");
    unsigned left = residuals(env->config->scratch_dir, false);
    if (allow_residual) check(left > 0, "persistent_remove_residual_reached");
    else check(!left, "failure_scratch_cleanup");
    return rc;
}
static int faults(const pgwt_b_env *env)
{
    data.n = 80;data.ordinal_base = UINT64_C(1) << 32;data.raw_only = data.observation_only = data.empty = false;
    for (unsigned which = 0; which < 4; ++which) {
        reset_fault();(void)fault_run(env, which, 0, false);
        uint64_t calls[OPS];memcpy(calls, visits, sizeof(calls));
        for (unsigned op = 0; op < OPS; ++op) {
            if (!calls[op]) continue;
            for (uint64_t at = 1; at <= calls[op]; ++at) {
                reset_fault();injected_op = (int)op;target = at;
                injected_code = op <= OP_NODE ? -5 : -3;
                (void)fault_run(env, which, injected_code, false);
                check(fired > 0, "injection_reached");
                if (op >= OP_CREATE) check(reports > 0 && last_errno == EIO && last_operation &&
                    !strncmp(last_operation, "P1.", 3), "saved_errno_sort_report");
            }
            printf("INJECTION stage=%u operation=%s sites=%" PRIu64 " first_error=preserved charges=entry scratch=0 outputs=zero sink_after_failure=0 PASS\n",
                which, operations[op], calls[op]);
        }
        /* Every owned allocation also refuses LIMIT and OOM, including a
         * successful accountant call returning a null allocation. */
        for (unsigned mode = 0; mode < 3; ++mode) for (uint64_t at = 1; at <= calls[OP_ALLOC]; ++at) {
            reset_fault();injected_op = OP_ALLOC;target = at;injected_code = mode == 0 ? -1 : -2;null_allocation = mode == 2;
            (void)fault_run(env, which, injected_code, false);
        }
        printf("INJECTION stage=%u allocation_LIMIT_OOM_null sites=%" PRIu64 " PASS\n", which, calls[OP_ALLOC]);
        if (calls[OP_REMOVE]) {
            reset_fault();injected_op = OP_REMOVE;target = 1;persistent = true;
            (void)fault_run(env, which, -3, true);
            reset_fault();check(residuals(env->config->scratch_dir, true) > 0, "persistent_residual_paths");
            reset_fault();injected_op = OP_WRITE;target = 1;injected_code = -3;second_remove = true;
            (void)fault_run(env, which, -3, true);
            reset_fault();(void)residuals(env->config->scratch_dir, true);
            reset_fault();injected_op = which == 0 ? OP_RAW : which < 3 ? OP_INDEX : OP_NODE;
            target = which == 3 ? 2 : 1;injected_code = -5;second_remove = true;
            (void)fault_run(env, which, -5, true);
            reset_fault();(void)residuals(env->config->scratch_dir, true);
            printf("INJECTION stage=%u persistent_remove_and_earlier_error charges=entry residual_paths=identified PASS\n", which);
            printf("INJECTION stage=%u earlier_callback_CANCELLED_then_remove_IO first_error=-5 PASS\n", which);
        }
        reset_fault();p6_account *account = env->config->memory.ctx;account->peak = account->used;
        (void)fault_run(env, which, 0, false);
        uint64_t exact = account->peak;
        account->limit = exact;(void)fault_run(env, which, 0, false);
        account->limit = exact - 1;(void)fault_run(env, which, -1, false);account->limit = UINT64_MAX;
        printf("INJECTION stage=%u exact_fit=%" PRIu64 " one_byte_under=LIMIT PASS\n", which, exact);
    }
    reset_fault();
    puts("INJECTION unused_operations=provenance_read,feed_replay,local_open,local_flush local_spools=0 sorter_owns_spills=1");
    return 0;
}
static int edge_cases(const pgwt_b_env *env)
{
    data.n = 32;data.raw_only = data.observation_only = data.empty = false;
    pgwt_lb_items items = fixture_items();pgwt_waits_cursor cursor = fixture_cursor();
    pgwt_lb_sink sink = {NULL, raw_sink, index_sink, node_sink};
    pgwt_lb_layout layout;uint64_t count;
    data.duplicate = true;check(pgwt_life_build_ordinals(env, &cursor, &sink, &count) == -4 && !count, "duplicate_ordinals");
    p6_external_identity duplicate;
    check(!p6_external_life_identity(env, &cursor, &items, 0, 8, &duplicate) &&
        duplicate.old_execution == -4 && duplicate.new_execution == -4 && !duplicate.differences &&
        !memcmp(duplicate.old_sha256, duplicate.new_sha256, 32), "duplicate_oracle_outcome_identity");
    data.duplicate = false;data.ordinal_base = UINT64_MAX - 31;
    p6_external_identity extreme;
    check(!p6_external_life_identity(env, &cursor, &items, (UINT64_C(1) << 32) + 32,
        (UINT64_C(1) << 32) + 8, &extreme) && identical(&extreme), "maximum_ordinal_high_offset_identity");
    data.ordinal_base = UINT64_C(1) << 32;data.missing = true;data.sorted = true;
    check(pgwt_life_build_cow(env, &items, &cursor, 8, &sink, &layout) == -3 && zero_layout(&layout), "missing_join");
    data.missing = false;
    check(pgwt_life_build_indexes(env, &items, false, UINT64_MAX, &sink, &layout) == -4 && zero_layout(&layout), "index_offset_overflow");
    check(pgwt_life_build_cow(env, &items, &cursor, UINT64_MAX, &sink, &layout) == -4 && zero_layout(&layout), "cow_offset_overflow");
    pgwt_lb_items missing_callback = items;missing_callback.word_code = NULL;
    check(pgwt_life_build_indexes(env, &missing_callback, false, 0, &sink, &layout) == -4 && zero_layout(&layout), "populated_code_callback_required");
    missing_callback = items;missing_callback.cow_key = NULL;
    check(pgwt_life_build_cow(env, &missing_callback, &cursor, 8, &sink, &layout) == -4 && zero_layout(&layout), "populated_key_callback_required");
    items.counts[0] = PGWT_LB_COW_BASE;
    check(pgwt_life_build_cow(env, &items, &cursor, 8, &sink, &layout) == -4 && zero_layout(&layout), "base_bit_collision");
    items = fixture_items();data.zero_links = true;items = fixture_items();
    check(!pgwt_life_build_indexes(env, &items, false, 32, &sink, &layout), "zero_link_execution");
    check(!layout.count[10] && !layout.count[11] && layout.begin[10] && layout.begin[10] == layout.begin[11], "zero_links_nonzero_support_begin");
    data.zero_links = false;data.empty = true;items = fixture_items();items.read = NULL;items.cow_key = NULL;items.word_code = NULL;
    check(!pgwt_life_build_indexes(env, &items, false, 32, NULL, &layout) && layout.end == 32, "empty_index_unused_callbacks");
    check(!pgwt_life_build_cow(env, &items, NULL, 8, NULL, &layout) && layout.end == 8, "empty_cow_unused_callbacks");
    data.n = 0;check(!pgwt_life_build_ordinals(env, &cursor, NULL, &count) && !count, "empty_ordinal_unused_sink");
    data.n = 80;data.empty = false;
    void *owner;pgwt_b_disk_report reporter;
    pgwt_sort_build_disk_scope(&outer_reports, disk_report, &owner, &reporter);
    pgwt_b_env nested = *env;nested.disk_error = NULL;
    reset_fault();injected_op = OP_WRITE;target = 1;
    (void)fault_run(&nested, 0, -3, false);
    check(outer_reports && !reports, "null_reporter_preserves_outer_scope");
    reset_fault();injected_op = OP_WRITE;target = 1;
    (void)fault_run(env, 0, -3, false);
    check(reports && !outer_reports, "nested_reporter_uses_inner_scope");
    reset_fault();injected_op = OP_WRITE;target = 1;
    (void)fault_run(&nested, 0, -3, false);
    check(outer_reports && !reports, "nested_reporter_restores_outer_scope");
    void *ignored;pgwt_b_disk_report ignored_report;
    pgwt_sort_build_disk_scope(owner, reporter, &ignored, &ignored_report);reset_fault();
    puts("INJECTION duplicate,missing_join,overflow,base_bit,empty,zero_link,high_ordinal_offset,nested_null_reporters PASS");
    return 0;
}
static int measure(const pgwt_b_env *env, unsigned which, uint64_t n, const char *family, unsigned tree)
{
    data.n = n;data.ordinal_base = UINT64_C(1) << 32;data.selected_tree = tree < PGWT_LB_TREES ? tree : UINT64_MAX;
    if (tree < PGWT_LB_TREES && which != 3) data.selected_tree = UINT64_MAX;
    control_family = strcmp(family, "none") ? family : NULL;control_tree = tree;control_reached = 0;
    p6_account *account = env->config->memory.ctx;
    inventory = true;p6_runtime_verbose = 1;
    p6_memory_begin(account);pgwt_lb_layout layout;uint64_t count;
    int rc = stage(env, which, &layout, &count);
    check(p6_test_balanced(), "measurement_balanced_markers");
    int seam = p6_memory_end("external_life_build", n, 7, rc);
    inventory = false;
    check(!rc && !seam && account->used == 17 && !retained, "measurement_execution_balance");
    if (control_family) check(control_reached > 0, "family_control_reached");
    printf("MEASUREMENT stage=%u buffer_bytes=%zu fan_in=%u control=%s tree=%u reached=%" PRIu64
           " admitted_raw=%" PRIu64 " catalog_life=%" PRIu64 " catalog_rows=%" PRIu64 " catalog_qualifications=%" PRIu64 "\n",
        which, env->config->buffer_bytes, env->config->fan_in, family, tree, control_reached, n,
        data.seed_counts[0], data.seed_counts[8], data.seed_counts[9]);return 0;
}
static int recording(const pgwt_b_env *env, const char *label, const char *raw_path,
                      const char *ordinal_path, uint64_t n, unsigned pid, uint64_t stop,
                      bool exited, uint64_t exit_stamp, uint64_t index)
{
    _Static_assert(sizeof(pgwt_lb_raw) == 72, "recording test wire adapter");
    recording_raw = fopen(raw_path, "rb");recording_ordinals = fopen(ordinal_path, "rb");
    check(recording_raw && recording_ordinals, "recording_input_open");
    data.n = n;data.sorted = false;
    pgwt_waits_input input = {PGWT_STREAM_VALID, &data, true, pid, index, stop, {exited, exit_stamp}};
    pgwt_waits_cursor cursor = fixture_cursor();
    check(!p6_old_tape_open(env, &input, &cursor, &recording_tape, recording_counts), "recording_pinned_prepare");
    p6_account *account = env->config->memory.ctx;p6_runtime_verbose = 1;inventory = true;
    for (unsigned which = 0; which < 4; ++which) {
        uint64_t entry = account->used;pgwt_lb_layout layout;uint64_t count;
        p6_memory_begin(account);
        int rc = stage(env, which, &layout, &count);
        check(p6_test_balanced(), "recording_balanced_markers");
        int seam = p6_memory_end(label, n, pid, rc);
        check(!rc && !seam && account->used == entry, "recording_stage_charge_balance");
        printf("RECORDING_STAGE label=%s lifetime_index=%" PRIu64 " pid=%u stage=%u admitted_raw=%" PRIu64
            " buffer=%zu fan_in=%u PASS\n", label, index, pid, which, n, env->config->buffer_bytes, env->config->fan_in);
    }
    inventory = false;p6_runtime_verbose = 0;
    check(!p6_old_tape_close(recording_tape), "recording_tape_close");recording_tape = NULL;
    check(!fclose(recording_raw) && !fclose(recording_ordinals), "recording_input_close");
    recording_raw = recording_ordinals = NULL;return 0;
}
int main(int argc, char **argv)
{
    check(argc >= 3, "arguments");
    hash_self_test();
    p6_account account = {0, 0, UINT64_MAX};
    pgwt_life_config config = {{&account, allocate, p6_memory_release}, argv[2], 4096, 2};
    pgwt_b_env env = {&config, &reports, disk_report};
    reset_fault();seed_init(&env);
    void *entry = NULL;check(!p6_memory_alloc(&account, 17, &entry), "entry_charge");
    int rc = 0;
    if (!strcmp(argv[1], "--identity")) {
        check(argc == 6, "identity_arguments");
        rc = identities(&env, strtoull(argv[3], NULL, 10), strtoull(argv[4], NULL, 10), strtoull(argv[5], NULL, 10));
    } else if (!strcmp(argv[1], "--measure")) {
        check(argc == 9, "measure_arguments");
        config.buffer_bytes = (size_t)strtoull(argv[5], NULL, 10);config.fan_in = (unsigned)strtoul(argv[6], NULL, 10);
        rc = measure(&env, (unsigned)strtoul(argv[3], NULL, 10), strtoull(argv[4], NULL, 10), argv[7], (unsigned)strtoul(argv[8], NULL, 10));
    } else if (!strcmp(argv[1], "--faults")) { rc = faults(&env);if (!rc) rc = edge_cases(&env); }
    else if (!strcmp(argv[1], "--reach")) {
        check(argc == 4, "reach_arguments");
        config.buffer_bytes = 0;config.fan_in = 0;data.dense = true;
        unsigned which = (unsigned)strtoul(argv[3], NULL, 10);data.dense_links = which < 3;
        rc = measure(&env, which, UINT64_C(4000000), "none", 99);
    }
    else if (!strcmp(argv[1], "--scale-identity")) {
        for (unsigned cell = 0; cell < 4; ++cell) {
            data.n = cell % 2 ? UINT64_C(1000000) : UINT64_C(100000);
            data.ordinal_base = UINT64_C(1) << 32;
            config.buffer_bytes = cell < 2 ? 0 : 4096;config.fan_in = cell < 2 ? 0 : 2;
            pgwt_lb_items items = fixture_items();pgwt_waits_cursor cursor = fixture_cursor();p6_external_identity result;
            check(!p6_external_life_identity(&env, &cursor, &items, (UINT64_C(1) << 32) + 32,
                (UINT64_C(1) << 32) + 8, &result) && identical(&result), "scale_identity");
            printf("p6_external_life_scale_identity admitted_raw=%" PRIu64 " buffer=%zu fan_in=%u old_items=%" PRIu64
                " new_items=%" PRIu64 " old_execution=0 new_execution=0 differences=0 old_sha256=",
                data.n, config.buffer_bytes, config.fan_in, result.old_items, result.new_items);
            hex_digest(result.old_sha256);fputs(" new_sha256=", stdout);hex_digest(result.new_sha256);putchar('\n');
        }
    }
    else if (!strcmp(argv[1], "--recording")) {
        check(argc == 14, "recording_arguments");
        config.buffer_bytes = (size_t)strtoull(argv[12], NULL, 10);config.fan_in = (unsigned)strtoul(argv[13], NULL, 10);
        rc = recording(&env, argv[3], argv[4], argv[5], strtoull(argv[6], NULL, 10), (unsigned)strtoul(argv[7], NULL, 10),
            strtoull(argv[8], NULL, 10), !strcmp(argv[9], "1"), strtoull(argv[10], NULL, 10), strtoull(argv[11], NULL, 10));
    } else check(false, "unknown_mode");
    p6_memory_release(&account, entry, 17);
    check(!account.used && !p6_disk_current() && !residuals(config.scratch_dir, false), "final_cleanup");
    puts("EXTERNAL_LIFE_DONE execution=0 residual_charged=0 residual_scratch=0");return rc;
}
#endif
