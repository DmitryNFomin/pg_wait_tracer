"""Source identities used by H's inventory and G1's executable verifier.

The scanner preserves offsets while removing comments, strings and directives.
It identifies definitions, never declarations, macro bodies or comment anchors.
LLVM coverage supplies the execution evidence; this scanner cannot invent it.
"""
import re


def supplementary_faults():
    """G1's additional algorithm faults; witnesses use existing P3 answers."""
    return (
        ('heap-retain-expired', 7,
         'while (p->heap.n && !s[h[0]].active) {',
         'while (p->heap.n && !s[h[0]].active && (pgwt_a_mutant_reached(),0)) {'),
        ('heap-reverse-priority', 7,
         'if (h[parent]<=value) break;',
         'if ((pgwt_a_mutant_reached(),h[parent]>=value)) break;'),
        ('multiplicity-decrement', 33,
         'if (!*n) return -4;--*n;',
         'if (!*n) return -4;pgwt_a_mutant_reached();'),
    )


def executable_text(source):
    pattern = r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|^[ \t]*\#(?:[^\n]*\\\n)*[^\n]*'
    return re.sub(pattern, lambda m: ''.join('\n' if c == '\n' else ' ' for c in m[0]),
                  source, flags=re.M)


def definitions(source):
    clean = executable_text(source)
    result = {}
    depth = 0
    boundary = 0
    current = None
    for at, character in enumerate(clean):
        if character == '{':
            if depth == 0:
                signature = clean[boundary:at]
                match = re.search(r'\b([A-Za-z_]\w*)\s*\([^;{}]*\)\s*$', signature)
                if match:
                    name = match[1]
                    current = dict(name=name, start=boundary + match.start(), body=at,
                                   body_line=source.count('\n', 0, at) + 1)
            depth += 1
        elif character == '}':
            depth -= 1
            if depth == 0:
                if current is not None:
                    current.update(end=at + 1, end_line=source.count('\n', 0, at) + 1)
                    result.setdefault(current['name'], []).append(current)
                    current = None
                boundary = at + 1
        elif character == ';' and depth == 0:
            boundary = at + 1
    return result


def authority(source, offset):
    found = [row['name'] for rows in definitions(source).values() for row in rows
             if row['body'] <= offset < row['end']]
    return found[0] if len(found) == 1 else None


def segment_counts(segments):
    counts = {}
    for index, segment in enumerate(segments):
        line, _, count, has_count, _, gap = segment
        if not has_count or gap:
            continue
        end = segments[index+1] if index+1 < len(segments) else segment
        last = end[0] - (end[1] == 1 and end[0] > line)
        for covered in range(line, last+1):
            counts[covered] = max(counts.get(covered, 0), count)
    return counts


def function_coverage(source, counts):
    code = executable_text(source)
    result = {}
    functions = definitions(source)
    line_owners = {}
    for rows in functions.values():
        for row in rows:
            start_line = source.count('\n', 0, row['start']) + 1
            for line in range(start_line, row['end_line'] + 1):
                line_owners.setdefault(line, set()).add(row['start'])
    for name, rows in functions.items():
        proofs = []
        for row in rows:
            # Clip off the signature and braces; a hit on a wrapper's call or
            # the declaration itself is not a hit on this authority's body.
            body = code[row['body']+1:row['end']-1]
            first = code.count('\n', 0, row['body']+1) + 1
            for offset, line in enumerate(body.splitlines()):
                number = first + offset
                # A line counter cannot distinguish two function bodies on
                # the same physical line. A wrapper's hit must never certify
                # an uncalled authority placed beside it.
                if line.strip(' \t{};') and counts.get(number, 0) > 0 and \
                        line_owners.get(number) == {row['start']}:
                    proofs.append(dict(line=number, count=counts[number]))
        result[name] = dict(definitions=len(rows), executable_body_lines=proofs)
    return result


def require_shared(source, coverage, shared, deleted, symbols):
    definitions_by_name = definitions(source)
    for name in shared:
        if len(definitions_by_name.get(name, [])) != 1:
            raise AssertionError('SHARED_AUTHORITY_DEFINITION ' + name)
        if not coverage.get(name, {}).get('executable_body_lines'):
            raise AssertionError('EXTERNAL_AUTHORITY_COVERAGE ' + name)
    for name in deleted:
        if name in definitions_by_name:
            raise AssertionError('DELETED_SOURCE_DEFINITION ' + name)
        if name in symbols or '_' + name in symbols:
            raise AssertionError('DELETED_OBJECT_SYMBOL ' + name)


DELETED = {
    'W': dict(x_maximum='index_maximum', x_query='query', x_any='conflict',
              x_ineligible='ineligible', x_relations='relations', x_lower='lower_stamp',
              x_match_calls='identify_calls', x_anchor='anchor anchor_sources', x_stores='stores source_events',
              x_ownership='ownership', x_episodes='episodes', x_base_sources='base_sources',
              x_call_sources='call_sources', x_store_sources='store_sources',
              x_store_observation='store_observation', x_emit='emit'),
    'A': dict(ae_union='union_intervals', ae_inside='inside', ae_intersects='masked',
              ae_raw_input='read_raw', ae_observation='observation', ae_raw_supports='raw_supports',
              ae_snapshot='add_snapshot', ae_snapshots='collect_snapshots', ae_event_add='add_event',
              ae_endpoints='endpoints', ae_events='collect_events', ae_output_supports='output_supports',
              ae_heap_push='heap_add', ae_heap_clean='heap_clean', ae_sweep='sweep', ae_tail='output_tail'),
}


W_OWNERS = {
    'W1a': 'lower_stamp call barrier candidate match identify_calls less append evaluate_control x_build_index',
    'W1b': 'query index_maximum ineligible eligible',
    'W2a': 'read_stamp anchor anchor_sources stores source_events',
    'W2b': 'transparent triple episodes',
    'W3a': 'overlap support_conflicts conflict relations ownership select_source base_sources call_sources store_sources call_observation',
    'W3b': 'emit store_observation',
}
A_OWNERS = {
    'A1a': 'lo inside evidence read_raw union_intervals pgwt_accounting_prepare',
    'A1b': 'raw_supports raw_start_cmp',
    'A1c': 'observation pgwt_accounting_retained_observation',
    'A2a': 'add_snapshot collect_snapshots',
    'A2b': 'endpoints add_event collect_events',
    'A3a': 'heap_add heap_clean multiplicity',
    'A3b': 'add arithmetic find_pair sweep',
    'A4a': 'masked output_supports',
    'A4b': 'rowcmp prepare_inner output_tail',
}
LANDING = ['G1', *W_OWNERS, *A_OWNERS, 'L', 'R', 'D', 'T', 'E1', 'E2']
SHARED = {
    'W1a': 'lower_stamp match identify_calls less',
    'W1b': 'index_maximum query ineligible eligible',
    'W2a': 'read_stamp anchor anchor_sources stores source_events',
    'W2b': 'transparent triple episodes',
    'W3a': 'overlap support_conflicts conflict relations ownership select_source base_sources call_sources store_sources call_observation',
    'W3b': 'emit store_observation',
    'A1a': 'lo inside evidence seqcmp union_intervals read_raw',
    'A1b': 'raw_start_cmp raw_supports', 'A1c': 'observation',
    'A2a': 'add_snapshot collect_snapshots', 'A2b': 'add_event endpoints collect_events',
    'A3a': 'heap_add heap_clean multiplicity', 'A3b': 'add arithmetic find_pair sweep',
    'A4a': 'masked output_supports', 'A4b': 'unique_rows rowcmp prepare_inner output_tail',
}
RETIRED = {
    'W1a': 'x_lower x_match_calls', 'W1b': 'x_maximum x_query x_ineligible',
    'W2a': 'x_anchor x_stores', 'W2b': 'x_episodes',
    'W3a': 'x_any x_relations x_ownership x_base_sources x_call_sources x_store_sources',
    'W3b': 'x_store_observation x_emit',
    'A1a': 'ae_union ae_inside ae_raw_input', 'A1b': 'ae_raw_supports', 'A1c': 'ae_observation',
    'A2a': 'ae_snapshot ae_snapshots', 'A2b': 'ae_event_add ae_endpoints ae_events',
    'A3a': 'ae_heap_push ae_heap_clean', 'A3b': 'ae_sweep',
    'A4a': 'ae_intersects ae_output_supports', 'A4b': 'ae_tail',
}
CONSUMERS = set('pgwt_accounting_wake catalogs contribution accumulate triple scheduler render_life query_inner pgwt_accounting_query'.split())


def final_owner(family, functions, recipe):
    owners = W_OWNERS if family == 'W' else A_OWNERS
    candidates = [owner for owner, names in owners.items() if set(names.split()) & set(functions)]
    if family == 'A':
        if recipe in ('M42.terminal-pre1', 'M48.first', 'M48.last'):
            candidates.append('A2a')
        if recipe == 'M71.thread-hits-as-waits':
            candidates.append('A1c')
    if candidates:
        return max(candidates, key=LANDING.index)
    if family == 'A' and functions and set(functions) <= CONSUMERS:
        return 'G1'
    raise AssertionError('OWNER_NO_FUNCTION_SCOPE ' + family + ':' + recipe + ' ' + repr(functions))
