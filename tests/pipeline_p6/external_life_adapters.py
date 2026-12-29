#!/usr/bin/env python3
"""Guarded lifetime adapter proof. Run serially through check-lock.sh.

S alone generates immutable input archives. An S executable and three separately
linked candidate executables dump complete canonical builder representations;
Python compares their bytes. All scratch and mutations stay outside the tree.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import itertools
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / 'src/core'
DRIVER = Path(__file__).with_suffix('.c')
S = 'ecdcb1546e0d12ee3e1993dde15e38b14a32f5b0'
PINS = {
    'pure_life.c': '1efccb59a422f190a35aac8a982b13b707309adbec9af7863290fbb1e7030d3a',
    'pure_waits.c': '4b8e2b1630612d35217245727f0f9a0b6376a6a4d74a1a2b07cdeb1aaf76b9c7',
    'pure_accounting.c': '93b92e43ccf09dd71468a07da085b28f41ffe2df49486c305633afd551aa8555',
    'pure_sort.c': '36242684cd485ab5524c4e7f60b6ed558f927451c0b0105a892db38590018cbd',
    'pure_waits.h': '84a101da094a03ce6674ef910361705e4de49d382aec1f599b6c0e98d8ecb773',
    'pure_accounting.h': 'dab1133f003fd553946fa0b488d4d3c7ebcfd8ec37031ca4ec548a5b4b01a861',
    'pure_sort.h': '5efcc41057641c5ba67f143e64fc27d188cf9a54c9d6a36b602c79cc7732308c',
    'pure_stream.c': 'b5fe72090ca8b19c119d0f7dbcdd55f8da1359e5ade08899296a07893d01a1c5',
    'pure_stream.h': 'aa569aa5ca98b88514faa9f0c0541f1d847dd7e242bbd29a53613f0d5bcdb503',
}
COUNTERS = ('ordinals', 'indexes', 'cow')


def require(ok, assertion):
    if not ok:
        raise AssertionError(assertion)


def sha(path):
    result = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(block)
    return result.hexdigest()


def replace_once(text, old, new):
    require(text.count(old) == 1, 'MUTATION_ANCHOR ' + repr(old))
    return text.replace(old, new, 1)


def invoke(argv, *, expected=0):
    result = subprocess.run([str(x) for x in argv], capture_output=True, text=True, timeout=1800)
    require('runtime error:' not in result.stderr and 'Sanitizer' not in result.stderr,
            'SANITIZER_FINDING ' + result.stderr)
    if expected is not None:
        require(result.returncode == expected,
                'CHILD_EXIT command=' + shlex.join(map(str, argv)) +
                f' exit={result.returncode}\n' + result.stdout + result.stderr)
    return result


def reach(stats, mode):
    values = [stats[k] for k in COUNTERS]
    require(all(v > 0 for v in values) if mode == '1' else values == [0, 0, 0], 'U2_REACH')


class Build:
    def __init__(self, work, sanitize):
        self.work = work
        self.cc = shlex.split(os.environ.get('CC') or 'clang')
        self.flags = ['-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic',
                      '-D_POSIX_C_SOURCE=200809L']
        if sanitize:
            self.flags += ['-fsanitize=address,undefined', '-fno-sanitize-recover=all',
                           '-fno-omit-frame-pointer']
        self.oracle_dir = work / 'S'
        self.oracle_dir.mkdir()
        for name, pin in sorted(PINS.items()):
            data = subprocess.check_output(['git', 'show', f'{S}:src/core/{name}'], cwd=ROOT)
            digest = hashlib.sha256(data).hexdigest()
            require(digest == pin, 'ORACLE_PIN ' + name)
            (self.oracle_dir / name).write_bytes(data)
            print(f'L_ORACLE_PIN source={name} sha256={digest}', flush=True)
        self.hooks = work / 'entries.h'
        self.hooks.write_text('#include <stdint.h>\nextern uint64_t l_raw_emit_hits, l_injection_hits;\n')
        self.source = work / 'candidate-life.c'
        self.source.write_text(replace_once((CORE / 'pure_life.c').read_text(),
            '    life_raw copy = {raw->record, raw->ordinal};',
            '    life_raw copy = {raw->record, raw->ordinal};\n    ++l_raw_emit_hits;'))
        self.support = {}
        self.binaries = {}
        self.dependency_record()
        for mode in ('S', 'unset', '0', '1'):
            self.binaries[mode] = self.route(mode)

    def dependency_record(self):
        paths = [DRIVER, Path(__file__), *CORE.glob('pure_*.h')]
        paths += [CORE / name for name in ('pure_life.c', 'pure_life_build.c', 'pure_waits.c',
                                         'pure_accounting.c', 'pure_sort.c', 'pure_stream.c')]
        for path in sorted(set(paths)):
            print(f'L_DEPENDENCY path={path.relative_to(ROOT)} sha256={sha(path)}', flush=True)

    def command(self, source, obj, mode, extra=()):
        includes = (['-I' + str(self.oracle_dir)] if mode == 'S' else [])
        includes += ['-I' + str(CORE), '-I' + str(DRIVER.parent)]
        selection = [] if mode in ('S', 'unset') else ['-DPGWT_P6_EXTERNAL_BUILD=' + mode]
        return self.cc + self.flags + includes + selection + list(extra) + ['-c', str(source), '-o', str(obj)]

    def route(self, mode, *, life=None, name=None):
        directory = self.work / (name or ('build-' + mode))
        directory.mkdir()
        if mode not in self.support:
            objects = []
            sources = self.oracle_dir if mode == 'S' else CORE
            for stem in ('pure_stream', 'pure_waits', 'pure_accounting', 'pure_sort'):
                obj = directory / (stem + '.o')
                observer = ['-finstrument-functions'] if stem in ('pure_waits', 'pure_accounting') else []
                invoke(self.command(sources / (stem + '.c'), obj, mode, observer))
                objects.append(obj)
            if mode != 'S':
                obj = directory / 'u2.o'
                invoke(self.command(DRIVER, obj, '1',
                    ['-DL_U2_SOURCE=' + json.dumps(str(CORE / 'pure_life_build.c'))]))
                objects.append(obj)
            self.support[mode] = objects
        objects = self.support[mode].copy()
        obj = directory / 'driver.o'
        target = life or (self.oracle_dir / 'pure_life.c' if mode == 'S' else self.source)
        extra = ['-include', str(self.hooks), '-DL_LIFE_SOURCE=' + json.dumps(str(target))]
        if mode == 'S':
            extra.append('-DL_ORACLE')
        command = self.command(DRIVER, obj, mode, extra)
        invoke(command)
        objects.append(obj)
        binary = directory / 'driver'
        link = self.cc + self.flags + [str(p) for p in objects] + ['-o', str(binary)]
        invoke(link)
        require(all(('build-S' in str(p)) == (mode == 'S') for p in objects), 'SEPARATE_EXECUTABLES')
        print(f'L_BUILD route={mode} name={directory.name} compile_exit=0 link_exit=0 objects={len(objects)} '
              f'command={shlex.join(command)}', flush=True)
        return binary


def execute(binary, archive, first, last, output, scratch, *, constants=False, probe=False):
    result = invoke([binary, 'dump', archive, first, last, output, scratch, int(constants), int(probe)])
    stats = json.loads(result.stdout)
    require(stats['wa_entries'] == 0, 'W_A_LINK_ONLY')
    require(stats['cases'] == last - first and stats['immutable'] == last - first, 'INPUT_IMMUTABLE')
    require(stats['tokens'] > 0, 'SOURCE_TOKENS')
    return stats


def compare(expected, actual):
    with expected.open('rb') as a, actual.open('rb') as b:
        for number, (old, new) in enumerate(itertools.zip_longest(a, b), 1):
            require(old == new, f'CANONICAL_DIFFERENCE line={number} old={old!r} new={new!r}')


def rows(path, kind):
    with path.open() as stream:
        return [line.split() for line in stream if line.startswith(kind + ' ')]


def constants_check(path):
    private = rows(path, 'PRIVATE')
    require(len(private) == 1 and private[0][1] == private[0][2], 'PRIVATE_RAW_FLAG')
    tags = rows(path, 'TAG')
    require(len(tags) == 13 and all(int(row[1]) == i and row[2] == row[3]
                                  for i, row in enumerate(tags)), 'TREE_TAGS')
    categories = rows(path, 'CATEGORY')
    require(len(categories) == 6 and all(int(row[1]) == i and row[2] == row[3]
                                       for i, row in enumerate(categories)), 'CATEGORY_NAMES')
    require(len(rows(path, 'CATEGORY_NULL')) == 1, 'CATEGORY_OUT_OF_RANGE')
    indexes = rows(path, 'INDEX')
    for rank in range(6):
        entries = [r for r in indexes if r[1] == '1' and r[2] == '7' and int(r[6]) == rank]
        require(len(entries) == 1 and int(entries[0][5]) >> 33 == rank, 'PRIMARY.category_rank')
        view = [r for r in indexes if r[1] == '1' and r[2] == '12' and int(r[4]) == 7 + rank]
        require(len(view) == 1 and view[0][6] == categories[rank][4], 'COUNT_VIEW.word_code')
    require(len(rows(path, 'RAW')) == 2 and rows(path, 'NODE'), 'THREE_BUILDER_SMOKE')


def smoke(build):
    archive = build.work / 'constants.archive'
    invoke([build.binaries['S'], 'generate', archive, 1, 1, 1, build.work])
    original = sha(archive)
    oracle = build.work / 'constants-S.dump'
    oracle_stats = execute(build.binaries['S'], archive, 0, 1, oracle, build.work, constants=True)
    reach(oracle_stats, 'S');constants_check(oracle)
    outputs, stats = {}, {}
    for mode in ('unset', '0', '1'):
        path = build.work / ('constants-' + mode + '.dump')
        stats[mode] = execute(build.binaries[mode], archive, 0, 1, path, build.work, constants=True)
        compare(oracle, path);constants_check(path);reach(stats[mode], mode)
        outputs[mode] = path
    require(sha(archive) == original, 'ARCHIVE_IMMUTABLE')
    print(f'L_INPUT constants=1 histories=1 sha256={original} generated_by=S '
          f'wa_entries={sum(s["wa_entries"] for s in stats.values())} '
          'candidate_generation=unavailable', flush=True)
    return archive, oracle, outputs, stats


def identity(build, histories, seed, jobs):
    archive = build.work / 'identity.archive'
    generated = invoke([build.binaries['S'], 'generate', archive, histories, seed, 0, build.work])
    require(json.loads(generated.stdout)['wa_entries'] > 0, 'S_W_A_INPUT_GENERATION')
    original = sha(archive)
    chunks = [(i * histories // jobs, (i + 1) * histories // jobs) for i in range(jobs)]
    chunks = [(first, last) for first, last in chunks if first < last]

    def one(pair):
        first, last = pair
        old = build.work / f'identity-S-{first}.dump'
        new = build.work / f'identity-1-{first}.dump'
        oracle_stats = execute(build.binaries['S'], archive, first, last, old, build.work)
        stats = execute(build.binaries['1'], archive, first, last, new, build.work)
        reach(oracle_stats, 'S');reach(stats, '1');compare(old, new)
        return first, new, stats

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        results = sorted(pool.map(one, chunks))
    digest = hashlib.sha256()
    counts = dict.fromkeys(COUNTERS, 0)
    for _, path, stats in results:
        with path.open('rb') as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b''):
                digest.update(block)
        for key in counts:
            counts[key] += stats[key]
    require(sha(archive) == original, 'ARCHIVE_IMMUTABLE')
    print(f'L_IDENTITY histories={histories} seed={seed} jobs={jobs} differences=0 '
          f'input_sha256={original} digest={digest.hexdigest()} sanitizer_findings=0', flush=True)
    return digest.hexdigest(), counts


LOCAL = [
    ('LIFE_TAGS', '#define LIFE_TAGS 10u', '#define LIFE_TAGS 11u',
     ['old LIFE_TAGS', 'old COW_TREES', 'old COW_SUPPORT', 'old COW_MASK', 'old COW_COUNT']),
    ('COW_TREES', '#define COW_TREES (LIFE_TAGS + 3u)', '#define COW_TREES (LIFE_TAGS + 4u)', ['old COW_TREES']),
    ('COW_SUPPORT', '#define COW_SUPPORT LIFE_TAGS', '#define COW_SUPPORT (LIFE_TAGS + 1u)', ['old COW_SUPPORT']),
    ('COW_MASK', '#define COW_MASK (LIFE_TAGS + 1u)', '#define COW_MASK (LIFE_TAGS + 2u)', ['old COW_MASK']),
    ('COW_COUNT', '#define COW_COUNT (LIFE_TAGS + 2u)', '#define COW_COUNT (LIFE_TAGS + 3u)', ['old COW_COUNT']),
    ('COW_BASE', '#define COW_BASE (UINT64_C(1) << 63)', '#define COW_BASE (UINT64_C(1) << 62)', ['old COW_BASE']),
    ('COW_RAW_KEY', '#define COW_RAW_KEY UINT32_C(0x80000000)', '#define COW_RAW_KEY UINT32_C(0x40000000)', ['old private raw flag']),
]
HEADER = [
    ('PGWT_LB_TAGS', 'PGWT_LB_TAGS = 10', 'PGWT_LB_TAGS = 11', ['old LIFE_TAGS']),
    ('PGWT_LB_TREES', 'PGWT_LB_TREES = 13', 'PGWT_LB_TREES = 14', ['old COW_TREES']),
    ('PGWT_LB_COW_SUPPORT', 'PGWT_LB_COW_SUPPORT = 10', 'PGWT_LB_COW_SUPPORT = 11', ['old COW_SUPPORT']),
    ('PGWT_LB_COW_MASK', 'PGWT_LB_COW_MASK = 11', 'PGWT_LB_COW_MASK = 12', ['old COW_MASK']),
    ('PGWT_LB_COW_COUNT', 'PGWT_LB_COW_COUNT = 12', 'PGWT_LB_COW_COUNT = 13', ['old COW_COUNT']),
    ('PGWT_LB_COW_BASE', '#define PGWT_LB_COW_BASE (UINT64_C(1) << 63)',
     '#define PGWT_LB_COW_BASE (UINT64_C(1) << 62)', ['old COW_BASE']),
    ('PGWT_LB_COUNT_CATEGORIES', 'PGWT_LB_COUNT_CATEGORIES = 6', 'PGWT_LB_COUNT_CATEGORIES = 7', ['old count categories']),
]


def compile_controls(build):
    directory = build.work / 'compile-controls';directory.mkdir()
    source = directory / 'life.c';header = directory / 'pure_life_build.h'
    ordinary = (CORE / 'pure_life.c').read_text()
    interface = (CORE / 'pure_life_build.h').read_text()
    trials = 0
    for family, table, modes in [('LOCAL_LITERAL', LOCAL, ('unset', '0')),
                                  ('HEADER_LITERAL', HEADER, ('1',))]:
        for number, (name, old, new, pins) in enumerate(table):
            for mode in modes:
                source.write_text(ordinary);header.write_text(interface)
                command = build.command(source, directory / 'trial.o', mode)
                clean = invoke(command)
                require(not clean.stderr, 'COMPILE_CONTROL_CLEAN_DIAGNOSTIC')
                print(f'L_PRE control={family}[{number}] route={mode} source={name} clean_exit=0 '
                      f'header_sha256={sha(header)} command={shlex.join(command)}', flush=True)
                target = source if family == 'LOCAL_LITERAL' else header
                target.write_text(replace_once(target.read_text(), old, new))
                red = invoke(command, expected=None)
                errors = [line for line in red.stderr.splitlines() if re.search(r'\berror:', line)]
                found = []
                for line in errors:
                    matches = [pin for pin in pins if pin in line]
                    require('static assertion' in line and len(matches) == 1, 'COMPILE_CONTROL_UNRELATED ' + red.stderr)
                    found.extend(matches)
                require(red.returncode != 0 and sorted(found) == sorted(pins) and 'warning:' not in red.stderr,
                        'COMPILE_CONTROL_SURVIVED_OR_WRONG_PIN ' + red.stderr)
                print(f'L_COMPILE_RED control={family}[{number}] route={mode} source={name} clean_exit=0 '
                      f'exit={red.returncode} errors={len(errors)} messages={json.dumps(found)} '
                      f'header_sha256={sha(header)} assertion=PIN', flush=True)
                trials += 1
    return trials


def semantic_controls(build, archive, oracle, outputs, stats):
    clean_text = build.source.read_text()
    stride = list(map(int, rows(outputs['1'], 'STRIDE')[0][1:]))
    clean_raw = rows(outputs['1'], 'RAW')
    require(len(clean_raw) == 2 and stats['1']['raw_emit_hits'] == 2, 'RAW_RECORD_PRECONDITION')
    il = next(row for row in rows(outputs['1'], 'IL') if row[1:3] == ['0', '2'])
    cl = next(row for row in rows(outputs['1'], 'CL') if row[1] == '2')
    require(int(il[4]) > 0 and int(il[3]) >= 4096 and int(cl[3]) == 3 and int(cl[4]) > 0,
            'LAYOUT_PRECONDITIONS')
    specifications = [
        ('RAW_RECORD', '    life_raw copy = {raw->record, raw->ordinal};',
         '    life_raw copy = {raw->record, raw->ordinal};\n    ++copy.record.seq;++l_injection_hits;',
         'RAW.record.seq', 2,
         f'raw_count={len(clean_raw)} ordinal={clean_raw[0][2]} seq={clean_raw[0][11]} emit_hits={stats["1"]["raw_emit_hits"]}'),
        ('ABS_OFFSET', '        t->manifest.index_begin[tag] = layout->begin[tag];',
         '        t->manifest.index_begin[tag] = layout->begin[tag] +\n'
         '            (tag == PGWT_A_SUPPORT && layout->count[tag] ? (++l_injection_hits, sizeof(life_index)) : 0);',
         'LAYOUT.begin', True, f'count={il[4]} clean_begin={il[3]} stride={stride[1]} base=4096'),
        ('ROOT', '        t->roots[tree] = layout->root[tree];',
         '        t->roots[tree] = layout->root[tree] +\n'
         '            (tree == PGWT_A_SUPPORT && layout->count[tree] ? (++l_injection_hits, sizeof(cow_node)) : 0);',
         'LAYOUT.root', False, f'count={cl[3]} clean_root={cl[4]} stride={stride[2]} base=8'),
    ]
    detected = 0
    for name, old, new, assertion, probe, precondition in specifications:
        clean = outputs['1']
        if probe:
            clean = build.work / (name + '-clean.dump')
            clean_stats = execute(build.binaries['1'], archive, 0, 1, clean, build.work, constants=True, probe=probe)
            if probe == 2:
                require(clean_stats['ordinals'] > 0, 'RAW_CONTROL_REACH')
            else:
                reach(clean_stats, '1')
        print(f'L_PRE control={name} route=1 {precondition} differences=0', flush=True)
        source = build.work / (name + '.c');source.write_text(replace_once(clean_text, old, new))
        binary = build.route('1', life=source, name='control-' + name)
        changed = build.work / (name + '.dump')
        measured = execute(binary, archive, 0, 1, changed, build.work, constants=True, probe=probe)
        require(measured['injection_hits'] > 0, name + '_REACHED')
        differences = []
        with clean.open() as a, changed.open() as b:
            for before, after in itertools.zip_longest(a, b):
                if before != after:
                    require(before is not None and after is not None, name + '_UNRELATED_LENGTH')
                    differences.append((before.split(), after.split()))
        require(differences, name + '_SURVIVED')
        for before, after in differences:
            field = 11 if name == 'RAW_RECORD' else 3 if name == 'ABS_OFFSET' else 4
            kind = 'RAW' if name == 'RAW_RECORD' else 'IL' if name == 'ABS_OFFSET' else 'CL'
            delta = 1 if name == 'RAW_RECORD' else stride[1] if name == 'ABS_OFFSET' else stride[2]
            expected = before.copy();expected[field] = str(int(before[field]) + delta)
            require(before[0] == kind and after == expected, name + '_UNRELATED_DIFFERENCE ' + repr((before, after)))
        print(f'L_RED control={name} route=1 compiled=1 reached=1 differences={len(differences)} '
              f'injection_hits={measured["injection_hits"]} assertion={assertion}', flush=True)
        detected += 1
    # The unselected executable has the identical entry counters linked in.
    compare(oracle, outputs['unset'])
    print('L_PRE control=REACH route=unset differences=0', flush=True)
    try:
        reach(stats['unset'], '1')
    except AssertionError as error:
        require(str(error) == 'U2_REACH', 'REACH_UNRELATED')
    else:
        raise AssertionError('REACH_SURVIVED')
    values = stats['unset']
    print('L_RED control=REACH route=unset compiled=1 reached=1 differences=0 u2_calls '
          f'ordinals={values["ordinals"]} indexes={values["indexes"]} cow={values["cow"]} assertion=U2_REACH', flush=True)
    return detected + 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ('build-only', 'constants', 'identity', 'sanitize', 'controls', 'cases', 'failures'):
        parser.add_argument('--' + flag, action='store_true')
    parser.add_argument('--histories', type=int, default=4096)
    parser.add_argument('--seed', type=int, default=202612026)
    parser.add_argument('--jobs', type=int, default=1)
    parser.add_argument('--control-set', choices=('l1', 'all'), default='l1')
    args = parser.parse_args()
    if args.cases or args.failures or args.control_set == 'all':
        parser.error('L2 selection unavailable in L1: --cases, --failures and --control-set all require L2')
    if args.histories < 1 or args.seed < 1 or args.seed >= 2**64 or not 1 <= args.jobs <= 32:
        parser.error('histories and seed must be positive, seed < 2^64, and jobs in 1..32')
    if not (args.build_only or args.constants or args.identity or args.controls):
        parser.error('select --build-only, --constants, --identity or --controls')
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix='pgwt-life-adapters-') as name:
        build = Build(Path(name), args.sanitize)
        if not (args.constants or args.identity or args.controls):
            print(f'L_ADAPTERS_BUILD routes={len(build.binaries)} build_exit=0 elapsed_s={time.monotonic()-start:.3f}')
            return
        archive, oracle, outputs, stats = smoke(build)
        digests = {mode: sha(path) for mode, path in outputs.items()}
        if args.identity:
            digests['1'], extra = identity(build, args.histories, args.seed, args.jobs)
            for counter in COUNTERS:
                stats['1'][counter] += extra[counter]
        if args.controls:
            trials = compile_controls(build)
            semantic = semantic_controls(build, archive, oracle, outputs, stats)
            print(f'L_CONTROLS control_set=l1 compile_trials={trials} semantic={semantic} detected={trials+semantic}', flush=True)
        for mode in ('unset', '0', '1'):
            reach(stats[mode], mode)
            print(f'L_ADAPTERS PASS stage=L1 macro={mode} differences=0 u2_calls '
                  f'ordinals={stats[mode]["ordinals"]} indexes={stats[mode]["indexes"]} cow={stats[mode]["cow"]} '
                  f'digest={digests[mode]} sanitizer_findings=0 elapsed_s={time.monotonic()-start:.3f}', flush=True)


if __name__ == '__main__':
    try:
        main()
    except (AssertionError, OSError, subprocess.SubprocessError, ValueError) as error:
        print(f'L_ADAPTERS FAIL {error}', file=sys.stderr, flush=True)
        sys.exit(1)
