#!/usr/bin/env python3
"""Unregistered E1 memory adapter. Invoke through scripts/check-lock.sh.

Full mode delegates its sole scale pair and final verdict to the native runner.
Supplements execute inside Provider.prepare, before that verdict is possible.
Small mode exercises the same supplement predicates without a scale verdict.
"""
import argparse
import contextlib
import copy
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

sys.dont_write_bytecode = True
import external_route_memory as NATIVE
import rebuild_memory as MEMORY

HERE = Path(__file__).resolve().parent
require = MEMORY.require


@contextlib.contextmanager
def native_trial_directories():
    native = NATIVE.cell

    def isolated(binary, out, scratch, name, *args, **kwargs):
        trial = out / (name + '-trial')
        trial.mkdir()
        old = Path.cwd()
        try:
            os.chdir(trial)
            return native(binary, out, scratch, name, *args, **kwargs)
        finally:
            os.chdir(old)

    NATIVE.cell = isolated
    try:
        yield
    finally:
        NATIVE.cell = native


@contextlib.contextmanager
def supplement_builder():
    """Use the native seven-unit wrapper/instrumentation builder unchanged.

    Its existing MEMORY.build hook selects our driver and adds census macros
    to generated wrappers only. Native qualification/control builds are restored.
    """
    native = MEMORY.build

    def observed(work, *, product_tus, driver, extra_flags):
        require(len(product_tus) in (6, 7), 'E1 instrumented unit closure')
        for path in product_tus:
            text = path.read_text()
            includes = re.findall(r'#include "([^"]+\.c)"', text)
            require(len(includes) == 1, 'E1 generated wrapper include')
            unit = Path(includes[0]).name
            prefix, include = text.split('#include ' + json.dumps(includes[0]), 1)
            hook = ('void e1_memory_phase(const char *, const char *, unsigned, int);\n'
                    'void e1_memory_family(const char *, unsigned, __UINT64_TYPE__, int);\n'
                    '#undef PGWT_REBUILD_PHASE\n'
                    '#define PGWT_REBUILD_PHASE(n,d,b) e1_memory_phase(' + json.dumps(unit) + ',n,d,b)\n'
                    '#define PGWT_LB_FAMILY(e,n,t,c,b) e1_memory_family(n,t,c,b)\n')
            path.write_text(prefix + hook + '#include ' + json.dumps(includes[0]) + include)
        return native(work, product_tus=product_tus, driver=HERE / 'e1_memory.c', extra_flags=extra_flags)

    MEMORY.build = observed
    try:
        yield
    finally:
        MEMORY.build = native


def expected_reach():
    """Derive hook populations from external product bodies, not driver output."""
    phases = set()
    sources = {}
    for name in ('pure_waits.c', 'pure_accounting.c', 'pure_life_build.c'):
        source = (MEMORY.CORE / name).read_text()
        labels = set(re.findall(r'PGWT_REBUILD_PHASE\(\s*"([^"]+)"', source))
        phases.update((name, label) for label in labels)
        sources[name] = sorted(labels)
    build = (MEMORY.CORE / 'pure_life_build.c').read_text()
    families = set(re.findall(r'PGWT_LB_FAMILY\(env, "([^"]+)"', build))
    conditional = re.findall(r'const char \*family = ([^;]+);', build)
    require(len(conditional) == 1, 'E1 family expression changed')
    families.update(re.findall(r'"([^"]+)"', conditional[0]))
    require(phases and families, 'E1 empty expected census')
    NATIVE.emit('E1_MEMORY_EXPECTED', phase_sources=sources,
                build_families=sorted(families), basis='product PGWT_REBUILD_PHASE/PGWT_LB_FAMILY calls')
    return phases, families


def reach_check(rows, expected):
    phases, families = expected
    reached_phases = {(r['unit'], r['name']) for r in rows if r['kind'] == 'phase' and r['count'] > 0}
    reached_families = {r['name'] for r in rows if r['kind'] == 'family' and r['count'] > 0}
    require(phases <= reached_phases, 'E1 FAMILY_PHASE missing phases=' + repr(sorted(phases - reached_phases)))
    require(families <= reached_families, 'E1 FAMILY_PHASE missing families=' + repr(sorted(families - reached_families)))


def sort_families(observations):
    # Family ownership follows the actual phase around each product sort open:
    # life_build ordinals/indexes/COW; waits x_build_index; accounting ae_sorted.
    mapping = {'raw_ordinal_index': 'life.raw_ordinal', 'tape_build_indexes': 'life.index',
               'cow_build': 'life.cow', 'W_evaluate': 'waits',
               'A_prepare': 'accounting', 'A_sweep': 'accounting', 'A_tail': 'accounting'}
    families = set()
    for observed in observations:
        if any(s['records'] > 0 for s in observed['external']):
            families.add('normalizer')
        for sample in observed['rebuilds']:
            phases = {p['id']: p['phase'] for p in sample['phases']}
            for sort in sample['external']:
                if sort['records']:
                    require(sort['phase_id'] in phases, 'E1 SORT phase owner missing')
                    families.add(mapping[phases[sort['phase_id']]])
    return families


def sort_family_check(observations):
    expected = {'normalizer', 'life.raw_ordinal', 'life.index', 'life.cow', 'waits', 'accounting'}
    actual = sort_families(observations)
    require(expected <= actual, 'E1 SORT_FAMILY missing=' + repr(sorted(expected - actual)))
    return actual


def multipass_check(observed):
    required = {'raw_ordinal_index', 'tape_build_indexes', 'cow_build'}
    reached = set()
    for sample in observed['rebuilds']:
        phases = {p['id']: p['phase'] for p in sample['phases']}
        reached.update(phases[s['phase_id']] for s in sample['external']
                       if s['runs'] > 1 and s['passes'] > 1)
    require(required <= reached, 'E1 MULTIPASS missing=' + repr(sorted(required - reached)))
    return reached


def zero_check(explicit, zero):
    require(len(explicit['rebuilds']) == len(zero['rebuilds']) == 2, 'E1 ZERO rebuild inventory')
    fields = ('peak_delta', 'largest_request', 'libc', 'entry', 'return_used', 'scratch_entry')
    for a, b in zip(explicit['rebuilds'], zero['rebuilds']):
        require(all(a[k] == b[k] for k in fields), 'E1 ZERO comparison')
        require(not any(a['libc']) and not any(b['libc']), 'E1 ZERO libc')


def recording_check(samples, normalizers=None):
    require(samples, 'E1 RECORDING empty rebuild inventory')
    require(all(not any(s['libc']) for s in samples), 'E1 RECORDING libc')
    if normalizers is not None:
        require(sum(s['label'] == 'normalizer' for s in samples) == normalizers,
                'E1 RECORDING normalizer inventory')


def normalizer_view(observed):
    recording_check(observed['rebuilds'])
    seeds = [s for s in observed['rebuilds'] if s['label'] == 'transport-empty-open']
    require(len(seeds) == 1 and seeds[0]['records'] == 0, 'E1 normalizer seed owner')
    return dict(observed, rebuilds=[s for s in observed['rebuilds']
                                   if s['label'] != 'transport-empty-open'])


def red(name, checker, *args):
    try:
        checker(*args)
    except AssertionError as error:
        NATIVE.emit('E1_MEMORY_CONTROL RED', name=name, assertion=str(error))
    else:
        raise AssertionError('E1 control survived ' + name)


def run_cell(binary, out, name, arguments):
    work = out / name
    work.mkdir()
    scratch = out / 'scratch'
    scratch.mkdir(exist_ok=True)
    # Equal configuration cells must use the identical scratch path: owned
    # path strings contribute to the charged peak and request sizes.
    NATIVE.scratch_empty(scratch)
    trial = work / 'trial'
    trial.mkdir()
    old = Path.cwd()
    try:
        os.chdir(trial)
        with (work / 'run.log').open('w') as log, contextlib.redirect_stdout(log):
            observed = MEMORY.run(binary, arguments(scratch), scratch)
    finally:
        os.chdir(old)
    NATIVE.scratch_empty(scratch)
    text = (work / 'run.log').read_text()
    observed['reach'] = [json.loads(line.split(' ', 1)[1]) for line in text.splitlines()
                         if line.startswith('E1_MEMORY_REACH ')]
    recording_check(observed['rebuilds'])
    NATIVE.emit('E1_MEMORY_CELL', name=name, scratch_empty=True,
                rebuilds=len(observed['rebuilds']), log=str(work / 'run.log'))
    return observed


def native_checks(binary, out):
    """Keep the existing double controls and two-cell normalizer reach gate."""
    work = out / 'native-checks'
    work.mkdir()
    scratch = work / 'scratch'
    scratch.mkdir()
    native_run = MEMORY.run
    reached = []
    index = 0

    def isolated(*arguments, **kwargs):
        nonlocal index
        trial = work / ('trial-' + str(index))
        index += 1
        trial.mkdir()
        old = Path.cwd()
        try:
            os.chdir(trial)
            observed = native_run(*arguments, **kwargs)
        finally:
            os.chdir(old)
        if arguments[1][0] == '--sort-reach':
            # The unchanged helper expects one populated rebuild. Seed-open
            # measurements are validated above and retained by the caller;
            # only actual normalizer events remain in observed['external'].
            view = normalizer_view(observed)
            reached.append(observed)
            return view
        return observed

    MEMORY.run = isolated
    try:
        with (work / 'run.log').open('w') as log, contextlib.redirect_stdout(log):
            MEMORY.controls(binary, scratch)
            MEMORY.reach(binary, scratch)
    finally:
        MEMORY.run = native_run
    # Suppress the tiny normalizer's passes in the observed event rows and
    # feed them back to precisely the same native reach checker.
    missing_owner = copy.deepcopy(reached[-1])
    missing_owner['rebuilds'] = [s for s in missing_owner['rebuilds']
                               if s['label'] != 'transport-empty-open']
    red('missing-seed-owner', normalizer_view, missing_owner)
    broken = [normalizer_view(copy.deepcopy(o)) for o in reached]
    for sort in broken[-1]['external']:
        if sort['runs'] > 1:
            sort['passes'] = 1
    iterator = iter(broken)
    MEMORY.run = lambda *a, **k: next(iterator)
    try:
        red('normalizer-multipass', MEMORY.reach, binary, scratch)
    finally:
        MEMORY.run = native_run
    NATIVE.emit('E1_MEMORY_NATIVE_CHECKS PASS', log=str(work / 'run.log'))
    return reached


def supplements(out, args):
    start = time.monotonic()
    NATIVE.receipt(out, [HERE / 'e1_memory.py', HERE / 'e1_memory.c',
                        MEMORY.ROOT / 'tests/pure_pipeline_load/replay.py'], 'e1-source-closure')
    with supplement_builder():
        binary = NATIVE.build(out / 'supplement-build')
    # Same native synthetic route, but the pair is a configuration comparison,
    # not a second scale qualification. 512 calls exceed the tiny sort capacity.
    n = 512 if args.small else 100000
    observations = []
    if args.zero_config or args.small:
        explicit = run_cell(binary, out, 'explicit', lambda s: ['--synthetic', n, s, 65536, 8])
        zero = run_cell(binary, out, 'zero', lambda s: ['--synthetic', n, s, 0, 0])
        zero_check(explicit, zero)
        NATIVE.emit('E1_MEMORY_ZERO PASS', records=n,
                    explicit=[{k: s[k] for k in ('label', 'peak_delta', 'largest_request', 'libc', 'entry', 'return_used', 'scratch_entry')} for s in explicit['rebuilds']],
                    zero=[{k: s[k] for k in ('label', 'peak_delta', 'largest_request', 'libc', 'entry', 'return_used', 'scratch_entry')} for s in zero['rebuilds']], cleanup=True)
        for field in ('peak_delta', 'largest_request', 'libc', 'entry', 'return_used', 'scratch_entry'):
            changed = copy.deepcopy(zero)
            if field == 'libc':
                changed['rebuilds'][-1][field][0] += 1
            else:
                changed['rebuilds'][-1][field] += 1
            red('zero-' + field, zero_check, explicit, changed)
        common_explicit, common_zero = copy.deepcopy(explicit), copy.deepcopy(zero)
        common_explicit['rebuilds'][-1]['libc'][0] += 1
        common_zero['rebuilds'][-1]['libc'][0] += 1
        red('zero-common-libc', zero_check, common_explicit, common_zero)
        observations.extend((explicit, zero))
    if args.family_phase_reach or args.small:
        tiny = run_cell(binary, out, 'tiny', lambda s: ['--synthetic', 512, s, 512, 2])
        observations.append(tiny)
        observations.append(run_cell(binary, out, 'raw-span-call-mask',
                                     lambda s: ['--shape-raw', s, 512, 2]))
        expected = expected_reach()
        rows = [r for o in observations for r in o['reach']]
        reach_check(rows, expected)
        for kind, removed in (('family', sorted(expected[1])[0]), ('phase', sorted(expected[0])[0][1])):
            red('missing-' + kind, reach_check,
                [r for r in rows if not (r['kind'] == kind and r['name'] == removed)], expected)
        reached = multipass_check(tiny)
        changed = copy.deepcopy(tiny)
        for sample in changed['rebuilds']:
            for sort in sample['external']:
                sort['passes'] = 1
        red('suppressed-multipass', multipass_check, changed)
        observations.extend(native_checks(binary, out))
        families = sort_family_check(observations)
        changed = copy.deepcopy(observations)
        for observed in changed:
            for sample in observed['rebuilds']:
                sample['external'] = []
        red('missing-sort-family', sort_family_check, changed)
        NATIVE.emit('E1_MEMORY_REACH PASS', phases=sorted(expected[0]), build_families=sorted(expected[1]),
                    sort_families=sorted(families), multipass_phases=sorted(reached), buffer=512, fan=2)
    if args.short_recordings:
        work = out / 'recordings'
        work.mkdir()
        scratch = work / 'scratch'
        scratch.mkdir()
        trial = work / 'trial'
        trial.mkdir()
        old = Path.cwd()
        try:
            os.chdir(trial)
            with (work / 'run.log').open('w') as log, contextlib.redirect_stdout(log):
                samples = MEMORY.recordings(binary, scratch, args.short_recordings.resolve())
        finally:
            os.chdir(old)
        recording_check(samples, len(MEMORY.SHORTS))
        normalizers = [s for s in samples if s['label'] == 'normalizer']
        for name in MEMORY.SHORTS:
            selected = [s for s in samples if s['label'].startswith(name + ':')]
            recording_check(selected)
            NATIVE.emit('E1_MEMORY_RECORDING PASS', name=name, rebuilds=len(selected),
                        peaks=[s['peak_delta'] for s in selected], libc=0, scratch_empty=True,
                        normalizer=normalizers[MEMORY.SHORTS.index(name)])
        changed = copy.deepcopy(samples)
        changed[-1]['libc'][0] += 1
        red('recording-libc', recording_check, changed)
        red('recording-normalizer', recording_check,
            [s for s in samples if s['label'] != 'normalizer'], len(MEMORY.SHORTS))
    elif args.small:
        # Exercise the identical normalization/rebuild predicate on a streamed
        # explicit shape, without a recording library in Linux smoke mode.
        measured = run_cell(binary, out, 'measured-normalizer',
                            lambda s: ['--measure-normalizer', 512, s, 4096, 2])
        samples = measured['rebuilds']
        recording_check(samples, 1)
        changed = copy.deepcopy(samples)
        changed[-1]['libc'][0] += 1
        red('recording-libc', recording_check, changed)
        red('recording-normalizer', recording_check,
            [s for s in samples if s['label'] != 'normalizer'], 1)
    scratch = out / 'scratch'
    NATIVE.scratch_empty(scratch)
    residue = scratch / 'deliberate-residue'
    residue.write_text('control\n')
    try:
        red('scratch-residue', NATIVE.scratch_empty, scratch)
    finally:
        residue.unlink()
    NATIVE.scratch_empty(scratch)
    NATIVE.prune_build(binary)
    NATIVE.timing(out, 'E1-supplements', time.monotonic() - start)


class Provider(NATIVE.Provider):
    def __init__(self, args):
        super().__init__()
        self.args = args

    def prepare(self, out):
        supplements(out, self.args)
        return super().prepare(out)


def small(out, args):
    start = time.monotonic()
    require(not out.exists(), 'OUT_MUST_BE_FRESH')
    out.mkdir(parents=True)
    NATIVE.provenance(out)
    supplements(out, args)
    # Actual generated omitted-unit canary, checked against the clean closure.
    scratch = out / 'closure-scratch'
    scratch.mkdir()
    for omit in (None, 0):
        binary = NATIVE.build(out / ('closure-' + str(omit)), omit=omit, canaries=True)
        result = NATIVE.cell(binary, out, scratch, 'closure-' + str(omit))
        sample = result['rebuilds'][0]
        intercepted = sample['libc'][0]
        require('R_MEMORY_CLOSURE executed=7\n' in result['text'], 'E1 closure reach')
        require(intercepted == (7 if omit is None else 6), 'E1 omitted-unit interception')
        if omit is None:
            require(sample['libc'] == [7, 0, 0, 0], 'E1 closure clean')
        else:
            red('omitted-unit', lambda s: require(s['libc'] == [7, 0, 0, 0], 'E1 SEVEN_TU_CLOSURE'), sample)
        NATIVE.prune_build(binary)
    NATIVE.timing(out, 'E1-small', time.monotonic() - start)
    NATIVE.output_bound(out)
    print('E1_MEMORY_SMALL PASS macro=1 instrumented_tus=7', flush=True)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--macro', required=True, choices=('1',))
    parser.add_argument('--sizes')
    for flag in ('controls', 'zero-config', 'family-phase-reach', 'small'):
        parser.add_argument('--' + flag, action='store_true')
    parser.add_argument('--short-recordings', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    if args.small:
        require(args.sizes is None and not args.short_recordings, 'E1 small accepts no scale/recording row')
        with native_trial_directories():
            return small(args.out.resolve(), args)
    require(args.sizes == '100000,1000000' and args.controls, 'E1 full needs native sizes/controls')
    require(args.zero_config and args.short_recordings and args.family_phase_reach,
            'E1 full needs every supplemental flag')
    args.short_recordings = args.short_recordings.resolve()
    out = args.out.resolve()
    # The native negative-control child also gets an empty launch directory.
    # Explicit read-only Git context preserves its provenance queries there.
    trial = out.parent / (out.name + '-launch-trial')
    trial.mkdir(parents=True)
    git_dir = subprocess.check_output(['git', 'rev-parse', '--absolute-git-dir'],
                                      cwd=MEMORY.ROOT, text=True).strip()
    environment = {'GIT_DIR': git_dir, 'GIT_WORK_TREE': str(MEMORY.ROOT), 'GIT_OPTIONAL_LOCKS': '0'}
    previous = {key: os.environ.get(key) for key in environment}
    old = Path.cwd()
    try:
        os.environ.update(environment)
        os.chdir(trial)
        with native_trial_directories():
            return NATIVE.main(['--macro', '1', '--sizes', args.sizes, '--controls', '--out', str(out)],
                               provider=Provider(args))
    finally:
        os.chdir(old)
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (AssertionError, OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print('E1_MEMORY INCOMPLETE ' + str(error), file=sys.stderr, flush=True)
        sys.exit(2)
