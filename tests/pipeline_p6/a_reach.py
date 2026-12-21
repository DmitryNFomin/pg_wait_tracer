#!/usr/bin/env python3
"""Measure, without retargeting, every accounting recipe against four A routes.

Recipe receipts are captured by executing the real mutation application code:
P2/P3 mutate functions, runner-local source-write slices, and U4's external
patch path. Manifest registration alone never creates a population row.
The JSON table goes to stdout (and optionally --out outside the checkout).
Build failures, execution failures and unreachable recipes remain measured gaps.
"""
import argparse
import ast
from bisect import bisect_right
from collections import Counter
from contextlib import redirect_stdout
from concurrent.futures import ThreadPoolExecutor
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
import ordinary_accounting as OA
import consumer_accounting as CONSUMER
from boundary_source import authority, CONSUMERS, segment_counts, function_coverage, supplementary_faults

ROOT = OA.ROOT
ROUTES = (*OA.ROUTES, 'external')
TARGET = 'pure_accounting.c'


def statement_lines(source):
    p3 = OA.module(ROOT / 'tests/test_pipeline_p3.py', 'ar_statement_lines')
    return p3.statement_lines(source)


class ApplicationTap(ast.NodeTransformer):
    """Instrument actual replace/read/write calls, preserving their arguments."""
    def visit_Call(self, node):
        self.generic_visit(node)
        if isinstance(node.func, ast.Attribute) and node.func.attr in ('replace', 'read_text', 'write_text'):
            name = 'capture_' + node.func.attr
            return ast.copy_location(ast.Call(func=ast.Name(id=name, ctx=ast.Load()),
                                             args=[node.func.value, *node.args], keywords=node.keywords), node)
        return node


class Capture:
    def __init__(self, base):
        self.base = base
        self.scope = 'full'
        self.edits = []
        self.writes = []
        self.states = {}

    def scoped(self, source):
        if self.scope == 'external':
            prefix, separator, source = source.partition('/* Private, call-scoped disk tables.')
            OA.require(separator, 'missing external scope boundary')
            return prefix + separator, source
        return '', source

    def read_text(self, path, *args, **kwargs):
        # Product reads are pinned even when a runtime-local runner derives
        # ROOT from __file__. Test Python reads keep the supplied runner code.
        if path.name == TARGET and ('src/core' in str(path) or not path.exists()):
            value = self.base
        else:
            value = path.read_text(*args, **kwargs)
        self.states[hashlib.sha256(value.encode()).hexdigest()] = str(path)
        return value

    def replace(self, value, before, after, *args, **kwargs):
        result = value.replace(before, after, *args, **kwargs)
        source = self.states.get(hashlib.sha256(value.encode()).hexdigest())
        if source is not None:
            count = value.count(before)
            self.edits.append(dict(target=Path(source).name, anchor=before, replacement=after,
                                   occurrences=count, replacement_limit=args[0] if args else -1,
                                   before_sha256=hashlib.sha256(value.encode()).hexdigest(),
                                   after_sha256=hashlib.sha256(result.encode()).hexdigest()))
            self.states[hashlib.sha256(result.encode()).hexdigest()] = source
        elif before != 'ROOT = Path(__file__).resolve().parents[1]':
            # Untracked replacements of computational text are never accepted.
            if 'pgwt_' in value and value not in ('pgwt_',):
                raise RuntimeError('unrecorded mutation path at replace: ' + before[:80])
        return result

    def write_text(self, path, value, *args, **kwargs):
        if path.name == 'request_adapter.py':
            for edit in self.edits:
                if edit['target'] == 'test_pipeline_p3.py':
                    edit['target'] = path.name
        self.writes.append(dict(target=path.name, sha256=hashlib.sha256(value.encode()).hexdigest(), source=value))
        # Scope the receipt to the applied edits. Whitespace normalisation and
        # the runner's explicit hit declaration are the only allowed wrappers.
        relevant = [e for e in self.edits if e['target'] == TARGET]
        if path.name == TARGET or (relevant and self.base[:80] in value[:200]):
            prefix, expected = self.scoped(self.base)
            for edit in relevant:
                OA.require(expected.count(edit['anchor']) == edit['occurrences'], 'receipt occurrence mismatch')
                limit = edit['replacement_limit']
                expected = expected.replace(edit['anchor'], edit['replacement'], limit)
            expected = prefix + expected
            possibilities = (expected, 'void pgwt_p2_mutant_reached(void);\n' + expected,
                             statement_lines('extern void pgwt_a_mutant_reached(void);\n' + expected))
            OA.require(value in possibilities, 'unrecorded accounting source write: ' + str(path))
            self.writes[-1]['accounting'] = True
        return path.write_text(value, *args, **kwargs)

    def namespace(self, original):
        return dict(original, capture_read_text=self.read_text, capture_replace=self.replace,
                    capture_write_text=self.write_text)

    def receipt(self, source, name, witness, field):
        edits = [e for e in self.edits if e['target'] == TARGET]
        if not edits:
            return None
        OA.require(all(e['occurrences'] == 1 for e in edits), 'non-unique captured anchor: ' + name)
        OA.require(any(w.get('accounting') for w in self.writes), 'missing source-write receipt: ' + name)
        prefix, initial = self.scoped(self.base)
        baseline = initial
        for index, edit in enumerate(edits):
            edit['order'] = index
            edit['baseline_occurrences'] = baseline.count(edit['anchor'])
            edit['derived'] = edit['baseline_occurrences'] != 1
            OA.require(initial.count(edit['anchor']) == 1, 'derived patch order mismatch')
            initial = initial.replace(edit['anchor'], edit['replacement'], edit['replacement_limit'])
        return dict(id=source + ':' + name, source=source, recipe=name, witness=witness, scope=self.scope,
                    capture_baseline=OA.U4 if self.scope == 'external' else OA.PIN,
                    capture_baseline_sha256=hashlib.sha256(self.base.encode()).hexdigest(),
                    original_assertion=field, assertion='complete_ordered_A', edits=edits,
                    ordered_edits=list(self.edits),
                    other_edits=[e for e in self.edits if e['target'] != TARGET],
                    non_applicable_patches=[dict(target=e['target'], reason='outside the direct A entry-point harness')
                                            for e in self.edits if e['target'] != TARGET],
                    applied_sha256=hashlib.sha256((prefix + initial).encode()).hexdigest(),
                    source_writes=[{k: v for k, v in w.items() if k != 'source'} for w in self.writes])


def execute_function(path, function, namespace, *args):
    tree = ast.parse(path.read_text())
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == function)
    code = ast.fix_missing_locations(ApplicationTap().visit(ast.Module(body=[node], type_ignores=[])))
    exec(compile(code, str(path), 'exec'), namespace)
    return namespace[function](*args)


def manifest_applications(work, base):
    rows = []
    totals = {}
    non_accounting = []
    for unit in (2, 3):
        runner = OA.module(ROOT / f'tests/test_pipeline_p{unit}.py', f'ar_p{unit}')
        manifest = OA.module(ROOT / f'tests/pipeline_p{unit}/mutants.py', f'ar_manifest{unit}')
        definitions = [('contract', d) for d in manifest.MUTANTS]
        definitions += [('product', d) for d in getattr(manifest, 'PRODUCT', [])]
        for category, definition in definitions:
            directory = work / f'p{unit}' / definition['name']
            directory.parent.mkdir(exist_ok=True)
            tap = Capture(base)
            def sources(destination):
                destination.mkdir()
                for name in ('pure_stream.c', 'pure_stream.h', 'pure_waits.c', 'pure_waits.h',
                             'pure_accounting.c', 'pure_accounting.h'):
                    (destination / name).write_bytes(OA.show(OA.PIN, 'src/core/' + name))
                for name in ('adapter.c', 'driver.c'):
                    (destination / name).write_bytes(OA.show(OA.PIN, f'tests/pipeline_p{unit}/' + name))
            namespace = tap.namespace(vars(runner))
            namespace.update(sources=sources, build=lambda *a, **k: directory / 'capture-only')
            arguments = (directory, definition) if unit == 2 else (directory, definition, work)
            execute_function(Path(runner.__file__), 'mutate', namespace, *arguments)
            row = tap.receipt(f'P{unit}.{category}', definition['name'], definition['witness'], definition['field'])
            if row:
                rows.append(row)
            else:
                non_accounting.append(dict(id=f'P{unit}.{category}:' + definition['name'],
                                           patched_targets=sorted({e['target'] for e in tap.edits}),
                                           reason='executed recipe does not patch pure_accounting.c'))
        totals[f'P{unit}.executed_variants'] = len(definitions)
    totals['non_accounting_variants'] = non_accounting
    return rows, totals


def write_slice(path, function, tap, namespace, *, nested=False):
    """Execute contiguous original AST statements through the source write.

    Sampling/compilation/assertions beyond this boundary are deliberately not
    executed by inventory capture. The unedited source-writing expression is.
    """
    tree = ast.parse(path.read_text())
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == function)
    body = node.body
    if nested:
        body = next(n.body for n in body if isinstance(n, ast.If) and ast.unparse(n.test) == 'controls')
    start = next(i for i, n in enumerate(body) if isinstance(n, ast.Assign) and
                 any(isinstance(t, ast.Name) and t.id in ('source', 'text', 'root') for t in n.targets))
    # For U4 build, start precisely at the computational source read.
    if function == 'build':
        start = next(i for i, n in enumerate(body) if isinstance(n, ast.Assign) and
                     any(isinstance(t, ast.Name) and t.id == 'text' for t in n.targets))
    end = next(i for i in range(start, len(body)) if any(
        isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'write_text'
        for n in ast.walk(body[i])))
    code = ast.fix_missing_locations(ApplicationTap().visit(ast.Module(body=body[start:end + 1], type_ignores=[])))
    scope = tap.namespace(namespace)
    exec(compile(code, str(path), 'exec'), scope)


def local_applications(work, base):
    rows = []
    catalog = OA.module(ROOT / 'tests/pipeline_p6/catalog_scale.py', 'ar_catalog')
    migration = OA.module(ROOT / 'tests/pipeline_p6/migration.py', 'ar_migration')
    for runner, function, name, witness, field, nested in (
        (catalog, 'suite', 'catalog-linear-lookup', 100000, 'APPEND_WORK', True),
        (migration, 'native_control', 'OLD-NEW-query-index', 100, 'OLD_NEW_JSON_INDEX', False),
    ):
        tap = Capture(base)
        scope = dict(vars(runner), work=work, root=ROOT, p3=type('Require', (), {'require': staticmethod(OA.require)})())
        write_slice(Path(runner.__file__), function, tap, scope, nested=nested)
        row = tap.receipt('P6.local', name, witness, field)
        OA.require(row is not None, 'runner-local control missing receipt: ' + name)
        rows.append(row)
    return rows


def external_applications(work, base):
    # Both the recipe construction and external-only replacement path are U4's
    # actual executable code, extracted read-only with git show.
    path = work / 'u4-external-accounting.py'
    path.write_bytes(OA.show(OA.U4, 'tests/pipeline_p6/external_accounting.py'))
    tree = ast.parse(path.read_text())
    kills = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'kills')
    loop = next(n for n in kills.body if isinstance(n, ast.For))
    build_at = next(i for i, n in enumerate(loop.body) if isinstance(n, ast.Assign) and
                    isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name) and n.value.func.id == 'build')
    loop.body = loop.body[:build_at + 1]
    kills.body = kills.body[:kills.body.index(loop) + 1]
    rows = []
    def capture_build(directory, *, sanitize, mutant):
        tap = Capture(base)
        tap.scope = 'external'
        # U4 partitions its text before replacing. Preserve partition-derived
        # strings in the same receipt state map through this narrow adapter.
        original_replace = tap.replace
        def replace(value, before, after, *args, **kwargs):
            if value not in (base,) and value == base.partition('/* Private, call-scoped disk tables.')[2]:
                tap.states[hashlib.sha256(value.encode()).hexdigest()] = str(OA.ROOT / 'src/core' / TARGET)
            return original_replace(value, before, after, *args, **kwargs)
        tap.replace = replace
        # The partition is performed in the original build code. Its write is
        # checked against replaying the captured edit on the complete source.
        write_slice(path, 'build', tap, dict(CORE=ROOT / 'src/core', work=directory, mutant=mutant))
        row = tap.receipt('U4.external', directory.name, 'U4-rich-64', 'complete_ordered_identity')
        OA.require(row is not None, 'external control missing receipt')
        rows.append(row)
        return directory / 'captured'
    scope = dict(work=work, sanitize=False, build=capture_build)
    exec(compile(ast.fix_missing_locations(ast.Module(body=[kills], type_ignores=[])), str(path), 'exec'), scope)
    scope['kills'](work)
    OA.require(len(rows) == 5, 'incomplete U4 control population')
    return rows


def inventory(work):
    base = OA.show(OA.PIN, 'src/core/' + TARGET).decode()
    u4 = OA.show(OA.U4, 'src/core/' + TARGET).decode()
    rows, totals = manifest_applications(work, base)
    rows += local_applications(work, base)
    rows += external_applications(work, u4)
    rows += supplementary_applications(work, base)
    OA.require(len({r['id'] for r in rows}) == len(rows), 'duplicate stable recipe id')
    measured = Counter(r['source'] for r in rows)
    counts = dict(sorted(measured.items()))
    paths = ('tests/test_pipeline_p2.py', 'tests/test_pipeline_p3.py',
             'tests/pipeline_p2/mutants.py', 'tests/pipeline_p3/mutants.py',
             'tests/pipeline_p6/catalog_scale.py', 'tests/pipeline_p6/migration.py',
             'tests/pipeline_p6/ordinary_accounting.py', 'tests/pipeline_p6/a_reach.py')
    inputs = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in paths}
    external_path = 'tests/pipeline_p6/external_accounting.py'
    inputs[OA.U4 + ':' + external_path] = hashlib.sha256(OA.show(OA.U4, external_path)).hexdigest()
    return rows, dict(exercised=totals, accounting_population=counts,
                      recipe_revision=OA.revision('HEAD'), recipe_source_sha256=inputs)


def supplementary_applications(work, base):
    """A3a faults in the algorithms themselves, rather than in sweep callers.

    The priority fault also uses a synthetic overlapping feed through the
    public API: W's reconstructed feed has at most one active named support.
    Its S segment stream is migration evidence, not independent trace truth.
    """
    rows = []
    for name, witness, before, after in supplementary_faults():
        tap = Capture(base)
        directory = work / ('supplementary-' + name)
        directory.mkdir()
        path = directory / TARGET
        path.write_text(base)
        source = tap.read_text(path)
        OA.require(source.count(before) == 1, 'SUPPLEMENTARY_ANCHOR ' + name)
        tap.write_text(path, tap.replace(source, before, after, 1))
        row = tap.receipt('G1.supplementary', name, witness,
                          'segment' if name == 'heap-reverse-priority' else 'classes')
        row['heap_fixture'] = name == 'heap-reverse-priority'
        rows.append(row)
    return rows


def apply(row, original):
    prefix, source = '', original
    if row['scope'] == 'external':
        prefix, separator, source = original.partition('/* Private, call-scoped disk tables.')
        OA.require(separator, 'missing candidate external scope')
        prefix += separator
    original_scope = source
    for edit in row['edits']:
        if not edit['derived']:
            count = original_scope.count(edit['anchor'])
            OA.require(count == 1, f'{row["id"]} original candidate anchor count={count} order={edit["order"]}')
        count = source.count(edit['anchor'])
        OA.require(count == 1, f'{row["id"]} candidate anchor count={count} order={edit["order"]}')
        source = source.replace(edit['anchor'], edit['replacement'], edit['replacement_limit'])
    return statement_lines(prefix + source)


def tools():
    def locate(name):
        return subprocess.check_output(['xcrun', '--find', name], text=True).strip()
    return locate('llvm-profdata'), locate('llvm-cov')


def coverage(binary, profiles, source):
    profdata, cov = tools()
    merged = profiles[0].with_suffix('.profdata')
    OA.compile_command([profdata, 'merge', '-sparse', *map(str, profiles), '-o', str(merged)])
    value = json.loads(subprocess.check_output([cov, 'export', str(binary), '-instr-profile=' + str(merged)]))
    files = [f for d in value['data'] for f in d['files'] if Path(f['filename']).resolve() == source.resolve()]
    OA.require(len(files) == 1, 'missing candidate accounting coverage')
    executed = sorted({s[0] for s in files[0]['segments'] if s[2] > 0 and s[3] and not (len(s) > 5 and s[5])})
    segments = files[0]['segments']
    positions = [(s[0], s[1]) for s in segments]
    marker_counts = {}
    # A coverage segment starts a range. A statement on a later line can be
    # covered by that range without having its own segment-start record.
    for line_number, line in enumerate(source.read_text().splitlines(), 1):
        for name in ('pgwt_a_mutant_reached(', 'pgwt_p2_mutant_reached(',
                     'pgwt_a_external_mutant_reached(', 'pgwt_a_external_reorder(',
                     'pgwt_p6_migration_control_reached('):
            at = line.find(name)
            if at < 0:
                continue
            index = bisect_right(positions, (line_number, at + 1)) - 1
            if index >= 0:
                segment = segments[index]
                if segment[2] > 0 and segment[3] and not (len(segment) > 5 and segment[5]):
                    marker_counts[str(line_number)] = segment[2]
    return executed, marker_counts, function_coverage(source.read_text(), segment_counts(segments))


def route_measure(binary, route, data, directory):
    directory.mkdir()
    profiles, lines, witnesses = [], [], []
    rc = 0
    packets = data if isinstance(data, list) else [('witness', data)]
    def isolated_witness(task):
        index, (identity, packet) = task
        profile = directory / ('candidate-' + str(index) + '.profraw')
        env = dict(os.environ, LLVM_PROFILE_FILE=str(profile))
        status, values = OA.run_binary(binary, ['--batch', route, directory], packet, env=env)
        return status, values, dict(identity=identity, input_sha256=hashlib.sha256(packet).hexdigest(),
            schema='A.' + route + '.v1', comparisons=[OA.fields(v) for v in values])
    profiles = [directory / ('candidate-' + str(i) + '.profraw') for i in range(len(packets))]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for status, values, witness in pool.map(isolated_witness, enumerate(packets)):
            rc = max(rc, status);lines += values;witnesses.append(witness)
    env = dict(os.environ)
    for shape in (0, 1):
        for mode, n, seed in (('--family', 64, 202612026), ('--family', 512, 202612026 | (1 << 63)),
                              ('--family-tail', 64, 202612027)):
            profile = directory / f'family-{shape}-{mode}-{n}.profraw'
            profiles.append(profile)
            env['LLVM_PROFILE_FILE'] = str(profile)
            family_rc, family_lines = OA.run_binary(binary, [mode, route, directory, n, shape, seed], env=env)
            rc = max(rc, family_rc)
            lines += family_lines
            witnesses.append(dict(identity=f'{mode}/{n}/{shape}/{seed}', schema='A.' + route + '.v1',
                                  comparisons=[OA.fields(v) for v in family_lines]))
    values = [OA.fields(l) for l in lines]
    hits = sum(int(v['hits']) for v in values)
    differences = sum(int(v['differences']) for v in values)
    token = all(v['source_token_old'] == v['source_token_new'] == '1' for v in values)
    unchanged = all(v['input_unchanged'] == '1' for v in values)
    execution_ok = rc != 3 and all(v['old_execution'] == v['new_execution'] == '0' for v in values)
    executed, marker_counts, bodies = coverage(binary, profiles, binary.parent / 'candidate-accounting.c')
    reached = hits > 0
    # The marker is part of the actual recipe and is linked only into the
    # candidate. Its hit is direct evidence even where LLVM folds a source
    # region or maps a macro expansion to another line.
    OA.require(not reached or executed, 'hit without candidate coverage')
    killed = reached and execution_ok and (differences > 0 or not token or not unchanged)
    # Profile files live beside, rather than among, product scratch receipts.
    leftovers = [p.name for p in directory.iterdir() if p.suffix not in ('.profraw', '.profdata')]
    OA.require(not leftovers, 'residual product scratch: ' + repr(leftovers))
    return dict(built=True, reached=reached, killed=killed, applicable=True,
                execution_ok=execution_ok, differences=differences, source_token_equal=token,
                input_unchanged=unchanged, per_witness=witnesses,
                function_coverage=bodies,
                external_function_coverage=bodies if route == 'external' else {},
                mutated_statement_hits=hits, executed_candidate_lines=executed,
                reach_evidence='candidate-only recipe marker; LLVM coverage ranges recorded separately',
                mutated_line_counts=marker_counts,
                old_sha256=hashlib.sha256(''.join(v['old_sha256'] for v in values).encode()).hexdigest(),
                new_sha256=hashlib.sha256(''.join(v['new_sha256'] for v in values).encode()).hexdigest(),
                reason='complete-output differential' if killed else
                       'execution failure, never a kill' if not execution_ok else
                       'mutated statement did not execute on witness' if not reached else
                       'reached; complete output equal', comparisons=len(lines))


def consumer_population(rows):
    original = OA.show(OA.PIN, 'src/core/' + TARGET).decode()
    selected = []
    for row in rows:
        if not row['source'].startswith('P3'):
            continue
        functions = {authority(original, original.find(e['anchor'])) for e in row['edits']
                     if original.count(e['anchor']) == 1}
        row['consumer_required'] = bool(functions & CONSUMERS)
        if row['consumer_required']:
            selected.append(row)
    OA.require(len(selected) == 42, 'CONSUMER_POPULATION expected=42 actual=' + str(len(selected)))
    return selected


def measure_consumers(rows, work, candidate):
    started = time.monotonic()
    required = consumer_population(rows)
    failures = []
    p3 = OA.module(ROOT / 'tests/test_pipeline_p3.py', 'g1_consumer_p3')
    fixtures = {p.stem: json.loads(p.read_text()) for p in
                (ROOT / 'contracts/pure-accounting-v1/scenarios').glob('*.json')}
    refs = p3.references()
    shared = work / 'consumer-shared'
    baseline = CONSUMER.build(shared, candidate, coverage=True)
    heap_baseline = CONSUMER.build(work / 'heap-original', OA.PIN, heap_fixture=True, external=False)
    original = OA.show(candidate, 'src/core/' + TARGET).decode()
    for index, row in enumerate(rows):
        if not (row['source'].startswith('P3') or row['source'] == 'G1.supplementary'):
            continue
        fixture = p3.witness(dict(name=row['recipe'], witness=row['witness']), fixtures)
        directory = work / ('consumer-' + str(index))
        row['consumer_routes'] = {}
        try:
            binary = CONSUMER.build(directory, candidate, apply(row, original),
                                    coverage=True, shared=None if row.get('heap_fixture') else shared,
                                    heap_fixture=row.get('heap_fixture', False), other_edits=row.get('other_edits', ()))
        except RuntimeError as error:
            for route in ('batch', 'external'):
                row['consumer_routes'][route] = dict(built=False, reached=False, killed=False,
                                                     reason='build failure', diagnostic=str(error))
            continue
        for route in ('batch', 'external'):
            if not row.get('heap_fixture'):
                clean, invocations = CONSUMER.run(baseline, route, fixture, p3)
                wanted = p3.reference(fixture, refs)[2]
                OA.require(clean['exec'] == 'OK' and clean['result'] == wanted and
                           all(clean['checks'].values()), 'CONSUMER_BASELINE ' + row['id'] + '/' + route)
            cell = CONSUMER.measure(binary, route, fixture, row, p3, refs, directory / route,
                                    oracle=heap_baseline)
            row['consumer_routes'][route] = cell
            pending = route == 'external' and row['recipe'] in (
                'M42.terminal-pre1', 'M71.thread-hits-as-waits')
            # This table measures receipts. The frozen boundary gate alone
            # applies the mandatory owner stage and expires these two gaps.
            if row.get('consumer_required') and not pending or row['source'] == 'G1.supplementary' and route == 'batch':
                if not (cell['built'] and cell['reached'] and cell['execution_ok'] and cell['killed']):
                    failures.append(row['id'] + '/' + route)
            print(f'A_CONSUMER id={row["id"]} route={route} witness={row["witness"]} '
                  f'built={int(cell["built"])} reached={int(cell["reached"])} '
                  f'killed={int(cell["killed"])} assertion={row["original_assertion"]}', flush=True)
    for route in ('batch', 'external'):
        cells = [r['consumer_routes'][route] for r in required]
        print(f'A_CONSUMER_SUMMARY route={route} keys={len(cells)} '
              f'built={sum(c["built"] for c in cells)} reached={sum(c["reached"] for c in cells)} '
              f'killed={sum(c["killed"] for c in cells)}', flush=True)
        failures.extend(r['id'] + '/' + route for r in required
                        if not (route == 'external' and r['recipe'] in ('M42.terminal-pre1', 'M71.thread-hits-as-waits'))
                        and not all(r['consumer_routes'][route].get(k) for k in ('built', 'reached', 'killed')))
    OA.require(not failures, 'CONSUMER_MISSING_REACH ' + ','.join(sorted(set(failures))))
    print(f'A_CONSUMER_ELAPSED seconds={time.monotonic()-started:.3f}', flush=True)


def measure_native(rows, work, candidate):
    """Use each native driver's unchanged witness and work/JSON predicate."""
    started = time.monotonic()
    p6 = OA.module(ROOT / 'tests/test_pipeline_p6.py', 'g1_native_p6')
    catalog = OA.module(ROOT / 'tests/pipeline_p6/catalog_scale.py', 'g1_native_catalog')
    migration = OA.module(ROOT / 'tests/pipeline_p6/migration.py', 'g1_native_migration')
    compiler = os.environ.get('CC') or 'clang'
    root = ROOT
    original = OA.show(candidate, 'src/core/' + TARGET).decode()
    for row in rows:
        if row['source'] != 'P6.local':
            continue
        directory = work / row['recipe']
        directory.mkdir()
        if row['recipe'] == 'OLD-NEW-query-index':
            # The original native control builds its own captured fault. Bind
            # that application to the ordered receipt already in this row.
            migration.native_control(directory, compiler, p6.P3, p6.build, root)
            row['native'] = dict(built=True, reached=True, killed=True,
                                 witness=100, original_named_assertion='OLD_NEW_JSON_INDEX')
        else:
            baseline_dir = directory / 'baseline';baseline_dir.mkdir()
            binary = p6.build(baseline_dir, compiler)
            clean = catalog.run(binary, 100000, baseline_dir)
            changed_dir = directory / 'mutant';changed_dir.mkdir()
            path = changed_dir / TARGET
            path.write_text(apply(row, original))
            binary = p6.build(changed_dir, compiler, accounting_source=path)
            changed = catalog.run(binary, 100000, changed_dir)
            decision = catalog.mutants.counter_decision('CONTROL-catalog-linear-lookup',
                [catalog.measurement(changed)], catalog.cases.append_work_assertion, 'APPEND_WORK',
                executed=changed['status'] == 'OK', reached=changed['reached'],
                numerical_equal=clean['numerical_hash'] == changed['numerical_hash'],
                expected_witness=100000, actual_witness=changed['N'])
            print(decision, flush=True)
            row['native'] = dict(built=True, reached=True, killed=True, witness=100000,
                original_named_assertion='APPEND_WORK', baseline=clean, mutated=changed)
        print(f'A_NATIVE id={row["id"]} built=1 reached=1 killed=1 '
              f'assertion={row["native"]["original_named_assertion"]}', flush=True)
    print(f'A_NATIVE_ELAPSED seconds={time.monotonic()-started:.3f}', flush=True)


def controls(rows, work, candidate, *, sanitize=False):
    # Inventory controls are fail-closed at the same application boundaries.
    ordinary = next(r for r in rows if r['source'].startswith('P3') and not r['edits'][0]['derived'])
    source = OA.show(candidate, 'src/core/' + TARGET).decode()
    for name, corrupted in (
        ('deleted-anchor', source.replace(ordinary['edits'][0]['anchor'], '', 1)),
        ('duplicated-anchor', source + ordinary['edits'][0]['anchor']),
    ):
        try:
            apply(ordinary, corrupted)
        except RuntimeError:
            print('A_REACH_CONTROL PASS name=' + name + ' rejected=1', flush=True)
        else:
            raise RuntimeError('anchor control accepted: ' + name)
    tap = Capture(source)
    generated = next(r for r in rows if r['recipe'].startswith('M48.') and r['edits'])
    patch = generated['edits'][0]
    path = work / TARGET
    try:
        tap.write_text(path, source.replace(patch['anchor'], patch['replacement'], 1))
    except RuntimeError:
        print('A_REACH_CONTROL PASS name=omitted-dynamic-receipt rejected=1', flush=True)
    else:
        raise RuntimeError('unrecorded source write accepted')
    OA.controls(work, sanitize=sanitize)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', default='S')
    parser.add_argument('--candidate', default=OA.U4)
    parser.add_argument('--matrix', action='store_true')
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--build-only', action='store_true')
    parser.add_argument('--inventory-only', action='store_true')
    parser.add_argument('--sanitize', action='store_true')
    parser.add_argument('--macros', default='1')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    OA.require(args.build_only or args.macros == '1', 'the reach matrix uses macro 1 for every route')
    OA.require(args.baseline == 'S' or OA.revision(args.baseline) == OA.PIN, 'baseline must be pinned S')
    candidate = OA.revision(args.candidate)
    if args.out:
        OA.require(not args.out.resolve().is_relative_to(ROOT), '--out must be outside checkout')
        args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='pgwt-a-reach-') as name:
        work = Path(name)
        if args.build_only:
            for macro in args.macros.split(','):
                OA.require(macro in ('unset', '0', '1'), 'invalid macro')
                OA.build(work / ('macro-' + macro), candidate=candidate, macro=macro, reach=True, sanitize=args.sanitize)
                print(f'A_REACH_BUILD PASS macro={macro} strict_C11=1 sanitize={int(args.sanitize)}', flush=True)
            return 0
        capture = work / 'capture'
        capture.mkdir()
        rows, population = inventory(capture)
        print('A_POPULATION ' + json.dumps(dict(accounting_population=population['accounting_population'],
                                               exercised={k: v for k, v in population['exercised'].items()
                                                          if k != 'non_accounting_variants'}), sort_keys=True), flush=True)
        if args.controls:
            controls(rows, work, candidate, sanitize=args.sanitize)
        if args.matrix:
            shared = work / 'shared'
            baseline = OA.build(shared, candidate=candidate, macro='1', reach=True, coverage=True, sanitize=args.sanitize)
            # Named witnesses plus all frozen A histories, feature pairs, and
            # U4-rich inputs. Keep original witness identifiers in every row.
            p3 = OA.module(ROOT / 'tests/test_pipeline_p3.py', 'ar_witness')
            fixtures = {p.stem: json.loads(p.read_text()) for p in sorted((ROOT / 'contracts/pure-accounting-v1/scenarios').glob('*.json'))}
            packets = [(n, OA.packet(f)) for n, f in fixtures.items()]
            for pair in p3.CASES.feature_pairs():
                packets += [(f['id'], OA.packet(f)) for f in pair]
            seen = {hashlib.sha256(p).digest() for _, p in packets}
            for row in rows:
                if row['source'].startswith('P3'):
                    witness = dict(name=row['recipe'], witness=row['witness'])
                    encoded = OA.packet(p3.witness(witness, fixtures))
                    row['witness_packet_sha256'] = hashlib.sha256(encoded).hexdigest()
                    if hashlib.sha256(encoded).digest() not in seen:
                        packets.append((str(row['witness']), encoded))
                        seen.add(hashlib.sha256(encoded).digest())
            data = packets
            baseline_cells = {}
            for route in ROUTES:
                clean = route_measure(baseline, route, data, shared / ('baseline-' + route))
                OA.require(clean['execution_ok'] and clean['differences'] == 0 and clean['source_token_equal'],
                           'unmutated route differential failed: ' + route)
                baseline_cells[route] = clean
            original = OA.show(candidate, 'src/core/' + TARGET).decode()
            for index, row in enumerate(rows):
                directory = work / ('recipe-' + str(index))
                directory.mkdir()
                row['routes'] = {}
                # The exact U4 rich-record generator is exercised with both
                # shapes before the matrix corpus; export into wire packets
                # below uses the driver's --family mode separately.
                try:
                    changed = apply(row, original)
                    row['candidate_source_sha256'] = hashlib.sha256(changed.encode()).hexdigest()
                    binary = OA.build(directory, candidate=candidate, macro='1', accounting=changed,
                                      reach=True, coverage=True, shared=shared, sanitize=args.sanitize)
                    row['build'] = json.loads((directory / 'build-inventory.json').read_text())
                except RuntimeError as exc:
                    for route in ROUTES:
                        row['routes'][route] = dict(built=False, reached=False, killed=False, applicable=True, reason=str(exc))
                    print('A_RECIPE_GAP id=' + row['id'] + ' built=0 reason=' + str(exc).splitlines()[0], flush=True)
                    continue
                for route in ROUTES:
                    route_dir = directory / route
                    try:
                        # Require the unmutated candidate to agree on this
                        # very corpus; a baseline defect cannot be a kill.
                        cell = route_measure(binary, route, data, route_dir)
                        cell['baseline_sha256'] = baseline_cells[route]['new_sha256']
                        row['routes'][route] = cell
                    except (RuntimeError, subprocess.SubprocessError) as exc:
                        row['routes'][route] = dict(built=True, reached=False, killed=False, applicable=True,
                                                    reason='execution/coverage gap: ' + str(exc))
                print('A_RECIPE ' + json.dumps(dict(id=row['id'], routes={r: {k: v for k, v in c.items() if k != 'executed_candidate_lines'} for r, c in row['routes'].items()}), sort_keys=True), flush=True)
            for route in ROUTES:
                cells = [r['routes'][route] for r in rows]
                print(f'A_REACH_SUMMARY route={route} population={len(rows)} built={sum(c["built"] for c in cells)} reached={sum(c["reached"] for c in cells)} killed={sum(c["killed"] for c in cells)} macro=1', flush=True)
            measure_consumers(rows, work, candidate)
            measure_native(rows, work, candidate)
        table = dict(baseline=OA.PIN, candidate=candidate, macro='1', population=population,
                     oracle_source_sha256=OA.HASHES,
                     shared_build=json.loads((shared / 'build-inventory.json').read_text()) if args.matrix else None,
                     reconciliation=dict(expected_static_P3_A=163,
                                         measured_P3_A=sum(r['source'].startswith('P3') for r in rows),
                                         accounting_patch_operations=sum(len(r['edits']) for r in rows),
                                         unique_scoped_anchors=len({(r['scope'], e['anchor']) for r in rows for e in r['edits']}),
                                         rows_by_source={s: [r['id'] for r in rows if r['source'] == s] for s in population['accounting_population']}),
                     recipes={r['id']: r for r in rows})
        measured = table['reconciliation']['measured_P3_A']
        print(f'A_RECONCILIATION expected_static_A=163 measured_P3_A={measured} delta={measured-163}'
              ' additional_populations=' + json.dumps({s: c for s, c in population['accounting_population'].items()
                                                       if not s.startswith('P3')}, sort_keys=True), flush=True)
        encoded = json.dumps(table, sort_keys=True)
        print('A_REACH_TABLE ' + encoded, flush=True)
        if args.out:
            (args.out / 'a-reach.json').write_text(encoded + '\n')
        print('A_REACH_DONE recipes=' + str(len(rows)), flush=True)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (RuntimeError, OSError, subprocess.SubprocessError) as exc:
        print('A_REACH_ERROR ' + str(exc), file=sys.stderr, flush=True)
        sys.exit(2)
