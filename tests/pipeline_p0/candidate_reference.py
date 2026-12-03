#!/usr/bin/env python3
"""JSONL reference candidate; imports only its private computational copies.

This is buffer-and-recompute, not an incremental engine or its qualification.
Future engines replace this command while retaining protocol.run_candidate.
"""

import argparse
import builtins
from pathlib import Path
import sys

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pipeline_p0.oracle import Evaluator, References
from pipeline_p0.protocol import dumps, loads


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference-tree', required=True)
    parser.add_argument('--reach-file')
    parser.add_argument('--cold-snapshots', action='store_true')
    parser.add_argument('--buffer-records', type=int, default=32)
    parser.add_argument('--control', choices=('crash', 'hidden-payload', 'execution-status'))
    args = parser.parse_args()
    current = [None]
    reached = set()

    def hit(name):
        if args.reach_file and name not in reached:
            reached.add(name)
            with open(args.reach_file, 'a', encoding='utf-8') as file:
                file.write(dumps(dict(id=current[0], fault=name)) + '\n')
        return False

    builtins.__p0_hit__ = hit
    # Compile before importing, so an unrelated syntax error cannot be a kill.
    for path in Path(args.reference_tree).glob('*.py'):
        compile(path.read_text(encoding='utf-8'), str(path), 'exec')
    if args.buffer_records <= 0:
        raise ValueError('buffer-records must be positive')
    evaluator = Evaluator(References(args.reference_tree, memoize_snapshots=not args.cold_snapshots and not args.reach_file),
                          buffer_bytes=args.buffer_records * 64)
    for line in sys.stdin:
        req = loads(line)
        current[0] = req['id']
        reached.clear()
        if args.control == 'crash':
            raise RuntimeError('deliberate child crash')
        result = evaluator.evaluate(req)
        if args.control == 'execution-status':
            result.update(exec='LIMIT', result=None)
        if args.control == 'hidden-payload':
            result.update(exec='LIMIT', result={'secret': 1})
        print(dumps(result), flush=True)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as error:
        print(type(error).__name__ + ': ' + str(error), file=sys.stderr)
        sys.exit(2)
