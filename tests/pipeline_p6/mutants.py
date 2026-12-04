"""Implemented text-edit controls; full contract/frontier inventory is pending."""


def counter_decision(name, measurements, gate, intended, *, executed, reached,
                     numerical_equal, expected_witness, actual_witness):
    if not executed or not reached or expected_witness != actual_witness or not numerical_equal:
        raise ValueError(name + ' not a kill: execution, reach, witness or complete numerical object')
    try:
        gate(measurements)
    except AssertionError as error:
        if not str(error).startswith(intended):
            raise ValueError(name + ' not a kill: unrelated assertion ' + str(error)) from error
        return name + ' KILLED assertion=' + intended
    raise AssertionError(name + ' SURVIVED')


def semantic_decision(name, intended, *, executed, reached, expected_witness,
                      actual_witness, baseline_equal, different, intended_difference):
    if not executed or not reached or expected_witness != actual_witness or not baseline_equal:
        raise ValueError(name + ' not a kill: execution, reach, witness or baseline')
    if not different:
        raise AssertionError(name + ' SURVIVED')
    if not intended_difference:
        raise ValueError(name + ' not a kill: unrelated difference')
    return name + ' KILLED assertion=' + intended

FULL_SCAN_RANGE = {
    'name': 'PRODUCT-full-scan-range-cursor',
    'witness': 'fixed-calls-window-100k-1M',
    'assertion': 'WINDOW_VISITS',
    'before': '''    range_cursor state;
    memset(&state, 0, sizeof(state));
    state.tape = life_accounting(life);
    state.window = q->window;
    state.b = life->waits->cut.b;
    pgwt_a_cursor cursor = {&state, range_rewind, range_next};''',
    'after': '''    tape_cursor state = {.tape = life_accounting(life), .numerical = true};
    pgwt_a_cursor cursor = {&state, tape_rewind, tape_next};''',
}

FULL_HISTORY_SUMMARY = {
    'name': 'PRODUCT-full-history-cumulative-summary-refresh',
    'witness': 'fixed-calls-live-100k-1M',
    'assertion': 'LIVE_SUMMARY',
    'before': '    if (q->window.r == W) {',
    'after': '    if (false && q->window.r == W) {',
}

WHOLE_PREFIX = {
    'name': 'PRODUCT-whole-prefix-replay',
    'edits': [
        ('#define LIFE_NOTES 25u', '''#define LIFE_NOTES 25u
static int repeated_emit(void *ctx, pgwt_waits_action action, const pgwt_waits_observation *observation)
{
    (void)ctx;
    (void)action;
    (void)observation;
    return 0;
}'''),
        ('''    pgwt_waits_memory memory = trusted->config.memory;
    life_raw *records = NULL;''', '''    pgwt_waits_memory memory = trusted->config.memory;
    pgwt_waits_cursor whole = {(pgwt_waits_machine *)trusted, raw_rewind, raw_next};
    pgwt_waits_result repeated;
    pgwt_waits_sink discarded = {NULL, repeated_emit};
    LTRY(pgwt_waits_evaluate(&trusted->input, &whole, &memory, &discarded, &repeated));
    life_raw *records = NULL;'''),
    ],
}

RESIDENT_INDEX = {
    'name': 'PRODUCT-lifetime-sized-resident-index',
    'edits': [
        ('    uint64_t hook4_count;', '    uint64_t hook4_count;\n    uint64_t *resident_index;'),
        ('    if (!rc) rc = file_flush(&m->sequence);\n    m->observations.sealed = false;',
         '''    if (!rc) rc = file_flush(&m->sequence);
    if (!rc && m->raw_count > SIZE_MAX / sizeof(*m->resident_index)) rc = -4;
    if (!rc && m->raw_count) rc = lalloc(c->memory, (size_t)m->raw_count * sizeof(*m->resident_index), (void **)&m->resident_index);
    for (uint64_t index = 0; !rc && index < m->raw_count; ++index) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        m->resident_index[index] = index;
    }
    m->observations.sealed = false;'''),
        ('    if (m->scratch_path) memory.release(memory.ctx, m->scratch_path, m->scratch_bytes);',
         '''    if (m->resident_index) memory.release(memory.ctx, m->resident_index, (size_t)m->raw_count * sizeof(*m->resident_index));
    if (m->scratch_path) memory.release(memory.ctx, m->scratch_path, m->scratch_bytes);'''),
    ],
}

LOST_ANCHOR = {
    'name': 'PRODUCT-lost-anchor-link',
    'before': '    return linked_supports(t, false, raw.ordinal, refs);',
    'after': '    pgwt_a_mutant_reached();\n    return 0;',
}

FORCED_ORDINARY_B = {
    'name': 'PRODUCT-forced-ordinary-B',
    'before': '    bool accounting_changed = !eof || trusted->accounting.cow_active || horizon_moving;',
    'after': '''    if (!eof && record.kind == 20 && record.seq == 2) return life_batch("CONTROL_forced_ordinary_B");
    bool accounting_changed = !eof || trusted->accounting.cow_active || horizon_moving;''',
}

FULL_COMPARISON = {
    'name': 'PRODUCT-full-history-append-comparison',
    'before': '    if (!audit && shared_comparison_context(trusted,candidate)) {',
    'after': '    if (false && !audit && shared_comparison_context(trusted,candidate)) {',
}

FULL_REPLAY_RESCAN = {
    'name': 'CONTROL-full-replay-rescan',
    'before': '''    tape_cursor state = {.tape = life_accounting(life)};
    LTRY(tape_rewind(&state));''',
    'after': '''    tape_cursor repeated = {.tape = life_accounting(life)};
    LTRY(tape_rewind(&repeated));
    for (;;) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        pgwt_a_item ignored;bool done;
        LTRY(tape_next(&repeated, &ignored, &done));
        if (done) break;
    }
    pgwt_a_mutant_reached();
    tape_cursor state = {.tape = life_accounting(life)};
    LTRY(tape_rewind(&state));''',
}

FULL_AUDIT_RESCAN = {
    'name': 'CONTROL-full-audit-rescan',
    'before': '    return life_compare_inner(trusted, candidate, out, true);',
    'after': '''    LTRY(life_compare_inner(trusted, candidate, out, true));
    pgwt_a_mutant_reached();
    return life_compare_inner(trusted, candidate, out, true);''',
}

NEAREST_FAILURE = {
    'name': 'PRODUCT-nearest-failure-match',
    'before': '        if (rewrite && group->users==1) LTRY(invalidate_failure_call(m,group));',
    'after': '        if (rewrite && group->users==1) { pgwt_a_mutant_reached();if (false) LTRY(invalidate_failure_call(m,group)); }',
}

LOST_SC = {
    'name': 'PRODUCT-lost-Sc-advance',
    'before': '    LTRY(life_advance_split(life, &trusted->waits->cut, UINT64_MAX));',
    'after': '    pgwt_a_mutant_reached();if (false) LTRY(life_advance_split(life, &trusted->waits->cut, UINT64_MAX));',
}


NULL_WAITS_SINK = {
    'name': 'PRODUCT-observation-traversal-null-waits-sink',
    'edits': [
        ('#define LIFE_NOTES 25u', '''#define LIFE_NOTES 25u
static int discarded_observation(void *ctx,pgwt_waits_action action,const pgwt_waits_observation *o)
{ (void)ctx;(void)action;(void)o;return 0; }'''),
        ('''    /* Logical state is immutable; only bounded file caches/cursor scratch move. */''',
         '''    if (!sink) {
        pgwt_waits_sink discarded={NULL,discarded_observation};
        return pgwt_waits_machine_project(machine,&discarded,result);
    }
    /* Logical state is immutable; only bounded file caches/cursor scratch move. */'''),
    ],
}


WRONG_F_COUNT = {
    'name': 'PRODUCT-wrong-F-count-finality',
    'before': '        item->raw_ordinal.present = closed || (cut->h.present && item->value.count.stamp < cut->h.value);',
    'after': '''        item->raw_ordinal.present = closed || (cut->h.present && item->value.count.stamp <= cut->h.value);
        if (!closed && cut->h.present && item->value.count.stamp==cut->h.value) pgwt_a_mutant_reached();''',
}

EMPTY_MASK_WINDOW = {
    'name': 'CONTROL-B1-empty-mask-window',
    'before': '    if (!root || (!touching && window.l >= window.r)) return 0;',
    'after': '''    if (!root) return 0;
    if (!touching && window.l == window.r) pgwt_a_mutant_reached();''',
}

VIRTUAL_EQUALITY = {
    'name': 'CONTROL-B2-virtual-equality',
    'before': '        bool durable = !t->cow_virtual || !(old.value & COW_BASE);',
    'after': '''        bool durable = true;
        if (t->cow_virtual && (old.value & COW_BASE)) pgwt_a_mutant_reached();''',
}

STALE_FRAGMENT_SUMMARY = {
    'name': 'CONTROL-B3-stale-fragment-summary',
    'before': '        start = trusted->waits->open_store_start.value;',
    'after': '        pgwt_a_mutant_reached();',
}

FORCED_EXIT_B = {
    'name': 'CONTROL-forced-exit-B',
    'before': '    const pgwt_life_cut *old = &trusted->waits->cut;',
    'after': '''    const pgwt_life_cut *old = &trusted->waits->cut;
    if (!option_equal(cut->exit_stamp, old->exit_stamp)) {
        pgwt_a_mutant_reached();return life_batch("CONTROL_forced_exit_B");
    }''',
}

APPEND_FRAGMENT_LOOP = {
    'name': 'CONTROL-append-write-fragments',
    'edits': [
        ('''    if (f->cached && f->position >= f->page &&
        f->position - f->page <= f->buffer_bytes &&''',
         '''    if (false && f->cached && f->position >= f->page &&
        f->position - f->page <= f->buffer_bytes &&'''),
        ('''    const unsigned char *in = p;
    while (n) {
        PGWT_LIFE_WORK(L_CONTROL, 1);''',
         '''    const unsigned char *in = p;
    while (n) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        pgwt_a_mutant_reached();'''),
    ],
}

RAW_AUDIT_RESCAN = {
    'name': 'CONTROL-horizon-quadratic-raw-audit',
    'before': '    return life_compare_inner(trusted, candidate, out, true);',
    'after': '''    for (uint64_t i = 0; i < candidate->waits->raw_count; ++i) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        pgwt_life_comparison ignored = {true, true, {false, 0}};
        LTRY(compare_raw((pgwt_life *)trusted, (pgwt_life *)candidate, &ignored));
    }
    pgwt_a_mutant_reached();
    return life_compare_inner(trusted, candidate, out, true);''',
}

LINEAR_HORIZON_LOOKUP = {
    'name':'CONTROL-linear-horizon-pair-lookup',
    'before':'''    *found = false;
    while (begin < end) {
        PGWT_LIFE_WORK(L_CONTROL, 1);
        uint64_t mid = begin + (end - begin) / 2;
        pgwt_a_item item;
        LTRY(tape_item(t, PGWT_A_SNAPSHOT, mid, &item));
        uint64_t ip = item.value.snapshot.p, is = item.value.snapshot.s;
        if (ip == p && is == s) {
            *found = true;
            return 0;
        }
        if (ip < p || (ip == p && is < s)) begin = mid + 1;
        else end = mid;
    }
    return 0;''',
    'after':'''    *found = false;
    for (uint64_t at=begin;at<end;++at) {
        PGWT_LIFE_WORK(L_CONTROL,1);pgwt_a_mutant_reached();
        pgwt_a_item item;LTRY(tape_item(t,PGWT_A_SNAPSHOT,at,&item));
        if (item.value.snapshot.p==p && item.value.snapshot.s==s) { *found=true;break; }
    }
    return 0;''',
}
