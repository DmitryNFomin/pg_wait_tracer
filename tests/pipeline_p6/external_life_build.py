#!/usr/bin/env python3
"""Opt-in frozen-header U2 qualification; invoke through scripts/check-lock.sh.

All build/oracle/mutant scratch lives in a TemporaryDirectory outside the repo.
The oracle is extracted only from S, never from a working-tree source. Migration
identity supplements the existing independent P2/P3/P6 gates; it is not truth.
"""
import argparse
import copy
from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import struct
import tempfile
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORE = ROOT / 'src/core'
S = 'ecdcb1546e0d12ee3e1993dde15e38b14a32f5b0'
# Verbatim P6-r2-oracle-pin-ecdcb154.txt. Keep the runner independent of the
# lead's untracked tests/results directory, absent in dispatched worktrees.
PINS = {
    'pure_life.c': '1efccb59a422f190a35aac8a982b13b707309adbec9af7863290fbb1e7030d3a',
    'pure_waits.c': '4b8e2b1630612d35217245727f0f9a0b6376a6a4d74a1a2b07cdeb1aaf76b9c7',
    'pure_accounting.c': '93b92e43ccf09dd71468a07da085b28f41ffe2df49486c305633afd551aa8555',
    'pure_sort.c': '36242684cd485ab5524c4e7f60b6ed558f927451c0b0105a892db38590018cbd',
    'pure_waits.h': '84a101da094a03ce6674ef910361705e4de49d382aec1f599b6c0e98d8ecb773',
    'pure_accounting.h': 'dab1133f003fd553946fa0b488d4d3c7ebcfd8ec37031ca4ec548a5b4b01a861',
    'pure_sort.h': '5efcc41057641c5ba67f143e64fc27d188cf9a54c9d6a36b602c79cc7732308c',
}


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


MEMORY = module(HERE / 'rebuild_memory.py', 'u2_memory')


def manifests(*, baseline=False):
    result = {}
    for track in (2, 3, 6):
        relative = f'tests/pipeline_p{track}/mutants.py'
        if baseline:
            namespace = {'__name__': f'u2_S_mutants_{track}'}
            source = subprocess.check_output(['git', 'show', S + ':' + relative], cwd=ROOT)
            exec(compile(source, S + ':' + relative, 'exec'), namespace)
        else:
            namespace = vars(module(ROOT / relative, f'u2_mutants_{track}'))
        result[track] = {key: value for key, value in namespace.items()
                         if not key.startswith('__') and isinstance(value, (list, tuple, dict))}
    return result


def recipe_identities(live):
    identities = set()
    for track, roots in live.items():
        seen = set()

        def visit(value):
            if not isinstance(value, (dict, list, tuple)) or id(value) in seen:
                return
            seen.add(id(value))
            if isinstance(value, dict):
                if 'name' in value:
                    identities.add((track, value['name']))
                children = value.values()
            else:
                children = value
            for child in children:
                visit(child)

        visit(roots)
    return identities


def recipe_population(live, *, echo=True):
    required = recipe_identities(manifests(baseline=True))
    current = recipe_identities(live)
    missing = required - current
    require(not missing, 'RECIPE_POPULATION ' + ' '.join(
        f'missing=P{track}:{name}' for track, name in sorted(missing)) +
        f' required={len(required)} missing_count={len(missing)} live={len(current)} baseline={S}')
    if echo:
        print(f'RECIPE_POPULATION PASS baseline={S} required={len(required)} missing=0 live={len(current)}', flush=True)
    return required, current


def translation_pairs():
    content = (HERE / 'boundary_translations.json').read_bytes()
    table = json.loads(content)
    pairs = [(edit['target'], edit['anchor']) for key, record in table.items()
             if key != '__inventory__' for edit in record['edits']]
    return pairs, hashlib.sha256(content).hexdigest()


def anchor_decision(relative, anchor, old, new, pairs):
    member = (Path(relative).name, anchor) in pairs
    if old == new:
        return 's_equal'
    if (relative in ('src/core/pure_waits.c', 'src/core/pure_accounting.c') and
            old == 0 and new == 1 and member):
        return 'translated'
    raise AssertionError(f'ANCHOR_COUNT file={relative} anchor={anchor!r} old={old} new={new} '
                         f'member={int(member)} wanted={old} actual={new}')


def anchor_counts(overrides=None, *, echo=True, catalog=None, live=None, translations=None):
    live = manifests() if live is None else live
    # Guard identities before enumeration: deleting or renaming a live recipe
    # must not silently reduce the anchor population being checked.
    recipe_population(live, echo=echo)
    committed_pairs, translations_digest = translation_pairs()
    pairs = committed_pairs if translations is None else translations
    rows, counts = [], defaultdict(int)
    baselines = {}
    for track, default in ((2, 'pure_waits.c'), (3, 'pure_accounting.c'), (6, 'pure_life.c')):
        seen = set()

        def visit(value):
            if isinstance(value, dict):
                if 'before' in value:
                    before = value['before']
                    before = [before] if isinstance(before, str) else before
                    filename = value.get('filename', default)
                    for anchor in before:
                        if not isinstance(anchor, str) or (filename, anchor) in seen:
                            continue
                        seen.add((filename, anchor))
                        candidates = [CORE / filename, ROOT / 'tests' / f'pipeline_p{track}' / filename]
                        path = next((p for p in candidates if p.exists()), None)
                        if path is None:
                            matches = list((ROOT / 'tests').rglob(filename))
                            path = matches[0] if len(matches) == 1 else None
                        if path is None:
                            continue  # Non-C/generated adapter anchors have their own runner.
                        relative = path.relative_to(ROOT).as_posix()
                        if relative not in baselines:
                            baselines[relative] = subprocess.check_output(
                                ['git', 'show', S + ':' + relative], cwd=ROOT).decode()
                        candidate = (overrides or {}).get(relative, path.read_text())
                        old, new = baselines[relative].count(anchor), candidate.count(anchor)
                        counts[anchor_decision(relative, anchor, old, new, pairs)] += 1
                        rows.append((track, relative, hashlib.sha256(anchor.encode()).hexdigest(), old, new))
                        if catalog is not None:
                            catalog.append((relative, anchor, old, new))
                for key, child in value.items():
                    if key not in ('before', 'after'):
                        visit(child)
            elif isinstance(value, (list, tuple)):
                for child in value:
                    visit(child)

        visit(live[track])
    digest = hashlib.sha256(json.dumps(sorted(rows), separators=(',', ':')).encode()).hexdigest()
    if echo:
        print(f'MUTANT_ANCHORS PASS baseline={S} entries={len(rows)} s_equal={counts["s_equal"]} '
              f'translated={counts["translated"]} inventory_sha256={digest} '
              f'translations_sha256={translations_digest}', flush=True)
    return rows


def expect_anchor_failure(call, relative, anchor, old, new, member):
    try:
        call()
    except AssertionError as error:
        message = str(error)
        require(message == (f'ANCHOR_COUNT file={relative} anchor={anchor!r} old={old} new={new} '
                            f'member={member} wanted={old} actual={new}'),
                'unrelated anchor-control failure: ' + message)
        return message
    raise AssertionError('ANCHOR_CONTROL SURVIVED ' + relative + ' ' + repr(anchor))


def anchor_controls():
    catalog = []
    anchor_counts(echo=False, catalog=catalog)
    pairs, _ = translation_pairs()
    relative, anchor, old, new = next(row for row in catalog
        if row[0] == 'src/core/pure_life.c' and row[2:] == (1, 1))
    original = (ROOT / relative).read_text()
    member = int((Path(relative).name, anchor) in pairs)
    for name, actual in (('changed-line', 0), ('duplicate-anchor', 2)):
        print(f'ANCHOR_PRECONDITION {name} file={relative} anchor={anchor!r} old={old} new={new} '
              f'member={member} baseline={S}', flush=True)
        changed = (original.replace(anchor, '/* removed anchor control */', 1) if actual == 0
                   else original + '\n' + anchor + '\n')
        # Model a committed mutant, while recording every baseline requested.
        original_show = subprocess.check_output
        revisions = []

        def committed_show(command, *args, **kwargs):
            if command[:2] == ['git', 'show']:
                revision, _, path = command[2].partition(':')
                revisions.append(revision)
                if revision == 'HEAD' and path == relative:
                    return changed if kwargs.get('text') or kwargs.get('encoding') else changed.encode()
            return original_show(command, *args, **kwargs)

        subprocess.check_output = committed_show
        try:
            error = expect_anchor_failure(lambda: anchor_counts({relative: changed}, echo=False),
                                          relative, anchor, 1, actual, member)
            require(revisions and all(revision == S for revision in revisions),
                    'ANCHOR_CONTROL baseline revisions ' + repr(revisions))
            print(f'ANCHOR_CONTROL {name} RED committed_HEAD=mutant git_show_revs=S n={len(revisions)} '
                  f'assertion={error}', flush=True)
        finally:
            subprocess.check_output = original_show

    relative, anchor, old, new = next(row for row in catalog if row[2:] == (0, 1))
    pair = (Path(relative).name, anchor)
    matches = pairs.count(pair)
    require(matches > 0, 'unrecorded-retarget missing precondition')
    print(f'ANCHOR_PRECONDITION unrecorded-retarget file={relative} anchor={anchor!r} '
          f'old={old} new={new} table_matches={matches}', flush=True)
    without = [value for value in pairs if value != pair]
    require(without.count(pair) == 0, 'unrecorded-retarget removal')
    error = expect_anchor_failure(lambda: anchor_counts(echo=False, translations=without),
                                  relative, anchor, 0, 1, 0)
    print('ANCHOR_CONTROL unrecorded-retarget RED old=0 new=1 table_matches=0 assertion=' + error, flush=True)

    live = manifests()
    required, current = recipe_population(live, echo=False)
    key, definition = next((key, value) for key, value in live[6].items()
                           if isinstance(value, dict) and 'name' in value)
    identity = (6, definition['name'])
    require(identity in required and identity in current, 'recipe-control missing precondition')
    for name in ('deleted-live-recipe', 'renamed-live-recipe'):
        print(f'ANCHOR_PRECONDITION {name} required={len(required)} live={len(current)} '
              f'identity=P6:{identity[1]} present=1 anchors=clean', flush=True)
        changed = copy.deepcopy(live)
        if name == 'deleted-live-recipe':
            del changed[6][key]
            wanted_live = len(current) - 1
        else:
            replacement = identity[1] + '-H2-renamed'
            require((6, replacement) not in current, 'recipe-control replacement already present')
            changed[6][key]['name'] = replacement
            wanted_live = len(current)
        changed_ids = recipe_identities(changed)
        require(len(changed_ids) == wanted_live and required - changed_ids == {identity},
                'recipe-control injection population')
        try:
            anchor_counts(echo=False, live=changed)
        except AssertionError as error:
            expected = (f'RECIPE_POPULATION missing=P6:{identity[1]} required={len(required)} '
                        f'missing_count=1 live={wanted_live} baseline={S}')
            require(str(error) == expected, 'unrelated recipe-control failure: ' + str(error))
            print(f'ANCHOR_CONTROL {name} RED assertion={error}', flush=True)
        else:
            raise AssertionError('ANCHOR_CONTROL ' + name + ' SURVIVED')

    original = (ROOT / relative).read_text()
    print(f'ANCHOR_PRECONDITION exception-bounds trial=translated-duplicate file={relative} '
          f'anchor={anchor!r} old={old} new={new} member=1', flush=True)
    error = expect_anchor_failure(
        lambda: anchor_counts({relative: original + '\n' + anchor + '\n'}, echo=False),
        relative, anchor, 0, 2, 1)
    print('ANCHOR_CONTROL exception-bounds RED trial=translated-duplicate assertion=' + error, flush=True)
    adapter_anchor = next(text for target, text in pairs if target == 'adapter.c')
    wrong_path = 'tests/pipeline_p2/adapter.c'
    print(f'ANCHOR_PRECONDITION exception-bounds trial=wrong-path file={wrong_path} '
          f'anchor={adapter_anchor!r} table_matches={pairs.count(("adapter.c", adapter_anchor))} '
          'old=0 new=1 member=1 allowed_path=0', flush=True)
    path_error = expect_anchor_failure(
        lambda: anchor_decision(wrong_path, adapter_anchor, 0, 1, pairs),
        wrong_path, adapter_anchor, 0, 1, 1)
    # One changed character, with membership measured before exercising the rule.
    near = ('!' if anchor[0] != '!' else '?') + anchor[1:]
    require(len(near) == len(anchor) and sum(a != b for a, b in zip(anchor, near)) == 1 and
            (Path(relative).name, near) not in pairs, 'near-match injection precondition')
    print(f'ANCHOR_PRECONDITION exception-bounds trial=near-match file={relative} anchor={near!r} '
          'old=0 new=1 member=0 character_differences=1', flush=True)
    near_error = expect_anchor_failure(lambda: anchor_decision(relative, near, 0, 1, pairs),
                                       relative, near, 0, 1, 0)
    print(f'ANCHOR_CONTROL exception-bounds RED trials=wrong-path,near-match '
          f'path_assertion={path_error} near_assertion={near_error}', flush=True)


def oracle_namespace(objects, *, echo=True):
    unrenamed = []
    for obj in objects:
        output = subprocess.check_output(['nm', '-g', str(obj)], text=True)
        for line in output.splitlines():
            fields = line.split()
            if not fields:
                continue
            name = fields[-1]
            if sys.platform == 'darwin' and name.startswith('_'):
                name = name[1:]
            if name.startswith('pgwt_'):
                unrenamed.append(f'ORACLE_SYMBOL_UNRENAMED object={obj.name} name={name}')
    require(not unrenamed, '\n'.join(unrenamed))
    if echo:
        print(f'ORACLE_NAMESPACE objects={len(objects)} unrenamed={len(unrenamed)} PASS', flush=True)


def oracle_namespace_control(work, reuse):
    oracle_namespace(reuse['oracle_objects'], echo=False)
    symbol = 'pgwt_accounting_live_clone'
    lines = reuse['namespace'].read_text().splitlines(keepends=True)
    mappings = [line for line in lines if line.split() ==
                ['#pragma', 'redefine_extname', symbol, 'p6_old_' + symbol]]
    require(len(mappings) == 1, 'oracle-symbol control mapping count ' + str(len(mappings)))
    selected = ('old_pure_accounting', 'old_life')
    print(f'ANCHOR_PRECONDITION unrenamed-oracle-symbol clean_check=PASS objects={len(reuse["oracle_objects"])} '
          f'namespace_line_count={len(mappings)} symbol={symbol} recompile={",".join(selected)}', flush=True)
    directory = work / 'namespace-control'
    directory.mkdir()
    namespace = directory / 'namespace.h'
    namespace.write_text(''.join(line for line in lines if line != mappings[0]))
    errors = []
    for name in selected:
        obj = directory / (name + '.o')
        command = [str(namespace) if part == str(reuse['namespace']) else
                   str(obj) if part == str(work / (name + '.o')) else part
                   for part in reuse['oracle_commands'][name]]
        subprocess.run(command, check=True, timeout=300)
        try:
            oracle_namespace([obj], echo=False)
        except AssertionError as error:
            expected = f'ORACLE_SYMBOL_UNRENAMED object={obj.name} name={symbol}'
            require(str(error) == expected, 'unrelated oracle-symbol control failure: ' + str(error))
            errors.append(str(error))
        else:
            raise AssertionError('ANCHOR_CONTROL unrenamed-oracle-symbol SURVIVED ' + obj.name)
    print('ANCHOR_CONTROL unrenamed-oracle-symbol RED assertion=' + ' ; '.join(errors), flush=True)


def build(work, *, sanitize=False, source=None, reuse=None):
    compiler = shlex.split(os.environ.get('CC') or 'clang')
    flags = ['-std=c11', '-O2', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic',
             '-I' + str(CORE), '-I' + str(HERE)] + shlex.split(os.environ.get('CFLAGS', ''))
    if sanitize:
        flags += ['-fsanitize=address,undefined', '-fno-omit-frame-pointer']
    if reuse is None:
        oracle = work / 'oracle'
        oracle.mkdir()
        files = set(PINS) | {'pure_stream.c', 'pure_stream.h'}
        for name in sorted(files):
            content = subprocess.check_output(['git', 'show', f'{S}:src/core/{name}'], cwd=ROOT)
            digest = hashlib.sha256(content).hexdigest()
            if name in PINS:
                require(digest == PINS[name], 'pinned source hash ' + name)
                print(f'ORACLE_PIN source={name} sha256={digest} PASS', flush=True)
            (oracle / name).write_bytes(content)
        symbols = set()
        for name in files:
            symbols.update(re.findall(r'\b(pgwt_[A-Za-z0-9_]+)\s*\(', (oracle / name).read_text()))
        symbols = {name for name in symbols if not name.endswith('_impl')}
        namespace = work / 'namespace.h'
        # The lifetime source owns public-name/_impl macros and later undefines
        # them. Linkage renaming leaves those exact source bytes untouched.
        namespace.write_text(''.join(f'#pragma redefine_extname {name} p6_old_{name}\n' for name in sorted(symbols)))
        hook = work / 'hooks.h'
        hook.write_text((HERE / 'rebuild_memory_hooks.h').read_text() +
                        '\nvoid p6_lb_family(const void *, const char *, unsigned, __UINT64_TYPE__, int);\n'
                        '#define PGWT_LB_FAMILY(e,n,t,c,b) p6_lb_family(e,n,t,c,b)\n'
                        'void p6_lb_mutant_reached(void);\n')
        objects = []
        oracle_commands = {}

        def compile_one(name, path, extra=()):
            obj = work / (name + '.o')
            command = compiler + flags + list(extra) + ['-c', str(path), '-o', str(obj)]
            subprocess.run(command, check=True, timeout=300)
            objects.append(obj)
            if name.startswith('old_'):
                oracle_commands[name] = command

        for name in ('pure_stream', 'pure_waits', 'pure_accounting', 'pure_sort'):
            compile_one('old_' + name, oracle / (name + '.c'), ['-include', str(namespace)])
        compile_one('old_life', HERE / 'external_life_build.c', ['-include', str(namespace),
                    '-DP6_OLD_LIFE_WRAPPER', '-DP6_PINNED_LIFE="' + str(oracle / 'pure_life.c') + '"'])
        oracle_objects = objects.copy()
        require(len(oracle_objects) == 5, 'oracle object population')
        oracle_namespace(oracle_objects)
        compile_one('runtime', HERE / 'external_life_build.c', ['-DP6_RUNTIME_WRAPPER',
                    '-DP6_RUNTIME_SOURCE="' + str(HERE / 'rebuild_memory_runtime.c') + '"'])
        compile_one('driver', HERE / 'external_life_build.c', ['-DPGWT_P6_EXTERNAL_BUILD=1'])
        sort_wrapper = work / 'sort-product.c'
        sort_wrapper.write_text('#ifdef __APPLE__\n#define _DARWIN_C_SOURCE\n#endif\n'
                                '#define _POSIX_C_SOURCE 200809L\n#include "rebuild_memory_product.h"\n'
                                '#include ' + json.dumps(str(CORE / 'pure_sort.c')) + '\n')
        compile_one('sort', sort_wrapper, ['-DPGWT_SORT_TEST', '-include', str(hook)])
        reuse = dict(objects=objects, hooks=hook, flags=flags, compiler=compiler, sanitize=sanitize,
                     oracle_objects=oracle_objects, namespace=namespace, oracle_commands=oracle_commands)
    else:
        oracle_namespace(reuse['oracle_objects'])
    wrapper = work / 'life-product.c'
    wrapper.write_text('#include "rebuild_memory_product.h"\n#include ' +
                       json.dumps(str(source or CORE / 'pure_life_build.c')) + '\n')
    product = work / 'life-product.o'
    command = reuse['compiler'] + reuse['flags'] + ['-DPGWT_P6_EXTERNAL_BUILD=1', '-include',
                str(reuse['hooks']), '-c', str(wrapper), '-o', str(product)]
    subprocess.run(command, check=True, timeout=300)
    binary = work / 'external-life-driver'
    subprocess.run(reuse['compiler'] + reuse['flags'] + [str(p) for p in reuse['objects']] +
                   [str(product), '-o', str(binary)], check=True, timeout=300)
    # Also compile the ordinary object without observers; unused arguments must
    # not accidentally depend on the measurement macro consuming them.
    subprocess.run(reuse['compiler'] + reuse['flags'] + ['-DPGWT_P6_EXTERNAL_BUILD=1', '-c',
                   str(source or CORE / 'pure_life_build.c'), '-o', str(work / 'ordinary.o')], check=True, timeout=300)
    if source is None:
        disabled = work / 'disabled.c'
        disabled.write_text('#include "pure_life_build.h"\n#include ' + json.dumps(str(CORE / 'pure_life_build.c')) +
                            '\nint p6_disabled_guard_anchor(void) { return PGWT_P6_EXTERNAL_BUILD; }\n')
        for extra in ([], ['-DPGWT_P6_EXTERNAL_BUILD=0']):
            obj = work / 'disabled.o'
            subprocess.run(reuse['compiler'] + reuse['flags'] + extra + ['-c', str(disabled), '-o', str(obj)], check=True, timeout=300)
            symbols = subprocess.check_output(['nm', '-g', str(obj)], text=True)
            require('pgwt_life_build_' not in symbols and 'pgwt_sort_' not in symbols, 'disabled external guard')
        print('EXTERNAL_GUARD unset=disabled explicit_zero=disabled PASS', flush=True)
    actual_sanitize = reuse['sanitize']
    print('STRICT_C11 ' + shlex.join(reuse['compiler']) + ' PASS sanitizer=' + str(int(actual_sanitize)) +
          ' flags="-std=c11 -Wall -Wextra -Werror -pedantic' +
          (' -fsanitize=address,undefined -fno-omit-frame-pointer' if actual_sanitize else '') + '"', flush=True)
    return binary, reuse


def execute(binary, scratch, mode, *args, timeout=1800, echo=True):
    result = subprocess.run([str(binary), mode, str(scratch), *map(str, args)],
                            capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        raise AssertionError(f'command={shlex.join(result.args)} exit={result.returncode}\n' + result.stdout[-8000:] + result.stderr)
    require(result.stdout.endswith('EXTERNAL_LIFE_DONE execution=0 residual_charged=0 residual_scratch=0\n'), 'final cleanup line')
    require(not list(scratch.iterdir()), 'residual scratch listing')
    if echo:
        print(result.stdout, end='', flush=True)
    return result.stdout


def identity(binary, work, seed, histories, jobs):
    require(histories > 0 and jobs > 0, 'identity cardinality')
    partitions = []
    for job in range(jobs):
        first, end = histories * job // jobs, histories * (job + 1) // jobs
        scratch = work / f'identity-{job}'
        scratch.mkdir()
        partitions.append((first, end - first, scratch))

    def run(part):
        first, count, scratch = part
        return execute(binary, scratch, '--identity', seed, first, count, echo=False)

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        outputs = list(pool.map(run, partitions))
    old, fresh = hashlib.sha256(), hashlib.sha256()
    total, serials = 0, []
    for output in outputs:
        for line in output.splitlines():
            if not line.startswith('IDENTITY_HISTORY '):
                continue
            row = dict(part.split('=', 1) for part in line.split()[1:])
            require(row['old_sha256'] == row['new_sha256'] and row['old_items'] == row['new_items'] and row['differences'] == '0',
                    'complete canonical identity')
            serials.append(int(row['serial']))
            total += int(row['old_items'])
            old.update(bytes.fromhex(row['old_sha256']))
            fresh.update(bytes.fromhex(row['new_sha256']))
    require(serials == list(range(histories)), 'identity shard completeness/order')
    require(old.digest() == fresh.digest(), 'identity aggregate')
    print(f'p6_external_life_identity seed={seed} histories={histories} jobs={jobs} old_items={total} new_items={total}'
          f' old_execution=0 new_execution=0 differences=0 old_sha256={old.hexdigest()} new_sha256={fresh.hexdigest()}', flush=True)
    return old.hexdigest()


def sample(binary, scratch, stage, n, buffer, fan, family='none', tree=99):
    output = execute(binary, scratch, '--measure', stage, n, buffer, fan, family, tree, echo=False)
    parsed = MEMORY.parse(output)
    require(len(parsed['rebuilds']) == 1, 'measurement cardinality')
    row = parsed['rebuilds'][0]
    require(row['valid'] and row['execution'] == 0 and row['entry'] == row['return_used'] == 17 and not any(row['libc']),
            'successful stage-only measurement')
    row['families'] = [json.loads(line.split(' ', 1)[1]) for line in output.splitlines() if line.startswith('FAMILY ')]
    row['config'] = (stage, buffer, fan, family, tree)
    require(row['families'], 'non-vacuous family inventory')
    validate_inventory(row)
    return row


def validate_inventory(row):
    """The frozen matrix, independently of the product's family observer.

    Count every actual sorter as well: deleting a marker or adding an unlisted
    spool must require a shape/control update instead of silently staying green.
    """
    stage, _, _, _, selected = row['config']
    counts = {(f['name'], f['tree']): f['count'] for f in row['families']}
    if stage == 0:
        expected = {('ordinal', 0)}
    elif stage < 3:
        expected = {(name, tree) for tree in range(1, 8) for name in ('index', 'index_reduction')}
        expected |= {('link', 10), ('link', 11), ('count_view', 12)}
    else:
        def tag(tree):
            return {10: 2, 11: 3, 12: 7}.get(tree, tree)
        trees = [tree for tree in range(13) if selected >= 13 or tree in (0, 8, 9) or tag(tree) == tag(selected)]
        expected = {(name, tree) for tree in trees for name in ('key', 'payload', 'reduction')}
        expected |= {('join', tree) for tree in trees if tree in (2, 3, 10, 11)}
    require(set(counts) == expected and len(counts) == len(row['families']),
            'complete_family_inventory actual=' + json.dumps(row['families']))
    phases = [('raw_ordinal_index', 0)] if stage == 0 else (
        [('tape_build_indexes', int(stage == 2))] if stage < 3 else [('cow_build', tree) for tree in range(13)])
    require([(p['phase'], p['detail']) for p in row['phases']] == phases, 'complete_phase_inventory')
    require(not row['retired'] and not row['sorts'], 'complete_sort_inventory unfinished_or_resident')
    wanted = []
    if stage == 0:
        require(counts[('ordinal', 0)] == row['records'], 'ordinal admitted raw count')
        wanted = [(72, row['records'])]
    elif stage < 3:
        for tree in range(1, 8):
            n = counts[('index', tree)]
            require(n == counts[('index_reduction', tree)], 'index reduction population')
            wanted += [(32, n), (128, n)]
        wanted += [(32, counts[(name, tree)]) for name, tree in (('link', 10), ('link', 11), ('count_view', 12))]
    else:
        for tree in trees:
            n = counts[('key', tree)]
            require(n == counts[('payload', tree)] == counts[('reduction', tree)], 'COW family population')
            wanted.append((120, n))
            if tree in (2, 3, 10, 11):
                require(0 < counts[('join', tree)] <= n, 'COW raw join population')
                wanted.append((120, n))
            wanted.append((128, n))
    actual = [(s['width'], s['records']) for s in row['external']]
    require(actual == wanted, 'complete_sort_inventory actual=' + repr(actual) + ' expected=' + repr(wanted))
    owners = ([row['phases'][0]['id']] * len(wanted) if stage < 3 else
              [row['phases'][tree]['id'] for tree in trees for _ in range(3 if tree in (2, 3, 10, 11) else 2)])
    require([s['phase_id'] for s in row['external']] == owners, 'complete_sort_phase_inventory')


def flat(samples, label, green=True):
    require(len(samples) == 2 and [s['records'] for s in samples] == [100000, 1000000], 'two-size family scale')
    a, b = samples
    equal = a['peak_delta'] == b['peak_delta'] and a['largest_request'] == b['largest_request'] and not any(a['libc'] + b['libc'])
    stage, _, _, _, tree = a['config']
    name, detail = ('raw_ordinal_index', 0) if stage == 0 else (
        ('tape_build_indexes', int(stage == 2)) if stage < 3 else ('cow_build', tree))
    relevant = [next((p for p in s['phases'] if p['phase'] == name and p['detail'] == detail), None) for s in samples]
    if green:
        require(len(a['phases']) == len(b['phases']), 'phase inventory equality')
        for x, y in zip(a['phases'], b['phases']):
            fields = ('phase', 'detail', 'entry', 'peak_delta', 'peak_above_rebuild_entry', 'largest_request')
            require(tuple(x[key] for key in fields) == tuple(y[key] for key in fields), 'phase flat equality ' + label)
    print(f'FAMILY_FLAT {"GREEN" if equal else "RED"} {label} peak_100k={a["peak_delta"]} peak_1M={b["peak_delta"]}'
          f' request_100k={a["largest_request"]} request_1M={b["largest_request"]} libc=0 entry_return=17', flush=True)
    require(equal == green, 'family retention control survived: ' + label)
    if not green:
        require(all(relevant), 'family control owning phase')
        x, y = relevant
        require(x['peak_delta'] != y['peak_delta'] or x['largest_request'] != y['largest_request'],
                'family retention phase gate survived: ' + label)


def report(row):
    stage, buffer, fan, family, tree = row['config']
    print(f'MEASUREMENT stage={stage} records={row["records"]} buffer={buffer or 8388608} fan_in={fan or 16} entry={row["entry"]}'
          f' return={row["return_used"]} total_peak_delta={row["peak_delta"]} largest_request={row["largest_request"]}'
          f' libc={sum(row["libc"])} scratch_peak={row["scratch_peak"]}'
          f' scratch_B_per_raw={row["scratch_peak"]/row["records"]:.6f}', flush=True)
    for phase in row['phases']:
        print('PHASE ' + json.dumps(phase, sort_keys=True), flush=True)
    for entry in row['families']:
        print('INVENTORY ' + json.dumps(entry, sort_keys=True), flush=True)
    for sort in row['external']:
        print('SORT ' + json.dumps(sort, sort_keys=True), flush=True)


def matrix(binary, scratch, *, controls):
    inventories = []
    baselines = {}
    for buffer, fan in ((0, 0), (4096, 2)):
        for stage in range(4):
            cells = [sample(binary, scratch, stage, n, buffer, fan) for n in (100000, 1000000)]
            flat(cells, f'stage={stage},buffer={buffer},fan={fan}')
            for row in cells:
                report(row)
            a, b = cells
            baselines[(stage, buffer)] = cells
            require([(x['name'], x['tree']) for x in a['families']] == [(x['name'], x['tree']) for x in b['families']], 'family inventory equality')
            for x, y in zip(a['families'], b['families']):
                fixed = stage == 3 and x['tree'] in (0, 8, 9)
                require(x['count'] > 0 and (x['count'] == y['count'] if fixed else x['count'] < y['count']),
                        'populated fixed/growing family ' + repr(x))
            if buffer == 4096:
                # All scalable sort handles in the million-record cell must
                # spill and merge more than once. Fixed catalog sorts are tiny.
                for sort in b['external']:
                    phase = next((p for p in b['phases'] if p['id'] == sort['phase_id']), None)
                    if phase and phase['phase'] == 'cow_build' and phase['detail'] in (0, 8, 9):
                        continue
                    require(sort['runs'] > 1 and sort['passes'] > 1, 'scalable sort multi-run/multi-pass reach')
                inventories.extend((stage, x['name'], x['tree']) for x in b['families'] if not (stage == 3 and x['tree'] in (0, 8, 9)))
    if controls:
        # Index detail 0 and 1 are separately controlled, just as their phase
        # measurements are separate. Every join/key/payload/reduction tree is
        # selected independently; the product's observer charges through peak.
        selected = {}
        for stage, name, tree in inventories:
            if stage == 3:
                tag = 2 if tree == 10 else 3 if tree == 11 else 7 if tree == 12 else tree
                if tag not in selected:
                    selected[tag] = [sample(binary, scratch, stage, n, 4096, 2, 'none', tree) for n in (100000, 1000000)]
                baseline = selected[tag]
            else:
                baseline = baselines[(stage, 4096)]
            cells = [sample(binary, scratch, stage, n, 4096, 2, name, tree) for n in (100000, 1000000)]
            flat(cells, f'control={name},tree={tree},stage={stage},built=1,reached=1,released=1', green=False)
            flat(baseline, f'control_off={name},tree={tree},stage={stage}')
        print(f'FAMILY_CONTROLS PASS controls={len(inventories)} killed={len(inventories)} survived=0', flush=True)
    print('U2_MATRIX GREEN default_and_4096_fan2 admitted_raw=100000,1000000 libc=0 balanced=1', flush=True)


def sort_reach(binary, scratch):
    # The million-record ordinal sort fits in ten 8-MiB runs (one fan-16
    # pass). A separate, denser four-million-record cell proves multiple
    # passes under the actual default config, without reducing its buffers.
    for stage in range(4):
        output = execute(binary, scratch, '--reach', stage, timeout=3600, echo=False)
        parsed = MEMORY.parse(output)
        row = parsed['rebuilds'][0]
        row['config'] = (stage, 0, 0, 'none', 99)
        row['families'] = [json.loads(line.split(' ', 1)[1]) for line in output.splitlines() if line.startswith('FAMILY ')]
        validate_inventory(row)
        for sort in row['external']:
            phase = next((p for p in row['phases'] if p['id'] == sort['phase_id']), None)
            if phase and phase['phase'] == 'cow_build' and phase['detail'] in (0, 8, 9):
                continue
            require(sort['runs'] > 1 and sort['passes'] > 1, 'default-buffer scalable sort reach')
        report(row)
        print(f'U2_SORT_REACH default_buffer=8388608 default_fan_in=16 stage={stage} all_scalable_runs_gt_1=1 all_scalable_passes_gt_1=1 PASS', flush=True)


def mutants(work, reuse, scratch):
    source = (CORE / 'pure_life_build.c').read_text()
    edits = (
        ('wrong_links', '*include = key.present;w->index.s = key.value;',
         '*include = key.present;w->index.s = key.value + 1;p6_lb_mutant_reached();'),
        ('wrong_offsets', 'sink->node(sink->ctx, tree, base + i * sizeof(pgwt_lb_node), &w->positioned.node)',
         '(p6_lb_mutant_reached(), sink->node(sink->ctx, tree, base + i * sizeof(pgwt_lb_node) + 8, &w->positioned.node))'),
        ('wrong_maxima', 'node->maximum = maximum;node->positive_maximum',
         'p6_lb_mutant_reached();node->maximum = maximum + 1;node->positive_maximum'),
    )
    for name, old, new in edits:
        require(source.count(old) == 1, 'U2 mutant anchor ' + name)
        # The observer-free build does not declare the reach hook.
        content = source.replace(old, new).replace('#include "pure_life_build.h"',
                  '#include "pure_life_build.h"\nextern void p6_lb_mutant_reached(void);')
        path = work / (name + '.c')
        path.write_text(content)
        binary, _ = build(work, source=path, reuse=reuse)
        completed = subprocess.run([str(binary), '--identity', str(scratch), '202612026', '1', '1'], capture_output=True, text=True, timeout=120)
        require(completed.returncode == 1 and 'ASSERT p6_external_life_identity' in completed.stderr and
                re.search(r'mutant_reached=[1-9][0-9]*', completed.stderr), 'built/reached semantic kill ' + name + ': ' + completed.stderr)
        require(not list(scratch.iterdir()), 'mutant scratch cleanup')
        print(f'U2_MUTANT {name} KILLED built=1 reached=1 assertion=p6_external_life_identity exit=1', flush=True)
    inventory_edits = (
        ('lost_family', 3, 'PGWT_LB_FAMILY(env, "join", tree, joined, 1);',
         'PGWT_LB_FAMILY(env, "join_missing", tree, joined, 1);', 'complete_family_inventory'),
        ('unmarked_sort', 0, '    if (!rc) rc = cursor->rewind(cursor->ctx);',
         '    if (!rc) {\n        pgwt_sort *extra = NULL;\n'
         '        rc = lb_open(env, sizeof(pgwt_lb_raw), lb_raw_order, &extra);\n'
         '        if (!rc) rc = pgwt_sort_finish(extra);\n'
         '        rc = lb_close(&extra, rc);\n    }\n'
         '    if (!rc) rc = cursor->rewind(cursor->ctx);', 'complete_sort_inventory'),
    )
    for name, stage, old, new, assertion in inventory_edits:
        require(source.count(old) == 1, 'inventory control anchor ' + name)
        path = work / (name + '.c')
        path.write_text(source.replace(old, new))
        binary, _ = build(work, source=path, reuse=reuse)
        try:
            sample(binary, scratch, stage, 80, 4096, 2)
        except AssertionError as error:
            require(str(error).startswith(assertion), 'inventory control unrelated assertion: ' + str(error))
            if name == 'lost_family':
                require(re.search(r'"name": "join_missing"[^}]*"count": [1-9][0-9]*', str(error)), 'missing family control reach')
            else:
                require('(72, 0)' in str(error), 'additional empty sorter control reach')
        else:
            raise AssertionError('inventory control survived: ' + name)
        print(f'U2_INVENTORY_CONTROL {name} KILLED built=1 reached=1 assertion={assertion}', flush=True)
    build(work, reuse=reuse)  # Restore the baseline executable for subsequent modes.


def recordings(binary, work, scratch, evidence):
    replay = module(ROOT / 'tests/pure_pipeline_load/replay.py', 'u2_recording_replay')
    reference = module(ROOT / 'contracts/pure-stream-v1/reference/validate.py', 'u2_recording_reference')
    before = MEMORY.listing(evidence)
    print('LISTING_BEFORE sha256=' + before, flush=True)
    total = 0
    try:
        for name in MEMORY.SHORTS:
            ident = replay.identity(evidence / name)
            require(ident['identity'] == 'PASS' and not ident['framing'], 'recording identity ' + name)
            print(f'RECORDING_IDENTITY name={name} raw_bytes={ident["raw_bytes"]} sha256={ident["raw_sha256"]}', flush=True)
            raw = b''.join(replay.chunks(evidence / name / 'capture.stream.gz'))
            require(hashlib.sha256(raw).hexdigest() == ident['raw_sha256'], 'fed archive identity')
            ordinary, origins = [], defaultdict(deque)
            at, ordinal = 0, 0
            while at < len(raw):
                require(at + 64 <= len(raw), 'recording framing')
                fields = reference.WIRE.unpack_from(raw, at)
                if fields[-2] == 90:
                    width = fields[8]
                    require(width >= 64 and width % 64 == 0 and at + width <= len(raw), 'checkpoint framing')
                else:
                    width = 64
                    ordinary.append(raw[at:at + width])
                    origins[fields].append(ordinal)
                ordinal += 1
                at += width
            result = reference.validate_bytes(b''.join(ordinary), ident['writer_close'],
                                              None if ident['writer_errors'] == 'unknown' else int(ident['writer_errors']))
            require(result['status'] == 'VALID', 'recording S admission ' + name + ': ' + str(result.get('reason')))
            stop = next(r['ts'] for r in result['run']['records'] if r['kind'] == 78)
            for serial, life in enumerate(result['lifetimes']):
                records = []
                for record in life['observations']:
                    fields = tuple(record[key] for key in reference.FIELDS)
                    records.append((origins[fields].popleft(), fields))
                source, sorted_source = work / 'recording.raw', work / 'recording.ordinals'
                for path, rows in ((source, records), (sorted_source, sorted(records))):
                    with path.open('wb') as output:
                        for origin, fields in rows:
                            output.write(struct.pack('<6Q3I2HQ', *fields, origin))
                for buffer, fan in ((0, 0), (4096, 2)):
                    output = execute(binary, scratch, '--recording', f'{name}:{serial}', source, sorted_source,
                        len(records), life['pid'], stop, int(life['exit_stamp'] is not None), life['exit_stamp'] or 0,
                        life['lifetime_index'], buffer, fan, echo=False)
                    parsed = MEMORY.parse(output)
                    pending, inventories = [], {}
                    for line in output.splitlines():
                        if line.startswith('FAMILY '):
                            pending.append(json.loads(line.split(' ', 1)[1]))
                        elif line.startswith('REBUILD_MEMORY '):
                            inventories[json.loads(line.split(' ', 1)[1])['rebuild_id']] = pending
                            pending = []
                    require(len(parsed['rebuilds']) == 4, 'four separate U2 stages per lifetime')
                    for stage, row in enumerate(parsed['rebuilds']):
                        require(row['valid'] and row['entry'] == row['return_used'] and not any(row['libc']),
                                'recording stage measurement')
                        row['config'] = (stage, buffer, fan, 'none', 99)
                        row['families'] = inventories[row['rebuild_id']]
                        print(f'RECORDING_STAGE label={name}:{serial} pid={life["pid"]} lifetime_index={life["lifetime_index"]}', flush=True)
                        report(row)
                    total += 1
            print(f'RECORDING_ALL_LIFETIMES name={name} lifetimes={len(result["lifetimes"])} configurations=2 PASS', flush=True)
    finally:
        after = MEMORY.listing(evidence)
        print('LISTING_AFTER sha256=' + after, flush=True)
        require(before == after, 'kept-input listing changed')
    print(f'U2_SHORT_RECORDINGS PASS recordings=5 lifetime_cells={total}', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ('build-only', 'identity', 'matrix', 'controls', 'faults', 'mutants', 'anchors', 'anchor-controls', 'sanitize', 'reach', 'scale-identity'):
        parser.add_argument('--' + flag, action='store_true')
    parser.add_argument('--seed', type=int, default=202612026)
    parser.add_argument('--histories', type=int, default=4096)
    parser.add_argument('--jobs', type=int, default=1)
    parser.add_argument('--short-recordings', type=Path)
    args = parser.parse_args()
    if not any((args.build_only, args.identity, args.matrix, args.controls, args.faults, args.mutants, args.anchors, args.anchor_controls, args.short_recordings, args.reach, args.scale_identity)):
        parser.error('select an explicit opt-in mode')
    started = time.monotonic()
    try:
        before = anchor_counts()
        if args.anchor_controls:
            anchor_controls()
        if args.anchors and not any((args.build_only, args.identity, args.matrix, args.controls, args.faults, args.mutants, args.short_recordings, args.reach, args.scale_identity, args.anchor_controls)):
            return 0
        with tempfile.TemporaryDirectory(prefix='pgwt-p6-r2u2-') as name:
            work = Path(name)
            binary, reuse = build(work, sanitize=args.sanitize)
            if args.anchor_controls:
                oracle_namespace_control(work, reuse)
            scratch = work / 'scratch'
            scratch.mkdir()
            if args.identity:
                identity(binary, work, args.seed, args.histories, args.jobs)
            if args.scale_identity:
                execute(binary, scratch, '--scale-identity', timeout=3600)
            if args.faults:
                execute(binary, scratch, '--faults')
            if args.matrix or args.controls:
                # Check the independent inventory and selected-family adapter
                # before starting the expensive two-size cells.
                for stage in range(4):
                    sample(binary, scratch, stage, 80, 4096, 2)
                for tree in (1, 2, 3, 4, 5, 6, 7, 10, 11, 12):
                    sample(binary, scratch, 3, 80, 4096, 2, 'none', tree)
                print('U2_INVENTORY_SMOKE PASS stages=4 selected_trees=10 fixed_catalogs=nonempty', flush=True)
                matrix(binary, scratch, controls=args.controls)
            if args.reach:
                sort_reach(binary, scratch)
            if args.mutants:
                mutants(work, reuse, scratch)
            if args.short_recordings:
                recordings(binary, work, scratch, args.short_recordings)
        require(anchor_counts() == before, 'mutant anchors changed during qualification')
        print(f'EXTERNAL_LIFE_QUALIFICATION PASS elapsed_s={time.monotonic()-started:.3f}', flush=True)
        return 0
    except (AssertionError, OSError, subprocess.SubprocessError) as error:
        print('EXTERNAL_LIFE_ERROR ' + str(error), file=sys.stderr, flush=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())
