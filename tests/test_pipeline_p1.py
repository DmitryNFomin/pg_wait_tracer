#!/usr/bin/env python3
"""P1: stable opaque-record sorting, bounded spills, resources and built mutants.

Standard library only. Generated builds and scratch files are outside Git.
0 = all assertions passed, 1 = assertion/surviving mutant, 2 = infrastructure,
build, crash, timeout, malformed output, or invalid/unreached mutant.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
# Hang detector only, not a budget: allow severe machine contention.
HANG_TIMEOUT = 1800
import pipeline_build_hooks
from pipeline_modes import execute_products, verify_modes, finish_mode

ROOT = Path(__file__).resolve().parents[1]
SEED = 202612021


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


try:
    CASES = module(ROOT / 'tests/pipeline_p1/cases.py', 'pipeline_p1_cases')
    MUTANTS = module(ROOT / 'tests/pipeline_p1/mutants.py', 'pipeline_p1_mutants').MUTANTS
except Exception as error:
    print('HARNESS_ERROR IMPORT_ERROR ' + str(error))
    raise SystemExit(2) from error


class HarnessError(RuntimeError):
    pass


class BuildError(HarnessError):
    pass


def sources(directory):
    directory.mkdir()
    for path in ('src/core/pure_sort.c', 'src/core/pure_sort.h', 'tests/pipeline_p1/driver.c'):
        shutil.copyfile(ROOT / path, directory / Path(path).name)
    (directory / 'scratch').mkdir()


def edit(directory, filename, anchor, replacement):
    path = directory / filename
    original = path.read_text()
    if original.count(anchor) != 1:
        raise HarnessError(f'PATCH_ERROR unique anchor occurs {original.count(anchor)} times')
    path.write_text(original.replace(anchor, replacement, 1))


def build(directory, scale=False):
    binary = directory / 'driver'
    command = (shlex.split(os.environ.get('CC') or 'cc') +
               ['-std=c11', '-O2' if scale else '-O1', '-g', '-Wall', '-Wextra', '-Werror', '-DPGWT_SORT_TEST'] +
               ([] if scale else shlex.split(os.environ.get('CFLAGS', ''))) +
               ['-I' + str(directory), str(directory / 'driver.c'),
                str(directory / 'pure_sort.c'), '-o', str(binary)])
    result = subprocess.run(command, capture_output=True, text=True, timeout=HANG_TIMEOUT, cwd=directory)
    if result.returncode:
        raise BuildError('BUILD_ERROR (not a kill):\n' + result.stdout + result.stderr)
    return binary


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def validate_shape(answer):
    schema = dict(rc=int, phase=str, close_rc=int, peak=int, used=int, allocations=int,
                  accounting=bool, clean=bool, unchanged=bool, poisoned=bool,
                  untouched=bool, offset_ok=bool, triggered=bool, calls=list, diagnostic=(str, type(None)),
                  output=(list, type(None)))
    if type(answer) is not dict or set(answer) != set(schema):
        raise HarnessError('malformed output object fields')
    for field, kind in schema.items():
        if type(answer[field]) not in (kind if type(kind) is tuple else (kind,)):
            raise HarnessError('malformed output field type: ' + field)
    if answer['rc'] not in (0, -1, -2, -3, -4, -5) or answer['close_rc'] not in (0, -3):
        raise HarnessError('malformed execution status')
    if len(answer['calls']) != 6 or any(type(n) is not int or n < 0 for n in answer['calls']):
        raise HarnessError('malformed operation counters')
    if answer['rc'] == answer['close_rc'] == 0 and answer['output'] is None:
        raise HarnessError('successful execution lacks a payload array')
    if answer['output'] is not None:
        if any(type(s) is not str for s in answer['output']):
            raise HarnessError('malformed output payload')
        try:
            for s in answer['output']:
                if bytes.fromhex(s).hex() != s:
                    raise ValueError('noncanonical hex')
        except ValueError as error:
            raise HarnessError('malformed hex') from error


def run(binary, cases):
    result = subprocess.run([str(binary), str(binary.parent / 'scratch')],
                            input=b''.join(CASES.encode(c) for c in cases),
                            capture_output=True, timeout=HANG_TIMEOUT, cwd=binary.parent)
    if result.returncode or result.stderr:
        raise HarnessError(f'RUNTIME_ERROR exit={result.returncode} cases={cases[0]["name"]}..{cases[-1]["name"]} (not a kill): '
                           + result.stderr.decode(errors='replace'))
    try:
        answers = [json.loads(line) for line in result.stdout.decode().splitlines()]
    except (ValueError, UnicodeError) as error:
        raise HarnessError('malformed driver JSON') from error
    if len(answers) != len(cases):
        raise HarnessError(f'malformed result count: {len(answers)} of {len(cases)}')
    for a in answers:
        validate_shape(a)
    return answers


def require(condition, label):
    if not condition:
        raise AssertionError(label)


def invariants(c, a):
    for name in ('accounting', 'clean', 'unchanged', 'poisoned', 'untouched', 'offset_ok'):
        require(a[name], c['name'] + ': ' + name)
    require(a['used'] == 0, c['name'] + ': outstanding memory charge')
    require(a['peak'] <= c['limit'], c['name'] + ': allowance exceeded')
    if a['rc'] or a['close_rc']:
        require(a['output'] is None, c['name'] + ': refusal carries output')
    if a['rc'] == -1:
        text = a['diagnostic']
        import re
        match = re.fullmatch(r'RESOURCE_LIMIT limit=([0-9]+) used=([0-9]+) requested=([0-9]+)', text or '')
        require(match is not None and int(match[1]) == c['limit'], c['name'] + ': limit diagnostic')
        require(int(match[2]) <= c['limit'] and int(match[3]) > 0, c['name'] + ': limit diagnostic values')
    else:
        require(a['diagnostic'] is None, c['name'] + ': unexpected resource diagnostic')


def success(c, a, expected=None):
    invariants(c, a)
    require(a['rc'] == a['close_rc'] == 0, c['name'] + ': execution refused ' + canonical(a))
    expected = CASES.expected(c) if expected is None else expected
    require(a['output'] == [expected]*c['replays'], c['name'] + ': complete payload/order/multiplicity')


def sorting(binary, seed, count):
    corpus = list(CASES.generated(seed, count))
    coverage = dict.fromkeys(CASES.CLASSES, 0)
    for start in range(0, len(corpus), 128):
        batch = corpus[start:start+128]
        for c, a in zip(batch, run(binary, batch)):
            success(c, a)
            coverage[c['name'].rsplit('-', 1)[0]] += 1
    require(all(n == count//8 for n in coverage.values()), 'balanced generator coverage')
    print(f'SORT generated={count} differences=0')


def spill_tests(binary):
    given = CASES.witnesses()
    selected = [given[k] for k in ('multipass', 'stable-ties', 'duplicates', 'unsigned-keys',
                                  'final-run', 'merge-tail')]
    # Force >=3 merge passes at every requested width and fan-in, including
    # 16: 515 records / 2 slots = 258 runs -> 17 -> 2 -> 1.
    for width in CASES.WIDTHS:
        for fan in (2, 3, 16):
            mode = 0 if width == 1 else 1
            records = [CASES.record(width, (i*7) % 13, serial=i) for i in range(515)]
            selected.append(CASES.case(f'multipass-{width}-{fan}', records, width=width,
                                       capacity=2, fan_in=fan, mode=mode))
    # Straddle the switch from workspace heads to buffer-backed input blocks,
    # including a partial final group and rewind after a partial block read.
    for fan in (2, 3, 16, 64):
        for capacity in (fan, fan+1, 2*(fan+1)):
            records = [CASES.record(64, (i*7) % 13, serial=i)
                       for i in range(capacity*(fan+1)+1)]
            selected.append(CASES.case(f'block-boundary-{fan}-{capacity}', records,
                                       capacity=capacity, fan_in=fan, api=21))
    # Cover the full fan-in range's boundary as well as requested 2/3/16.
    selected += [dict(given['multipass'], name='fan-in-64', fan_in=64),
                 dict(given['multipass'], name='fan-in-16', fan_in=16),
                 dict(given['stable-ties'], name='in-memory-ties', buffer_bytes=65536),
                 dict(given['multipass'], name='partial-spill-rewind', api=21),
                 dict(given['unsigned-keys'], name='partial-memory-rewind', api=21),
                 given['ordinal-32-boundary'], given['offset-32-probe'], given['offset-32-sort'],
                 dict(given['ordinal-32-boundary'], name='ordinal-32-memory', buffer_bytes=65536)]
    for c, a in zip(selected, run(binary, selected)):
        success(c, a)
        if c['name'].startswith('multipass'):
            require(a['calls'][0] >= 4, 'multipass: at least three merge passes reached')
    print('SPILL multipass=PASS stability=PASS rewind=PASS')


def resources(binary):
    c = CASES.witnesses()['fault-sweep']
    base = run(binary, [c])[0]
    success(c, base)
    require(base['allocations'] == 2, 'every owned allocation represented')
    large = dict(c, name='bounded-run-metadata',
                 records=[CASES.record(64, i % 17, serial=i) for i in range(1025)])
    larger = run(binary, [large])[0]
    success(large, larger)
    require(larger['peak'] == base['peak'] and larger['allocations'] == base['allocations'],
            'run manifest/merge workspace must not grow with run count')
    for limit in (base['peak'], base['peak']-1, 0):
        v = dict(c, name=f'allowance-{limit}', limit=limit)
        a = run(binary, [v])[0]
        invariants(v, a)
        if limit == base['peak']:
            success(v, a)
        else:
            require(a['rc'] == -1, v['name'] + ': exact LIMIT refusal')
    batch = []
    for site in range(1, base['allocations']+1):
        for refusal in (1, 2, 5):
            batch.append(dict(c, name=f'alloc-{site}-{refusal}', alloc_fail=site, alloc_rc=refusal))
    for v, a in zip(batch, run(binary, batch)):
        invariants(v, a)
        require(a['rc'] == -v['alloc_rc'] and a['allocations'] == v['alloc_fail'],
                v['name'] + ': allocator refusal propagated')
    fault_sweep(binary, c, base)
    # Exercise buffered refills/flushes as well as the original one-record
    # fallback. The wide case also crosses read_full/write_full's syscall cap.
    for label, width, capacity, count in (('blocks', 64, 12, 73),
                                          ('wide-blocks', 4096, 256, 257)):
        v = CASES.case('fault-sweep-' + label,
                       [CASES.record(width, (i*7) % 11, serial=i) for i in range(count)],
                       width=width, capacity=capacity, fan_in=3, replays=2)
        a = run(binary, [v])[0]
        success(v, a)
        fault_sweep(binary, v, a)
    unfinished = dict(c, name='discard-unfinished', api=10, replays=0)
    success(unfinished, run(binary, [unfinished])[0])
    arguments(binary)
    print('RESOURCE accounting=PASS faults=PASS cleanup=PASS')


def fault_sweep(binary, c, base):
    fault_cases, retry_cases = [], []
    for kind, total in enumerate(base['calls'], 1):
        require(total > 0, f'fault kind {kind} reached')
        for index in range(1, total+1):
            modes = (0, 3) if kind in (2, 3) else (0,)
            for mode in modes:
                fault_cases.append(dict(c, name=f'io-{kind}-{index}-{mode}',
                                        fault_kind=kind, fault_index=index, fault_mode=mode))
            if kind in (2, 3):
                for mode in (1, 2):
                    retry_cases.append(dict(c, name=f'retry-{kind}-{index}-{mode}',
                                            fault_kind=kind, fault_index=index, fault_mode=mode))
    for start in range(0, len(fault_cases), 128):
        batch = fault_cases[start:start+128]
        for v, a in zip(batch, run(binary, batch)):
            invariants(v, a)
            require(a['triggered'], v['name'] + ': unreachable fault')
            require((a['rc'] == -3 and a['close_rc'] in (0, -3)) or
                    (a['rc'] == 0 and a['close_rc'] == -3), v['name'] + ': exact IO refusal')
    if c['width'] == 64:
        retry_cases += [dict(c, name=f'short-transfer-{kind}', fault_kind=kind,
                             fault_index=0, fault_mode=1) for kind in (2, 3)]
    for start in range(0, len(retry_cases), 32):
        batch = retry_cases[start:start+32]
        for v, a in zip(batch, run(binary, batch)):
            success(v, a)
            require(a['triggered'], v['name'] + ': transfer fault reached')
    print('RESOURCE coverage case=' + c['name'] + ' allocations=' + str(base['allocations']) +
          ' io_faults=' + str(len(fault_cases)) + ' retries=' + str(len(retry_cases)) +
          ' operation_counts=' + ','.join(map(str, base['calls'])), flush=True)


def arguments(binary):
    v = CASES.case('arguments', [CASES.record(64, 1)])
    invalid = [dict(v, name=f'api-{mode}', api=mode) for mode in
               (1, 2, 3, 4, 5, 6, 7, 9, 12, 13, 14, 15, 16, 17, 18, 20)]
    invalid += [dict(v, name='zero-width', width=0, records=[], mode=0),
                dict(v, name='small-buffer', buffer_bytes=143),
                dict(v, name='small-fan-in', fan_in=1),
                dict(v, name='large-fan-in', fan_in=65)]
    maximum = 2**(8*struct.calcsize('P'))-1
    invalid += [dict(v, name='stride-overflow', records=[], width=maximum, mode=0),
                dict(v, name='heads-overflow', records=[], width=maximum//4,
                     buffer_bytes=maximum, mode=0),
                dict(v, name='accountant-overflow', records=[], buffer_bytes=maximum)]
    for c, a in zip(invalid, run(binary, invalid)):
        invariants(c, a)
        require(a['rc'] == -4, c['name'] + ': exact ARGUMENT/OVERFLOW')


def assertion_holds(kind, c, a, baseline):
    # Require successful execution for semantic/product mutants. An IO refusal,
    # sanitizer error or unrelated rejection is invalid, never a payload kill.
    if kind in ('payload', 'rewind', 'accounting', 'cleanup', 'offset'):
        if a['rc'] or a['close_rc']:
            raise HarnessError('mutant rejected its semantic witness (not a kill): ' + canonical(a))
        if kind == 'offset':
            for field in ('accounting', 'clean', 'unchanged', 'poisoned', 'untouched'):
                if not a[field]:
                    raise HarnessError('unrelated offset mutant rejection: ' + field)
            if a['output'] != [CASES.expected(c)]*c['replays']:
                raise HarnessError('offset mutant changed unrelated output')
            return a['offset_ok']
        if kind in ('payload', 'rewind'):
            for field in ('accounting', 'clean', 'unchanged', 'poisoned', 'untouched'):
                if not a[field]:
                    raise HarnessError('unrelated mutant rejection: ' + field)
            if kind == 'rewind':
                require(a['output'][0] == CASES.expected(c), 'rewind first replay must remain correct')
            return a['output'] == [CASES.expected(c)]*c['replays']
        if a['output'] != [CASES.expected(c)]*c['replays']:
            raise HarnessError('resource mutant also changed payload (not its assertion)')
        return (a['accounting'] and a['peak'] == baseline['peak'] and a['used'] == 0
                if kind == 'accounting' else a['clean'])
    if not a['triggered'] and kind != 'allocation-refusal':
        raise HarnessError('unreachable I/O mutation')
    if kind == 'allocation-refusal':
        if a['rc'] not in (0, -1):
            raise HarnessError('unrelated allocator rejection')
        require(a['allocations'] >= c['alloc_fail'], 'allocator witness reached')
        return a['rc'] == -1 and a['output'] is None
    if kind == 'write-refusal':
        if a['rc'] not in (0, -3):
            raise HarnessError('unrelated write rejection')
        return a['rc'] == -3 and a['phase'] == 'push' and a['output'] is None
    if kind == 'read-refusal':
        if a['rc'] not in (0, -3):
            raise HarnessError('unrelated read rejection')
        return a['rc'] == -3 and a['phase'] == 'next' and a['output'] is None
    raise HarnessError('unknown mutant assertion')


def witness_checks(binary):
    # These clean configurations used to run only inside mutant_run().
    known = CASES.witnesses()
    for *_, witness, assertion in MUTANTS:
        c = known[witness]
        baseline = run(binary, [c])[0]
        if assertion in ('allocation-refusal', 'write-refusal', 'read-refusal'):
            invariants(c, baseline)
        else:
            success(c, baseline)
        require(assertion_holds(assertion, c, baseline, baseline),
                witness + ': baseline witness assertion did not pass')
    print('WITNESSES configurations=14 PASS', flush=True)


def product_checks(work, binary, args):
    return [
        ('sorting', lambda: sorting(binary, args.seed, args.generated)),
        ('spill', lambda: spill_tests(binary)),
        ('resources', lambda: resources(binary)),
        ('build-hooks', lambda: pipeline_build_hooks.suite(work, 1)),
        ('witnesses', lambda: witness_checks(binary)),
        ('scales', lambda: scale_test(work, long=args.long)),
    ]


def mutant_run(work, baseline_binary, definitions):
    known = CASES.witnesses()
    for name, description, filename, before, after, witness, assertion in definitions:
        if witness not in known:
            raise HarnessError(name + ': unreachable witness')
        c = known[witness]
        baseline = run(baseline_binary, [c])[0]
        if assertion in ('allocation-refusal', 'write-refusal', 'read-refusal'):
            invariants(c, baseline)
        else:
            success(c, baseline)
        if not assertion_holds(assertion, c, baseline, baseline):
            raise HarnessError(name + ': baseline witness assertion did not pass')
        directory = work / name
        sources(directory)
        edit(directory, filename, before, after)
        binary = build(directory)
        answer = run(binary, [c])[0]
        if assertion_holds(assertion, c, answer, baseline):
            print(f'{name} SURVIVED witness={witness} assertion={assertion}')
            return 1
        print(f'{name} KILLED {description}; witness={witness} assertion={assertion}')
    print(f'MUTANTS killed={len(definitions)} survived=0 invalid=0')
    return 0


def self_test():
    commands = [('clean', 0, 'CONTROL clean PASS'),
                ('noop', 1, 'M00 SURVIVED'),
                ('bad-order', 1, 'ASSERT bad expected ordering'),
                ('compiler', 2, 'BUILD_ERROR'),
                ('crash', 2, 'RUNTIME_ERROR'),
                ('empty', 1, 'generation must be nonempty'),
                ('disabled-charge', 1, 'accounting'),
                ('missing-anchor', 2, 'PATCH_ERROR'),
                ('duplicate-anchor', 2, 'PATCH_ERROR'),
                ('unreachable', 2, 'unreachable witness')]
    for control, wanted, marker in commands:
        environment = dict(os.environ)
        if control == 'compiler':
            environment['CC'] = 'false'
        result = subprocess.run([sys.executable, '-B', str(Path(__file__).resolve()),
                                 '--control', control], cwd=ROOT, env=environment,
                                capture_output=True, text=True, timeout=HANG_TIMEOUT)
        require(result.returncode == wanted and marker in result.stdout and
                ' KILLED ' not in result.stdout, f'self-test {control}: wanted={wanted} '
                f'got={result.returncode}\n{result.stdout}{result.stderr}')
        print(f'SELF_TEST control={control} exit={result.returncode} expected={wanted} PASS')
    print('SELF_TEST PASS')


def control_run(control, work, binary):
    known = CASES.witnesses()
    if control == 'empty':
        list(CASES.generated(SEED, 0))
    if control == 'noop':
        row = ('M00', 'no-op', 'pure_sort.c', '#define STACK_CHARGE 1024u',
               '#define STACK_CHARGE 1024u', 'unsigned-keys', 'payload')
        return mutant_run(work, binary, [row])
    if control in ('missing-anchor', 'duplicate-anchor'):
        directory = work / 'anchor'
        sources(directory)
        if control == 'duplicate-anchor':
            with (directory / 'pure_sort.c').open('a') as f:
                f.write('\n/* repeated-token repeated-token */\n')
        edit(directory, 'pure_sort.c', 'repeated-token', 'replacement')
    if control == 'unreachable':
        row = (*MUTANTS[0][:5], 'missing-witness', 'payload')
        return mutant_run(work, binary, [row])
    if control == 'bad-order':
        c = known['unsigned-keys']
        a = run(binary, [c])[0]
        expected = b''.join(sorted(c['records'], key=lambda r: CASES.key(r, c['mode']), reverse=True)).hex()
        require(a['output'] == [expected]*c['replays'], 'bad expected ordering')
    if control in ('disabled-charge', 'crash'):
        directory = work / control
        sources(directory)
        if control == 'disabled-charge':
            _, _, filename, before, after, witness, _ = MUTANTS[9]
            edit(directory, filename, before, after)
            c = known[witness]
        else:
            edit(directory, 'driver.c', 'if (argc != 2) return 2;', 'if (argc != 2) return 2;\n    abort();')
            c = known['unsigned-keys']
        success(c, run(build(directory), [c])[0])
    if control in ('clean', 'compiler'):
        c = known['unsigned-keys']
        success(c, run(binary, [c])[0])
        print('CONTROL clean PASS')
    return 0


def scale_test(work, *, long=False):
    directory = work / 'scale'
    sources(directory)
    binary = build(directory, scale=True)
    previous = None
    peak = None
    for count in (4000000, 8000000, 16000000):
        result = subprocess.run([str(binary), str(directory / 'scratch'), '--scale', str(count)],
                                capture_output=True, text=True, timeout=HANG_TIMEOUT, cwd=directory)
        if result.returncode or result.stderr:
            raise HarnessError(f'scale runtime exit={result.returncode}: {result.stderr}')
        try:
            answer = json.loads(result.stdout)
        except ValueError as error:
            raise HarnessError('malformed scale JSON') from error
        schema = dict(valid=bool, records=int, seconds=float, syscalls=int, charged_bytes=int)
        if (type(answer) is not dict or set(answer) != set(schema) or
                any(type(answer[k]) is not t for k, t in schema.items())):
            raise HarnessError('malformed scale fields')
        require(answer['records'] == count and answer['valid'], 'scale complete record verification')
        elapsed = answer['seconds']
        print(f'SCALE records={count} seconds={elapsed:.6f} syscalls={answer["syscalls"]} '
              f'charged_bytes={answer["charged_bytes"]} load_average={os.getloadavg()}', flush=True)
        require(0 < answer['syscalls'] <= count*0.05, 'scale syscalls per record <= 0.05')
        if previous is not None:
            if long:
                require(elapsed <= 2.4*previous,
                    f'scale time(2N) <= 2.4*time(N): {elapsed:.6f} > 2.4*{previous:.6f}')
            require(answer['charged_bytes'] == peak, 'scale constant charged workspace')
        if long and count == 16000000:
            require(elapsed < 60, 'scale 16 million records < 60 seconds')
        previous, peak = elapsed, answer['charged_bytes']
    print('SCALE PASS', flush=True)


def dispatch_product(stages, all_mode, invoke):
    # Both modes walk this one product manifest; qualification is added outside it.
    for name, check in stages:
        invoke(name, check)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all', action='store_true')
    parser.add_argument('--seed', type=int, default=SEED)
    parser.add_argument('--generated', type=int, default=4096)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--scale-test', action='store_true')
    parser.add_argument('--long', action='store_true', help='also assert scale wall-clock bounds')
    parser.add_argument('--control', choices=('clean', 'noop', 'bad-order', 'compiler', 'crash', 'empty',
                                             'disabled-charge', 'missing-anchor', 'duplicate-anchor',
                                             'unreachable'), help=argparse.SUPPRESS)
    parser.add_argument('--test-mode-completeness', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    start = time.monotonic()
    try:
        if args.test_mode_completeness:
            verify_modes(product_checks(None, None, args), dispatch_product)
            return 0
        if args.self_test:
            self_test()
            return 0
        with tempfile.TemporaryDirectory(prefix='pgwt-pipeline-p1-') as temporary:
            work = Path(temporary)
            if args.scale_test:
                scale_test(work, long=args.long)
                print(f'ELAPSED seconds={time.monotonic()-start:.3f} load_average={os.getloadavg()}')
                return 0
            directory = work / 'baseline'
            sources(directory)
            binary = build(directory)
            if args.control:
                return control_run(args.control, work, binary)
            killed = 0
            execute_products(product_checks(work, binary, args), args.all, dispatch_product)
            if args.all:
                if {row[0] for row in MUTANTS} != {f'M{i:02}' for i in range(1, 15)} or len(MUTANTS) != 14:
                    raise HarnessError('mutant set differs from exactly M01 through M14')
                result = mutant_run(work, binary, MUTANTS)
                if result:
                    return result
                killed = len(MUTANTS)
                self_test()
        print(f'ELAPSED seconds={time.monotonic()-start:.3f} load_average={os.getloadavg()}')
        finish_mode(args.all, killed, 14)
        return 0
    except AssertionError as error:
        print('ASSERT ' + str(error))
        return 1
    except Exception as error:
        print('HARNESS_ERROR ' + str(error))
        return 2


if __name__ == '__main__':
    sys.exit(main())
