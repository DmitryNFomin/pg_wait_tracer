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
SANITIZE = False
SANITIZER_CHILDREN = 0
NAMED_CATEGORIES = set()
IDENTITY_DIGEST = '3ff0511edf692623424d26c9162e3deff7021cec657ef3a2a82ded10313c6874'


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


def invoke(argv, *, expected=0, instrumented=False):
    global SANITIZER_CHILDREN
    result = subprocess.run([str(x) for x in argv], capture_output=True, text=True, timeout=1800)
    if instrumented:
        SANITIZER_CHILDREN += 1
        require('runtime error:' not in result.stderr and 'Sanitizer' not in result.stderr,
                'SANITIZER_FINDING ' + result.stderr)
    if expected is not None:
        require(result.returncode == expected,
                'CHILD_EXIT command=' + shlex.join(map(str, argv)) +
                f' exit={result.returncode}\n' + result.stdout + result.stderr)
    return result


def verify_plan(result):
    scheduled = re.findall(r'^L_PLAN scheduled=(\S+)', result.stderr, re.MULTILINE)
    completed = re.findall(r'^L_PLAN completed=(\S+)', result.stderr, re.MULTILINE)
    require(len(scheduled) == 1 and scheduled == completed, 'CHILD_SCHEDULE_COMPLETION')


def print_child(stats, result, label):
    print(f'L_CHILD id={label} external={stats["external"]} sanitize={stats["sanitize"]} '
          f'wa_entries={stats["wa_entries"]} u2_calls '
          + ' '.join(f'{key}={stats[key]}' for key in COUNTERS)
          + ' plan_entries=' + json.dumps(stats['expected'],separators=(',',':'))
          + ' unit_successes=' + json.dumps(stats['u2_success'],separators=(',',':'))
          + ' adapter_successes=' + json.dumps(stats['success'],separators=(',',':'))
          + ' ' + result.stderr.replace('\n',' ').strip(),flush=True)


def generate_input(build, args):
    result = invoke([build.binaries['S'], 'generate', *args], instrumented=SANITIZE)
    stats = json.loads(result.stdout)
    require(stats['sanitize'] == int(SANITIZE), 'GENERATOR_SANITIZER')
    verify_plan(result)
    print_child(stats,result,'generate-'+Path(args[0]).stem)
    return result


def reach(stats, mode):
    values = [stats[k] for k in COUNTERS]
    require(values == stats['expected'] if mode == '1' else values == [0, 0, 0], 'U2_REACH')
    require(stats['entries'] == stats['expected'], 'DECLARED_PLAN_ENTRIES')
    expected_success = stats['success'].copy()
    # The explicitly named invalid raw-count witness lets U succeed with fewer
    # cursor records; the lifetime adapter then rejects its count, as specified.
    if stats.get('invalid') == 4:
        require(mode == '1' and expected_success[0] == 0, 'INVALID_COUNT_ADAPTER_REJECTION')
        expected_success[0] = 1
    require(stats['u2_success'] == expected_success if mode == '1' else stats['u2_success'] == [0, 0, 0], 'DECLARED_SUCCESSES')


class Build:
    def __init__(self, work, sanitize):
        self.work = work
        self.sanitize = sanitize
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
        self.hooks.write_text('#include <stdint.h>\nextern uint64_t l_raw_emit_hits, l_injection_hits, l_measured_tree_base;\nextern uint64_t l_word_window, l_word_armed, l_word_hits, l_word_outside, l_key_raw, l_key_null, l_cache_hits, l_cow_key_calls;\n')
        self.source = work / 'candidate-life.c'
        self.source.write_text(replace_once(self.instrument((CORE / 'pure_life.c').read_text(), False),
            '    life_raw copy = {raw->record, raw->ordinal};',
            '    life_raw copy = {raw->record, raw->ordinal};\n    ++l_raw_emit_hits;'))
        (self.oracle_dir / 'measured-life.c').write_text(self.instrument((self.oracle_dir / 'pure_life.c').read_text(), True))
        self.support = {}
        self.binaries = {}
        self.dependency_record()
        for mode in ('S', 'unset', '0', '1'):
            self.binaries[mode] = self.route(mode)

    def instrument(self, text, oracle):
        text = replace_once(text, 'static int word_code(const char *s, uint32_t *out)\n{',
            'static int word_code(const char *s, uint32_t *out)\n{\n'
            '    if (l_word_armed) { if (l_word_window) ++l_word_hits;else ++l_word_outside; }')
        text = replace_once(text, '    LTRY(file_write(&t->cow, &reserved, sizeof(reserved)));\n    for (unsigned tree',
                            '    LTRY(file_write(&t->cow, &reserved, sizeof(reserved)));\n    l_measured_tree_base = t->cow.position;\n    for (unsigned tree')
        text = replace_once(text, 'static int cow_key(life_tape *t, const pgwt_a_item *item, unsigned tree, uint64_t key[4])\n{',
            'static int cow_key(life_tape *t, const pgwt_a_item *item, unsigned tree, uint64_t key[4])\n{\n    ++l_cow_key_calls;')
        if not oracle:
            text = replace_once(text, '    return life_lb_cow_build(t, t->cow.position);',
                                '    l_measured_tree_base = t->cow.position;return life_lb_cow_build(t, t->cow.position);')
            text = replace_once(text, '        t->key_sequence = raw->record.seq;',
                                '        ++l_key_raw;t->key_sequence = raw->record.seq;')
            text = replace_once(text, '    return cow_key(t, item, tree, key);',
                                '    if (!raw) { ++l_key_null; }\n    return cow_key(t, item, tree, key);')
            text = replace_once(text, '            if (!t->key_ready || t->key_ordinal != item->raw_ordinal.value) {',
                '            bool l_seeded_cache = t->key_ready && t->key_ordinal == item->raw_ordinal.value;\n'
                '            if (!t->key_ready || t->key_ordinal != item->raw_ordinal.value) {')
            text = replace_once(text, '            key[0] = item->tag == PGWT_A_SUPPORT ? (t->key_kind == 67 ? 2 : 1) :',
                '            if (l_seeded_cache) ++l_cache_hits;\n'
                '            key[0] = item->tag == PGWT_A_SUPPORT ? (t->key_kind == 67 ? 2 : 1) :')
        return text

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

    def route(self, mode, *, life=None, name=None, u2=None):
        directory = self.work / (name or ('build-' + mode))
        directory.mkdir()
        if mode not in self.support:
            objects = []
            sources = self.oracle_dir if mode == 'S' else CORE
            for stem in ('pure_stream', 'pure_waits', 'pure_accounting', 'pure_sort'):
                obj = directory / (stem + '.o')
                observer = ['-finstrument-functions'] if stem in ('pure_waits', 'pure_accounting') else ['-DPGWT_SORT_TEST'] if stem == 'pure_sort' else []
                invoke(self.command(sources / (stem + '.c'), obj, mode, observer))
                objects.append(obj)
            if mode != 'S':
                obj = directory / 'u2.o'
                invoke(self.command(DRIVER, obj, '1',
                    ['-DL_U2_SOURCE=' + json.dumps(str(CORE / 'pure_life_build.c'))]))
                objects.append(obj)
            self.support[mode] = objects
        objects = self.support[mode].copy()
        if u2:
            require(mode != 'S', 'ORACLE_NO_U2')
            objects.pop()
            obj = directory / 'mutant-u2.o'
            invoke(self.command(DRIVER, obj, '1', ['-include',str(self.hooks),
                '-DL_U2_SOURCE=' + json.dumps(str(u2))]))
            objects.append(obj)
        obj = directory / 'driver.o'
        target = life or (self.oracle_dir / 'measured-life.c' if mode == 'S' else self.source)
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
        marker = invoke([binary, 'metadata'], instrumented=self.sanitize)
        compiled = json.loads(marker.stdout)
        require(compiled['sanitize'] == int(self.sanitize), 'EXECUTABLE_COMPILED_SANITIZER')
        verify_plan(marker)
        print_child(compiled,marker,directory.name+'-metadata')
        print(f'L_BUILD route={mode} sanitize={compiled["sanitize"]} name={directory.name} compile_exit=0 link_exit=0 objects={len(objects)} '
              f'command={shlex.join(command)}', flush=True)
        return binary


def execute(binary, archive, first, last, output, scratch, *, constants=False, probe=False):
    result = invoke([binary, 'dump', archive, first, last, output, scratch, int(constants), int(probe)], instrumented=SANITIZE)
    stats = json.loads(result.stdout)
    require(stats['sanitize'] == int(SANITIZE), 'COMPILED_SANITIZER')
    verify_plan(result)
    print_child(stats,result,output.stem)
    require(stats['wa_entries'] == 0, 'W_A_LINK_ONLY')
    require(stats['cases'] == last - first and stats['immutable'] == last - first, 'INPUT_IMMUTABLE')
    require(stats['tokens'] > 0, 'SOURCE_TOKENS')
    reach(stats, '1' if stats['external'] else 'unset')
    result_successes(stats, output)
    require(stats['success'] == stats['entries'], 'HISTORY_BUILD_SUCCESS')
    return stats


def compare(expected, actual):
    with expected.open('rb') as a, actual.open('rb') as b:
        for number, (old, new) in enumerate(itertools.zip_longest(a, b), 1):
            require(old == new, f'CANONICAL_DIFFERENCE line={number} old={old!r} new={new!r}')


def rows(path, kind):
    with path.open() as stream:
        return [line.split() for line in stream if line.startswith(kind + ' ')]


def result_successes(stats, path):
    results = rows(path, 'RESULT')
    require(stats['success'] == [sum(int(r[-1]) == 0 and r[1] == stage for r in results)
                                 for stage in COUNTERS], 'RESULT_SUCCESS_COUNTS')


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
    generate_input(build, [archive, 1, 1, 1, build.work])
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
    NAMED_CATEGORIES.update(int(r[5]) >> 33 for r in rows(oracle, 'INDEX') if r[1:3] == ['1','7'])
    print('L_CASE id=all_categories_smoke class=identity witness=S_tape_emit:l_smoke categories=0,1,2,3,4,5 result=PASS',flush=True)
    return archive, oracle, outputs, stats


def identity(build, histories, seed, jobs):
    archive = build.work / 'identity.archive'
    generated = generate_input(build, [archive, histories, seed, 0, build.work])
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
    totals = None
    plan_totals = {key: [0,0,0] for key in ("expected","entries","success","u2_success")}
    for _, path, stats in results:
        for key in plan_totals: plan_totals[key] = [a+b for a,b in zip(plan_totals[key], stats[key])]
        part = census(path)
        if totals is None: totals = part
        else:
            for key, value in part.items():
                if key == "index_nonempty":
                    totals[key] = [[a+b for a,b in zip(x,y)] for x,y in zip(totals[key],value)]
                elif isinstance(value,list): totals[key] = [a+b for a,b in zip(totals[key], value)]
                else: totals[key] += value
        with path.open('rb') as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b''):
                digest.update(block)
        for key in counts:
            counts[key] += stats[key]
    require(sha(archive) == original, 'ARCHIVE_IMMUTABLE')
    census_check(totals, histories)
    build.identity_census = (totals, histories)
    if histories == 4096 and seed == 202612026:
        require(digest.hexdigest() == IDENTITY_DIGEST, 'IDENTITY_DIGEST_STOP')
    print(f'L_IDENTITY histories={histories} seed={seed} jobs={jobs} differences=0 '
          f'input_sha256={original} digest={digest.hexdigest()} sanitize={int(SANITIZE)} '
          f'census_enforced={int(histories >= 4096)}' + (' sanitizer_findings=0' if SANITIZE else ''), flush=True)
    counts.update(plan_totals)
    return digest.hexdigest(), counts


def named_archive(build, name):
    path = build.work / ('named-' + name + '.archive')
    if not path.exists():
        result = generate_input(build, [path, 1, 1, 0, build.work, name])
        require(json.loads(result.stdout)['sanitize'] == int(SANITIZE), 'GENERATOR_SANITIZER')
    return path


def named_dump(build, name, mode='1', *, binary=None, index_base=4096, tree_base=0, probe=0, label=None):
    path = build.work / ((label or name + '-' + mode) + '.dump')
    archive = named_archive(build, name)
    original = sha(archive)
    result = invoke([binary or build.binaries[mode], 'dump', archive, 0, 1, path, build.work,
                     0, probe, index_base, tree_base, name], instrumented=SANITIZE)
    verify_plan(result)
    stats = json.loads(result.stdout)
    require(stats['sanitize'] == int(SANITIZE), 'COMPILED_SANITIZER')
    require(stats['wa_entries'] == 0 and stats['immutable'] == 1, 'NAMED_IMMUTABLE')
    require(sha(archive) == original, 'ARCHIVE_IMMUTABLE')
    print_child(stats,result,label or name+'-'+mode)
    reach(stats, mode)
    result_successes(stats, path)
    return path, stats


def relocated(path, delta):
    result, links, nulls = [], 0, 0
    for line in path.read_text().splitlines():
        r = line.split()
        if r[0] == 'BASE':
            continue
        if r[0] == 'CL':
            for i in (2, 4):
                if int(r[i]): r[i] = str(int(r[i]) + delta)
            r[5] = str(int(r[5]) + delta)
        elif r[0] == 'NODE':
            r[2] = str(int(r[2]) + delta)
            for i in (8, 9):
                if int(r[i]): r[i] = str(int(r[i]) + delta);links += 1
                else: nulls += 1
        result.append(r)
    return result, links, nulls


def compare_named(expected, actual):
    require(len(expected) == len(actual), 'NAMED_ROW_COUNT')
    for a,b in zip(expected,actual):
        if a == b: continue
        require(len(a) == len(b) and a[:2] == b[:2], 'NAMED_ROW_ID')
        field = next(i for i,(x,y) in enumerate(zip(a,b)) if x != y)
        names = {
            'NODE': ('kind','tree','offset','key[0]','key[1]','key[2]','key[3]',
                     'value','left','right','count','weight','s','e','maximum',
                     'left_count','positive_maximum','height','reserved'),
            'CL': ('kind','tree','begin','count','root','length'),
        }
        raise AssertionError(a[0]+'.'+names[a[0]][field] if a[0] in names else 'NAMED_'+a[0])


def named_pair(build, name, *, index_base=4096, tree_base=0, probe=0, label=None):
    old, os = named_dump(build, name, 'S', index_base=index_base, probe=probe, label=(label or name)+'-S')
    new, ns = named_dump(build, name, index_base=index_base, tree_base=tree_base,
                         probe=probe, label=(label or name)+'-1')
    if tree_base:
        delta = tree_base - os['tree_base']
        expected, links, nulls = relocated(old, delta)
        actual, _, _ = relocated(new, 0)
        compare_named(expected, actual)
        require(links > 0 and nulls > 0, 'RELOCATION_LINK_POPULATION')
        empty = {r[1] for r in rows(old, 'CL') if int(r[3]) == 0}
        preserved = sum(r[1] in empty and r[2:5] == ['0', '0', '0'] for r in rows(new, 'CL'))
        require(preserved == len(empty), 'RELOCATION_EMPTY_TREES')
        print(f'L_CASE id={label or name} class=relocated_identity requested_base={tree_base} '
              f'oracle_base={os["tree_base"]} delta={delta} relocated_links={links} '
              f'null_links_preserved={nulls} empty_trees_preserved={preserved} result=PASS', flush=True)
    elif name in ('duplicate', 'unknown_category', 'absent_join'):
        expected = -3 if name == 'absent_join' else -4
        require(rows(old, 'RESULT') == rows(new, 'RESULT') and
                int(rows(old, 'RESULT')[-1][-1]) == expected, 'SHARED_REJECTION ' + name)
        print(f'L_CASE id={name} class=shared_rejection S_rc={expected} candidate_rc={expected} '
              'comparison=return_codes_only result=PASS', flush=True)
    else:
        compare(old, new)
        require(all(int(r[-1]) == 0 for r in rows(new, 'RESULT')), 'NAMED_SUCCESS ' + name)
        print(f'L_CASE id={label or name} class=identity index_base={index_base} '
              f'phase0={rows(new,"PHASE")[0][1]} phase1={rows(new,"PHASE")[0][2]} result=PASS', flush=True)
    return old, new, os, ns


def named_cases(build):
    completed = []
    for name in ('all_tags', 'empty', 'permuted_high', 'duplicate', 'unknown_category',
                 'raw_join', 'absent_join', 'zero10', 'zero11', 'single_observation',
                 'point_count', 'intervals', 'both_links'):
        old, new, os, ns = named_pair(build, name, probe=3 if name == 'both_links' else 0)
        if name == 'all_tags':
            require({int(r[1]) for r in rows(new, 'CL') if int(r[3])} == set(range(13)), 'NAMED_ALL_TREES')
            primary = [r for r in rows(new, 'INDEX') if r[1:3] == ['1', '7']]
            require({int(r[5]) >> 33 for r in primary} == set(range(6)), 'NAMED_ALL_CATEGORIES')
            NAMED_CATEGORIES.update(range(6))
        if name in ('zero10', 'zero11'):
            stream = '10' if name == 'zero10' else '11'
            r = next(r for r in rows(new, 'IL') if r[1:3] == ['1', stream])
            require(int(r[3]) > 0 and int(r[4]) == 0, 'NAMED_ZERO_LINK')
        if name == 'empty':
            require(all(r[2:5] == ['0','0','0'] for r in rows(new,'CL')), 'NAMED_EMPTY_TREES')
        if name == 'point_count':
            require(all(int(r[7]) == (2**32 | 42) for r in rows(new,'INDEX') if r[2] == '12'), 'NAMED_WORD_BEARING_COUNT')
        if name == 'permuted_high':
            raw = rows(new,'RAW');require(len(raw) == 3 and all(int(r[2]) >= 2**32 for r in raw), 'NAMED_HIGH_ORDINAL')
            require([int(r[2]) for r in raw] == sorted(int(r[2]) for r in raw), 'NAMED_ORDINAL_SORT')
        if name == 'raw_join':
            require(ns['key_raw'] > 0 and ns['key_null'] > 0 and ns['cache_hits'] >= ns['key_raw'], 'NAMED_JOIN_CACHE')
            for tree, group, seq, ordinal in ((2,2,37,17), (3,1,91,29)):
                require(any(r[1] == str(tree) and list(map(int,r[3:6])) == [group,seq,ordinal]
                            for r in rows(new,'NODE')), 'NAMED_JOIN_KIND')
        if name not in ('duplicate', 'unknown_category'):
            require(rows(new,'PHASE')[0][1:] == ['1','1'], 'INDEX_DETAIL_MODES')
        completed.append(name)
    named_pair(build, 'all_tags', tree_base=4096, label='tree_base_4096')
    completed.append('tree_base_4096')
    named_pair(build, 'all_tags', tree_base=2**32+4096, label='tree_base_high')
    completed.append('tree_base_high')
    named_pair(build, 'all_tags', index_base=2**32+4096, label='index_base_high')
    completed.append('index_base_high')
    old, new, _, _ = named_pair(build, 'raw_join', tree_base=4096, label='tree_base_empty')
    require(any(int(r[3]) == 0 for r in rows(old, 'CL')), 'RELOCATION_EMPTY_POPULATION')
    completed.append('tree_base_empty')
    for witness,stage,fault,reason in (
        ('point_count',1,'invalid_null','S_would_dereference_NULL_category'),
        ('zero10',2,'invalid_identity','S_joins_ordinal_zero_but_candidate_rejects_missing_identity'),
        ('raw_join',2,'invalid_order','S_has_no_strictly_increasing_join_cursor_contract'),
        ('all_tags',0,'invalid_count','candidate_checks_raw_count_after_cursor_EOF')):
        f = fault_trial(build,witness,stage,fault,-4,armed=False,label=fault)
        require(f['rc'] == -4 and f['after']-f['arena_delta'] == f['before'] and
                f['after_close'] == 0 and not f['residual'], 'CANDIDATE_INVALID_' + fault)
        print(f'L_CASE id={fault} class=candidate_only reason={reason} candidate_rc=-4 cleanup=PASS result=PASS',flush=True)
        completed.append(fault)
    changed,st = named_dump(build,'single_observation',tree_base=2**63-1,label='base_overflow')
    require(int(rows(changed,'RESULT')[-1][-1]) == -4,'TREE_BASE_OVERFLOW')
    print('L_CASE id=base_overflow class=candidate_only reason=S_has_no_explicit_base_helper candidate_rc=-4 result=PASS',flush=True)
    completed.append('base_overflow')
    print(f'L_CASES named={len(completed)} common_smoke=1 result=PASS', flush=True)


def census(path):
    c = dict(cases=0, tree_nonempty=[0]*13, index_nonempty=[[0]*13 for _ in range(2)],
             raw_backed=[0]*4, raw_kind67_support=[0]*2, raw_kind60_mask=[0]*2, primary_categories=[0]*6,
             zero10_support=0, zero11_support=0, count_words=0, high_ordinals=0, no_raw=0)
    raw, il = {}, {}
    def finish():
        if not raw: c['no_raw'] += 1
        for stream in (10,11):
            if il.get((1,2), 0) and not il.get((1,stream),0): c['zero10_support' if stream == 10 else 'zero11_support'] += 1
    with path.open() as f:
        for line in f:
            r = line.split();kind = r[0]
            if kind == 'CASE':
                if c['cases']: finish()
                c['cases'] += 1;raw={};il={}
            elif kind == 'RAW':
                raw[int(r[2])] = int(r[12]);c['high_ordinals'] += int(int(r[2]) >= 2**32)
            elif kind == 'CL': c['tree_nonempty'][int(r[1])] += int(int(r[3]) > 0)
            elif kind == 'IL':
                mode,stream,count = int(r[1]),int(r[2]),int(r[4]);il[mode,stream]=count
                c['index_nonempty'][mode][stream] += int(count > 0)
            elif kind == 'INDEX' and r[1] == '1':
                if r[2] == '7': c['primary_categories'][int(r[5]) >> 33] += 1
                if r[2] == '12': c['count_words'] += int(bool(int(r[7]) & 2**32))
            elif kind == 'NODE' and int(r[1]) in (2,3,10,11):
                tree=int(r[1]);ordinal=int(r[5] if tree < 10 else r[6])
                if ordinal:
                    c['raw_backed'][(2,3,10,11).index(tree)] += 1
                    group = int(r[3] if tree < 10 else r[4])
                    if tree in (2,10) and raw.get(ordinal) == 67 and group == 2:
                        c['raw_kind67_support'][(2,10).index(tree)] += 1
                    if tree in (3,11) and raw.get(ordinal) == 60 and group == 1:
                        c['raw_kind60_mask'][(3,11).index(tree)] += 1
    if c['cases']: finish()
    return c


def census_check(c, histories, *, scope='identity'):
    enforced = histories >= 4096
    print(f'L_CENSUS scope={scope} required_trees=0,1,2,3,4,5,6,7,8,9,10,11,12 '
          'required_streams_both_modes=1,2,3,4,5,6,7,10,11,12 '
          'raw_backed_trees=2,3,10,11 kind67_support_trees=2,10 kind60_mask_trees=3,11 '
          f'census_enforced={int(enforced)} counts=' + json.dumps(c, sort_keys=True, separators=(',',':')), flush=True)
    if not enforced: return
    require(c['cases'] == histories and all(c['tree_nonempty']), 'CENSUS_TREES')
    require(all(c['index_nonempty'][m][i] for m in (0,1) for i in (*range(1,8),10,11,12)), 'CENSUS_STREAMS')
    for name in ('raw_backed','raw_kind67_support','raw_kind60_mask','zero10_support','zero11_support',
                 'count_words','high_ordinals','no_raw'):
        require(all(c[name]) if isinstance(c[name],list) else c[name] > 0, 'CENSUS_' + name)
    for rank, count in enumerate(c['primary_categories']):
        if not count:
            category = ('completed_waits','ends_not_observed','open_at_stop','point_events','unattributed_completions','unclassified_calls')[rank]
            print(f'L_CENSUS_EXCEPTION category={category} named_witness=all_categories_smoke present={int(rank in NAMED_CATEGORIES)}', flush=True)
            # L1 identity selections retain their meaning: run the named category
            # witness when the generated corpus lacks that category.
            require(rank in NAMED_CATEGORIES, 'CENSUS_CATEGORY_' + category)


def fault_trial(build, witness, stage, fault, code, *, armed=True, at=1,
                second=False, persistent=False, mode='1', binary=None, label=None):
    archive = named_archive(build, witness)
    original = sha(archive)
    scratch = Path(tempfile.mkdtemp(prefix='failure-', dir=build.work))
    before = sorted(str(p) for p in scratch.iterdir())
    require(before == [], 'FAILURE_PRIVATE_EMPTY')
    input_case = fault.startswith('invalid_')
    print(f'L_{"CASE" if input_case else "FAILURE"}_DIR id={label or fault} before={json.dumps(before)} path={scratch}', flush=True)
    result = invoke([binary or build.binaries[mode], 'fault', archive, scratch, stage, fault, at,
                     code, int(armed), int(second), int(persistent)], instrumented=SANITIZE)
    verify_plan(result)
    stats = json.loads(result.stdout)
    require(stats['sanitize'] == int(SANITIZE) and stats['wa_entries'] == 0, 'FAULT_COMPILED_ROUTE')
    reach(stats, mode)
    lines = result.stderr.splitlines()
    require(sum(line.startswith('L_FAULT ') for line in lines) == 1, 'FAULT_RESULT_PRESENT')
    f = json.loads(next(line[8:] for line in lines if line.startswith('L_FAULT ')))
    residual = sorted(str(p) for p in scratch.iterdir())
    f['input_mutation'] = stats['invalid']
    f['witness'] = witness
    f['input_sha256'] = original
    f['residual'] = residual
    f['unlink_attempts'] = [dict(re.findall(r'(path|injected)=([^ ]+)',line)) for line in lines if line.startswith('L_UNLINK ')]
    print(f'L_{"INPUT" if input_case else "FAILURE"}_EVIDENCE id={label or fault} route={mode} class=' +
          ('shared' if mode == 'S' or (fault in ('read','write') and stage == 0) else 'candidate_only') +
          ' evidence=' + json.dumps(f, sort_keys=True, separators=(',',':')), flush=True)
    print_child(stats,result,label or fault+'-'+mode)
    require(sha(archive) == original, 'FAULT_INPUT_IMMUTABLE')
    # Capture residual names before deliberate harness cleanup.
    for path in scratch.iterdir(): path.unlink()
    scratch.rmdir()
    return f


def failure_assertions(f, code, *, armed=True, persistent=False, second=False):
    require(f['rc'] == code, 'FAILURE_RETURN_CODE')
    require(f['after'] - f['arena_delta'] == f['before'] and f['after_close'] == 0, 'FAILURE_CLEANUP')
    require(f['after_fault'] == [0,0,0], 'FAILURE_NO_EMISSION')
    require(f['seen'] > 0, 'FAILURE_FAULT_REACHED')
    require(f['fired'] == (f['seen'] if persistent else 1) if armed else f['fired'] == 0, 'FAILURE_FIRED')
    if second: require(f['second_fired'] == 1 and f['second_code'] != -5, 'FIRST_ERROR_BOTH_FIRED')
    if persistent:
        require(f['fired'] == len(f['unlink_attempts']) and len(f['residual']) > 0 and
                all(a['injected'] == '1' for a in f['unlink_attempts']) and
                set(a['path'] for a in f['unlink_attempts']) == set(f['residual']) and
                all(sum(a['path'] == path for a in f['unlink_attempts']) >= 2 for path in f['residual']),
                'PERSISTENT_REMOVE_ATTEMPTS')
    else: require(f['residual'] == [], 'FAILURE_RESIDUAL')


def failures(build):
    specifications = [
        ('callback','all_tags',0,'rewind',-1), ('callback','all_tags',0,'next',-1),
        ('callback','all_tags',1,'item',-1), ('callback','all_tags',1,'word',-1),
        ('callback','all_tags',2,'key',-1),
        ('file','all_tags',0,'read',-3), ('file','all_tags',0,'write',-3),
        ('file','all_tags',1,'write',-3), ('file','all_tags',2,'write',-3),
        ('file','spill',0,'create',-3), ('file','spill',0,'sort_write',-3),
        ('file','spill',0,'sort_read',-3), ('file','spill',0,'unlink',-3),
        ('sink','all_tags',0,'raw_sink',-1), ('sink','all_tags',1,'index_sink',-1),
        ('sink','all_tags',2,'node_sink',-1),
        ('cancellation','all_tags',0,'alloc',-5), ('cancellation','all_tags',1,'item',-5),
        ('cancellation','all_tags',2,'node_sink',-5),
        ('allocation','empty',0,'alloc',-2), ('allocation','empty',1,'alloc',-2),
        ('allocation','empty',2,'alloc',-2),
    ]
    for number, (family,witness,stage,fault,code) in enumerate(specifications):
        label=f'{family}-{stage}-{fault}-{number}'
        clean = fault_trial(build,witness,stage,fault,code,armed=False,label=label+'-disarmed')
        failure_assertions(clean,0,armed=False)
        changed = fault_trial(build,witness,stage,fault,code,label=label)
        failure_assertions(changed,code)
        remaining=sum(clean['emissions'])-clean['emission_at']
        if family in ('callback','sink'): require(remaining > 0, 'FAILURE_CLEAN_NONVACUOUS')
        if fault in ('read','write') and stage == 0:
            shared = fault_trial(build,witness,stage,fault,code,mode='S',label=label+'-S')
            failure_assertions(shared,code)
            require(shared['rc'] == changed['rc'], 'SHARED_FAILURE_RETURN_ONLY')
        print(f'L_FAILURE id={label} family={family} class=' +
              ('shared' if fault in ('read','write') and stage == 0 else 'candidate_only') +
              f' reason={"external_empty_allocation" if witness == "empty" else "adapter_callback_or_external_sorter"} '
              f'disarmed_rc=0 armed_rc={code} fired={changed["fired"]} site={changed["site"]} '
              f'cleanup=PASS after_close=0 after_fault=0 clean_remaining={remaining} result=PASS', flush=True)
    persistent = fault_trial(build,'spill',0,'unlink',-3,persistent=True,label='persistent_remove')
    failure_assertions(persistent,-3,persistent=True)
    print('L_FAILURE id=persistent_remove result=PASS residual=' + json.dumps(persistent['residual']),flush=True)
    first = fault_trial(build,'spill',0,'raw_sink',-5,second=True,label='first_error')
    failure_assertions(first,-5,second=True)
    second = fault_trial(build,'spill',0,'raw_sink',-5,armed=False,second=True,label='first_disarmed')
    require(second['rc'] == -3 and second['second_fired'] == 1, 'FIRST_ERROR_SECOND_CODE')
    failure_assertions(second,-3,armed=False,second=True)
    print('L_FAILURE id=first_error first_code=-5 second_code=-3 first_fired=1 second_fired=1 '
          'first_disarmed_rc=-3 cleanup=PASS result=PASS',flush=True)
    failure_mutants(build)
    print(f'L_FAILURES injection_cases={len(specifications)+2} result=PASS',flush=True)


def failure_mutants(build):
    directory = build.work / 'release-mutant';directory.mkdir()
    unit = directory / 'pure_life_build.c'
    old = '        env->config->memory.release(env->config->memory.ctx, call->work, sizeof(lb_work));'
    unit.write_text(replace_once((CORE/'pure_life_build.c').read_text(),old,'        (void)call->work;'))
    binary = build.route('1',name='release-assertion-mutant',u2=unit)
    print('L_PRE control=SKIPPED_RELEASE route=1 clean_cleanup=PASS fault=alloc disarmed=1',flush=True)
    f = fault_trial(build,'empty',0,'alloc',-2,armed=False,binary=binary,label='skipped_release')
    try: failure_assertions(f,0,armed=False)
    except AssertionError as error: require(str(error) == 'FAILURE_CLEANUP','RELEASE_WRONG_ASSERTION')
    else: raise AssertionError('RELEASE_ASSERTION_SURVIVED')
    print('L_RED control=SKIPPED_RELEASE route=1 compiled=1 reached=1 assertion=FAILURE_CLEANUP',flush=True)
    # The proxy returns the injected error to U; only the copied U swallows it.
    unit = build.work / 'swallowed-sink.c'
    old = '        rc = sink->raw(sink->ctx, &call.work->raw);'
    unit.write_text(replace_once((CORE/'pure_life_build.c').read_text(),old,
                                '        (void)sink->raw(sink->ctx, &call.work->raw);'))
    binary = build.route('1',name='sink-assertion-mutant',u2=unit)
    print('L_PRE control=SWALLOWED_SINK route=1 clean_rc=0 armed_rc=-1 clean_remaining=1',flush=True)
    f = fault_trial(build,'all_tags',0,'raw_sink',-1,binary=binary,label='swallowed_sink')
    require(f['fired'] == 1,'SWALLOWED_SINK_REACHED')
    try: failure_assertions(f,-1)
    except AssertionError as error: require(str(error) in ('FAILURE_RETURN_CODE','FAILURE_NO_EMISSION'),'SINK_WRONG_ASSERTION')
    else: raise AssertionError('SINK_ASSERTION_SURVIVED')
    print('L_RED control=SWALLOWED_SINK route=1 compiled=1 reached=1 assertion=FAILURE_RETURN_CODE',flush=True)


def mapping_dump(build,binary,label,mode):
    out=build.work/(label+'.dump');result=invoke([binary,'mapping',out],instrumented=SANITIZE);verify_plan(result);stats=json.loads(result.stdout)
    require(stats['sanitize'] == int(SANITIZE),'MAPPING_SANITIZER');reach(stats,mode)
    print_child(stats,result,label)
    return out,stats


def changed_rows(clean,changed):
    old=clean.read_text().splitlines();new=changed.read_text().splitlines()
    require(len(old) == len(new),'CONTROL_UNRELATED_LENGTH')
    return [(a.split(),b.split()) for a,b in zip(old,new) if a != b]


def l2_controls(build):
    detected=0;clean_text=build.source.read_text();header=(CORE/'pure_life_build.h').read_text()
    # Mapping controls never enter a builder in the mutated executable.
    oracle,_=mapping_dump(build,build.binaries['S'],'mapping-S','S')
    for name,modes in (('TREE_MAP_LOCAL',('unset','0')),('TREE_MAP_HEADER',('1',)),('TREE_MAP_ALIAS',('1',))):
        for mode in modes:
            clean,cs=mapping_dump(build,build.binaries[mode],name+'-clean-'+mode,mode);compare(oracle,clean)
            directory=build.work/(name+'-'+mode);directory.mkdir();life=directory/'life.c';text=clean_text
            if name == 'TREE_MAP_LOCAL':
                text=replace_once(text,'    return tree == COW_SUPPORT ? PGWT_A_SUPPORT : tree == COW_MASK ? PGWT_A_MASK :',
                    '    return tree == COW_SUPPORT ? (++l_injection_hits, PGWT_A_MASK) : tree == COW_MASK ? PGWT_A_MASK :')
            elif name == 'TREE_MAP_ALIAS':
                text=replace_once(text,'    return (unsigned)pgwt_lb_tree_tag(tree);',
                    '    return tree == 10 ? (++l_injection_hits, (unsigned)PGWT_A_MASK) : (unsigned)pgwt_lb_tree_tag(tree);')
            else:
                (directory/'pure_life_build.h').write_text(replace_once(header,
                    '    return tree == PGWT_LB_COW_SUPPORT ? PGWT_A_SUPPORT :',
                    '    return tree == PGWT_LB_COW_SUPPORT ? (++l_injection_hits, PGWT_A_MASK) :'))
            life.write_text(text)
            print(f'L_PRE control={name} route={mode} tree=10 expected=PGWT_A_SUPPORT clean_actual={rows(clean,"TAG")[10][2]} differences=0 '
                  +('comparison_sensitivity=1' if mode != '1' else ''),flush=True)
            binary=build.route(mode,life=life,name=name+'-build-'+mode)
            changed,st=mapping_dump(build,binary,name+'-mutated-'+mode,mode)
            diffs=changed_rows(oracle,changed)
            require(len(diffs) == 1 and diffs[0][0][:2] == ['TAG','10'] and diffs[0][1][2] == '3',name+'_MAPPING')
            a,b=diffs[0];require(b == ['TAG','10','3', '3' if name == 'TREE_MAP_HEADER' else a[3]],name+'_ONLY_MAPPING')
            require(st['injection_hits'] > 0,name+'_REACH')
            print(f'L_RED control={name} route={mode} compiled=1 reached=1 actual=PGWT_A_MASK '
                  f'injection_hits={st["injection_hits"]} assertion=TREE_TAG[10] '
                  +('comparison_sensitivity=1' if mode != '1' else ''),flush=True);detected+=1
    specs=[
        ('CATEGORY_LOCAL',('unset','0'),'all_tags','PRIMARY.category_rank'),
        ('CATEGORY_HEADER',('1',),'all_tags','PRIMARY.category_rank'),
        ('BASE_BIT_RESIDENT',('unset','0'),'single_observation','NODE.value'),
        ('BASE_BIT_EMIT',('1',),'single_observation','NODE.value'),
        ('SHARED_WORD_CODE',('unset','0','1'),'point_count','INDEX[12].id'),
        ('SHARED_COW_KEY',('unset','0','1'),'single_observation','NODE.key[0]'),
        ('RAW_JOIN',('1',),'raw_join','NODE.key.sequence'),
        ('LINK_SOURCE',('1',),'both_links','INDEX[10/11].s'),
        ('ZERO_LINK_10',('1',),'zero10','LAYOUT.begin[10]'),
        ('ZERO_LINK_11',('1',),'zero11','LAYOUT.begin[11]'),
        ('MAXIMUM',('1',),'intervals','NODE.maximum'),
        ('POSITIVE_MAXIMUM',('1',),'intervals','NODE.positive_maximum'),
        ('RELOC_LEFT',('1',),'all_tags','NODE.left'),
        ('RELOC_NULL',('1',),'all_tags','NODE.left'),
        ('ABS_OFFSET_HIGH',('1',),'all_tags','LAYOUT.begin'),
        ('ROOT_HIGH',('1',),'all_tags','LAYOUT.root'),
    ]
    for name,modes,witness,assertion in specs:
        for mode in modes:
            tree_base=2**32+4096 if name in ('RELOC_LEFT','RELOC_NULL','ROOT_HIGH') else 0
            index_base=2**32+4096 if name == 'ABS_OFFSET_HIGH' else 4096
            probe=3 if name in ('LINK_SOURCE','SHARED_WORD_CODE') else 1 if name == 'ABS_OFFSET_HIGH' else 0
            # Compare the clean route to S, relocating only the S tree pointers.
            old,os=named_dump(build,witness,'S',index_base=index_base,probe=probe,label=name+'-oracle-'+mode)
            clean,cs=named_dump(build,witness,mode,index_base=index_base,tree_base=tree_base,probe=probe,label=name+'-clean-'+mode)
            a,links,nulls=relocated(old,tree_base-os['tree_base'] if tree_base else 0);b,_,_=relocated(clean,0)
            require(a == b,name+'_CLEAN_IDENTITY')
            text=clean_text;unit=None;pre='';directory=build.work/(name+'-'+mode);directory.mkdir()
            if name.startswith('CATEGORY_'):
                categories=[r for r in rows(clean,'INDEX') if r[1:3] == ['1','7']]
                require({int(r[5])>>33 for r in categories} == set(range(6)),'CATEGORY_ALL_RANKS')
                pre='all_ranks=0,1,2,3,4,5 input_categories_unchanged=1 allowed=PRIMARY.e,PRIMARY.maximum source=rank_shift33_and_index_maxima'
                if name == 'CATEGORY_LOCAL':
                    text=replace_once(text,'"open_at_stop", "point_events", "unattributed_completions", "unclassified_calls"};',
                                          '"point_events", "open_at_stop", "unattributed_completions", "unclassified_calls"};')
                    text=replace_once(text,'if (!strcmp(item.value.count.category, order[category])) break;',
                                          'if (!strcmp(item.value.count.category, order[category])) { ++l_injection_hits;break; }')
                else:
                    (directory/'pure_life_build.h').write_text(replace_once(header,
                        '"completed_waits", "ends_not_observed", "open_at_stop",\n        "point_events",',
                        '"completed_waits", "ends_not_observed", "point_events",\n        "open_at_stop",'))
                    unit=directory/'pure_life_build.c';unit.write_text(replace_once((CORE/'pure_life_build.c').read_text(),
                        'if (!strcmp(name, pgwt_lb_count_category(i))) break;',
                        'if (!strcmp(name, pgwt_lb_count_category(i))) { ++l_injection_hits;break; }'))
                    # Only U sees this header. The driver retains the clean H.
                    life=build.work/(name+'-driver.c')
                    pre+=f' driver_header_sha256={sha(CORE/"pure_life_build.h")} unit_header_sha256={sha(directory/"pure_life_build.h")}'
            elif name.startswith('BASE_BIT'):
                node=rows(clean,'NODE')[0];require(len(rows(clean,'NODE')) == 1 and int(node[7]) & 2**63,'BASE_BIT_PRE')
                pre=f'count={len(rows(clean,"NODE"))} clean_high_bit={int(bool(int(node[7]) & 2**63))}'
                oldsite='            nodes[i].value = COW_BASE | (i + 1);' if mode != '1' else '    copy.value = node->value;'
                newsite='            nodes[i].value = (++l_injection_hits, i + 1);' if mode != '1' else '    copy.value = node->value & ~COW_BASE;++l_injection_hits;'
                text=replace_once(text,oldsite,newsite)
            elif name == 'SHARED_WORD_CODE':
                view=[r for r in rows(clean,'INDEX') if r[2] == '12'];require(view and all(r[6] == '51' for r in view),'WORD_PRE')
                pre=f'emission_hits={cs["word_outside"]} item_category=point_events primary_equal=1 count_view_hits={len(view)} original_code={view[0][6]}'
                text=replace_once(text,'if (!strcmp(s, life_words[51])) { *out = 51;return 0; }',
                    'if (!strcmp(s, life_words[51])) { *out = 51;if (l_word_armed) { *out ^= 1;++l_injection_hits; }return 0; }')
            elif name == 'SHARED_COW_KEY':
                require(rows(clean,'NODE')[0][3] == '7' and cs['cow_key_hits'] > 0,'COW_KEY_PRE');pre=f'observation_id=7 cow_key_hits={cs["cow_key_hits"]} clean_key0={rows(clean,"NODE")[0][3]}'
                text=replace_once(text,'case PGWT_A_OBSERVATION: key[0] = item->value.observation.id;break;',
                    'case PGWT_A_OBSERVATION: key[0] = item->value.observation.id+1;++l_injection_hits;break;')
            elif name == 'RAW_JOIN':
                require(cs['key_raw'] > 0 and cs['key_null'] > 0 and cs['cache_hits'] >= cs['key_raw'],'RAW_JOIN_PRE')
                raw = {int(r[12]):r for r in rows(clean,'RAW')}
                require(raw[67][2] == '17' and raw[67][11] == '37' and raw[60][2] == '29' and raw[60][11] == '91','JOIN_RAW_FIELDS')
                pre=f'kind67_ordinal={raw[67][2]} kind67_seq={raw[67][11]} kind60_ordinal={raw[60][2]} kind60_seq={raw[60][11]} raw_callbacks={cs["key_raw"]} null_raw_callbacks={cs["key_null"]} seeded_cache_consumed={cs["cache_hits"]}'
                text=replace_once(text,'t->key_sequence = raw->record.seq;', 't->key_sequence = raw->record.seq+1;++l_injection_hits;')
            elif name == 'LINK_SOURCE':
                entries={int(r[2]):r for r in rows(clean,'INDEX') if r[1] == '1' and r[2] in ('10','11')}
                require(entries[10][4] == '17' and entries[11][4] == '29','LINK_SOURCE_PRE')
                support=next(r for r in rows(clean,'IL') if r[1:3] == ['1','2'])
                require(support[4] == '1','LINK_SINGLE_SUPPORT')
                pre=f'support_count={support[4]} stream10_s={entries[10][4]} stream11_s={entries[11][4]} both_present=1'
                oldsite='static int life_lb_item(void *ctx, pgwt_a_tag tag, uint64_t rank, pgwt_a_item *item)\n{\n    return tape_item(ctx, (unsigned)tag, rank, item);\n}'
                newsite='static int life_lb_item(void *ctx, pgwt_a_tag tag, uint64_t rank, pgwt_a_item *item)\n{\n    int rc = tape_item(ctx, (unsigned)tag, rank, item);\n    if (!rc) { pgwt_waits_optional v = item->raw_ordinal;item->raw_ordinal = item->observation_id;item->observation_id = v;++l_injection_hits; }\n    return rc;\n}'
                text=replace_once(text,oldsite,newsite)
            elif name.startswith('ZERO_LINK'):
                stream=10 if name.endswith('10') else 11
                il=next(r for r in rows(clean,'IL') if r[1:3] == ['1',str(stream)])
                require(int(il[3]) > 0 and il[4] == '0','ZERO_PRE')
                support=next(r for r in rows(clean,'IL') if r[1:3] == ['1','2'])
                require(int(support[4]) > 0,'ZERO_LINK_SUPPORT')
                pre=f'support_count={support[4]} selected_count={il[4]} clean_begin={il[3]} base={cs["index_base"]}'
                field='raw_support_begin' if stream == 10 else 'observation_support_begin'
                text=replace_once(text,f'    t->manifest.{field} = layout->begin[{stream}];',f'    t->manifest.{field} = 0;++l_injection_hits;')
            elif name in ('MAXIMUM','POSITIVE_MAXIMUM','RELOC_LEFT','RELOC_NULL'):
                cl=next(r for r in rows(clean,'CL') if r[1] == '2');root=int(cl[4])
                nodes=[r for r in rows(clean,'NODE') if r[1] == '2'];node=next(r for r in nodes if int(r[2]) == root)
                if name == 'RELOC_NULL': node=next(r for r in nodes if r[8] == '0')
                field='maximum' if name == 'MAXIMUM' else 'positive_maximum' if name == 'POSITIVE_MAXIMUM' else 'left'
                column=14 if field == 'maximum' else 16 if field == 'positive_maximum' else 8
                if name != 'RELOC_NULL': require(int(node[column]) > 0,'ROOT_FIELD_PRE')
                if name in ('MAXIMUM','POSITIVE_MAXIMUM'):
                    require([int(r[13]) for r in nodes] == [50,3,99] and node[12:14] == ['2','3'],'MAXIMA_INTERVAL_ORDER')
                    require(node[14] == '99' and node[16] == '50','ROOT_DISTINCT_MAXIMA')
                pre=f'count={cl[3]} clean_root={root} selected_offset={node[2]} clean_field={node[column]} base={cs["tree_base"]} relocated_links={links} null_links_preserved={nulls} '
                pre+='key_order='+json.dumps([r[3:7] for r in nodes],separators=(',',':'))+' root_key='+json.dumps(node[3:7],separators=(',',':'))
                value='0' if name in ('MAXIMUM','POSITIVE_MAXIMUM') else f'node->left+sizeof(cow_node)' if name == 'RELOC_LEFT' else 'sizeof(cow_node)'
                text=replace_once(text,f'    copy.{field} = node->{field};',f'    copy.{field} = node->{field};\n    if (tree == 2 && offset == UINT64_C({node[2]})) {{ copy.{field} = {value};++l_injection_hits; }}')
            elif name == 'ABS_OFFSET_HIGH':
                il=next(r for r in rows(clean,'IL') if r[1:3] == ['0','2']);require(int(il[4]) > 0,'HIGH_INDEX_PRE')
                pre=f'count={il[4]} clean_begin={il[3]} base={cs["index_base"]}'
                text=replace_once(text,'        t->manifest.index_begin[tag] = layout->begin[tag];',
                    '        t->manifest.index_begin[tag] = layout->begin[tag]+(tag == 2 ? (++l_injection_hits,sizeof(life_index)) : 0);')
            elif name == 'ROOT_HIGH':
                cl=next(r for r in rows(clean,'CL') if r[1] == '2');pre=f'count={cl[3]} clean_root={cl[4]} base={cs["tree_base"]}'
                text=replace_once(text,'        t->roots[tree] = layout->root[tree];',
                    '        t->roots[tree] = layout->root[tree]+(tree == 2 ? (++l_injection_hits,sizeof(cow_node)) : 0);')
            life=build.work/(name+'-driver.c') if name == 'CATEGORY_HEADER' else directory/'life.c'
            life.write_text(text)
            print(f'L_PRE control={name} route={mode} {pre} differences=0 '+('comparison_sensitivity=1' if mode != '1' else ''),flush=True)
            binary=build.route(mode,life=life,name=name+'-build-'+mode,u2=unit)
            changed,st=named_dump(build,witness,mode,binary=binary,index_base=index_base,tree_base=tree_base,probe=probe,label=name+'-mutated-'+mode)
            require(st['injection_hits'] > 0,name+'_INJECTION_REACHED')
            diffs=changed_rows(clean,changed);require(diffs,name+'_SURVIVED')
            for a,b in diffs:
                fields={i for i,(x,y) in enumerate(zip(a,b)) if x != y}
                if name.startswith('CATEGORY_'):
                    require(a[0] == 'INDEX' and a[2] == '7' and fields <= {5,7},name+'_ALLOWED_CATEGORY_FIELDS')
                    if 5 in fields:
                        rank=int(a[5])>>33;require(rank in (2,3) and int(b[5]) == (int(a[5]) ^ (1<<33)),name+'_RANK_SWAP')
                elif name.startswith('BASE_BIT'): require(a[0] == 'NODE' and fields == {7} and int(b[7]) == (int(a[7]) & ~(1<<63)),name+'_VALUE')
                elif name == 'SHARED_WORD_CODE': require(a[0] == 'INDEX' and a[2] == '12' and fields == {6} and a[6] == '51' and b[6] == '50',name+'_COUNT_VIEW_ONLY')
                elif name == 'SHARED_COW_KEY': require(a[0] == 'NODE' and fields == {3} and a[3] == '7' and b[3] == '8',name+'_KEY')
                elif name == 'RAW_JOIN':
                    field=4 if int(a[1]) < 10 else 5
                    require(a[0] == 'NODE' and int(a[1]) in (2,3,10,11) and fields == {field} and int(b[field]) == int(a[field])+1,name+'_SEQUENCE_ONLY')
                elif name == 'LINK_SOURCE': require(a[0] == 'INDEX' and a[2] in ('10','11') and fields == {4} and {a[4],b[4]} == {'17','29'},name+'_LINK_ONLY')
                elif name.startswith('ZERO_LINK'): require(a[0] == 'IL' and a[2] == name[-2:] and fields == {3} and b[3] == '0',name+'_BEGIN_ONLY')
                elif name in ('MAXIMUM','POSITIVE_MAXIMUM','RELOC_LEFT','RELOC_NULL'):
                    field=14 if name == 'MAXIMUM' else 16 if name == 'POSITIVE_MAXIMUM' else 8
                    require(a[0] == 'NODE' and a[1] == '2' and a[2] == node[2] and fields == {field},name+'_ROOT_FIELD_ONLY')
                elif name == 'ABS_OFFSET_HIGH': require(a[0] == 'IL' and a[2] == '2' and fields == {3} and int(b[3])-int(a[3]) == 32,name+'_BEGIN_ONLY')
                elif name == 'ROOT_HIGH': require(a[0] == 'CL' and a[1] == '2' and fields == {4} and int(b[4])-int(a[4]) == 120,name+'_ROOT_ONLY')
            if name == 'SHARED_WORD_CODE':
                require(st['word_hits'] > 0 and st['word_outside'] == 0,'WORD_ARMED_WINDOW')
                pre=f' armed_hits={st["word_hits"]} emission_hits={st["word_outside"]} primary_equal=1'
            else: pre=''
            if name in ('RELOC_LEFT','RELOC_NULL'):
                a,_,_=relocated(old,tree_base-os['tree_base']);b,_,_=relocated(changed,0)
                try: compare_named(a,b)
                except AssertionError as error: require(str(error) == 'NODE.left','RELOCATION_WRONG_ASSERTION')
                else: raise AssertionError('RELOCATING_COMPARATOR_SURVIVED')
            print(f'L_RED control={name} route={mode} compiled=1 reached=1 injection_hits={st["injection_hits"]} '
                  f'differences={len(diffs)} assertion={assertion}{pre} '+('comparison_sensitivity=1' if mode != '1' else ''),flush=True);detected+=1
    return detected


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
         'LAYOUT.begin', True, f'count={il[4]} clean_begin={il[3]} stride={stride[1]} base={stats["1"]["index_base"]}'),
        ('ROOT', '        t->roots[tree] = layout->root[tree];',
         '        t->roots[tree] = layout->root[tree] +\n'
         '            (tree == PGWT_A_SUPPORT && layout->count[tree] ? (++l_injection_hits, sizeof(cow_node)) : 0);',
         'LAYOUT.root', False, f'count={cl[3]} clean_root={cl[4]} stride={stride[2]} base={stats["1"]["tree_base"]}'),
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
    print('L_PRE control=REACH route=unset differences=0 comparison_sensitivity=1', flush=True)
    try:
        reach(stats['unset'], '1')
    except AssertionError as error:
        require(str(error) == 'U2_REACH', 'REACH_UNRELATED')
    else:
        raise AssertionError('REACH_SURVIVED')
    values = stats['unset']
    print('L_RED control=REACH route=unset compiled=1 reached=1 differences=0 u2_calls '
          f'ordinals={values["ordinals"]} indexes={values["indexes"]} cow={values["cow"]} assertion=U2_REACH comparison_sensitivity=1', flush=True)
    return detected + 1


def proof_controls(build, oracle, outputs):
    detected = 0
    # A shared rejection is legitimate for named cases, but cannot qualify a
    # generated history. Use the same real archive through execute's plain dump
    # route, where the complete three-builder plan still reaches the failed COW.
    clean_codes = [int(r[-1]) for r in rows(oracle, 'RESULT')]
    require(clean_codes and all(code == 0 for code in clean_codes), 'SUCCESS_CONTROL_CLEAN')
    for path in outputs.values():
        compare(oracle, path)
    print('L_PRE control=HISTORY_SUCCESS routes=S,unset,0,1 differences=0 '
          f'clean_result_codes={json.dumps(clean_codes,separators=(",",":"))} comparison_sensitivity=1', flush=True)
    archive = named_archive(build, 'history_rejection')
    failed, codes = [], []
    for mode in ('S', 'unset', '0', '1'):
        path = build.work / ('history-rejection-' + mode + '.dump')
        try:
            execute(build.binaries[mode], archive, 0, 1, path, build.work)
        except AssertionError as error:
            require(str(error) == 'HISTORY_BUILD_SUCCESS', 'HISTORY_SUCCESS_WRONG_ASSERTION ' + str(error))
        else:
            raise AssertionError('HISTORY_SUCCESS_SURVIVED ' + mode)
        results = rows(path, 'RESULT')
        require([r[1] for r in results] == ['ordinals', 'indexes', 'indexes', 'cow'] and
                [int(r[-1]) for r in results] == [0, 0, 0, -3], 'HISTORY_SUCCESS_WRONG_REJECTION')
        if failed:
            require(rows(failed[0], 'RESULT') == results, 'HISTORY_SUCCESS_RETURN_CODES')
        failed.append(path);codes.append(int(results[-1][-1]))
    print('L_RED control=HISTORY_SUCCESS routes=S,unset,0,1 compiled=1 reached=1 '
          f'rejected_builds={len(failed)} result_differences=0 comparison=return_codes_only generated_history_path=1 '
          f'tree_return_codes={json.dumps(codes,separators=(",",":"))} assertion=HISTORY_BUILD_SUCCESS comparison_sensitivity=1', flush=True)
    detected += 1

    # Start with an enforced census measured from real generated dumps. Keep
    # control-only selections valid by collecting that census when necessary.
    if not hasattr(build, 'identity_census'):
        identity(build, 4096, 202612026, 1)
    clean, histories = build.identity_census
    if histories < 4096:
        identity(build, 4096, 202612026, 1)
        clean, histories = build.identity_census
    census_check(clean, histories, scope='control-clean')
    changed = json.loads(json.dumps(clean))
    tree = 0
    before = clean['tree_nonempty'][tree]
    require(before > 0, 'CENSUS_CONTROL_POPULATION')
    changed['tree_nonempty'][tree] = 0
    print(f'L_PRE control=CENSUS_REQUIRED route=python differences=0 histories={histories} '
          f'required_tree={tree} clean_nonempty={before}', flush=True)
    try:
        census_check(changed, histories, scope='control-missing-tree')
    except AssertionError as error:
        require(str(error) == 'CENSUS_TREES', 'CENSUS_CONTROL_WRONG_ASSERTION ' + str(error))
    else:
        raise AssertionError('CENSUS_CONTROL_SURVIVED')
    print(f'L_RED control=CENSUS_REQUIRED route=python reached=1 required_tree={tree} '
          f'nonempty={changed["tree_nonempty"][tree]} removed_cases={before} assertion=CENSUS_TREES', flush=True)
    detected += 1
    return detected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ('build-only', 'constants', 'identity', 'sanitize', 'controls', 'cases', 'failures'):
        parser.add_argument('--' + flag, action='store_true')
    parser.add_argument('--histories', type=int, default=4096)
    parser.add_argument('--seed', type=int, default=202612026)
    parser.add_argument('--jobs', type=int, default=1)
    parser.add_argument('--control-set', choices=('l1', 'all'), default='l1')
    args = parser.parse_args()
    if args.control_set == 'all' and not args.controls:
        parser.error('--control-set all requires --controls')
    if args.histories < 1 or args.seed < 1 or args.seed >= 2**64 or not 1 <= args.jobs <= 32:
        parser.error('histories and seed must be positive, seed < 2^64, and jobs in 1..32')
    if not (args.build_only or args.constants or args.identity or args.controls or args.cases or args.failures):
        parser.error('select --build-only, --constants, --identity or --controls')
    global SANITIZE
    SANITIZE = args.sanitize
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix='pgwt-life-adapters-') as name:
        build = Build(Path(name), args.sanitize)
        if not (args.constants or args.identity or args.controls or args.cases or args.failures):
            print(f'L_ADAPTERS_BUILD routes={len(build.binaries)} build_exit=0 elapsed_s={time.monotonic()-start:.3f}')
            return
        archive, oracle, outputs, stats = smoke(build)
        digests = {mode: sha(path) for mode, path in outputs.items()}
        if args.cases:
            named_cases(build)
        if args.failures:
            failures(build)
        if args.identity:
            digests['1'], extra = identity(build, args.histories, args.seed, args.jobs)
            for counter in COUNTERS:
                stats['1'][counter] += extra[counter]
            for key in ('expected','entries','success','u2_success'):
                stats['1'][key] = [a+b for a,b in zip(stats['1'][key], extra[key])]
        if args.controls:
            trials = compile_controls(build)
            semantic = semantic_controls(build, archive, oracle, outputs, stats)
            if args.control_set == 'all':
                semantic += l2_controls(build)
                semantic += proof_controls(build, oracle, outputs)
            print(f'L_CONTROLS control_set={args.control_set} compile_trials={trials} semantic={semantic} detected={trials+semantic}', flush=True)
        for mode in ('unset', '0', '1'):
            reach(stats[mode], mode)
            print(f'L_ADAPTERS PASS stage=L2 macro={mode} differences=0 u2_calls '
                  f'ordinals={stats[mode]["ordinals"]} indexes={stats[mode]["indexes"]} cow={stats[mode]["cow"]} '
                  f'digest={digests[mode]} sanitize={stats[mode]["sanitize"]} '
                  f'plan_entries={json.dumps(stats[mode]["expected"],separators=(",",":"))} '
                  f'unit_successes={json.dumps(stats[mode]["u2_success"],separators=(",",":"))} '
                  f'census_enforced={int(args.identity and args.histories >= 4096 and mode == "1")} '
                  + (f'sanitizer_findings=0 sanitizer_children={SANITIZER_CHILDREN} ' if SANITIZE else '') + f'elapsed_s={time.monotonic()-start:.3f}', flush=True)


if __name__ == '__main__':
    try:
        main()
    except (AssertionError, OSError, subprocess.SubprocessError, ValueError) as error:
        print(f'L_ADAPTERS FAIL {error}', file=sys.stderr, flush=True)
        sys.exit(1)
