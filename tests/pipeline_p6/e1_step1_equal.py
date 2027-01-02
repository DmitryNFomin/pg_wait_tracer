#!/usr/bin/env python3
"""Compare complete native step1 receipts without running another evaluator."""
import argparse
import json
from pathlib import Path
import re
import sys


def receipts(text, jobs):
    if re.search(r'(?m)^(?:FAIL:|INFRASTRUCTURE:|E1_EXTERNAL_ERROR|E1_.* FAIL)', text):
        raise AssertionError('E1_STEP1_EQUAL failed run')
    def record(prefix):
        lines = [line[len(prefix):] for line in text.splitlines() if line.startswith(prefix)]
        if len(lines) != 1:
            raise AssertionError('E1_STEP1_EQUAL missing/ambiguous run record ' + prefix)
        return json.loads(lines[0])
    start, end = record('E1_RUN '), record('E1_RUN_END ')
    if (start['id'] != end['id'] or start['macro'] != '1' or end['macro'] != '1' or
        start['jobs'] != jobs or end['jobs'] != jobs or end['exit'] != 0 or
        any(end[key] <= 0 for key in ('positives', 'sort_events', 'max_width', 'waits', 'accounting'))):
        raise AssertionError('E1_STEP1_EQUAL run configuration/reach/end')
    result = {}
    for kind, prefix in (('life', 'LIFE_REBUILD histories=4096 differences=0'),
                         ('union', 'OLD_NEW union=STEP1 fixtures=4281 differences=0')):
        lines = [line for line in text.splitlines() if line.startswith(prefix + ' hash=')]
        if len(lines) != 1 or not re.fullmatch(re.escape(prefix) + r' hash=[0-9a-f]{64}', lines[0]):
            raise AssertionError('E1_STEP1_EQUAL missing/ambiguous native receipt ' + kind)
        result[kind] = lines[0].rsplit('=', 1)[1]
    return result, start['id']


def compare(a, b):
    (left, first), (right, second) = receipts(a, 1), receipts(b, 4)
    if first == second:
        raise AssertionError('E1_STEP1_EQUAL same run')
    if left != right:
        raise AssertionError('E1_STEP1_EQUAL digest mismatch')
    return left


def compare_files(a, b):
    if a.samefile(b):
        raise AssertionError('E1_STEP1_EQUAL same file')
    return compare(a.read_text(), b.read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('jobs1', type=Path)
    parser.add_argument('jobs4', type=Path)
    parser.add_argument('--controls', action='store_true')
    args = parser.parse_args()
    a, b = args.jobs1.read_text(), args.jobs4.read_text()
    hashes = compare_files(args.jobs1, args.jobs4)
    if args.controls:
        try:
            compare_files(args.jobs1, args.jobs1)
        except AssertionError as error:
            if str(error) != 'E1_STEP1_EQUAL same file':
                raise
            print('E1_STEP1_CONTROL RED name=same-file assertion=' + str(error))
        else:
            raise AssertionError('E1_STEP1 same-file control survived')
        first = hashes['life']
        changed = ('0' if first[0] != '0' else '1') + first[1:]
        def change_record(text, prefix, **changes):
            lines = text.splitlines()
            for i, line in enumerate(lines):
                if line.startswith(prefix):
                    value = json.loads(line[len(prefix):])
                    value.update(changes)
                    lines[i] = prefix + json.dumps(value)
            return '\n'.join(lines) + '\n'
        first_id = json.loads(next(l[7:] for l in a.splitlines() if l.startswith('E1_RUN ')))['id']
        same = change_record(change_record(b, 'E1_RUN ', id=first_id), 'E1_RUN_END ', id=first_id)
        for name, broken in (
                ('failed-log', b + '\nFAIL: injected\n'),
                ('infrastructure-log', b + '\nINFRASTRUCTURE: injected\n'),
                ('macro-zero', change_record(change_record(b, 'E1_RUN ', macro='0'), 'E1_RUN_END ', macro='0')),
                ('same-run', same),
                ('wrong-jobs', change_record(b, 'E1_RUN_END ', jobs=1)),
                ('no-positive-reach', change_record(b, 'E1_RUN_END ', positives=0)),
                ('unclean-end', change_record(b, 'E1_RUN_END ', exit=1)),
                ('missing-end', '\n'.join(l for l in b.splitlines() if not l.startswith('E1_RUN_END '))),
                ('digest-change', b.replace(first, changed)),
                ('missing-receipt', '\n'.join(line for line in b.splitlines() if not line.startswith('LIFE_REBUILD ')))):
            try:
                compare(a, broken)
            except AssertionError as error:
                print('E1_STEP1_CONTROL RED name=' + name + ' assertion=' + str(error))
            else:
                raise AssertionError('E1_STEP1 control survived ' + name)
    print('E1_STEP1_EQUAL PASS life=' + hashes['life'] + ' union=' + hashes['union'])
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (AssertionError, OSError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
