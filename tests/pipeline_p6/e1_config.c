/* Unregistered white-box configuration regression. Sources/mutants are supplied
 * by e1_config.py in an external temporary directory. */
#define _POSIX_C_SOURCE 200809L
#ifndef PGWT_ACCOUNTING_TEST
#define PGWT_ACCOUNTING_TEST
#endif
#ifndef E1_LIFE_SOURCE
#define E1_LIFE_SOURCE "pure_life.c"
#endif
void e1_sparse_tape(const void *);
#include E1_LIFE_SOURCE
#include "pure_sort.h"
#include <dirent.h>
#include <inttypes.h>

void pgwt_a_test_visit(unsigned n) { (void)n; }
static const char *row;
static size_t used, calls, peak, largest;
static void check(bool ok, const char *detail)
{
    if (!ok) {
        printf("E1_ASSERT FAIL row=%s detail=%s\n", row, detail);
        exit(1);
    }
}
/* Observe the live tape immediately after sparse_check opens it. At unset/0
 * file_open itself defaults a zero buffer (pure_life.c); fan-in is not stored.
 * At macro 1 build_config must contain the entry's normalized copy. */
void e1_sparse_tape(const void *value)
{
    const life_tape *t = value;
    check(t->data.buffer_bytes == 65536, "sparse tape buffer");
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
    check(t->build_config.buffer_bytes == 65536, "sparse tape build buffer");
    check(t->build_config.fan_in == 8, "sparse tape build fan-in");
#endif
}
static int allocate(void *ctx, size_t n, void **out)
{
    (void)ctx;
    ++calls;
    *out = malloc(n);
    if (!*out) return -2;
    used += n;
    if (used > peak) peak = used;
    if (n > largest) largest = n;
    return 0;
}
static void release(void *ctx, void *p, size_t n)
{
    (void)ctx;
    check(n <= used, "release accounting");
    used -= n;
    free(p);
}
static bool empty(void)
{
    DIR *d = opendir(".");
    check(d != NULL, "opendir");
    struct dirent *e;
    bool result = true;
    while ((e = readdir(d))) {
        if (strcmp(e->d_name, ".") && strcmp(e->d_name, "..")) result = false;
    }
    check(!closedir(d), "closedir");
    return result;
}
static pgwt_life_config config(size_t buffer, unsigned fan)
{
    pgwt_life_config c = {{NULL, allocate, release}, ".", buffer, fan};
    return c;
}
static int observe(void *ctx, size_t n)
{
    *(size_t *)ctx = n;
    check(used >= n, "workspace charged");
    return 0;
}
static pgwt_waits_input input(void)
{
    static int token;
    pgwt_waits_input in = {PGWT_STREAM_VALID, &token, true, 7, 0, 20, {false, 0}};
    return in;
}
static void refused(const pgwt_life_config *c)
{
    pgwt_life_config normalized;
    check(life_config_normalize(c, &normalized, true) == -4, "helper refusal");
    pgwt_waits_input in = input();
    pgwt_waits_machine *m = (pgwt_waits_machine *)(uintptr_t)1;
    size_t before = calls;
    check(pgwt_waits_machine_open(c, &in, &m) == -4 && !m, "machine refusal/reset");
    uint64_t offset = 1;
    check(pgwt_life_sparse_check(c, &offset) == -4 && !offset, "sparse refusal/reset");
    /* The workspace entry deliberately accepts buffers below the minimum. */
    bool minimum_only = c && c->memory.alloc && c->memory.release && c->scratch_dir &&
        *c->scratch_dir && (!c->fan_in || (c->fan_in >= 2 && c->fan_in <= 64));
    if (!minimum_only) {
        size_t workspace = 0;
        check(pgwt_life_workspace_check(c, &workspace, observe) == -4 && !workspace,
              "workspace refusal");
    }
    check(calls == before && !used && empty(), "refusal before allocation/scratch");
}

typedef struct { pgwt_stream_record records[3]; size_t at; } cursor_data;
static int rewind_records(void *ctx)
{
    ((cursor_data *)ctx)->at = 0;
    return 0;
}
static int next_record(void *ctx, pgwt_stream_record *out, uint64_t *ordinal, bool *eof)
{
    cursor_data *c = ctx;
    *eof = c->at == 3;
    if (!*eof) {
        *out = c->records[c->at];
        *ordinal = c->at++;
    }
    return 0;
}
typedef struct { uint64_t hash, bytes, items; size_t peak, largest; } transcript;
static void hash_bytes(transcript *t, const unsigned char *p, size_t n)
{
    for (size_t i = 0; i < n; ++i) t->hash = (t->hash ^ p[i]) * UINT64_C(1099511628211);
    t->bytes += n;
}
static int write_json(void *ctx, const unsigned char *p, size_t n)
{
    hash_bytes(ctx, p, n);
    return 0;
}
static void hash_number(transcript *t, uint64_t value)
{
    unsigned char bytes[8];
    for (unsigned i = 0; i < 8; ++i) bytes[i] = (unsigned char)(value >> (8 * i));
    hash_bytes(t, bytes, sizeof(bytes));
}
static void hash_string(transcript *t, const char *text)
{
    hash_number(t, text != NULL);
    if (text) {
        hash_number(t, strlen(text));
        hash_bytes(t, (const unsigned char *)text, strlen(text));
    }
}
static void hash_optional(transcript *t, pgwt_waits_optional value)
{
    hash_number(t, value.present); hash_number(t, value.value);
}
static void hash_word(transcript *t, pgwt_a_word value)
{
    hash_number(t, value.known); hash_number(t, value.value);
}
static void hash_row(transcript *t, pgwt_a_row value)
{
    hash_string(t, value.class_name); hash_string(t, value.cause); hash_word(t, value.word);
}
static void hash_observation(transcript *t, const pgwt_waits_observation *o)
{
    hash_number(t, o->id); hash_number(t, o->observed_at); hash_number(t, o->episode);
    hash_number(t, o->word); hash_number(t, o->word_unknown); hash_number(t, o->no_kernel_wait);
    const char *strings[] = {o->kind, o->word_status, o->timing_source, o->call_family,
        o->start_status, o->end_status, o->ownership};
    for (size_t i = 0; i < sizeof(strings)/sizeof(*strings); ++i) hash_string(t, strings[i]);
    pgwt_waits_optional values[] = {o->syscall, o->start, o->end, o->end_upper, o->duration_ns, o->call_seq};
    for (size_t i = 0; i < sizeof(values)/sizeof(*values); ++i) hash_optional(t, values[i]);
    hash_number(t, o->source_seqs.count);
    for (uint64_t at = 0; at < o->source_seqs.count;) {
        uint32_t seqs[64]; size_t got = 0;
        check(o->source_seqs.read && !o->source_seqs.read(o->source_seqs.ctx, at, seqs, 64, &got), "replay provenance read");
        check(got && got <= 64 && got <= o->source_seqs.count - at, "replay provenance progress");
        for (size_t j = 0; j < got; ++j) hash_number(t, seqs[j]);
        at += got;
    }
    hash_number(t, o->note_count);
    for (size_t i = 0; i < o->note_count; ++i) hash_string(t, o->notes[i]);
}
static int replay_item(void *ctx, const pgwt_a_item *item)
{
    transcript *t = ctx;
    ++t->items;
    hash_number(t, item->tag); hash_number(t, item->id);
    hash_optional(t, item->observation_id); hash_optional(t, item->raw_ordinal);
    switch (item->tag) {
    case PGWT_A_LIFE: {
        const pgwt_waits_input *in = &item->value.life.input;
        check(in->source_token == input().source_token, "replay source token identity");
        hash_number(t, in->upstream); hash_number(t, in->has_lifetime); hash_number(t, in->pid);
        hash_number(t, in->lifetime_index); hash_number(t, in->stop); hash_optional(t, in->exit_stamp);
        hash_optional(t, item->value.life.a); hash_number(t, item->value.life.b);
        hash_number(t, item->value.life.ends_at_exit); break;
    }
    case PGWT_A_OBSERVATION: hash_observation(t, &item->value.observation); break;
    case PGWT_A_SUPPORT:
        hash_number(t, item->value.support.s); hash_number(t, item->value.support.e);
        hash_word(t, item->value.support.word); hash_string(t, item->value.support.cause);
        hash_number(t, item->value.support.named); hash_number(t, item->value.support.uncertain);
        hash_number(t, item->value.support.unclassified); break;
    case PGWT_A_MASK: hash_number(t, item->value.mask.s); hash_number(t, item->value.mask.e); break;
    case PGWT_A_BOUNDARY: hash_number(t, item->value.boundary.stamp); hash_number(t, item->value.boundary.roles); break;
    case PGWT_A_SNAPSHOT:
        hash_number(t, item->value.snapshot.stamp); hash_number(t, item->value.snapshot.p);
        hash_number(t, item->value.snapshot.s); break;
    case PGWT_A_SEGMENT:
        hash_number(t, item->value.segment.s); hash_number(t, item->value.segment.e);
        hash_row(t, item->value.segment.row); hash_number(t, item->value.segment.reasons);
        hash_number(t, item->value.segment.cpu); hash_number(t, item->value.segment.rq);
        hash_number(t, item->value.segment.asleep); break;
    case PGWT_A_COUNT:
        hash_number(t, item->value.count.stamp); hash_string(t, item->value.count.category);
        hash_word(t, item->value.count.word); break;
    case PGWT_A_ROW: hash_row(t, item->value.row); break;
    case PGWT_A_QUALIFICATION: hash_string(t, item->value.qualification); break;
    }
    return 0;
}
static int no_records(void *ctx, pgwt_stream_record *out, uint64_t *ordinal, bool *eof)
{
    (void)ctx; (void)out; (void)ordinal; *eof = true; return 0;
}
static transcript machine(size_t buffer, unsigned fan)
{
    check(!used && empty(), "machine entry ownership");
    peak = largest = 0;
    pgwt_life_config c = config(buffer, fan);
    pgwt_waits_input in = input();
    pgwt_waits_machine *m = NULL;
    check(!pgwt_waits_machine_open(&c, &in, &m), "machine open");
    check(m->config.buffer_bytes == (buffer ? buffer : 65536), "stored buffer");
    check(m->config.fan_in == (fan ? fan : 8), "stored fan-in");
    check(m->observations.data.buffer_bytes == (buffer ? buffer : 65536), "tape buffer");
    check(!pgwt_waits_machine_close(m), "machine close");
    cursor_data data = {0};
    for (unsigned i = 0; i < 3; ++i) {
        pgwt_stream_record *r = &data.records[i];
        r->kind = 20; r->pid = 7; r->seq = i + 1; r->flags = i ? 16 : 24;
        r->ts = 3 * i + 2; r->end = r->ts + 1; r->val = UINT32_C(0x05000001);
    }
    pgwt_waits_cursor cursor = {&data, rewind_records, next_record};
    pgwt_life_cut cut = {20, 20, {false, 0}, {true, 20}, {false, 0}, false};
    pgwt_life *opened = NULL, *built = NULL, *resumed = NULL;
    check(!pgwt_life_open(&c, &in, &opened), "life open");
    check(!pgwt_life_rebuild(opened, &cursor, &cut, &built), "nonempty rebuild");
    check(built->accounting.manifest.cow_end[PGWT_A_OBSERVATION] > built->accounting.manifest.cow_begin[PGWT_A_OBSERVATION], "nonempty tree");
    transcript t = {UINT64_C(1469598103934665603), 0, 0, 0, 0};
    pgwt_a_sink sink = {&t, replay_item};
    check(!pgwt_life_replay(built, &sink), "replay");
    pgwt_life_query q = {{true, 0, 20}, {"absent", {false, 0}, false}, "e1-config", 0};
    pgwt_a_json json = {&t, write_json};
    check(!pgwt_life_project(built, &q, NULL, &json), "project");
    cursor_data delta = {0};
    /* Resume the populated generation with a genuinely empty delta. */
    pgwt_waits_cursor empty_cursor = {&delta, rewind_records, no_records};
    pgwt_life_step step = PGWT_LIFE_NEEDS_BATCH;
    check(!pgwt_life_resume(built, &empty_cursor, &cut, &resumed, &step), "resume");
    check(resumed && step == PGWT_LIFE_READY, "resume ready");
    check(!pgwt_life_replay(resumed, &sink), "resume replay");
    check(!pgwt_life_close(resumed) && !pgwt_life_close(built) && !pgwt_life_close(opened), "life close");
    check(!used && empty(), "machine final ownership");
    t.peak = peak; t.largest = largest;
    printf("E1_TRANSCRIPT buffer=%zu fan=%u hash=%" PRIx64 " bytes=%" PRIu64 " items=%" PRIu64 " peak=%zu largest=%zu\n",
           buffer, fan, t.hash, t.bytes, t.items, t.peak, t.largest);
    return t;
}
static void equal_transcript(transcript a, transcript b)
{
    check(a.hash == b.hash && a.bytes == b.bytes && a.items == b.items &&
          a.peak == b.peak && a.largest == b.largest, "default execution/transcript/charges equality");
}
static int order(const void *a, const void *b, void *ctx)
{
    (void)ctx;
    return memcmp(a, b, 128);
}
int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    row = argv[1];
    check(empty(), "empty trial directory");
    pgwt_life_config c = config(65536, 8), normalized;
    if (!strncmp(row, "validation-", 11)) {
        const char *kind = row + 11;
        if (!strcmp(kind, "null")) refused(NULL);
        else {
            if (!strcmp(kind, "alloc")) c.memory.alloc = NULL;
            if (!strcmp(kind, "release")) c.memory.release = NULL;
            if (!strcmp(kind, "path-null")) c.scratch_dir = NULL;
            if (!strcmp(kind, "path-empty")) c.scratch_dir = "";
            refused(&c);
        }
    } else if (!strcmp(row, "buffer-zero") || !strcmp(row, "fan-zero")) {
        bool buffer = !strcmp(row, "buffer-zero");
        c.buffer_bytes = buffer ? 0 : 65536; c.fan_in = buffer ? 8 : 0;
        check(!life_config_normalize(&c, &normalized, true), "normalize zero");
        check(normalized.buffer_bytes == 65536 && normalized.fan_in == 8, "exact defaults");
        check(c.buffer_bytes == (buffer ? 0u : 65536u) && c.fan_in == (buffer ? 8u : 0u), "caller unchanged");
        equal_transcript(machine(c.buffer_bytes, c.fan_in), machine(65536, 8));
    } else if (!strcmp(row, "positive")) {
        const size_t buffers[] = {64, 256, 512, 4096, 65536};
        for (size_t i = 0; i < sizeof(buffers)/sizeof(*buffers); ++i) {
            c.buffer_bytes = buffers[i];
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
            if (buffers[i] < 512) { refused(&c); continue; }
#endif
            check(!life_config_normalize(&c, &normalized, true) && normalized.buffer_bytes == buffers[i], "positive preserved");
        }
    } else if (!strcmp(row, "minimum")) {
        const size_t buffers[] = {1, 64, 256, 511};
        for (size_t i = 0; i < sizeof(buffers)/sizeof(*buffers); ++i) {
            c.buffer_bytes = buffers[i];
#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD
            refused(&c);
#else
            check(!life_config_normalize(&c, &normalized, true) && normalized.buffer_bytes == buffers[i], "ordinary small buffer");
#endif
        }
        (void)machine(512, 2);
    } else if (!strcmp(row, "fan-bounds")) {
        c.fan_in = 1; refused(&c); c.fan_in = 65; refused(&c);
        for (unsigned fan = 2; fan <= 64; fan += 62) {
            c.fan_in = fan;
            check(!life_config_normalize(&c, &normalized, true) && normalized.fan_in == fan, "inclusive fan bounds");
            (void)machine(65536, fan);
        }
    } else if (!strcmp(row, "machine")) {
        equal_transcript(machine(0, 0), machine(65536, 8));
    } else if (!strcmp(row, "sparse")) {
        uint64_t zero = 0, explicit_value = 0;
        c.fan_in = 65;
        size_t before = calls;
        check(pgwt_life_sparse_check(&c, &zero) == -4 && !zero && calls == before && empty(), "sparse own validation");
        c.buffer_bytes = 0; c.fan_in = 0;
        check(!pgwt_life_sparse_check(&c, &zero), "sparse zero");
        c.buffer_bytes = 65536; c.fan_in = 8;
        check(!pgwt_life_sparse_check(&c, &explicit_value), "sparse explicit");
        check(zero == explicit_value && zero > UINT32_MAX, "sparse wide offset");
    } else if (!strcmp(row, "workspace")) {
        size_t zero = 0, explicit_value = 0;
        c.fan_in = 65;
        size_t before = calls;
        check(pgwt_life_workspace_check(&c, &zero, observe) == -4 && !zero && calls == before && empty(), "workspace own validation");
        c.buffer_bytes = 0; c.fan_in = 0;
        check(!pgwt_life_workspace_check(&c, &zero, observe), "workspace zero");
        c.buffer_bytes = 65536; c.fan_in = 8;
        check(!pgwt_life_workspace_check(&c, &explicit_value, observe) && zero == explicit_value, "workspace default equality");
        c.buffer_bytes = 256;
        check(!pgwt_life_workspace_check(&c, &explicit_value, observe), "workspace minimum exemption");
    } else if (!strcmp(row, "sort-backstop")) {
        pgwt_sort_config sc = {128, 271, 8, ".", {NULL, allocate, release}, order, NULL};
        pgwt_sort *sort = NULL;
        size_t before = calls;
        check(pgwt_sort_open(&sc, &sort) == -4 && !sort && before == calls && empty(), "sort rejects below width floor");
        sc.buffer_bytes = 272;
        check(!pgwt_sort_open(&sc, &sort) && sort, "sort accepts width equality");
        check(!pgwt_sort_close(sort), "sort close");
    } else return 2;
    check(!used && empty(), "final ownership");
    printf("E1_CONFIG_ROW PASS row=%s\n", row);
    return 0;
}
