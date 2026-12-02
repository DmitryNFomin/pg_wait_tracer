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


class LeakError(HarnessError):
    pass


class BuildError(HarnessError):
    pass


def build(directory):
    binary = directory / 'driver'
    command = (shlex.split((os.environ.get('CC') or 'cc')) +
               ['-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Werror', '-DPGWT_STREAM_TEST_ALLOCATOR'] +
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
    if result.returncode == 3 and 'INVALID carries projection' in stderr:
        raise LeakError(f'driver error (exit 3): {stderr}')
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
        except adapter.Malformed as error:
            answers[name] = dict(error.answer)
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
    streams = []
    widths = (8, 8, 8, 8, 8, 8, 4, 4, 4, 2, 2)
    offsets = (0, 8, 16, 24, 32, 40, 48, 52, 56, 60, 62)

    def edit(records, operation):
        if not records:
            records.append(bytes(64))
        i = rng.randrange(len(records))
        if operation in (0, 1):
            record = bytearray(records[i])
            if operation == 0:
                field = rng.randrange(len(widths))
                width, offset = widths[field], offsets[field]
                value = rng.choice((0, 1, (1 << (width*8))-1, rng.getrandbits(width*8)))
            else:
                # Relational boundaries use another record's ts OR end. A
                # delta of zero is deliberate: random uint64s never reach ties.
                j = rng.randrange(len(records))
                if len(records) > 1 and j == i:
                    j = (j+1) % len(records)
                source_offset = rng.choice((0, 8))
                value = int.from_bytes(records[j][source_offset:source_offset+8], 'little')
                value = max(0, min(2**64-1, value + rng.choice((-1, 0, 1))))
                width, offset = 8, rng.choice((0, 8))
            record[offset:offset+width] = value.to_bytes(width, 'little')
            records[i] = bytes(record)
        elif operation == 2:
            # Insertion after removal reaches arbitrary positions, not swaps.
            record = records.pop(i)
            records.insert(rng.randrange(len(records)+1), record)
        elif operation == 3:
            del records[i]
        else:
            records.insert(rng.randrange(len(records)+1), records[i])

    for fixture in fixtures.values():
        try:
            original, _, _ = CASES.encode(fixture)
        except CASES.Malformed:
            continue
        streams.append(original)
        original_records = [original[i:i+64] for i in range(0, len(original), 64)]
        for iteration in range(18):
            records = original_records.copy()
            # Six each of one, two and three edits; edits compose on the
            # current stream and can combine field, stamp and structural faults.
            for step in range(1 + iteration % 3):
                edit(records, (iteration//3 + step) % 5)
            streams.append(b''.join(records))
        # Explicit ts/end equality and both neighbours for every stream.
        if len(original_records) > 1:
            for source_offset in (0, 8):
                for delta in (-1, 0, 1):
                    records = original_records.copy()
                    record = bytearray(records[0])
                    value = int.from_bytes(records[1][source_offset:source_offset+8], 'little')
                    record[:8] = max(0, min(2**64-1, value+delta)).to_bytes(8, 'little')
                    records[0] = bytes(record)
                    streams.append(b''.join(records))
        # Cover every nonzero framing residue; rotate through fixtures and use
        # both truncation and padding at lengths beyond the old fixed cases.
        residue = rng.randrange(1, 64)
        streams.extend((original[:-residue], original + bytes(rng.getrandbits(8) for _ in range(residue))))
    streams.extend(bytes(rng.getrandbits(8) for _ in range(64+residue)) for residue in range(1, 64))
    # All twelve representative writer combinations cross EVERY generated
    # stream, including originals, compound edits, ties, moves and bad framing.
    return [(data, close, errors) for data in streams
            for close in ('OK', 'ERROR', 'UNKNOWN') for errors in (0, 1, 2**64-1, None)]


def differential(binary, fixtures, oracle):
    inputs = perturbed(fixtures)
    if len(inputs) < 20000:
        raise HarnessError('differential corpus too small')
    # Bound protocol and JSON memory independently of total corpus size.
    actual = (answer for begin in range(0, len(inputs), 512)
              for answer in run_bytes(binary, inputs[begin:begin+512]))
    differences = 0
    for i, (given, answer) in enumerate(zip(inputs, actual)):
        reference = oracle.validate_bytes(*given)
        if canonical(answer) != canonical(reference):
            differences += 1
            print(f'differential[{i}] FAIL expected={canonical(reference)} actual={canonical(answer)}')
    print(f'pure-stream-v1 differential: seed={SEED} count={len(inputs)} differences={differences}')
    return differences == 0


def claims(passed, killed, failed=()):
    rows = []
    with (CONTRACT / 'CLAIMS.tsv').open() as source:
        for row in csv.DictReader((line for line in source if not line.startswith('#')), delimiter='\t'):
            mutants = row['mutants'].split()
            ids = [re.match(r'M(\d+)', name) for name in mutants]
            eligible = all(match and 1 <= int(match[1]) <= 191 for match in ids)
            proven = (eligible and bool(mutants) and set(row['scenarios'].split()) <= passed
                      and all('M' + match[1].zfill(2) in killed for match in ids))
            broken = (not set(row['scenarios'].split()) <= passed or
                      any('M' + match[1].zfill(2) in failed for match in ids if match))
            rows.append(dict(row, status='PASS' if proven else 'FAIL' if broken else 'NOT_RUN'))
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
    killed, failed = set(), set()
    outcome = 0
    for name, filename, before, after, witness in definitions:
        if filename is None:
            print(f'{name} NOT_EXPRESSED witness={witness} {before}')
            continue
        directory = work / name
        sources(directory)
        target = directory / filename
        original = target.read_text()
        patches = zip(before, after) if isinstance(before, list) else [(before, after)]
        for anchor, replacement in patches:
            if original.count(anchor) != 1:
                raise HarnessError(f'{name} PATCH_ERROR anchor occurs {original.count(anchor)} times')
            original = original.replace(anchor, replacement, 1)
        target.write_text(original)
        if witness not in baseline or canonical(baseline[witness]) != canonical(expected[witness]):
            raise HarnessError(f'{name} baseline did not reach/pass witness {witness}')
        try:
            binary = build(directory)
        except BuildError as error:
            print(f'{name} BUILD_ERROR witness={witness} (not a kill)\n{error}')
            outcome = 2
            continue
        adapter = module(directory / 'cases.py', name + '_adapter')
        try:
            actual = fixture_results(binary, {witness: fixtures[witness]}, adapter)[witness]
        except HarnessError as error:
            if isinstance(error, LeakError) and name.split('.')[0] == 'M38':
                print(f'{name} KILLED witness={witness} driver detected INVALID carries projection')
                killed.add(name)
            else:
                print(f'{name} HARNESS_ERROR witness={witness} (not a kill): {error}')
                outcome = 2
            continue
        if canonical(actual) == canonical(expected[witness]):
            print(f'{name} SURVIVED witness={witness} input={canonical(fixtures[witness])} '
                  f'expected={canonical(expected[witness])} actual={canonical(actual)}')
            outcome = max(outcome, 1)
            failed.add(name.split('.')[0])
        else:
            print(f'{name} KILLED witness={witness} complete result differs')
            killed.add(name)
    complete = {name.split('.')[0] for name, *_ in definitions
                if all(row[0] in killed for row in definitions if row[0].split('.')[0] == name.split('.')[0])}
    return complete, outcome, failed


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
    # Product-level control: remove the invalid early return so the full
    # projection is built. Outside the M38 mutant run, driver exit 3 is an error.
    fixtures, expected, _ = load(CONTRACT / 'expected.json')
    definitions = module(ROOT / 'tests/pure_stream/mutants.py', 'selftest_mutants').MUTANTS
    row = next(row for row in definitions if row[0] == 'M38.03')
    directory = work / 'invalid-projection'
    sources(directory)
    target = directory / row[1]
    original = target.read_text()
    if original.count(row[2]) != 1:
        raise HarnessError('projection control PATCH_ERROR')
    target.write_text(original.replace(row[2], row[3]))
    binary = build(directory)
    witness = CASES.encode(fixtures[row[4]])
    request = struct.pack('<BBQQ', 0, 1, 0, len(witness[0])) + witness[0]
    result = subprocess.run([str(binary)], input=request, capture_output=True, timeout=60)
    okay = result.returncode == 3 and b'INVALID carries projection' in result.stderr and not result.stdout
    print(f'self-test product INVALID full projection: exit={result.returncode} expected=3 '
          f'harness error, not a kill {"PASS" if okay else "FAIL"}')
    passed &= okay
    directory = work / 'reason-name'
    sources(directory)
    target = directory / 'driver.c'
    target.write_text(target.read_text().replace(
        'int main(int argc, char **argv)\n{',
        'int main(int argc, char **argv)\n{\n'
        '    if (argc==2 && !strcmp(argv[1],"--reason-name-test")) {\n'
        '        const char *name=pgwt_stream_reason_name(PGWT_STREAM_INTERNAL_ERROR);\n'
        '        if (!name) return 1;\n'
        '        puts(name);return 0;\n    }', 1))
    result = subprocess.run([str(build(directory)), '--reason-name-test'],
                            capture_output=True, text=True, timeout=60)
    okay = result.returncode == 0 and result.stdout == 'INTERNAL_ERROR\n' and not result.stderr
    print(f'self-test internal-error reason name: exit={result.returncode} '
          f'expected=0 {result.stdout.strip()} {"PASS" if okay else "FAIL"}')
    passed &= okay
    for label, patches in (
            ('allocation sentinel', []),
            ('missing initial sentinel', [('out->reason=PGWT_STREAM_INTERNAL_ERROR;',
                                          'out->reason=PGWT_STREAM_VALID;')]),
            ('missing cleanup sentinel', [('pgwt_stream_result_free(out);out->reason=PGWT_STREAM_INTERNAL_ERROR;',
                                          'pgwt_stream_result_free(out);')])):
        directory = work / label.replace(' ', '-')
        sources(directory)
        target = directory / 'pure_stream.c'
        text = target.read_text()
        for before, after in patches:
            # First occurrence is the pre-work sentinel; the second control
            # anchors the cleanup separately, so both failure paths are tested.
            text = text.replace(before, after, 1)
        target.write_text(text)
        result = subprocess.run([str(build(directory)), '--allocation-test'],
                                capture_output=True, text=True, timeout=60)
        wanted = 4 if patches else 0
        okay = result.returncode == wanted
        print(f'self-test {label}: exit={result.returncode} expected={wanted} '
              f'{result.stdout.strip()} {"PASS" if okay else "FAIL"}')
        passed &= okay
    return 0 if passed else 1


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--mutants', action='store_true')
    parser.add_argument('--only', help='comma-separated mutant ids, requires --mutants')
    parser.add_argument('--status-dir', type=Path)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--expected', type=Path, default=CONTRACT / 'expected.json', help=argparse.SUPPRESS)
    parser.add_argument('--control', choices=('noop', 'build-error'), help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.only and not args.mutants:
        parser.error('--only requires --mutants')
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
            killed, failed = set(), set()
            outcome = 0 if okay else 1
            if okay and (args.mutants or args.control):
                baseline = fixture_results(binary, fixtures)
                if args.control:
                    original = '#include "pure_stream.h"'
                    replacement = original if args.control == 'noop' else original + '\nTHIS IS NOT C;'
                    definitions = [('M00', 'pure_stream.c', original, replacement, '01-two-lifetimes')]
                else:
                    definitions = module(ROOT / 'tests/pure_stream/mutants.py', 'pure_stream_mutants').MUTANTS
                    if {row[0].split('.')[0] for row in definitions} != {f'M{i:02}' for i in range(1, 192)}:
                        raise HarnessError('mutant-key sets differ from M01 to M191')
                    if len({row[0] for row in definitions}) != len(definitions):
                        raise HarnessError('duplicate mutant variant')
                    if args.only:
                        chosen = set(args.only.split(','))
                        known = {row[0].split('.')[0] for row in definitions}
                        if not chosen <= known:
                            raise HarnessError('unknown --only ids: ' + ','.join(sorted(chosen-known)))
                        definitions = [row for row in definitions if row[0].split('.')[0] in chosen]
                killed, outcome, failed = mutant_run(work, baseline, fixtures, expected, definitions)
            elif okay:
                outcome = 0 if differential(binary, fixtures, oracle) else 1
            rows = claims(passed, killed, failed)
            if args.status_dir:
                status(args.status_dir, work, rows, passed, killed, 'mutants' if args.mutants else 'scenarios')
            return outcome
    except (OSError, ValueError, HarnessError, subprocess.SubprocessError) as error:
        print(f'pure-stream-v1 harness error: {error}')
        return 2


if __name__ == '__main__':
    sys.exit(main())
