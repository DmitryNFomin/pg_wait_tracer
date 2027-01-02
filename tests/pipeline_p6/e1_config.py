#!/usr/bin/env python3
"""Unregistered E1 regression; run through scripts/check-lock.sh.

Each negative source runs the same row/checker as its clean twin. Infrastructure
failures and crashes never count as a killed control. All artifacts are temporary.
"""
import argparse
from collections import Counter
import importlib.util
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import types

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / 'src/core'
sys.path.insert(0, str(ROOT / 'tests'))
HERE = Path(__file__).resolve().parent
ROWS = ('validation-null', 'validation-alloc', 'validation-release',
        'validation-path-null', 'validation-path-empty', 'buffer-zero',
        'fan-zero', 'positive', 'minimum', 'fan-bounds', 'machine',
        'sparse', 'workspace', 'sort-backstop')

# Each entry protects the sorter open beside it, including repeated types.
FIT_SITES = {
    'pure_waits.c': ('x_key',),  # x_build_index: pgwt_sort_open(..., &x->sorter)
    'pure_accounting.c': ('ae_value',),  # ae_sorted: pgwt_sort_open(..., &p->sorter)
    'pure_life_build.c': (
        'pgwt_lb_raw',    # pgwt_life_build_ordinals: lb_open(..., &sort)
        'pgwt_lb_index',  # lb_indexes_stream: lb_open(..., &input)
        'lb_positioned',  # lb_indexes_stream: lb_open(..., &reduced)
        'pgwt_lb_node',   # lb_join: lb_open(..., &resolved)
        'pgwt_lb_node',   # lb_cow_tree: lb_open(..., &input)
        'lb_positioned',  # lb_cow_tree: lb_open(..., &output)
    ),
}


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def invoke(argv, **kwargs):
    print('E1_COMMAND ' + shlex.join(map(str, argv)), flush=True)
    result = subprocess.run(list(map(str, argv)), capture_output=True, text=True, timeout=300, **kwargs)
    require(len(result.stdout) + len(result.stderr) < 16 * 1024 * 1024, 'log ceiling')
    return result


def fit_assertion_control(work):
    expected = Counter((file, record) for file, records in FIT_SITES.items()
                       for record in records)
    scanned = Counter()
    assertion = re.compile(
        r'_Static_assert\s*\(\s*PGWT_LB_FITS\s*\(\s*(\w+)\s*\)\s*,\s*'
        r'"external buffer must fit (\w+)"\s*\)\s*;')
    for file in FIT_SITES:
        text = (CORE / file).read_text()
        sites = assertion.findall(text)
        require(len(sites) == len(re.findall(r'_Static_assert\s*\(\s*PGWT_LB_FITS\b', text)),
                'E1 fit assertion format ' + file)
        require(all(record == message for record, message in sites),
                'E1 fit assertion message ' + file)
        scanned.update((file, record) for record, _ in sites)
    require(scanned == expected,
            'E1 fit source inventory missing=' + str(expected - scanned) +
            ' extra=' + str(scanned - expected))

    clean = work / 'fit-clean'
    lowered = work / 'fit-lowered'
    shutil.copytree(CORE, clean)
    shutil.copytree(CORE, lowered)
    header = lowered / 'pure_life_build.h'
    text = header.read_text()
    minimum = '#define PGWT_LB_MIN_BUFFER 512u'
    require(text.count(minimum) == 1, 'E1 fit minimum anchor')
    header.write_text(text.replace(minimum, '#define PGWT_LB_MIN_BUFFER 16u', 1))
    compiler = shlex.split(os.environ.get('CC') or '/usr/bin/clang')
    flags = ['-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic',
             '-DPGWT_ACCOUNTING_TEST'] + shlex.split(os.environ.get('CFLAGS', ''))
    flags += ['-DPGWT_P6_EXTERNAL_BUILD=1', '-fsyntax-only', '-fdiagnostics-color=never']
    diagnosed = Counter()
    # Restrict matching to diagnostic lines: compiler source excerpts repeat
    # the message and must not count as another assertion failure.
    diagnostic = re.compile(r'^(.+?):\d+(?::\d+)?: (?:fatal )?error: (.*)$', re.MULTILINE)
    message = re.compile(r'external buffer must fit (\w+)\b')
    for file in FIT_SITES:
        twin = invoke(compiler + flags + ['-I' + str(clean), clean / file])
        require(twin.returncode == 0,
                'E1 fit clean BUILD_ERROR\n' + twin.stdout + twin.stderr)
        broken = invoke(compiler + flags + ['-I' + str(lowered), lowered / file])
        errors = diagnostic.findall(broken.stderr)
        file_diagnosed = Counter()
        for path, error in errors:
            match = message.search(error)
            require(Path(path) == lowered / file and match is not None,
                    'E1 fit unrelated diagnostic ' + path + ': ' + error)
            file_diagnosed[(file, match.group(1))] += 1
        file_expected = Counter({site: n for site, n in expected.items() if site[0] == file})
        require(file_diagnosed == file_expected,
                'E1 fit diagnostic inventory missing=' + str(file_expected - file_diagnosed) +
                ' extra=' + str(file_diagnosed - file_expected))
        require(broken.returncode > 0, 'E1 fit lowered compile survived/crashed ' + file)
        diagnosed.update(file_diagnosed)
    require(diagnosed == expected,
            'E1 fit diagnostic inventory missing=' + str(expected - diagnosed) +
            ' extra=' + str(diagnosed - expected))
    for file, records in FIT_SITES.items():
        print('E1_CONFIG_FIT file=' + file + ' sites=' + ','.join(records) +
              ' matched=' + str(sum(n for (source, _), n in diagnosed.items() if source == file)),
              flush=True)
    print('E1_CONFIG_CONTROL RED macro=1 mutant=lower-fit-minimum assertion=fit-sites', flush=True)


def build(work, macro, *, life=None, sorter=None):
    binary = work / 'probe'
    flags = [] if macro == 'unset' else ['-DPGWT_P6_EXTERNAL_BUILD=' + macro]
    text = (life or CORE / 'pure_life.c').read_text()
    anchor = 'int rc = tape_open(t, config, &token);'
    require(text.count(anchor) == 1, 'E1 sparse tape observation anchor')
    observed = work / 'observed-life.c'
    observed.write_text(text.replace(anchor, anchor + '\n    if (!rc) e1_sparse_tape(t);'))
    flags += ['-DE1_LIFE_SOURCE=' + json.dumps(str(observed))]
    command = shlex.split(os.environ.get('CC') or '/usr/bin/clang') + [
        '-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic',
        '-DPGWT_ACCOUNTING_TEST', '-I' + str(CORE)]
    command += shlex.split(os.environ.get('CFLAGS', '')) + flags
    command += [HERE / 'e1_config.c'] + [CORE / (name + '.c') for name in
        ('pure_stream', 'pure_waits', 'pure_accounting', 'pure_life_build')]
    command += [sorter or CORE / 'pure_sort.c', '-o', binary]
    result = invoke(command)
    require(result.returncode == 0, 'E1 BUILD_ERROR not a kill\n' + result.stdout + result.stderr)
    return binary


def trial(work, binary, row, red=False):
    work.mkdir()
    result = invoke([binary, row], cwd=work)
    require(not result.stderr, 'E1 runtime stderr not a kill ' + result.stderr)
    if red:
        require(result.returncode == 1 and 'E1_ASSERT FAIL row=' + row + ' ' in result.stdout,
                'E1 control survived/crashed/unrelated ' + result.stdout)
    else:
        require(result.returncode == 0 and 'E1_CONFIG_ROW PASS row=' + row in result.stdout,
                'E1 clean failed ' + result.stdout)
        require(not list(work.iterdir()), 'E1 clean scratch residual')
    print(result.stdout, end='', flush=True)
    return result


def controls(macro):
    # Explicit accept-invalid controls stop in the helper assertion before an
    # invalid pointer can reach a dereference. The tested rejection is semantic.
    invalid = {'null': '!input', 'alloc': '!input->memory.alloc',
               'release': '!input->memory.release', 'path-null': '!input->scratch_dir',
               'path-empty': '!*input->scratch_dir'}
    for name, predicate in invalid.items():
        guard = ('input && ' if name != 'null' else '')
        if name == 'path-empty':
            guard += 'input->scratch_dir && '
        yield ('validation-' + name, 'accept-' + name, 'life',
               '    if (!input || !input->memory.alloc || !input->memory.release ||',
               '    if (' + guard + predicate + ') return 0;\n'
               '    if (!input || !input->memory.alloc || !input->memory.release ||')
    yield ('buffer-zero', 'omit-buffer-default', 'life',
           'normalized->buffer_bytes = 65536;', 'normalized->buffer_bytes = 0;')
    yield ('buffer-zero', 'wrong-buffer-default', 'life',
           'normalized->buffer_bytes = 65536;', 'normalized->buffer_bytes = 8388608;')
    yield ('fan-zero', 'omit-fan-default', 'life',
           'normalized->fan_in = 8;', 'normalized->fan_in = 0;')
    yield ('fan-zero', 'wrong-fan-default', 'life',
           'normalized->fan_in = 8;', 'normalized->fan_in = 16;')
    yield ('positive', 'enlarge-positive', 'life',
           '    *normalized = *input;',
           '    *normalized = *input;\n    if (normalized->buffer_bytes) normalized->buffer_bytes *= 2;')
    for name, before, after in (
        ('lower', 'normalized->fan_in < 2', 'normalized->fan_in < 1'),
        ('upper', 'normalized->fan_in > 64', 'normalized->fan_in > 65'),
        ('two', 'normalized->fan_in < 2', 'normalized->fan_in <= 2'),
        ('sixty-four', 'normalized->fan_in > 64', 'normalized->fan_in >= 64')):
        yield ('fan-bounds', 'fan-' + name, 'life', before, after)
    for row, variable, sorts in (('machine', 'c', 'true'),
                                 ('sparse', 'config', 'true'),
                                 ('workspace', 'config', 'false')):
        anchor = 'life_config_normalize(' + variable + ', &normalized, ' + sorts + ')'
        yield (row, 'bypass-' + row, 'life', anchor, '(normalized = *' + variable + ', 0)')
    yield ('sparse', 'sparse-tape-buffer', 'life',
           'f->buffer_bytes = c->buffer_bytes ? c->buffer_bytes : 65536;',
           'f->buffer_bytes = 32768;')
    if macro == '1':
        yield ('sparse', 'sparse-tape-fan', 'life',
               't->build_config = *c;', 't->build_config = *c; t->build_config.fan_in = 16;')
        yield ('sparse', 'sparse-raw-copy', 'life',
               '    config = &normalized;\n    life_tape *t = NULL;',
               '    life_tape *t = NULL;')
        yield ('minimum', 'accept-small', 'life',
               'sorts && normalized->buffer_bytes < PGWT_LB_MIN_BUFFER', 'false && sorts')
        yield ('minimum', 'reject-minimum', 'life',
               'normalized->buffer_bytes < PGWT_LB_MIN_BUFFER', 'normalized->buffer_bytes <= PGWT_LB_MIN_BUFFER')
        yield ('workspace', 'workspace-not-exempt', 'life',
               'life_config_normalize(config, &normalized, false)', 'life_config_normalize(config, &normalized, true)')
    else:
        yield ('minimum', 'ordinary-minimum', 'life',
               '    (void)sorts;', '    if (sorts && normalized->buffer_bytes < 512) return -4;')
    yield ('sort-backstop', 'sort-width-weakened', 'sort',
           'c->buffer_bytes < minimum', 'c->buffer_bytes + 1 < minimum')
    yield ('sort-backstop', 'sort-width-exclusive', 'sort',
           'c->buffer_bytes < minimum', 'c->buffer_bytes <= minimum')


def disk64(work, macro, with_controls):
    p6 = load(ROOT / 'tests/test_pipeline_p6.py', 'e1_disk_p6')
    hooks = load(ROOT / 'tests/pipeline_build_hooks.py', 'e1_disk_hooks')
    native = p6.build
    def external_build(directory, compiler, extra='', **kwargs):
        flags = extra + ('' if macro == 'unset' else ' -DPGWT_P6_EXTERNAL_BUILD=' + macro)
        kwargs['objects'] = tuple(kwargs.get('objects', ())) + (CORE / 'pure_sort.c', CORE / 'pure_life_build.c')
        return native(directory, compiler, extra=flags, **kwargs)
    p6.build = external_build
    source = (CORE / 'pure_life.c').read_text()
    result = hooks.compile_run(work / 'disk-clean', 6, source, p6=p6)
    require(result.returncode == 0, 'E1 disk64 clean ' + result.stdout)
    print(result.stdout, end='', flush=True)
    print('E1_CONFIG_ROW PASS row=disk64 macro=' + macro, flush=True)
    if with_controls:
        recipe = next(r for r in hooks.definitions(6, source) if r[0] == 'drop-P6.fwrite')
        name, before, after, label, _ = recipe
        changed = hooks.replace_once(source, before, after)
        result = hooks.compile_run(work / 'disk-red', 6, changed, p6=p6)
        require(result.returncode == 1 and 'HOOK_ASSERT ' + label + ' reached=1' in result.stdout,
                'E1 disk64 control survived/crashed ' + result.stdout)
        print('E1_CONFIG_CONTROL RED row=disk64 mutant=' + name + ' ' + result.stdout.strip(), flush=True)


def check_widths(records, families):
    require(records and {r[0] for r in records} == families, 'E1 WIDTH family coverage')
    require(all(0 < r[1] <= (512 // 2 - 8) for r in records), 'E1 WIDTH minimum exceeded')


def all_families(work, with_controls):
    route = load(HERE / 'external_route.py', 'e1_config_route')
    native = route.check_sorters
    records = []
    def checked(operation):
        for event in operation['events']:
            if event['kind'] == 'sort_begin':
                require(0 < event['width'] <= 248, 'E1 WIDTH minimum exceeded')
                records.append((event['family'], event['width']))
        return native(operation)
    route.check_sorters = checked
    saved = sys.argv
    try:
        sys.argv = ['external_route.py', '--cases', 'all', '--phases', '--generated', '0',
                    '--jobs', '4', '--out', str(work / 'all-families')]
        require(route.main() == 0, 'E1 all-family native verdict')
    finally:
        sys.argv = saved
    # Independent of the measured events: read the external sort-open call
    # graph in pure_life.c (raw_ordinal_index, tape_build_indexes, cow_build),
    # pure_waits.c:x_build_index and pure_accounting.c:ae_sorted. The route
    # observer names these five callers at external_route.c:r_sort_event.
    families = {'life.raw_ordinal', 'life.index', 'life.cow', 'waits', 'accounting'}
    print('E1_WIDTH_EXPECTED families=' + ','.join(sorted(families)) +
          ' sources=pure_life.c:raw_ordinal_index,tape_build_indexes,cow_build;'
          'pure_waits.c:x_build_index;pure_accounting.c:ae_sorted', flush=True)
    check_widths(records, families)
    print('E1_WIDTH PASS maximum=' + str(max(r[1] for r in records)) +
          ' widths=' + ','.join(map(str, sorted({r[1] for r in records}))) +
          ' families=' + ','.join(sorted(families)) + ' events=' + str(len(records)), flush=True)
    if with_controls:
        missing = next(iter(sorted(families)))
        for name, broken in (('missing-family', [r for r in records if r[0] != missing]),
                             ('too-wide', records + [(next(iter(families)), 249)])):
            try:
                check_widths(broken, families)
            except AssertionError as error:
                print('E1_CONFIG_CONTROL RED row=width mutant=' + name + ' ' + str(error), flush=True)
            else:
                raise AssertionError('E1 width control survived ' + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--macros', default='unset,0,1')
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--all-families', action='store_true')
    parser.add_argument('--measure-widths', action='store_true')
    args = parser.parse_args()
    macros = args.macros.split(',')
    require(macros and all(m in ('unset', '0', '1') for m in macros), 'E1 invalid macros')
    with tempfile.TemporaryDirectory(prefix='e1-config-') as name:
        work = Path(name)
        if args.controls:
            fit_assertion_control(work)
        for macro in macros:
            directory = work / ('macro-' + macro); directory.mkdir()
            binary = build(directory, macro)
            for row in ROWS:
                trial(directory / ('clean-' + row), binary, row)
            if args.controls:
                for row, mutant, kind, before, after in controls(macro):
                    original = (CORE / ('pure_life.c' if kind == 'life' else 'pure_sort.c')).read_text()
                    require(original.count(before) == 1, 'E1 BAD_ANCHOR ' + mutant)
                    child = directory / mutant; child.mkdir()
                    source = child / 'candidate.c'; source.write_text(original.replace(before, after, 1))
                    changed = build(child, macro, **({'life': source} if kind == 'life' else {'sorter': source}))
                    result = trial(child / 'trial', changed, row, red=True)
                    red = next(line for line in result.stdout.splitlines() if line.startswith('E1_ASSERT FAIL'))
                    print('E1_CONFIG_CONTROL RED macro=' + macro + ' mutant=' + mutant + ' ' + red, flush=True)
            disk64(directory, macro, args.controls)
        if args.all_families or args.measure_widths:
            require('1' in macros, 'E1 widths require macro 1')
            all_families(work, args.controls)
    print('E1_CONFIG PASS macros=' + ','.join(macros), flush=True)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (AssertionError, OSError, subprocess.SubprocessError) as error:
        print('E1_CONFIG_ERROR ' + str(error), file=sys.stderr)
        sys.exit(1)
