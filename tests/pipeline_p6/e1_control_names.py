#!/usr/bin/env python3
"""Reconcile native control names across ordinary and external qualification logs."""
import argparse
import ast
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
VERDICT = r'KILLED|RED|NOT-APPLICABLE|SURVIVED|SURVIVOR|PASS'
FAILING = {'SURVIVED', 'SURVIVOR', 'NOT_A_KILL', 'SURVIVED_OR_UNREACHED'}
NAME = r'[A-Za-z0-9_.:/+-]+(?: [A-Za-z0-9_.:/+-]+)?'


def require(ok, message):
    if not ok:
        raise AssertionError('E1_CONTROL_NAMES ' + message)


def ordinary_by_construction():
    """Follow concurrency's variants dict values to history.pure_life pins."""
    tree = ast.parse((ROOT / 'tests/pipeline_p6/concurrency.py').read_text())
    names = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign) or not any(isinstance(t, ast.Name) and t.id == 'variants'
                                                       for t in node.targets):
            continue
        require(isinstance(node.value, ast.Dict), 'concurrency variants no longer a dict')
        for key, value in zip(node.value.keys, node.value.values):
            calls = [call for call in ast.walk(value) if isinstance(call, ast.Call) and
                     isinstance(call.func, ast.Attribute) and call.func.attr == 'pure_life' and
                     isinstance(call.func.value, ast.Name) and call.func.value.id == 'history']
            if calls:
                require(isinstance(key, ast.Constant) and isinstance(key.value, str),
                        'dynamic pinned concurrency label')
                require(all(call.args and isinstance(call.args[0], ast.Constant) and
                            isinstance(call.args[0].value, str) for call in calls),
                        'dynamic concurrency baseline pin')
                names.add(key.value)
    require(names, 'no pinned concurrency source classifications derived')
    return names


def extract(text):
    result = {}
    for line in text.splitlines():
        # Builder argv contain source text and diagnostics; these are not
        # verdict records. SELF_* lines test the classifier, not product edits.
        if line.startswith(('E1_BUILD ', 'E1_ORACLE ', 'SELF_', 'E1_RUN ', 'E1_RUN_END ', 'FRONTIER_EDIT_RESULTS ')):
            continue
        # main prints assertion failures after FAIL: and invalid kills after
        # INFRASTRUCTURE:. These prefixes are not part of the control name.
        failed_record = line.startswith(('FAIL: ', 'INFRASTRUCTURE: ', 'E1_EXTERNAL_ERROR '))
        line = re.sub(r'^(?:FAIL:|INFRASTRUCTURE:|E1_EXTERNAL_ERROR) ', '', line)
        # P2's distinct Infrastructure class and protocol errors reach main's
        # generic handler, which also prints the exception type.
        line = re.sub(r'^(?:Infrastructure|InfrastructureError|RuntimeError): ', '', line)
        invalid = re.match(r'^(' + NAME + r') not a kill:', line)
        contract_invalid = re.match(r'^(\S+) .*\(not a kill\)', line)
        product_invalid = re.match(r'^(\S+) execution is not a kill:', line)
        hook_failure = re.match(r'^BUILD_HOOKS SURVIVED_OR_UNREACHED (\S+):', line)
        if product_invalid:
            name, verdict = 'PRODUCT-' + product_invalid[1], 'NOT_A_KILL'
        elif line.startswith('inflated charge did not reach CHARGED_BYTES:'):
            name, verdict = 'inflated-charge', 'NOT_A_KILL'
        elif line == 'independent range closure control SURVIVED':
            name, verdict = 'RANDOM_RANGE_CONTROL', 'SURVIVED'
        elif invalid or contract_invalid:
            name, verdict = (invalid or contract_invalid)[1], 'NOT_A_KILL'
        elif hook_failure:
            name, verdict = 'BUILD_HOOKS ' + hook_failure[1], 'SURVIVED_OR_UNREACHED'
        elif line.startswith('BUILD_HOOKS '):
            match = re.match(r'BUILD_HOOKS (' + VERDICT + r') (\S+)(?: |$)', line)
            if match is None:
                require(not failed_record, 'failing BUILD_HOOKS record ' + line)
                continue  # CLEAN and aggregate MUTANTS lines contain no per-control verdict.
            name, verdict = 'BUILD_HOOKS ' + match[2], match[1]
        elif line.startswith('AM_RETAINED_CONTROL '):
            match = re.match(r'AM_RETAINED_CONTROL (' + VERDICT + r') name=(\S+)(?: |$)', line)
            require(match is not None, 'malformed retained control record')
            name, verdict = 'AM_RETAINED_CONTROL ' + match[2], match[1]
        elif re.match(r'^\S+ CONCURRENCY (?:' + VERDICT + r')\b', line):
            match = re.match(r'^(\S+) CONCURRENCY (' + VERDICT + r')\b', line)
            name, verdict = match[1], match[2]
        elif line.startswith('CONTROL-') and re.search(r'\bred=', line):
            match = re.match(r'^(\S+) .*\bred=(' + VERDICT + r')(?: |$)', line)
            require(match is not None, 'malformed inline control verdict')
            name, verdict = match[1], match[2]
        else:
            match = re.match(r'^(' + NAME + r') (' + VERDICT + r')(?: |$)', line)
            if match is None and failed_record:
                # Named interface/resource refusals need not say SURVIVED.
                # main's error record is itself a failing verdict.
                name, verdict = line.split(' ', 1)[0].rstrip(':'), 'NOT_A_KILL'
            elif match is None:
                # A new verdict shape requires an explicit parser decision.
                require(not re.search(r'\b(?:KILLED|SURVIVED|SURVIVOR|NOT-APPLICABLE|RED)\b', line),
                        'unrecognised verdict line ' + line)
                continue
            else:
                name, verdict = match[1], match[2]
                named = re.search(r'(?:^| )name=(\S+)', line)
                if named:
                    name += ' ' + named[1]
        if failed_record and verdict not in FAILING:
            verdict = 'NOT_A_KILL'
        if verdict == 'NOT-APPLICABLE':
            reason = re.search(r'(?:^| )reason=(\S+)', line)
            require(reason is not None and bool(reason[1]), 'NOT-APPLICABLE lacks reason name=' + name)
        result.setdefault(name, []).append(verdict)
    return result


def reconcile(ordinary, external, *, partial=False, echo=True):
    require(not any(line.startswith('E1_RUN ') for line in ordinary.splitlines()),
            'macro0 contains wrapper E1_RUN record')
    left, right = extract(ordinary), extract(external)
    for name, verdicts in right.items():
        require(not FAILING.intersection(verdicts),
                'failing verdict name=' + name + ' verdicts=' + repr(verdicts))
    required = {name for name, verdicts in left.items() if any(v in ('KILLED', 'RED') for v in verdicts)}
    require(required, 'macro0 has no control verdicts')
    pinned = ordinary_by_construction()
    ordinary_names = required & pinned
    missing, killed, na = [], set(), set()
    for name in sorted(required):
        verdicts = right.get(name, [])
        if not verdicts:
            missing.append(name)
            continue
        require(all(v in ('KILLED', 'RED', 'NOT-APPLICABLE') for v in verdicts),
                'kill became pass/survivor name=' + name + ' verdicts=' + repr(verdicts))
        if name in ordinary_names:
            continue
        if 'NOT-APPLICABLE' in verdicts:
            require(not any(v in ('KILLED', 'RED') for v in verdicts),
                    'NOT-APPLICABLE also counted as kill name=' + name)
            na.add(name)
        else:
            killed.add(name)
    if echo:
        for name in sorted(ordinary_names):
            print('E1_CONTROL_CLASS ordinary-route by construction name=' + name +
                  ' macro1=' + ','.join(right.get(name, ['missing'])))
        for name in missing:
            print('E1_CONTROL_MISSING name=' + name)
    require(partial or not missing, 'missing names=' + json.dumps(missing))
    return dict(macro0=len(required), macro1_killed=len(killed), not_applicable=len(na),
                ordinary_by_construction=len(ordinary_names & right.keys()), missing=len(missing))


def external_logs(texts):
    """Each input is one completed macro-1 wrapper run, never an ordinary log."""
    for text in texts:
        starts = [json.loads(line[len('E1_RUN '):]) for line in text.splitlines()
                  if line.startswith('E1_RUN ')]
        ends = [json.loads(line[len('E1_RUN_END '):]) for line in text.splitlines()
                if line.startswith('E1_RUN_END ')]
        require(len(starts) == len(ends) == 1, 'macro1 wrapper records missing/duplicate')
        start, end = starts[0], ends[0]
        require(isinstance(start, dict) and isinstance(end, dict) and
                start.get('macro') == end.get('macro') == '1' and
                isinstance(start.get('id'), str) and bool(start['id']) and
                start['id'] == end.get('id') and type(end.get('exit')) is int and end['exit'] == 0,
                'macro1 wrapper run not clean or mismatched')
        require(text.index('E1_RUN ') < text.index('E1_RUN_END '), 'macro1 end before start')
    return '\n'.join(texts)


def controls():
    clean = 'CONTROL-example KILLED assertion=EXAMPLE\nCONTROL-other KILLED assertion=OTHER\n'
    def wrapped(body, macro='1', code=0, end_id='control'):
        return ('E1_RUN ' + json.dumps(dict(id='control', macro=macro)) + '\n' + body +
                'E1_RUN_END ' + json.dumps(dict(id=end_id, macro=macro, exit=code)) + '\n')
    def check(*logs):
        return reconcile(clean, external_logs(logs), echo=False)
    check(wrapped(clean))
    try:
        reconcile(wrapped(clean), external_logs([wrapped(clean)]), echo=False)
    except AssertionError as error:
        require(str(error) == 'E1_CONTROL_NAMES macro0 contains wrapper E1_RUN record',
                'unrelated macro0 control rejection')
        print('E1_CONTROL_NAMES_CONTROL RED name=macro1-as-macro0 assertion=' + str(error))
    else:
        raise AssertionError('E1_CONTROL_NAMES control survived macro1-as-macro0')
    check(wrapped('CONTROL-example NOT-APPLICABLE reason=resident-arm\nCONTROL-other KILLED\n'))
    for name, broken, intended in (
        ('missing-name', wrapped('CONTROL-other KILLED\n'), 'missing names='),
        ('missing-reason', wrapped('CONTROL-example NOT-APPLICABLE\nCONTROL-other KILLED\n'), 'NOT-APPLICABLE lacks reason'),
        ('kill-became-pass', wrapped('CONTROL-example PASS\nCONTROL-other KILLED\n'), 'kill became pass/survivor'),
        ('kill-became-survivor', wrapped('FAIL: CONTROL-example SURVIVED\n'), 'failing verdict name=CONTROL-example'),
        ('not-a-kill', wrapped('INFRASTRUCTURE: CONTROL-example not a kill: unrelated assertion EXAMPLE\n'), 'failing verdict name=CONTROL-example'),
        ('contract-not-a-kill', wrapped('INFRASTRUCTURE: Infrastructure: CONTROL-example UNREACHED (not a kill)\n'), 'failing verdict name=CONTROL-example'),
        ('product-not-a-kill', wrapped('INFRASTRUCTURE: InfrastructureError: partial-generation-publication execution is not a kill: diagnostic\n'), 'failing verdict name=PRODUCT-partial-generation-publication'),
        ('range-survivor', wrapped('FAIL: independent range closure control SURVIVED\n'), 'failing verdict name=RANDOM_RANGE_CONTROL'),
        ('interface-failure', wrapped('FAIL: CONTROL-example interface mutant not detected\n'), 'failing verdict name=CONTROL-example'),
        ('resource-failure', wrapped('FAIL: skip-release did not fail the intended resource gate: CONCURRENCY PASS checked=512\n'), 'failing verdict name=skip-release'),
        ('inflated-charge-failure', wrapped('FAIL: inflated charge did not reach CHARGED_BYTES: CONCURRENCY RED assertion=CACHE_BYTES\n'), 'failing verdict name=inflated-charge'),
        ('hook-survivor', wrapped('E1_EXTERNAL_ERROR BUILD_HOOKS SURVIVED_OR_UNREACHED example: output\n'), 'failing verdict name=BUILD_HOOKS example'),
        ('hook-incomplete', wrapped('E1_EXTERNAL_ERROR BUILD_HOOKS P6 INCOMPLETE killed=0 defined=1\n'), 'failing BUILD_HOOKS record'),
        ('missing-wrapper-records', clean, 'macro1 wrapper records missing/duplicate'),
        ('macro0-as-macro1', wrapped(clean, macro='0'), 'macro1 wrapper run not clean'),
        ('failed-end', wrapped(clean, code=1), 'macro1 wrapper run not clean'),
        ('mismatched-id', wrapped(clean, end_id='other'), 'macro1 wrapper run not clean'),
        ('missing-start', wrapped(clean).split('\n', 1)[1], 'macro1 wrapper records missing/duplicate'),
        ('missing-end', wrapped(clean).rsplit('E1_RUN_END ', 1)[0], 'macro1 wrapper records missing/duplicate'),
        ('duplicate-records', wrapped(clean) + wrapped(clean), 'macro1 wrapper records missing/duplicate'),
        ('end-before-start', '\n'.join(reversed(wrapped(clean).splitlines())), 'macro1 end before start')):
        try:
            # Keep a kill in a different log: a second log cannot erase a failure.
            check(*((broken,) if name == 'missing-name' else (wrapped(clean), broken)))
        except AssertionError as error:
            require(str(error).startswith('E1_CONTROL_NAMES ' + intended), 'unrelated control rejection')
            print('E1_CONTROL_NAMES_CONTROL RED name=' + name + ' assertion=' + str(error))
        else:
            raise AssertionError('E1_CONTROL_NAMES control survived ' + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('macro0', type=Path)
    parser.add_argument('macro1', type=Path, nargs='+')
    parser.add_argument('--allow-partial', action='store_true')
    parser.add_argument('--controls', action='store_true')
    args = parser.parse_args()
    if args.controls:
        controls()
    counts = reconcile(args.macro0.read_text(), external_logs([path.read_text() for path in args.macro1]),
                       partial=args.allow_partial)
    prefix = 'E1_CONTROL_NAMES PARTIAL' if args.allow_partial and counts['missing'] else 'E1_CONTROL_NAMES PASS'
    print(prefix + ''.join(' ' + key + '=' + str(value) for key, value in counts.items()
                          if key != 'missing' or 'PARTIAL' in prefix))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (AssertionError, OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
