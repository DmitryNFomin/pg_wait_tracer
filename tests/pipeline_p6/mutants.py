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
    'after': '''    tape_cursor state = {life_accounting(life), 0, 0, true};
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
