"""Build-hook checks registered inside P1, P4 and P6 (no P7 dependency).

Mutants must build, hit their marker and fail their named assertion. All source
copies, instrumented builds and scratch stay in the caller's temporary tree.
"""
import os
from pathlib import Path
import re
import shlex
import json
import subprocess

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / 'src/core'
MUTANT_COUNTS = {1: 17, 4: 15, 6: 22}


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def compile_run(directory, unit, source, *, distinct=False, p6=None):
    directory.mkdir()
    scratch = directory / 'scratch'
    scratch.mkdir()
    product = directory / 'product.c'
    product.write_text(source)
    wrapper = directory / 'probe.c'
    preamble = 'int pgwt_build_hooks_mutant_seen;\n#define PGWT_HOOKS_SOURCE ' + json.dumps(str(product)) + '\n'
    if unit == 6:
        # P6's normal driver and accountant are used for page/COW tests. Its
        # build() wrapper still owns the usual PGWT_LIFE_IO instrumentation.
        wrapper.write_text('#ifdef __APPLE__\n#define _DARWIN_C_SOURCE\n#endif\n'
                           '#define _POSIX_C_SOURCE 200809L\n' + preamble +
                           '#include "' + str(ROOT / 'tests/pipeline_p6/build_hooks_disk.c') + '"\n')
        binary = p6.build(directory, os.environ.get('CC') or 'clang',
                          extra='-DPGWT_BUILD_HOOKS', life_source=wrapper)
        command = [str(binary), '--p6-build-hooks', str(scratch)]
    else:
        wrapper.write_text(preamble + '#include "' + str(ROOT / f'tests/pipeline_p{unit}/build_hooks.c') + '"\n')
        binary = directory / 'probe'
        command = shlex.split(os.environ.get('CC') or 'cc') + [
            '-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Werror', '-DPGWT_SORT_TEST',
            '-I' + str(CORE)] + shlex.split(os.environ.get('CFLAGS', ''))
        if unit == 4:
            command += ['-DPGWT_NORMALIZE_TEST', str(CORE / 'pure_sort.c'), str(CORE / 'pure_stream.c')]
        if distinct:
            command += ['-DPGWT_HOOKS_DISTINCT_ERRORS']
        command += [str(wrapper), '-o', str(binary)]
        result = subprocess.run(command, capture_output=True, text=True, timeout=300)
        if result.returncode:
            raise RuntimeError('BUILD_HOOKS BUILD_ERROR (not a kill): ' + result.stdout + result.stderr)
        command = [str(binary), str(scratch)]
    result = subprocess.run(command, capture_output=True, text=True, timeout=300)
    if result.stderr or result.returncode not in (0, 1):
        raise RuntimeError('BUILD_HOOKS RUNTIME_ERROR (not a kill): ' + result.stdout + result.stderr)
    require(not list(scratch.iterdir()), 'BUILD_HOOKS scratch cleanup')
    return result


def replace_once(source, before, after):
    require(source.count(before) == 1, 'BUILD_HOOKS unique mutant anchor: ' + before)
    return source.replace(before, after, 1)


def distinct_errors(source):
    # Production reports return -3 for both close and unlink. Distinguish only
    # those two results in a test build, otherwise last-error-wins is
    # observationally identical. Keep every caller/cleanup branch unchanged.
    before = '    return -3;\n}\n'
    start = source.index('static int build_disk_error(')
    end = source.index(before, start)
    return source[:end] + source[end:].replace(before,
        '    if (strstr(operation, ".close")) return -31;\n'
        '    if (strstr(operation, ".unlink")) return -32;\n' + before, 1)


def definitions(unit, source):
    # Mutate each reporter occurrence, including both P1.lseek sites and both
    # arms of P4's transfer. The intended assertion identifies the exact site.
    lines = source.splitlines(keepends=True)
    seen = {}
    for line in lines:
        if 'build_disk_error(' not in line or 'static int' in line:
            continue
        for name in re.findall(r'"(P[146]\.[a-z]+)"', line):
            seen[name] = seen.get(name, 0) + 1
            suffix = '-offset' if unit == 1 and name == 'P1.lseek' and seen[name] == 2 else ''
            label = 'P1.offset-lseek-report' if suffix else name + '-report'
            if unit == 4 and name in ('P4.pread', 'P4.pwrite'):
                removed = line.replace('return build_disk_error(writing ? "P4.pwrite":"P4.pread",errno);',
                    'return (pgwt_build_hooks_mutant_seen=1, -3);')
                # A dropped shared call has two witnesses; name its write arm.
                label = 'P4.pwrite-report'
            else:
                removed = re.sub(r'build_disk_error\("' + re.escape(name) + r'",\s*errno\)',
                                 '(pgwt_build_hooks_mutant_seen=1, -3)', line)
            if name != 'P4.pread':
                yield 'drop-' + name + suffix, line, removed, label, False
            else:
                label = 'P4.pread-report'
            swapped = line.replace('"' + name + '"', '"P0.wrong"')
            # Execute the marker on this failure line, preserving control flow.
            swapped = swapped.replace('build_disk_error(', '(pgwt_build_hooks_mutant_seen=1, build_disk_error(', 1)
            # Extra close paren immediately after the call, including ternary.
            swapped = swapped.replace('errno)', 'errno))', 1)
            yield 'swap-' + name + suffix, line, swapped, label, False
    yield ('scope-owner-P' + str(unit),
           '*previous_owner=build_disk_owner;*previous_report=build_disk_reporter;',
           '*previous_owner=NULL;*previous_report=build_disk_reporter;pgwt_build_hooks_mutant_seen=1;',
           'scope-nested', False)
    yield ('scope-reporter-P' + str(unit),
           '*previous_owner=build_disk_owner;*previous_report=build_disk_reporter;',
           '*previous_owner=build_disk_owner;*previous_report=NULL;pgwt_build_hooks_mutant_seen=1;',
           'scope-nested', False)
    if unit == 1:
        yield ('last-error-wins-P1', '            if (!rc) rc = removed;',
               '            pgwt_build_hooks_mutant_seen=1;rc = removed;', 'P1.first-error-wins', True)
    if unit == 4:
        yield ('last-error-wins-P4', 'int removed=build_disk_error("P4.unlink",errno);if (!rc) rc=removed;',
               'int removed=build_disk_error("P4.unlink",errno);pgwt_build_hooks_mutant_seen=1;rc=removed;',
               'P4.first-error-wins', True)
        yield ('record-bytes-P4', '4*sizeof(entry)+sizeof(catalog)+32+2*(sizeof(entry)+16)',
               '(pgwt_build_hooks_mutant_seen=1, 4*sizeof(entry)+sizeof(catalog)+31+2*(sizeof(entry)+16))',
               'P4.record-bytes', False)
    if unit == 6:
        yield ('flush-overflow-P6', 'if (f->page > UINT64_MAX - f->valid) return -4;',
               'if (f->page > UINT64_MAX - f->valid) { pgwt_build_hooks_mutant_seen=1;return 0; }',
               'P6.flush-overflow', False)
        yield ('record-bytes-P6', 'return sizeof(life_raw);',
               'return (pgwt_build_hooks_mutant_seen=1, sizeof(life_raw)-1);', 'P6.record-bytes', False)
        yield ('inclusive-lower-bound-P6',
               'index_lower(t, PGWT_A_OBSERVATION, after_id, false, true, &position)',
               '(pgwt_build_hooks_mutant_seen=1, index_lower(t, PGWT_A_OBSERVATION, after_id, false, false, &position))',
               'P6.page-exclusive', False)
        # Removing the public checked-call rollback commits the successful
        # inner page when descriptor release subsequently fails. Editing only
        # the inner sink path would be masked by this outer rollback.
        yield ('error-page-commit-P6',
               'if (last_id) *last_id = ((pgwt_waits_optional){false, 0}); if (more) *more = false)',
               'pgwt_build_hooks_mutant_seen=1)', 'P6.page-release-error-reset', False)



def suite(work, unit, *, p6=None, mutants=False):
    filename = {1: 'pure_sort.c', 4: 'pure_normalize.c', 6: 'pure_life.c'}[unit]
    source = (CORE / filename).read_text()
    # Pin the inventory independently of the loop, then account for every row
    # only after its intended assertion has killed a reached, built mutant.
    rows = list(definitions(unit, source)) if mutants else []
    names = [row[0] for row in rows]
    if mutants:
        require(len(names) == len(set(names)) == MUTANT_COUNTS[unit],
                f'BUILD_HOOKS P{unit} INVENTORY defined={len(names)} expected={MUTANT_COUNTS[unit]}')
    directory = work / f'build-hooks-P{unit}'
    directory.mkdir()
    clean = compile_run(directory / 'clean', unit, source, p6=p6)
    require(clean.returncode == 0, 'BUILD_HOOKS clean: ' + clean.stdout)
    print(clean.stdout, end='', flush=True)
    if unit in (1, 4):
        clean = compile_run(directory / 'distinct-errors', unit, distinct_errors(source), distinct=True)
        require(clean.returncode == 0, 'BUILD_HOOKS distinct clean: ' + clean.stdout)
    print(f'BUILD_HOOKS P{unit} CLEAN=PASS', flush=True)
    if not mutants:
        return
    killed = []
    for name, before, after, label, distinct in rows:
        changed = replace_once(source, before, after)
        if distinct:
            changed = distinct_errors(changed)
        run = compile_run(directory / name, unit, changed, distinct=distinct, p6=p6)
        require(run.returncode == 1 and f'HOOK_ASSERT {label} reached=1' in run.stdout,
                'BUILD_HOOKS SURVIVED_OR_UNREACHED ' + name + ': ' + run.stdout)
        print(f'BUILD_HOOKS KILLED {name} assertion={label} reached=1', flush=True)
        killed.append(name)
    require(killed == names,
            f'BUILD_HOOKS P{unit} INCOMPLETE killed={len(killed)} defined={len(names)}')
    print(f'BUILD_HOOKS P{unit} MUTANTS={len(killed)}/{len(names)} PASS', flush=True)


if __name__ == '__main__':
    import argparse
    import tempfile
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--unit', type=int, required=True, choices=(1, 4, 6))
    args = parser.parse_args()
    p6 = None
    if args.unit == 6:
        import test_pipeline_p6 as p6
    with tempfile.TemporaryDirectory(prefix='pgwt-build-hooks-') as name:
        suite(Path(name), args.unit, p6=p6, mutants=True)
