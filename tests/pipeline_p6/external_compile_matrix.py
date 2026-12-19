#!/usr/bin/env python3
"""Strict translation-unit matrix. Invoke serially through check-lock.sh.

Include fragments are compiled in their real parent translation unit; each
printed row names that context. No warnings are disabled. Objects and control
sources live outside the checkout. CC may include compiler arguments.
"""
import argparse
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / 'tests/pipeline_p6'
CORE = ROOT / 'src/core'
FLAGS = ['-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic', '-O1']


def include(path):
    return '#include ' + json.dumps(str(path)) + '\n'


def contexts(work):
    """Use the production builders' include graph, without linking or running."""
    hooks = work / 'life_counter.h'
    hooks.write_text('void pgwt_life_test_work(unsigned, __UINT64_TYPE__);\n'
                     '#define PGWT_LIFE_WORK(k,n) pgwt_life_test_work(k,n)\n'
                     'void pgwt_life_test_batch_work(__UINT64_TYPE__);\n'
                     '#define PGWT_WAITS_WORK(n) pgwt_life_test_batch_work(n)\n'
                     'void pgwt_a_mutant_reached(void);\n')
    driver_flags = ['-DPGWT_ACCOUNTING_TEST', '-include', str(hooks)]
    result = {}
    for path in sorted(CORE.glob('*.c')) + sorted(HERE.glob('*.c')):
        result[path] = (path, [], 'standalone')
    memory_flags = ['-DPGWT_SORT_TEST', '-DPGWT_NORMALIZE_TEST', '-include',
                    str(HERE / 'rebuild_memory_hooks.h')]
    for name in ('external_waits.c', 'rebuild_memory_driver.c', 'rebuild_memory_probe.c'):
        result[HERE / name] = (HERE / name, memory_flags, 'rebuild_memory.build hooks')
    result[HERE / 'rebuild_memory_runtime_test.c'] = (
        HERE / 'rebuild_memory_runtime_test.c', memory_flags + ['-DP6_U1R_REQUIRED_FLAG=73'],
        'runtime integration builder extra_flags')
    # These are include fragments, not independent drivers. Enabling both
    # optional includes also exercises build_hooks.c and migration.c.
    for name in ('adapter.c', 'concurrency.c', 'io_retry.c', 'build_hooks.c',
                 'migration.c', 'driver.c'):
        result[HERE / name] = (HERE / 'driver.c', driver_flags +
                              ['-DPGWT_BUILD_HOOKS', '-DPGWT_P6_MIGRATION'], 'driver.c')
    sys.path.insert(0, str(HERE))
    from ordinary_product import driver_body
    body = work / 'p0_driver.inc'
    driver_body(HERE / 'driver.c', body)
    result[HERE / 'ordinary_product.c'] = (HERE / 'ordinary_product.c', driver_flags +
                                          ['-DP0_P6_DRIVER=' + json.dumps(str(body))],
                                          'ordinary P6 driver with P0 work receipts')
    disk = work / 'disk.c'
    disk.write_text('#ifdef __APPLE__\n#define _DARWIN_C_SOURCE\n#endif\n'
                    '#define _POSIX_C_SOURCE 200809L\n'
                    'int pgwt_build_hooks_mutant_seen;\n'
                    '#define PGWT_HOOKS_SOURCE ' + json.dumps(str(CORE / 'pure_life.c')) + '\n' +
                    include(HERE / 'build_hooks_disk.c'))
    result[HERE / 'build_hooks_disk.c'] = (disk, driver_flags, 'build-hooks product wrapper')
    # contract_waits.c is included in the P2 adapter. Keep its actual caller
    # reachable, including under GCC's unused-function diagnostics.
    contract = work / 'contract.c'
    contract_adapter = work / 'contract-adapter.c'
    adapter = (ROOT / 'tests/pipeline_p2/adapter.c').read_text()
    before = 'int rc=pgwt_waits_evaluate(&in,&cursor,&a->memory,&sink,&out);'
    if adapter.count(before) != 1:
        raise AssertionError('MATRIX contract adapter anchor')
    contract_adapter.write_text(include(HERE / 'contract_waits.c') + adapter.replace(
        before, 'int rc=p6_contract_waits_evaluate(&in,&cursor,&a->memory,&sink,&out);'))
    contract_driver = (ROOT / 'tests/pipeline_p2/driver.c').read_text()
    if contract_driver.count('#include "adapter.c"') != 1:
        raise AssertionError('MATRIX contract driver include')
    contract.write_text(contract_driver.replace('#include "adapter.c"', include(contract_adapter).strip(), 1))
    result[HERE / 'contract_waits.c'] = (contract, [], 'P2 retained adapter')
    return result


def compile_one(compiler, path, obj, extra=()):
    command = compiler + FLAGS + ['-I' + str(CORE), '-I' + str(HERE)] + list(extra)
    command += ['-c', str(path), '-o', str(obj)]
    return command, subprocess.run(command, capture_output=True, text=True, timeout=300)


def controls(compiler, work, recipes):
    version = subprocess.check_output(compiler + ['--version'], text=True)
    if 'clang' in version.lower():
        print('COMPILE_CONTROL misleading-indentation GCC_ONLY not_exercised compiler=clang', flush=True)
    else:
        source = work / 'misleading.c'
        driver = (HERE / 'ordinary_product.c').read_text()
        anchor = '    *total += count;'
        if driver.count(anchor) != 1:
            raise AssertionError('MATRIX misleading driver control anchor')
        source.write_text(driver.replace(anchor, '    if (count) *total += count; p0_batch++;', 1))
        command, result = compile_one(compiler, source, work / 'misleading.o',
                                      recipes[HERE / 'ordinary_product.c'][1])
        if result.returncode == 0 or 'misleading-indentation' not in result.stderr:
            raise AssertionError('MATRIX_MISLEADING_INDENTATION control survived: ' + shlex.join(command) +
                                 '\n' + result.stderr)
        print('COMPILE_CONTROL misleading-indentation RED assertion=MATRIX_MISLEADING_INDENTATION', flush=True)
    source = work / 'empty.c'
    original = (CORE / 'pure_life_build.c').read_text()
    anchor = 'typedef int pgwt_p6_external_build_disabled;'
    if original.count(anchor) != 1:
        raise AssertionError('MATRIX disabled declaration control anchor')
    source.write_text(original.replace(anchor, '', 1))
    _, result = compile_one(compiler, source, work / 'empty.o', ['-DPGWT_P6_EXTERNAL_BUILD=0'])
    markers = ('empty translation unit', 'empty-translation-unit', 'at least one declaration')
    if result.returncode == 0 or not any(marker in result.stderr for marker in markers):
        raise AssertionError('MATRIX_DISABLED_TU control did not reject empty TU: ' + result.stderr)
    print('COMPILE_CONTROL disabled-TU RED assertion=MATRIX_DISABLED_TU', flush=True)


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    started = time.monotonic()
    compiler = shlex.split(os.environ.get('CC') or 'clang')
    passed = 0
    try:
        with tempfile.TemporaryDirectory(prefix='pgwt-p6-compile-') as name:
            work = Path(name)
            recipes = contexts(work)
            # Contexts shared by fragments compile once per setting, while
            # every file still has an explicit accounting row.
            cache = {}
            for path, (translation_unit, extra, label) in recipes.items():
                for setting in ('unset', '0', '1'):
                    key = (translation_unit, tuple(extra), setting)
                    if key not in cache:
                        macro = [] if setting == 'unset' else ['-DPGWT_P6_EXTERNAL_BUILD=' + setting]
                        command, result = compile_one(compiler, translation_unit,
                            work / ('object-' + str(len(cache)) + '.o'), extra + macro)
                        if result.returncode:
                            raise AssertionError('MATRIX_BUILD ' + shlex.join(command) + '\n' + result.stderr)
                        cache[key] = True
                    passed += 1
                    print(f'COMPILE file={path.relative_to(ROOT)} macro={setting} context={label} PASS', flush=True)
            controls(compiler, work, recipes)
            print(f'COMPILE_MATRIX PASS files={len(recipes)} settings=3 cells={passed} '
                  f'compiler={shlex.join(compiler)} elapsed_s={time.monotonic()-started:.3f}', flush=True)
        return 0
    except (AssertionError, OSError, subprocess.SubprocessError) as error:
        print('COMPILE_MATRIX FAIL ' + str(error), file=sys.stderr, flush=True)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
