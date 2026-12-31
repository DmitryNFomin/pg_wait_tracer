/* Replay-only scratch policy. Frozen D3 arithmetic; no product policy selection. */
#ifndef PGWT_REPLAY_SCRATCH_POLICY_H
#define PGWT_REPLAY_SCRATCH_POLICY_H
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <inttypes.h>
#include <string.h>

#ifndef PGWT_P6_EXTERNAL_BUILD
#define PGWT_P6_EXTERNAL_BUILD 0
#endif

typedef struct {
    uint64_t raw, records, largest, allowance;
    uint64_t build, retained, W, indexes, A, COW, projection, provenance, stage;
    uint64_t whole, need, buffer, fan_in;
    bool declared, whole_valid, need_valid;
    unsigned term_valid;
    const char *verdict;
} scratch_plan;

static inline bool scratch_add(uint64_t a, uint64_t b, uint64_t *out)
{
    if (b > UINT64_MAX - a) return false;
    *out = a + b;
    return true;
}
static inline bool scratch_mul(uint64_t a, uint64_t b, uint64_t *out)
{
    if (a && b > UINT64_MAX / a) return false;
    *out = a * b;
    return true;
}
static inline uint64_t scratch_max(uint64_t a, uint64_t b) { return a > b ? a : b; }
static inline const char *scratch_scope(const scratch_plan *p)
{ return p->declared ? "WHOLE_RUN_ESTIMATE" : "BUILD_STAGE_MINIMUM"; }

static inline scratch_plan scratch_policy(uint64_t raw, bool declared, uint64_t largest, uint64_t allowance)
{
    scratch_plan p;
    memset(&p, 0, sizeof(p));
    p.raw = raw;p.allowance = allowance;p.declared = declared;
    /* Division first: raw+63 itself need not be representable. The checked
     * sum is at most UINT64_MAX/64+1 and therefore always representable. */
    if (!scratch_add(raw / 64, raw % 64 != 0, &p.records)) {
        p.verdict = "ESTIMATE_OVERFLOW";return p;
    }
    p.largest = declared ? largest : p.records;
    p.verdict = "ADMISSIBLE";
    bool build_ok = scratch_mul(224, p.records, &p.build);
    bool retained_ok = scratch_mul(104, p.records, &p.retained);
    bool w_ok = scratch_mul(936, p.largest, &p.W);
    bool indexes_ok = scratch_mul(5376, p.largest, &p.indexes);
    bool a_ok = scratch_mul(4680, p.largest, &p.A);
    bool cow_ok = scratch_mul(6720, p.largest, &p.COW);
    bool projection_ok = scratch_mul(6720, p.largest, &p.projection);
    bool provenance_ok = scratch_mul(160, p.largest, &p.provenance);
    uint64_t maximum = scratch_max(scratch_max(p.W, p.indexes), scratch_max(p.A, scratch_max(p.COW, p.projection)));
    bool stage_ok = w_ok && indexes_ok && a_ok && cow_ok && projection_ok && provenance_ok &&
        scratch_add(maximum, p.provenance, &p.stage);
    p.term_valid = (build_ok ? 1u : 0u) | (retained_ok ? 2u : 0u) | (w_ok ? 4u : 0u) |
        (indexes_ok ? 8u : 0u) | (a_ok ? 16u : 0u) | (cow_ok ? 32u : 0u) |
        (projection_ok ? 64u : 0u) | (provenance_ok ? 128u : 0u) | (stage_ok ? 256u : 0u);
    uint64_t retained_stage = 0;
    p.whole_valid = build_ok && retained_ok && stage_ok &&
        scratch_add(p.retained, p.stage, &retained_stage) &&
        scratch_add(UINT64_C(67108864), scratch_max(p.build, retained_stage), &p.whole);
    if (declared) {
        p.need_valid = p.whole_valid;
        if (p.need_valid) p.need = p.whole;
    } else p.need_valid = build_ok && scratch_add(UINT64_C(67108864), p.build, &p.need);
    if (!p.need_valid) p.verdict = "ESTIMATE_OVERFLOW";
    p.buffer = 65536;p.fan_in = 8;
#if PGWT_P6_EXTERNAL_BUILD
    /* Subtract only after the minimum check. No operation depends on allowance+constant. */
    if (allowance < UINT64_C(17170432)) p.verdict = "ALLOWANCE_TOO_SMALL";
    else {
        uint64_t q = (allowance - UINT64_C(16777216)) / 96;
        if (q > UINT64_C(16777216)) q = UINT64_C(16777216);
        p.buffer = 4096;
        while (p.buffer <= q / 2) {
            if (!scratch_mul(p.buffer, 2, &p.buffer)) { p.verdict = "ESTIMATE_OVERFLOW";return p; }
        }
        p.fan_in = 16;
    }
#endif
    return p;
}

/* The canonical receipt is also the execution acknowledgement. Failed whole-run
 * arithmetic is explicitly unavailable, never represented by saturation. */
static inline void scratch_receipt(const scratch_plan *p, char *out, size_t capacity)
{
    char largest[32], whole[32], need[32], terms[9][32];
    const uint64_t values[9] = {p->build, p->retained, p->W, p->indexes, p->A, p->COW, p->projection, p->provenance, p->stage};
    for (unsigned i = 0; i < 9; ++i) {
        if (p->term_valid & (1u << i)) (void)snprintf(terms[i], sizeof(terms[i]), "%" PRIu64, values[i]);
        else (void)snprintf(terms[i], sizeof(terms[i]), "ESTIMATE_OVERFLOW");
    }
    if (p->declared) (void)snprintf(largest, sizeof(largest), "%" PRIu64, p->largest);
    else (void)snprintf(largest, sizeof(largest), "undeclared");
    if (p->whole_valid) (void)snprintf(whole, sizeof(whole), "%" PRIu64, p->whole);
    else (void)snprintf(whole, sizeof(whole), "ESTIMATE_OVERFLOW");
    if (p->need_valid) (void)snprintf(need, sizeof(need), "%" PRIu64, p->need);
    else (void)snprintf(need, sizeof(need), "ESTIMATE_OVERFLOW");
    (void)snprintf(out, capacity,
        "policy=D3 raw_bytes=%" PRIu64 " N=%" PRIu64 " L=%" PRIu64
        " M=67108864 build=%s retained=%s W=%s indexes=%s A=%s COW=%s projection=%s provenance=%s stage=%s"
        " estimate_unit=total_raw_slots+largest_lifetime_records declared_largest_lifetime=%s"
        " declaration_source=%s scratch_scope=%s scratch_need=%s whole_run_estimate=%s"
        " whole_run_status=%s information_only=%u used_for_admission=%u macro=%u allowance=%" PRIu64
        " lifetime_buffer=%" PRIu64 " fan_in=%" PRIu64 " verdict=%s input_reads=0",
        p->raw, p->records, p->largest, terms[0], terms[1], terms[2], terms[3], terms[4], terms[5], terms[6], terms[7], terms[8], largest, p->declared ? "SUPPLIED" : "NONE",
        scratch_scope(p), need, whole, p->whole_valid ? "AVAILABLE" : "ESTIMATE_OVERFLOW",
        p->declared ? 0u : 1u, p->declared ? 1u : 0u, (unsigned)PGWT_P6_EXTERNAL_BUILD,
        p->allowance, p->buffer, p->fan_in, p->verdict);
}
#endif
