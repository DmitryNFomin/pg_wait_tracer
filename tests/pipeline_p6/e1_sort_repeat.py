#!/usr/bin/env python3
"""Repeat a real external COW key sort; use the native inventory checker."""
import argparse
import json
from pathlib import Path
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline_p6 import external_life_build as native


def repeated_source(source):
    start = source.index('static int lb_cow_tree(')
    end = source.index('\nint pgwt_life_build_cow(', start)
    body = source[start:end]
    edits = (
        ('    pgwt_sort *input = NULL, *output = NULL;',
         '    pgwt_sort *input = NULL, *output = NULL, *repeat = NULL;'),
        ('    rc = lb_open(env, sizeof(pgwt_lb_node), lb_node_order, &input);',
         '    rc = lb_open(env, sizeof(pgwt_lb_node), lb_node_order, &input);\n'
         '    if (!rc && tree == 1) rc = lb_open(env, sizeof(pgwt_lb_node), lb_node_order, &repeat);'),
        ('        if (!rc) rc = pgwt_sort_push(input, &w->node);',
         '        if (!rc) rc = pgwt_sort_push(input, &w->node);\n'
         '        if (!rc && repeat) rc = pgwt_sort_push(repeat, &w->node);'),
        ('    PGWT_LB_FAMILY(env, "key", tree, count, 1);',
         '    if (!rc && repeat) rc = pgwt_sort_finish(repeat);\n'
         '    rc = lb_close(&repeat, rc);\n'
         '    PGWT_LB_FAMILY(env, "key", tree, count, 1);'),
    )
    for before, after in edits:
        native.require(body.count(before) == 1, 'E1_SORT_REPEAT unique anchor ' + before)
        body = body.replace(before, after)
    return source[:start] + body + source[end:]


def measurement(binary, scratch, records):
    output = native.execute(binary, scratch, '--measure', 3, records, 4096, 2, 'none', 1, echo=False)
    parsed = native.MEMORY.parse(output)
    native.require(len(parsed['rebuilds']) == 1, 'E1_SORT_REPEAT measurement cardinality')
    row = parsed['rebuilds'][0]
    native.require(row['valid'] and row['execution'] == 0 and row['entry'] == row['return_used'] == 17
                   and not any(row['libc']), 'E1_SORT_REPEAT measurement execution')
    row['families'] = [json.loads(line.split(' ', 1)[1]) for line in output.splitlines()
                       if line.startswith('FAMILY ')]
    row['config'] = (3, 4096, 2, 'none', 1)
    return row


def inventory(row):
    return [(sort['width'], sort['records']) for sort in row['external']]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--records', type=int, default=80)
    parser.add_argument('--seed', type=int, default=202612026)
    parser.add_argument('--histories', type=int, default=8)
    args = parser.parse_args()
    native.require(args.records > 0 and args.histories > 0, 'E1_SORT_REPEAT positive populations')
    with tempfile.TemporaryDirectory(prefix='e1-sort-repeat-') as name:
        work = Path(name)
        scratch = work / 'scratch'
        scratch.mkdir()
        binary, reuse = native.build(work)
        clean = measurement(binary, scratch, args.records)
        native.validate_inventory(clean)
        before = native.identity(binary, work, args.seed, args.histories, 1)
        print('E1_SORT_REPEAT clean_inventory=' + json.dumps(inventory(clean)), flush=True)
        source = work / 'repeated.c'
        source.write_text(repeated_source((native.CORE / 'pure_life_build.c').read_text()))
        binary, _ = native.build(work, source=source, reuse=reuse)
        # identity() creates its shard directories; keep the two trials separate.
        trial = work / 'mutant-identity'
        trial.mkdir()
        after = native.identity(binary, trial, args.seed, args.histories, 1)
        native.require(before == after, 'E1_SORT_REPEAT numerical output changed')
        changed = measurement(binary, scratch, args.records)
        print('E1_SORT_REPEAT mutant_inventory=' + json.dumps(inventory(changed)), flush=True)
        phase = next(p['id'] for p in clean['phases'] if p['detail'] == 1)
        index = next(i for i, sort in enumerate(clean['external']) if sort['phase_id'] == phase)
        first = inventory(clean)[index]
        admitted = next(f['count'] for f in clean['families'] if f['name'] == 'key' and f['tree'] == 1)
        expected = inventory(clean)[:index] + [first] + inventory(clean)[index:]
        native.require(first[1] == admitted and admitted > 0 and inventory(changed) == expected,
                       'E1_SORT_REPEAT repeated nonempty key sorter not reached')
        try:
            native.validate_inventory(changed)
        except AssertionError as error:
            native.require(str(error).startswith('complete_sort_inventory actual='),
                           'E1_SORT_REPEAT unrelated rejection ' + str(error))
            print('E1_SORT_REPEAT CONTROL KILLED assertion=' + str(error), flush=True)
        else:
            raise AssertionError('E1_SORT_REPEAT STOP complete_sort_inventory accepted repeated key sort')
        print('E1_SORT_REPEAT PASS reached=1 numerical_equal=1 carrier=complete_sort_inventory records=' + str(admitted), flush=True)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (AssertionError, OSError) as error:
        print('E1_SORT_REPEAT FAIL ' + str(error), file=sys.stderr)
        sys.exit(1)
