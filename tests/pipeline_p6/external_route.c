/* Public-route migration proof. The runner compiles this twice: a private
 * lifetime inspection TU, and the transport/observer TU. Product symbols are
 * never shared between the separately linked S and candidate executables. */
#ifdef __APPLE__
#ifndef _DARWIN_C_SOURCE
#define _DARWIN_C_SOURCE
#endif
#endif
#ifndef _POSIX_C_SOURCE
#define _POSIX_C_SOURCE 200809L
#endif
#include "pure_accounting.h"
#include "rebuild_memory_runtime.h"
#include <inttypes.h>
#include <limits.h>
#include <stdlib.h>
#include <string.h>

void p6_memory_phase(const char *, unsigned, int);
void p6_memory_sort(const char *, uint64_t, size_t, uint64_t, unsigned);
void p6_memory_sort_event(unsigned, const void *, uint64_t, size_t);
extern FILE *r_metrics;
extern const void *r_token;
extern uint64_t r_entries[5];
void r_check(bool, const char *);
void r_value(FILE *, const char *, uint64_t);
void r_optional(FILE *, pgwt_waits_optional);
void r_record(FILE *, const pgwt_stream_record *);
void r_input(FILE *, const pgwt_waits_input *);
void r_cut(FILE *, const pgwt_life_cut *);
void r_observation(FILE *, const pgwt_waits_observation *);
int r_item(void *, const pgwt_a_item *);
int r_waits(const pgwt_life *, const pgwt_waits_sink *, pgwt_waits_result *);
int r_state(FILE *, const pgwt_life *);
int r_diagnostic(const pgwt_life_config *);
extern int pgwt_life_sparse_check(const pgwt_life_config *, uint64_t *);
extern int pgwt_life_dictionary_check(void);
extern int pgwt_life_workspace_check(const pgwt_life_config *, void *, int (*)(void *, size_t));

#ifdef R_LIFE_SOURCE
#include R_LIFE_SOURCE
/* The generated wrapper installs these names before the FIRST external or
 * builder header inclusion, then only this TU calls through the counters. */
#ifdef R_CANDIDATE
#undef pgwt_waits_evaluate_external
#undef pgwt_accounting_prepare_external
#undef pgwt_life_build_ordinals
#undef pgwt_life_build_indexes
#undef pgwt_life_build_cow
int pgwt_waits_evaluate_external(const pgwt_b_env *, const pgwt_waits_input *, pgwt_waits_cursor *, const pgwt_waits_sink *, pgwt_waits_result *, bool *);
int pgwt_accounting_prepare_external(const pgwt_b_env *, const pgwt_waits_input *, pgwt_waits_cursor *, const pgwt_a_waits *, const pgwt_a_sink *, pgwt_waits_result *);
int pgwt_life_build_ordinals(const pgwt_b_env *, pgwt_waits_cursor *, const pgwt_lb_sink *, uint64_t *);
int pgwt_life_build_indexes(const pgwt_b_env *, const pgwt_lb_items *, bool, uint64_t, const pgwt_lb_sink *, pgwt_lb_layout *);
int pgwt_life_build_cow(const pgwt_b_env *, const pgwt_lb_items *, pgwt_waits_cursor *, uint64_t, const pgwt_lb_sink *, pgwt_lb_layout *);

typedef struct { const pgwt_a_waits *feed; const pgwt_waits_sink *sink; } r_feed;
static int r_feed_emit(void *ctx, pgwt_waits_action action, const pgwt_waits_observation *o)
{
    r_feed *p = ctx;
    fprintf(r_metrics, "FEED %u ", (unsigned)action);r_observation(r_metrics, o);
    return p->sink->emit(p->sink->ctx, action, o);
}
static int r_feed_replay(void *ctx, const pgwt_waits_sink *sink, pgwt_waits_result *result)
{
    r_feed *p = ctx;p->sink = sink;
    pgwt_waits_sink observed = {p, r_feed_emit};
    int rc = p->feed->replay(p->feed->ctx, sink ? &observed : NULL, result);
    fprintf(r_metrics, "FEED_RESULT %d %u %u\n", rc, (unsigned)result->verdict,
            (unsigned)(result->source_token == r_token));
    return rc;
}
int r_entry_waits(const pgwt_b_env *e, const pgwt_waits_input *i, pgwt_waits_cursor *c,
                  const pgwt_waits_sink *s, pgwt_waits_result *r, bool *z)
{ ++r_entries[0];return pgwt_waits_evaluate_external(e, i, c, s, r, z); }
int r_entry_accounting(const pgwt_b_env *e, const pgwt_waits_input *i, pgwt_waits_cursor *c,
                       const pgwt_a_waits *f, const pgwt_a_sink *s, pgwt_waits_result *r)
{
    ++r_entries[1];r_feed proxy = {f, NULL};pgwt_a_waits feed = {&proxy, r_feed_replay};
    return pgwt_accounting_prepare_external(e, i, c, &feed, s, r);
}
int r_entry_ordinals(const pgwt_b_env *e, pgwt_waits_cursor *c, const pgwt_lb_sink *s, uint64_t *n)
{ ++r_entries[2];return pgwt_life_build_ordinals(e, c, s, n); }
int r_entry_indexes(const pgwt_b_env *e, const pgwt_lb_items *i, bool a, uint64_t b,
                    const pgwt_lb_sink *s, pgwt_lb_layout *l)
{ ++r_entries[3];return pgwt_life_build_indexes(e, i, a, b, s, l); }
int r_entry_cow(const pgwt_b_env *e, const pgwt_lb_items *i, pgwt_waits_cursor *c, uint64_t b,
                const pgwt_lb_sink *s, pgwt_lb_layout *l)
{ ++r_entries[4];return pgwt_life_build_cow(e, i, c, b, s, l); }
#endif
uint64_t r_entries[5];
#define RV(x) r_value(f, #x, (uint64_t)(x))
static void r_pair(FILE *f, const life_pair *p)
{ RV(p->stamp);RV(p->p);RV(p->s);RV(p->count);RV(p->present); }
static void r_controls(FILE *f, const pgwt_waits_machine *m)
{
    fputs("CONTROL\n", f);
    r_optional(f, m->open_store_start);RV(m->open_store_word.known);RV(m->open_store_word.value);
    RV(m->open_store_id);RV(m->open_store_conflict);r_optional(f, m->pending_id);
    r_optional(f, m->retry_target);RV(m->pending_episode);RV(m->pending_word.known);RV(m->pending_word.value);
    RV(m->pending_kernel);RV(m->armed);RV(m->last_count);
    r_record(f, &m->last_two[0]);r_record(f, &m->last_two[1]);r_record(f, &m->predecessor);
    RV(m->has_predecessor);RV(m->raw_start_max);RV(m->last_barrier_stamp);RV(m->last_barrier_fragment);
    RV(m->interruption_root);RV(m->has_barrier_fragment);RV(m->store_zero);RV(m->first_store_seen);
    const life_read_group *groups[2] = {&m->latest_read, &m->previous_read};
    for (unsigned i = 0; i < 2; ++i) {
        const life_read_group *g = groups[i];RV(i);RV(g->present);RV(g->agrees);RV(g->stamp);
        RV(g->root);RV(g->source_count);RV(g->word);
    }
    r_optional(f, m->read_barrier);r_optional(f, m->loss_end);
    RV(m->failure_stamp_present);RV(m->failure_stamp);
    for (unsigned i = 0; i < 2; ++i) {
        const life_failure_hook *h = &m->failure_hooks[i];r_record(f, &h->first);
        RV(h->failures);RV(h->users);RV(h->unique_call);
    }
}
static int r_words(FILE *f, life_file *file, unsigned width)
{
    RV(file->length);
    for (uint64_t at = 0; at < file->length; at += width) {
        uint64_t v = 0;LTRY(file_read_at(file, at, &v, width));
        fprintf(f, "WORD %" PRIu64 " %" PRIu64 "\n", at, v);
    }
    return 0;
}
static int r_tape(FILE *f, life_tape *t, const char *label)
{
    fprintf(f, "TAPE %s\n", label);life_tape *physical = tape_physical(t);
    const life_manifest *m = &t->manifest;
    RV(m->magic);RV(m->count);RV(m->sources);RV(t->sealed);RV(t->base_W);RV(t->base_b);
    r_cut(f, &t->view_cut);RV(t->cow_active);RV(t->cow_virtual);
    RV(t->generation_offset);RV(t->graph_root);RV(t->graph_count);
    r_pair(f, &t->previous_pair);r_pair(f, &t->last_pair);
    r_optional(f, t->envelope_start);RV(t->pending_masks);
    RV(physical->data.length);RV(physical->indexes.length);RV(physical->cow.length);RV(physical->updates.length);
    for (unsigned i = 0; i < LIFE_TAGS; ++i) {
        fprintf(f, "LAYOUT %u %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
                i, m->begin[i], m->counts[i], m->index_begin[i]);
        for (uint64_t j = 0; j < m->counts[i]; ++j) {
            pgwt_a_item item;LTRY(tape_item(t, i, j, &item));LTRY(r_item(f, &item));
            life_disk_item disk;uint64_t at;
            LTRY(offset_at(m->begin[i], j, sizeof(disk), &at));
            LTRY(file_read_at(&physical->data, at, &disk, sizeof(disk)));
            RV(disk.source_offset);
            for (unsigned k = 0; k < sizeof(disk.strings); ++k) { RV(disk.strings[k]); }
        }
    }
    RV(m->raw_support_begin);RV(m->raw_support_count);
    RV(m->observation_support_begin);RV(m->observation_support_count);
    RV(m->count_view_begin);RV(m->count_view_count);
    for (unsigned tree = 0; tree < COW_TREES; ++tree) {
        uint64_t begin = 0, count = 0;
        if (tree >= PGWT_A_OBSERVATION && tree <= PGWT_A_COUNT) {
            begin = m->index_begin[tree];count = m->counts[tree];
        } else if (tree == COW_SUPPORT) { begin = m->raw_support_begin;count = m->raw_support_count; }
        else if (tree == COW_MASK) { begin = m->observation_support_begin;count = m->observation_support_count; }
        else if (tree == COW_COUNT) { begin = m->count_view_begin;count = m->count_view_count; }
        fprintf(f, "IL %u %" PRIu64 " %" PRIu64 "\n", tree, begin, count);
        for (uint64_t j = 0; j < count; ++j) {
            life_index v;uint64_t at;LTRY(offset_at(begin, j, sizeof(v), &at));
            LTRY(file_read_at(&physical->indexes, at, &v, sizeof(v)));
            fprintf(f, "INDEX %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
                    at, v.s, v.e, v.id, v.maximum);
        }
        fprintf(f, "CL %u %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
                tree, m->cow_begin[tree], m->cow_end[tree], t->roots[tree]);
        for (uint64_t at = m->cow_begin[tree]; at < m->cow_end[tree]; at += sizeof(cow_node)) {
            cow_node n;LTRY(file_read_at(&physical->cow, at, &n, sizeof(n)));RV(at);
            for (unsigned k = 0; k < 4; ++k) { RV(n.key[k]); }
            RV(n.value);RV(n.left);RV(n.right);RV(n.count);RV(n.weight);RV(n.s);RV(n.e);
            RV(n.maximum);RV(n.left_count);RV(n.positive_maximum);RV(n.height);RV(n.reserved);
        }
    }
    for (unsigned i = 0; i < 7; ++i) { RV(t->qual_counts[i]); }
    if (physical->cow.length) {
        struct {
            uint64_t magic, roots[COW_TREES], counts[LIFE_TAGS], qualifications[7], waits;
            pgwt_life_cut cut;life_pair previous, last;uint64_t pending_masks;
        } stored;
        LTRY(file_read_at(&physical->cow, t->generation_offset, &stored, sizeof(stored)));
        fputs("STORED_COW_MANIFEST\n", f);RV(stored.magic);
        for (unsigned i = 0; i < COW_TREES; ++i) { RV(stored.roots[i]); }
        for (unsigned i = 0; i < LIFE_TAGS; ++i) { RV(stored.counts[i]); }
        for (unsigned i = 0; i < 7; ++i) { RV(stored.qualifications[i]); }
        RV(stored.waits);r_cut(f, &stored.cut);r_pair(f, &stored.previous);r_pair(f, &stored.last);RV(stored.pending_masks);
    }
    return r_words(f, &physical->sources, sizeof(uint32_t));
}
/* Checkpoint serializers have native struct padding. Decode the public R-a
 * base checkpoints by fields, including every limb of the 128-bit figures.
 * R-a's continuation is the existing no-delta sharing witness, with root=0. */
typedef struct { uint32_t v[4]; } r_number;
typedef struct { r_number length, split, cpu, rq, asleep, reason[10]; } r_figures;
typedef struct { r_figures f; r_number final, extra[3]; } r_live_figures;
typedef struct {
    uint64_t magic, l, r, index, b, rows, family, root, base_rows;
    bool base_present;uint32_t pid, labels;pgwt_waits_optional a;bool exit;
    r_number counts[2][6], label_count[2];
} r_checkpoint_header;
typedef struct { uint32_t category, word;bool known;r_live_figures figures;r_number counts[2][2]; } r_checkpoint_row;
static void r_number_dump(FILE *f, const r_number *v)
{ for (unsigned i = 0; i < 4; ++i) { RV(v->v[i]); } }
static int r_checkpoint(FILE *f, life_file *file)
{
    RV(file->length);uint64_t at = 0;
    while (at < file->length) {
        pgwt_life_cut cut;LTRY(file_read_at(file, at, &cut, sizeof(cut)));at += sizeof(cut);r_cut(f, &cut);
        for (unsigned view = 0; view < 2; ++view) {
            r_checkpoint_header h;LTRY(file_read_at(file, at, &h, sizeof(h)));at += sizeof(h);
            if (h.magic != UINT64_C(0x5047575441434331) || h.root) { return -4; }
            RV(h.magic);RV(h.l);RV(h.r);RV(h.index);RV(h.b);RV(h.rows);RV(h.family);RV(h.root);
            RV(h.base_rows);RV(h.base_present);RV(h.pid);RV(h.labels);r_optional(f, h.a);RV(h.exit);
            for (unsigned i = 0; i < 2; ++i) {
                for (unsigned j = 0; j < 6; ++j) { r_number_dump(f, &h.counts[i][j]); }
                r_number_dump(f, &h.label_count[i]);
            }
            for (uint64_t i = 0; h.base_present && i < h.base_rows; ++i) {
                r_checkpoint_row row;LTRY(file_read_at(file, at, &row, sizeof(row)));at += sizeof(row);
                RV(row.category);RV(row.word);RV(row.known);
                r_number_dump(f, &row.figures.f.length);r_number_dump(f, &row.figures.f.split);
                r_number_dump(f, &row.figures.f.cpu);r_number_dump(f, &row.figures.f.rq);r_number_dump(f, &row.figures.f.asleep);
                for (unsigned j = 0; j < 10; ++j) { r_number_dump(f, &row.figures.f.reason[j]); }
                r_number_dump(f, &row.figures.final);
                for (unsigned j = 0; j < 3; ++j) { r_number_dump(f, &row.figures.extra[j]); }
                for (unsigned j = 0; j < 2; ++j) {
                    for (unsigned k = 0; k < 2; ++k) { r_number_dump(f, &row.counts[j][k]); }
                }
            }
        }
    }
    return at == file->length ? 0 : -4;
}
int r_state(FILE *f, const pgwt_life *life)
{
    pgwt_waits_machine *m = life->waits, *origin = machine_origin(m);
    fprintf(f, "STATE\n");r_input(f, &m->input);r_cut(f, &m->cut);
    RV(m->raw_count);RV(m->positive_count);RV(m->hook4_count);RV(m->observation_count);
    RV(m->observation_root);RV(m->raw_root);RV(m->sequence_root);RV(m->change_root);
    RV(m->ordinal_root);RV(m->hook4_root);RV(m->observation_ranks);RV(m->qid_ranks);RV(m->generation_offset);
    r_controls(f, m);
    life_raw_manifest header;LTRY(file_read_at(&origin->raw, 0, &header, sizeof(header)));
    RV(header.magic);RV(header.count);RV(header.positive_count);r_input(f, &header.input);r_cut(f, &header.cut);
    for (uint64_t i = 0; i < origin->raw_count; ++i) {
        life_raw raw;LTRY(file_read_at(&origin->raw, sizeof(header) + i * sizeof(raw), &raw, sizeof(raw)));
        fputs("RAW ", f);RV(raw.ordinal);r_record(f, &raw.record);
        LTRY(file_read_at(&origin->ordinals, i * sizeof(raw), &raw, sizeof(raw)));
        fputs("ORDINAL ", f);RV(raw.ordinal);r_record(f, &raw.record);
    }
    fputs("SEQUENCE\n", f);LTRY(r_words(f, &origin->sequence, sizeof(uint64_t)));
    fputs("HOOK4\n", f);LTRY(r_words(f, &origin->hook4, sizeof(uint64_t)));
    fputs("SOURCE_ROOTS\n", f);LTRY(r_words(f, &origin->source_roots, sizeof(uint64_t)));
    fputs("SOURCE_NODES\n", f);RV(origin->nodes.length);
    for (uint64_t at = 64; at < origin->nodes.length; at += sizeof(life_node)) {
        life_node n;LTRY(file_read_at(&origin->nodes, at, &n, sizeof(n)));RV(at);
        RV(n.key);RV(n.value);RV(n.left);RV(n.right);RV(n.count);RV(n.height);RV(n.reserved);
        RV(n.start);RV(n.end);RV(n.maximum);
    }
    /* Generations persist the same controls independently of the live handle. */
    struct r_generation {
        uint64_t magic, raw_count, positive_count, observation_count;
        uint64_t observations, raw, sequence, ranks, qids, changed, ordinals, hook4, interruptions;
        pgwt_waits_input input;pgwt_life_cut cut;
        unsigned char control[offsetof(pgwt_waits_machine, observations) - offsetof(pgwt_waits_machine, open_store_start)];
    } generation;
    for (uint64_t at = 0; at < origin->generations.length; at += sizeof(generation)) {
        LTRY(file_read_at(&origin->generations, at, &generation, sizeof(generation)));RV(at);
        RV(generation.magic);RV(generation.raw_count);RV(generation.positive_count);RV(generation.observation_count);
        RV(generation.observations);RV(generation.raw);RV(generation.sequence);RV(generation.ranks);RV(generation.qids);
        RV(generation.changed);RV(generation.ordinals);RV(generation.hook4);RV(generation.interruptions);
        r_input(f, &generation.input);r_cut(f, &generation.cut);
        pgwt_waits_machine control;memset(&control, 0, sizeof(control));
        memcpy(&control.open_store_start, generation.control, sizeof(generation.control));r_controls(f, &control);
    }
    RV(origin->future_raw.length);RV(origin->future_observations.length);
    LTRY(r_tape(f, &m->observations, "observations"));
    LTRY(r_tape(f, (life_tape *)&life->accounting, "accounting"));
    LTRY(r_checkpoint(f, (life_file *)&(life->origin ? life->origin : life)->numerical));
    fprintf(r_metrics, "POP %" PRIu64 " %" PRIu64 " %" PRIu64,
            m->raw_count, m->observations.manifest.counts[PGWT_A_OBSERVATION], life->accounting.manifest.count);
    for (unsigned i = 0; i < COW_TREES; ++i) { fprintf(r_metrics, " %u", (unsigned)(life->accounting.roots[i] != 0)); }
    fputc('\n', r_metrics);return 0;
}
int r_waits(const pgwt_life *life, const pgwt_waits_sink *sink, pgwt_waits_result *result)
{ return pgwt_waits_machine_project(life->waits, sink, result); }
#ifdef PGWT_ACCOUNTING_TEST
static int r_workspace_observe(void *ctx, size_t required)
{
    const pgwt_life_config *c = ctx;const p6_account *a = c->memory.ctx;
    fprintf(r_metrics, "PROBE workspace buffer=%zu required=%zu charged=%" PRIu64 "\n", c->buffer_bytes, required, a->used);
    return a->used >= required && required >= c->buffer_bytes * LIFE_PAGES ? 0 : -4;
}
#endif
int r_diagnostic(const pgwt_life_config *config)
{
#ifdef PGWT_ACCOUNTING_TEST
    LTRY(pgwt_life_dictionary_check());fputs("PROBE dictionary execution=0\n", r_metrics);
    for (unsigned i = 0; i < 2; ++i) {
        pgwt_life_config c = *config;c.buffer_bytes = i ? 65536 : 256;
        LTRY(pgwt_life_workspace_check(&c, &c, r_workspace_observe));
        r_check(((p6_account *)c.memory.ctx)->used == 0, "WORKSPACE_ACCOUNTANT");
    }
    return 0;
#else
    (void)config;return -4;
#endif
}
#undef RV
#else
/* No private layout is visible to the transport. Every public call below has
 * its own measured operation interval, including open and continuation. */
FILE *r_metrics;
const void *r_token;
static FILE *r_output;
static uint64_t r_case, r_lifetime, r_operation, r_work_vector[8], r_phase_id, r_sort_id;
static const char *r_operation_name = "outside";
typedef struct { const char *name;unsigned detail;uint64_t id; } r_phase_frame;
static r_phase_frame r_stack[128];
static unsigned r_depth;
typedef struct {
    const void *handle;uint64_t id, operation, records, runs;unsigned passes, detail;
    size_t width;const char *phase, *family;uint64_t phase_id;unsigned tree;
} r_sort_frame;
static r_sort_frame r_sorts[32];
void r_check(bool ok, const char *name)
{ if (!ok) { fprintf(stderr, "R_ASSERT %s case=%" PRIu64 " life=%" PRIu64 " operation=%s\n", name, r_case, r_lifetime, r_operation_name);exit(1); } }
void r_value(FILE *f, const char *name, uint64_t value)
{ fprintf(f, "%s=%" PRIu64 "\n", name, value); }
void r_optional(FILE *f, pgwt_waits_optional v)
{ fprintf(f, "OPTION %u %" PRIu64 "\n", (unsigned)v.present, v.value); }
void r_record(FILE *f, const pgwt_stream_record *r)
{
    fprintf(f, "RECORD %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
            " %" PRIu32 " %" PRIu32 " %" PRIu32 " %u %u\n", r->ts, r->end, r->pre0, r->pre1,
            r->slp0, r->slp1, r->pid, r->val, r->seq, (unsigned)r->kind, (unsigned)r->flags);
}
static void r_string(FILE *f, const char *s)
{ fprintf(f, "STRING %s\n", s ? s : "<null>"); }
void r_input(FILE *f, const pgwt_waits_input *i)
{
    r_check(!i->source_token || i->source_token == r_token, "SOURCE_TOKEN_IDENTITY");
    fprintf(f, "INPUT %u %u %u %" PRIu32 " %" PRIu64 " %" PRIu64 "\n",
            (unsigned)i->upstream, (unsigned)(i->source_token != NULL), (unsigned)i->has_lifetime,
            i->pid, i->lifetime_index, i->stop);r_optional(f, i->exit_stamp);
}
void r_cut(FILE *f, const pgwt_life_cut *c)
{
    fprintf(f, "CUT %" PRIu64 " %" PRIu64 " %u\n", c->W, c->b, (unsigned)c->finished);
    r_optional(f, c->h);r_optional(f, c->Sc);r_optional(f, c->exit_stamp);
}
void r_observation(FILE *f, const pgwt_waits_observation *o)
{
    fprintf(f, "OBS %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu32 " %u %u\n",
            o->id, o->observed_at, o->episode, o->word, (unsigned)o->word_unknown, (unsigned)o->no_kernel_wait);
    const char *str[] = {o->kind, o->word_status, o->timing_source, o->call_family, o->start_status, o->end_status, o->ownership};
    for (unsigned i = 0; i < 7; ++i) { r_string(f, str[i]); }
    pgwt_waits_optional values[] = {o->syscall, o->start, o->end, o->end_upper, o->duration_ns, o->call_seq};
    for (unsigned i = 0; i < 6; ++i) { r_optional(f, values[i]); }
    fprintf(f, "SOURCES %" PRIu64 "\n", o->source_seqs.count);
    for (uint64_t at = 0; at < o->source_seqs.count;) {
        uint32_t seq[64];size_t got = 0;
        r_check(o->source_seqs.read && !o->source_seqs.read(o->source_seqs.ctx, at, seq, 64, &got), "SOURCE_READ");
        r_check(got && got <= 64 && got <= o->source_seqs.count - at, "SOURCE_COUNT");
        for (size_t j = 0; j < got; ++j) { fprintf(f, "SEQ %" PRIu32 "\n", seq[j]); }
        at += got;
    }
    fprintf(f, "NOTES %zu\n", o->note_count);
    for (size_t i = 0; i < o->note_count; ++i) { r_string(f, o->notes[i]); }
    fputs("END_OBS\n", f);
}
static void r_word(FILE *f, pgwt_a_word w)
{ fprintf(f, "A_WORD %u %" PRIu32 "\n", (unsigned)w.known, w.value); }
static void r_row(FILE *f, pgwt_a_row row)
{ r_string(f, row.class_name);r_string(f, row.cause);r_word(f, row.word); }
int r_item(void *ctx, const pgwt_a_item *item)
{
    FILE *f = ctx;fprintf(f, "ITEM %u %" PRIu64 "\n", (unsigned)item->tag, item->id);
    r_optional(f, item->observation_id);r_optional(f, item->raw_ordinal);
    switch (item->tag) {
    case PGWT_A_LIFE:r_input(f, &item->value.life.input);r_optional(f, item->value.life.a);
        fprintf(f, "LIFE %" PRIu64 " %u\n", item->value.life.b, (unsigned)item->value.life.ends_at_exit);break;
    case PGWT_A_OBSERVATION:r_observation(f, &item->value.observation);break;
    case PGWT_A_SUPPORT:
        fprintf(f, "SUPPORT %" PRIu64 " %" PRIu64 " %u %u %u\n", item->value.support.s, item->value.support.e,
                (unsigned)item->value.support.named, (unsigned)item->value.support.uncertain, (unsigned)item->value.support.unclassified);
        r_word(f, item->value.support.word);r_string(f, item->value.support.cause);break;
    case PGWT_A_MASK:fprintf(f, "MASK %" PRIu64 " %" PRIu64 "\n", item->value.mask.s, item->value.mask.e);break;
    case PGWT_A_BOUNDARY:fprintf(f, "BOUNDARY %" PRIu64 " %" PRIu32 "\n", item->value.boundary.stamp, item->value.boundary.roles);break;
    case PGWT_A_SNAPSHOT:fprintf(f, "SNAPSHOT %" PRIu64 " %" PRIu64 " %" PRIu64 "\n", item->value.snapshot.stamp, item->value.snapshot.p, item->value.snapshot.s);break;
    case PGWT_A_SEGMENT:
        fprintf(f, "SEGMENT %" PRIu64 " %" PRIu64 " %" PRIu32 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
                item->value.segment.s, item->value.segment.e, item->value.segment.reasons,
                item->value.segment.cpu, item->value.segment.rq, item->value.segment.asleep);
        r_row(f, item->value.segment.row);break;
    case PGWT_A_COUNT:fprintf(f, "COUNT %" PRIu64 "\n", item->value.count.stamp);r_string(f, item->value.count.category);r_word(f, item->value.count.word);break;
    case PGWT_A_ROW:r_row(f, item->value.row);break;
    case PGWT_A_QUALIFICATION:r_string(f, item->value.qualification);break;
    }
    fputs("END_ITEM\n", f);return ferror(f) ? -3 : 0;
}
static void r_event_owner(FILE *f)
{ fprintf(f, "\"operation\":%" PRIu64 ",\"case\":%" PRIu64 ",\"lifetime\":%" PRIu64, r_operation, r_case, r_lifetime); }
void r_phase(const char *name, unsigned detail, int begin)
{
    p6_memory_phase(name, detail, begin); /* preserve the original observer */
    if (!r_metrics) { return; }
    if (begin) {
        r_check(r_depth < 128, "PHASE_CAPACITY");r_stack[r_depth++] = (r_phase_frame){name, detail, ++r_phase_id};
    } else {
        r_check(r_depth && !strcmp(r_stack[r_depth-1].name, name) && r_stack[r_depth-1].detail == detail, "PHASE_BALANCED");
    }
    fprintf(r_metrics, "EVENT {\"kind\":\"phase\",\"name\":\"%s\",\"detail\":%u,\"begin\":%d,\"id\":%" PRIu64 ",",
            name, detail, begin, r_stack[r_depth-1].id);r_event_owner(r_metrics);fputs("}\n", r_metrics);
    if (!begin) { --r_depth; }
}
void r_work(unsigned kind, uint64_t n)
{ r_check(kind < 8, "WORK_CATEGORY");r_work_vector[kind] += n; }
void r_w_family(const char *name, uint64_t n)
{
    if (!r_metrics) { return; }
    fprintf(r_metrics, "EVENT {\"kind\":\"waits_family\",\"name\":\"%s\",\"count\":%" PRIu64 ",", name, n);
    r_event_owner(r_metrics);fputs("}\n", r_metrics);
}
static void r_sort_row(r_sort_frame *, const char *, uint64_t);
void r_lb_family(const char *name, unsigned tree, uint64_t n, int begin)
{
    if (!r_metrics) { return; }
    if (begin) {
        for (unsigned i = 0; i < 32; ++i) {
            r_sort_frame *s = &r_sorts[i];
            if (s->handle && !strcmp(s->family, "life.index") && s->tree == UINT_MAX) {
                s->tree = tree;r_sort_row(s, "sort_context", n);
            }
        }
    }
    fprintf(r_metrics, "EVENT {\"kind\":\"life_build_family\",\"name\":\"%s\",\"tree\":%u,\"count\":%" PRIu64 ",\"begin\":%d,",
            name, tree, n, begin);r_event_owner(r_metrics);fputs("}\n", r_metrics);
}
void r_resident_sort(const char *name, uint64_t n, size_t width, uint64_t runs, unsigned passes)
{
    p6_memory_sort(name, n, width, runs, passes);
    if (!r_metrics) { return; }
    fprintf(r_metrics, "EVENT {\"kind\":\"resident_sort\",\"name\":\"%s\",\"records\":%" PRIu64 ",\"width\":%zu,\"runs\":%" PRIu64 ",\"passes\":%u,", name, n, width, runs, passes);
    r_event_owner(r_metrics);fputs("}\n", r_metrics);
}
static void r_sort_row(r_sort_frame *s, const char *kind, uint64_t count)
{
    fprintf(r_metrics, "EVENT {\"kind\":\"%s\",\"id\":%" PRIu64 ",\"operation\":%" PRIu64 ",\"phase\":\"%s\",\"phase_id\":%" PRIu64
            ",\"detail\":%u,\"family\":\"%s\",\"tree\":%u,\"count\":%" PRIu64 ",\"width\":%zu,\"runs\":%" PRIu64 ",\"passes\":%u}\n",
            kind, s->id, s->operation, s->phase, s->phase_id, s->detail, s->family, s->tree, count, s->width, s->runs, s->passes);
}
void r_sort_event(unsigned event, const void *handle, uint64_t count, size_t width)
{
    p6_memory_sort_event(event, handle, count, width);
    if (!r_metrics) { return; }
    r_sort_frame *s = NULL;
    for (unsigned i = 0; i < 32; ++i) { if (r_sorts[i].handle == handle) { s = &r_sorts[i]; } }
    if (!event) {
        r_check(!s && r_depth, "SORT_BEGIN_CONTEXT");
        for (unsigned i = 0; !s && i < 32; ++i) { if (!r_sorts[i].handle) { s = &r_sorts[i]; } }
        r_check(s != NULL, "SORT_CAPACITY");r_phase_frame p = r_stack[r_depth-1];
        const char *family = !strcmp(p.name, "raw_ordinal_index") ? "life.raw_ordinal" :
            !strcmp(p.name, "tape_build_indexes") ? "life.index" : !strcmp(p.name, "cow_build") ? "life.cow" :
            !strcmp(p.name, "W_evaluate") ? "waits" : "accounting";
        *s = (r_sort_frame){handle, ++r_sort_id, r_operation, 0, 0, 0, p.detail, width, p.name, family, p.id, !strcmp(family, "life.cow") ? p.detail : !strcmp(family, "life.raw_ordinal") ? 0 : UINT_MAX};
        r_sort_row(s, "sort_begin", count);return;
    }
    r_check(s && s->width == width, "SORT_HANDLE");
    if (event == 1) { ++s->runs; }
    else if (event == 2) { ++s->passes; }
    else { r_check(event == 3, "SORT_EVENT");s->records = count; }
    r_sort_row(s, event == 1 ? "sort_run" : event == 2 ? "sort_pass" : "sort_complete", count);
    if (event == 3) { memset(s, 0, sizeof(*s)); }
}
static int r_alloc(void *ctx, size_t n, void **out)
{ return p6_memory_alloc(ctx, n, out); }
static void r_release(void *ctx, void *p, size_t n)
{
    for (unsigned i = 0; p && i < 32; ++i) {
        if (r_sorts[i].handle == p) { r_sort_row(&r_sorts[i], "sort_retired", r_sorts[i].records);memset(&r_sorts[i], 0, sizeof(r_sorts[i])); }
    }
    p6_memory_release(ctx, p, n);
}
/* A separately linked diagnostic lifetime TU can reference the test seam.
 * Identity objects do not define PGWT_ACCOUNTING_TEST. */
void pgwt_a_test_visit(unsigned kind) { (void)kind; }
static void r_begin(const char *name)
{
    r_check(r_depth == 0, "OPERATION_PHASE_ENTRY");++r_operation;r_operation_name = name;
    memset(r_entries, 0, sizeof(uint64_t) * 5);memset(r_work_vector, 0, sizeof(r_work_vector));
    fprintf(r_metrics, "BEGIN %" PRIu64 " %" PRIu64 " %" PRIu64 " %s\n", r_operation, r_case, r_lifetime, name);
    fprintf(r_output, "BEGIN %" PRIu64 " %s\n", r_operation, name);
}
static void r_end(int rc, bool published, int expected)
{
    r_check(!r_depth, "OPERATION_PHASE_EXIT");
    fprintf(r_metrics, "END %" PRIu64 " %d %u", r_operation, rc, (unsigned)published);
#ifdef R_CANDIDATE
    for (unsigned i = 0; i < 5; ++i) { fprintf(r_metrics, " %" PRIu64, r_entries[i]); }
#endif
    fputc('\n', r_metrics);fprintf(r_metrics, "WORK %" PRIu64, r_operation);
    for (unsigned i = 0; i < 8; ++i) { fprintf(r_metrics, " %" PRIu64, r_work_vector[i]); }
    fputc('\n', r_metrics);fprintf(r_output, "END %d %u\n", rc, (unsigned)published);
    r_check(rc == expected, "EXPECTED_EXECUTION");
}
typedef struct { const pgwt_stream_record *records;size_t count, at; } r_cursor;
static int r_rewind(void *ctx) { ((r_cursor *)ctx)->at = 0;return 0; }
static int r_next(void *ctx, pgwt_stream_record *record, uint64_t *ordinal, bool *eof)
{
    r_cursor *c = ctx;*eof = c->at == c->count;
    if (!*eof) { *record = c->records[c->at];*ordinal = c->at++; }
    return 0;
}
static int r_w_emit(void *ctx, pgwt_waits_action action, const pgwt_waits_observation *o)
{ fprintf(ctx, "ACTION %u\n", (unsigned)action);r_observation(ctx, o);return ferror(ctx) ? -3 : 0; }
static int r_json(void *ctx, const unsigned char *p, size_t n)
{ return fwrite(p, 1, n, ctx) == n ? 0 : -3; }
static int r_catalog(void *ctx, const pgwt_a_item *item)
{ return item->tag == PGWT_A_ROW || item->tag == PGWT_A_QUALIFICATION ? r_item(ctx, item) : 0; }
static void r_inspect(const pgwt_life *life)
{ r_begin("stored-state");int rc = r_state(r_output, life);r_end(rc, true, 0); }
static void r_responses(const pgwt_life *life, const pgwt_waits_input *in,
                        const pgwt_a_window *windows, size_t nw, pgwt_a_wake wake)
{
    pgwt_waits_sink waits = {r_output, r_w_emit};pgwt_waits_result result;
    r_begin("waits-project");int rc = r_waits(life, &waits, &result);
    fprintf(r_output, "VERDICT %u %u\n", (unsigned)result.verdict, (unsigned)(result.source_token == r_token));
    r_end(rc, !rc, 0);r_check(result.verdict == in->upstream && result.source_token == r_token, "WAITS_RESULT");
    pgwt_a_sink sink = {r_output, r_item};r_begin("replay");rc = pgwt_life_replay(life, &sink);r_end(rc, !rc, 0);
    for (size_t i = 0; i < nw; ++i) {
        pgwt_life_query q = {windows[i], wake, "route", i};pgwt_a_json json = {r_output, r_json};
        r_begin("query");rc = pgwt_life_project(life, &q, &waits, &json);fputc('\n', r_output);r_end(rc, !rc, 0);
        r_begin("range");rc = pgwt_life_replay_range(life, windows[i], &sink);
        r_end(rc, !rc, windows[i].valid && windows[i].l < windows[i].r ? 0 : -4);
    }
    pgwt_a_sink catalog = {r_output, r_catalog};r_begin("catalog");
    rc = pgwt_life_replay_range(life, (pgwt_a_window){true, 0, UINT64_MAX}, &catalog);r_end(rc, !rc, 0);
}
static void r_one_life(const pgwt_life_config *config, pgwt_waits_input in,
                        const pgwt_stream_record *records, size_t count,
                        const pgwt_a_window *windows, size_t nw, pgwt_a_wake wake, bool resume)
{
    r_cursor c = {records, count, 0};pgwt_waits_cursor cursor = {&c, r_rewind, r_next};
    pgwt_life_cut cut = {in.stop, in.exit_stamp.present && in.exit_stamp.value < in.stop ? in.exit_stamp.value : in.stop,
                        {false, 0}, {false, 0}, in.exit_stamp, !resume};
    if (resume) { cut.Sc = (pgwt_waits_optional){true, cut.W}; }
    pgwt_life *opened = NULL, *built = NULL;r_begin("open");
    int rc = pgwt_life_open(config, &in, &opened);r_end(rc, opened != NULL, 0);r_check(opened != NULL, "OPEN_PUBLICATION");r_inspect(opened);
    r_begin("rebuild");rc = pgwt_life_rebuild(opened, &cursor, &cut, &built);
    r_end(rc, built != NULL, 0);r_check(built != NULL, "REBUILD_PUBLICATION");r_inspect(built);
    r_responses(built, &in, windows, nw, wake);
    if (resume) {
        r_cursor no_delta = {NULL, 0, 0};pgwt_waits_cursor delta = {&no_delta, r_rewind, r_next};
        pgwt_life *continued = NULL, *rebuilt = NULL;pgwt_life_step step = PGWT_LIFE_NEEDS_BATCH;
        /* Existing P6's no-delta sharing witness, followed by public B. */
        cut.Sc = (pgwt_waits_optional){true, cut.W};r_begin("continuation");
        rc = pgwt_life_resume(built, &delta, &cut, &continued, &step);
        fprintf(r_output, "STEP %u\n", (unsigned)step);r_end(rc, continued != NULL, 0);
        r_check(step == PGWT_LIFE_READY && continued, "RESUME_ADMITTED");r_inspect(continued);
        r_responses(continued, &in, windows, nw, wake);
        r_begin("rebuild-after-resume");rc = pgwt_life_rebuild(continued, &cursor, &cut, &rebuilt);
        r_end(rc, rebuilt != NULL, 0);r_check(rebuilt != NULL, "POST_RESUME_REBUILD");r_inspect(rebuilt);
        r_responses(rebuilt, &in, windows, nw, wake);
        r_begin("close-rebuilt");rc = pgwt_life_close(rebuilt);r_end(rc, false, 0);
        r_begin("close-continuation");rc = pgwt_life_close(continued);r_end(rc, false, 0);
    }
    r_begin("close-built");rc = pgwt_life_close(built);r_end(rc, false, 0);
    r_begin("close-opened");rc = pgwt_life_close(opened);r_end(rc, false, 0);
}
static uint64_t r_get64(const unsigned char *p)
{ uint64_t value = 0;for (unsigned i = 0; i < 8; ++i) { value |= (uint64_t)p[i] << (8*i); }return value; }
static void r_read(FILE *f, void *p, size_t n)
{ r_check(fread(p, 1, n, f) == n, "TRANSPORT_READ"); }
int main(int argc, char **argv)
{
    if (argc != 6) { return 2; }
    r_output = fopen(argv[3], "w");r_metrics = fopen(argv[4], "w");
    if (!r_output || !r_metrics) { return 2; }
    p6_account account = {0, 0, UINT64_C(1073741824)};
    pgwt_life_config config = {{&account, r_alloc, r_release}, argv[5], 65536, 8};
    if (!strcmp(argv[1], "sparse")) {
        uint64_t offset = 0;int rc = pgwt_life_sparse_check(&config, &offset);
        fprintf(r_metrics, "PROBE sparse execution=%d offset=%" PRIu64 " used=%" PRIu64 "\n", rc, offset, account.used);
        r_check(!rc && offset == UINT64_C(4295032832) && !account.used, "SPARSE_PROBE");
    } else if (!strcmp(argv[1], "diagnostic")) {
        r_check(!r_diagnostic(&config) && !account.used, "DIAGNOSTIC_PROBES");
    } else if (!strcmp(argv[1], "run")) {
        FILE *input = fopen(argv[2], "rb");if (!input) { return 2; }
        unsigned char header[42];
        while (fread(header, 1, 1, input) == 1) {
            r_read(input, header+1, sizeof(header)-1);
            uint64_t errors = r_get64(header+2), length = r_get64(header+10), nw = r_get64(header+18);
            r_case = r_get64(header+26);uint64_t flags = r_get64(header+34);
            r_check(header[0] <= 2 && header[1] <= 1 && length <= SIZE_MAX && nw && nw < 64, "TRANSPORT_HEADER");
            pgwt_a_window windows[64];
            for (uint64_t i = 0; i < nw; ++i) {
                unsigned char w[17];r_read(input, w, sizeof(w));windows[i] = (pgwt_a_window){w[0] != 0, r_get64(w+1), r_get64(w+9)};
            }
            unsigned char *bytes = malloc(length ? (size_t)length : 1);r_check(bytes != NULL, "TRANSPORT_ALLOCATION");
            r_read(input, bytes, (size_t)length);pgwt_stream_result stream;
            int rc = pgwt_stream_validate(bytes, (size_t)length,
                (pgwt_stream_writer){(pgwt_stream_close)header[0], header[1] != 0, errors}, &stream);
            r_check(!rc, "STREAM_EXECUTION");r_token = &stream;
            fprintf(r_output, "CASE %" PRIu64 " %u %zu\n", r_case, (unsigned)stream.reason, stream.lifetime_count);
            fprintf(r_metrics, "CASE %" PRIu64 " %u %zu\n", r_case, (unsigned)stream.reason, stream.lifetime_count);
            r_cursor run = {stream.run_records, stream.run_record_count, 0};pgwt_waits_cursor cursor = {&run, r_rewind, r_next};
            pgwt_a_wake wake = {"absent", {false, 0}, false};
            uint64_t stop = 0;
            for (size_t i = 0; i < stream.run_record_count; ++i) {
                if (stream.run_records[i].kind == 78) { stop = stream.run_records[i].ts; }
            }
            if (stream.reason == PGWT_STREAM_VALID) { r_check(!pgwt_accounting_wake(&cursor, &config.memory, &wake), "WAKE_EXECUTION"); }
            size_t lives = stream.reason == PGWT_STREAM_VALID ? stream.lifetime_count : 0;
            for (size_t i = 0; i < (lives ? lives : 1); ++i) {
                r_lifetime = i;
                const pgwt_stream_lifetime *sl = lives ? &stream.lifetimes[i] : NULL;
                pgwt_waits_input in = {stream.reason, r_token, sl != NULL || (flags & 2) != 0,
                    sl ? sl->pid : 7, sl ? sl->lifetime_index : 0, stop, {sl && sl->has_exit, sl ? sl->exit_stamp : 0}};
                fprintf(r_metrics, "LIFETIME %" PRIu64 " %u %zu\n", r_lifetime, (unsigned)(in.upstream == PGWT_STREAM_VALID && in.has_lifetime), sl ? sl->observation_count : 0);
                r_one_life(&config, in, sl ? sl->observations : NULL, sl ? sl->observation_count : 0,
                           windows, (size_t)nw, wake, (flags & 1) != 0);
            }
            pgwt_stream_result_free(&stream);free(bytes);r_check(!account.used, "ACCOUNTANT_BALANCED");
        }
        r_check(!ferror(input), "TRANSPORT_EOF");fclose(input);
    } else { return 2; }
    for (unsigned i = 0; i < 32; ++i) { r_check(!r_sorts[i].handle, "SORT_RECONCILIATION"); }
    r_check(!account.used && !ferror(r_output) && !ferror(r_metrics), "CLEAN_RETURN");
    if (fclose(r_output) || fclose(r_metrics)) { return 2; }
    return 0;
}
#endif
