#!/usr/bin/env python3
"""pure-stream-v1: frozen answers, byte differential, and built witness mutants.

Standard library only; import has no build/run side effects. All generated
sources, executables and controls live outside the checkout. Exit 1 means a
contract assertion failed; exit 2 means a build, runtime or harness error.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import random
import re
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / 'contracts/pure-stream-v1'
SEED = 1007_20261202


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


CASES = module(ROOT / 'tests/pure_stream/cases.py', 'pure_stream_cases')


class HarnessError(RuntimeError):
    pass


class BuildError(HarnessError):
    pass


def build(directory):
    binary = directory / 'driver'
    command = (shlex.split((os.environ.get('CC') or 'cc')) +
               ['-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Werror'] +
               shlex.split(os.environ.get('CFLAGS', '')) +
               ['-I' + str(directory), str(directory / 'driver.c'),
                str(directory / 'pure_stream.c'), '-o', str(binary)])
    result = subprocess.run(command, capture_output=True, text=True, timeout=60)
    if result.returncode:
        raise BuildError('BUILD_ERROR (not a kill):\n' + result.stdout + result.stderr)
    return binary


def sources(directory):
    directory.mkdir()
    for path in ('src/core/pure_stream.c', 'src/core/pure_stream.h',
                 'tests/pure_stream/driver.c', 'tests/pure_stream/cases.py'):
        shutil.copyfile(ROOT / path, directory / Path(path).name)


def run_bytes(binary, inputs):
    wire = bytearray()
    for data, close, errors in inputs:
        wire.extend(struct.pack('<BBQQ', ('OK', 'ERROR', 'UNKNOWN').index(close),
                                errors is not None, errors or 0, len(data)))
        wire.extend(data)
    result = subprocess.run([str(binary)], input=wire, capture_output=True, timeout=60)
    stderr = result.stderr.decode(errors='replace')
    if result.returncode or stderr:
        raise HarnessError(f'driver error (exit {result.returncode}; not a kill): {stderr}')
    try:
        lines = result.stdout.decode().splitlines()
        answers = [json.loads(line) for line in lines]
    except (ValueError, UnicodeError) as error:
        raise HarnessError('driver did not return JSON') from error
    if len(answers) != len(inputs):
        raise HarnessError(f'driver returned {len(answers)} of {len(inputs)} results')
    return answers


def canonical(value):
    # Python equality aliases True and 1; canonical JSON preserves their types.
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def fixture_results(binary, fixtures, adapter=CASES):
    answers, encoded, slots = {}, [], []
    for name, fixture in fixtures.items():
        try:
            encoded.append(adapter.encode(fixture))
            slots.append(name)
        except adapter.Malformed:
            answers[name] = dict(CASES.MALFORMED)
    answers.update(zip(slots, run_bytes(binary, encoded)))
    return answers


def load(expected_path):
    expected = json.loads(expected_path.read_text())
    if not isinstance(expected, dict):
        raise HarnessError('expected.json must be an object keyed by scenario id')
    fixtures = {}
    for path in sorted((CONTRACT / 'scenarios').glob('*.json')):
        fixture = json.loads(path.read_text())
        if fixture.get('id') != path.stem or path.stem in fixtures:
            raise HarnessError('inconsistent/duplicate fixture id: ' + path.stem)
        fixtures[path.stem] = fixture
    if not fixtures or fixtures.keys() != expected.keys():
        print('FAIL scenario-key sets differ: missing=' + str(sorted(fixtures.keys() - expected.keys()))
              + ' extra=' + str(sorted(expected.keys() - fixtures.keys())))
        return fixtures, expected, False
    return fixtures, expected, True


def scenarios(binary, fixtures, expected, oracle):
    actual = fixture_results(binary, fixtures)
    expected_pass, reference_pass, passed = 0, 0, set()
    for name, fixture in fixtures.items():
        try:
            data = CASES.encode(fixture)
        except CASES.Malformed:
            # Independently check the logical boundary; wire bytes cannot retain
            # a rejected boolean's type. The reference owns its own adapter.
            try:
                reference = oracle.validate_bytes(*oracle.fixture_bytes(fixture))
            except oracle.Malformed:
                reference = oracle.invalid('MALFORMED_INPUT')
        else:
            reference = oracle.validate_bytes(*data)
        a, e, r = map(canonical, (actual[name], expected[name], reference))
        expected_pass += a == e
        reference_pass += a == r
        if a == e == r:
            passed.add(name)
        else:
            print(f'{name} FAIL expected={e} reference={r} actual={a}')
    total = len(fixtures)
    print(f'pure-stream-v1 expected.json: {expected_pass}/{total} scenario result objects equal')
    print(f'pure-stream-v1 reference: {reference_pass}/{total} scenario result objects equal')
    return passed


def perturbed(fixtures):
    rng = random.Random(SEED)
    inputs = []
    widths = (8, 8, 8, 8, 8, 8, 4, 4, 4, 2, 2)
    offsets = (0, 8, 16, 24, 32, 40, 48, 52, 56, 60, 62)
    for fixture in fixtures.values():
        try:
            original, close, errors = CASES.encode(fixture)
        except CASES.Malformed:
            continue
        for iteration in range(16):
            records = [original[i:i+64] for i in range(0, len(original), 64)]
            operation = iteration % 4
            if not records:
                continue
            i = rng.randrange(len(records))
            if operation == 0:
                field = rng.randrange(len(widths))
                width, offset = widths[field], offsets[field]
                record = bytearray(records[i])
                value = rng.choice((0, 1, (1 << (width*8)) - 1, rng.getrandbits(width*8)))
                old = int.from_bytes(record[offset:offset+width], 'little')
                if value == old:
                    value ^= 1
                record[offset:offset+width] = value.to_bytes(width, 'little')
                records[i] = bytes(record)
            elif operation == 1:
                j = rng.randrange(len(records))
                if len(records) > 1 and j == i:
                    j = (j+1) % len(records)
                records[i], records[j] = records[j], records[i]
            elif operation == 2:
                del records[i]
            else:
                records.insert(i, records[i])
            changed = b''.join(records)
            if changed != original:
                inputs.append((changed, close, errors))
    # Byte framing and writer evidence are also tested directly, independently
    # of the fixture adapter (and under the selected sanitizers).
    inputs.extend([(b'\0', 'OK', 0), (b'\0'*63, 'OK', 0), (b'', 'UNKNOWN', None)])
    return inputs


def differential(binary, fixtures, oracle):
    inputs = perturbed(fixtures)
    if len(inputs) < 2000:
        raise HarnessError('differential corpus too small')
    actual = run_bytes(binary, inputs)
    differences = 0
    for i, (given, answer) in enumerate(zip(inputs, actual)):
        reference = oracle.validate_bytes(*given)
        if canonical(answer) != canonical(reference):
            differences += 1
            print(f'differential[{i}] FAIL expected={canonical(reference)} actual={canonical(answer)}')
    print(f'pure-stream-v1 differential: seed={SEED} count={len(inputs)} differences={differences}')
    return differences == 0


def claims(passed, killed):
    rows = []
    with (CONTRACT / 'CLAIMS.tsv').open() as source:
        for row in csv.DictReader((line for line in source if not line.startswith('#')), delimiter='\t'):
            mutants = row['mutants'].split()
            ids = [re.match(r'M(\d+)', name) for name in mutants]
            eligible = all(match and 1 <= int(match[1]) <= 48 for match in ids)
            proven = (eligible and bool(mutants) and set(row['scenarios'].split()) <= passed
                      and all('M' + match[1].zfill(2) in killed for match in ids))
            rows.append(dict(row, status='PASS' if proven else 'NOT_RUN'))
    counts = {status: sum(row['status'] == status for row in rows) for status in ('PASS', 'NOT_RUN', 'FAIL')}
    print('pure-stream-v1 claims ' + ' '.join(f'{key}={value}' for key, value in counts.items()))
    return rows


def status(directory, work, rows, passed, killed, mode):
    # Compute the actual working-tree Git hash without writing Git's index or
    # object store. The existing box verifier reads every manifest path's bytes.
    paths = subprocess.check_output(['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'], cwd=ROOT)
    manifest = work / 'manifest'
    manifest.write_bytes(b''.join(b'100644 blob -\t' + path + b'\0'
                                  for path in sorted(set(paths.split(b'\0')))
                                  if path and os.path.lexists(ROOT / os.fsdecode(path))))
    tree = subprocess.check_output([sys.executable, '-B', str(ROOT / 'scripts/box-source-hash.py'), str(manifest)],
                                   cwd=ROOT, text=True).strip()
    result = {'contract': 'pure-stream-v1', 'commit': subprocess.check_output(
                  ['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
              'tree_hash': tree,
              'contract_sha256': hashlib.sha256((CONTRACT / 'CONTRACT.md').read_bytes()).hexdigest(),
              'mode': mode, 'claims': rows, 'scenarios_passed': sorted(passed), 'mutants_killed': sorted(killed)}
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f'pure-stream-v1-{mode}.json').write_text(json.dumps(result, indent=2) + '\n')


def mutant_run(work, baseline, fixtures, expected, definitions):
    killed = set()
    outcome = 0
    for name, filename, before, after, witness in definitions:
        directory = work / name
        sources(directory)
        target = directory / filename
        original = target.read_text()
        if original.count(before) != 1:
            raise HarnessError(f'{name} PATCH_ERROR anchor occurs {original.count(before)} times')
        target.write_text(original.replace(before, after, 1))
        if witness not in baseline or canonical(baseline[witness]) != canonical(expected[witness]):
            raise HarnessError(f'{name} baseline did not reach/pass witness {witness}')
        try:
            binary = build(directory)
        except BuildError as error:
            print(f'{name} BUILD_ERROR witness={witness} (not a kill)\n{error}')
            outcome = 2
            continue
        adapter = module(directory / 'cases.py', name + '_adapter')
        actual = fixture_results(binary, {witness: fixtures[witness]}, adapter)[witness]
        if canonical(actual) == canonical(expected[witness]):
            print(f'{name} SURVIVED witness={witness}')
            outcome = max(outcome, 1)
        else:
            print(f'{name} KILLED witness={witness} {canonical(expected[witness])} -> {canonical(actual)}')
            killed.add(name)
    return killed, outcome


def self_test(work):
    commands = [('no-op mutant', ['--control', 'noop'], 1, 'M00 SURVIVED'),
                ('noncompiling mutant', ['--control', 'build-error'], 2, 'M00 BUILD_ERROR')]
    expected = json.loads((CONTRACT / 'expected.json').read_text())
    del expected[sorted(expected)[0]]
    missing = work / 'missing-expected.json'
    missing.write_text(json.dumps(expected))
    commands += [('missing expected key', ['--expected', str(missing)], 1, 'scenario-key sets differ'),
                 ('CC=false', [], 2, 'BUILD_ERROR')]
    passed = True
    for label, args, wanted, marker in commands:
        environment = dict(os.environ)
        if label == 'CC=false':
            environment['CC'] = 'false'
        result = subprocess.run([sys.executable, '-B', str(Path(__file__).resolve())] + args,
                                cwd=ROOT, env=environment, capture_output=True, text=True, timeout=120)
        okay = result.returncode == wanted and marker in result.stdout and ' KILLED ' not in result.stdout
        print(f'self-test {label}: exit={result.returncode} expected={wanted} '
              f'{marker} {"PASS" if okay else "FAIL"}')
        if not okay:
            print(result.stdout + result.stderr)
        passed &= okay
    return 0 if passed else 1


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--mutants', action='store_true')
    parser.add_argument('--status-dir', type=Path)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--expected', type=Path, default=CONTRACT / 'expected.json', help=argparse.SUPPRESS)
    parser.add_argument('--control', choices=('noop', 'build-error'), help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    try:
        with tempfile.TemporaryDirectory(prefix='pgwt-pure-stream-') as temporary:
            work = Path(temporary)
            if args.self_test:
                return self_test(work)
            fixtures, expected, matched = load(args.expected)
            if not matched:
                return 1
            directory = work / 'baseline'
            sources(directory)
            binary = build(directory)
            oracle = module(CONTRACT / 'reference/validate.py', 'pure_stream_reference')
            passed = scenarios(binary, fixtures, expected, oracle)
            okay = len(passed) == len(fixtures)
            killed = set()
            outcome = 0 if okay else 1
            if okay and (args.mutants or args.control):
                baseline = fixture_results(binary, fixtures)
                if args.control:
                    original = '#include "pure_stream.h"'
                    replacement = original if args.control == 'noop' else original + '\nTHIS IS NOT C;'
                    definitions = [('M00', 'pure_stream.c', original, replacement, '01-two-lifetimes')]
                else:
                    definitions = module(ROOT / 'tests/pure_stream/mutants.py', 'pure_stream_mutants').MUTANTS
                    if [row[0] for row in definitions] != [f'M{i:02}' for i in range(1, 49)]:
                        raise HarnessError('mutant-key sets differ from M01 to M48')
                killed, outcome = mutant_run(work, baseline, fixtures, expected, definitions)
            elif okay:
                outcome = 0 if differential(binary, fixtures, oracle) else 1
            rows = claims(passed, killed)
            if args.status_dir:
                status(args.status_dir, work, rows, passed, killed, 'mutants' if args.mutants else 'scenarios')
            return outcome
    except (OSError, ValueError, HarnessError, subprocess.SubprocessError) as error:
        print(f'pure-stream-v1 harness error: {error}')
        return 2


if __name__ == '__main__':
    sys.exit(main())
