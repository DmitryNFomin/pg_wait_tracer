#!/usr/bin/env python3
"""Frozen P6 boundary receipts and mutation equivalence.

Freeze is an S execution, never a candidate-recipe translation. Check invokes
the frozen harness in a child process; candidate translations are data only.
A bundle is accepted only after every file and its manifest digest validate.
All builds, profiles and generated source files stay outside the checkout.
"""
import argparse
import base64
from contextlib import contextmanager
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import ordinary_accounting as OA
from boundary_source import authority, definitions, executable_text, require_shared, DELETED, SHARED, RETIRED, LANDING
from ordinary_product import extract

FORMAT = 'P6.G1.boundary.v1'
SNAPSHOT = ('boundary_gate.py', 'boundary_source.py', 'ordinary_product.py',
            'ordinary_waits.py', 'ordinary_waits.c', 'w_reach.py', 'w_reach.c',
            'ordinary_accounting.py', 'ordinary_accounting.c', 'a_reach.py', 'a_reach.c',
            'consumer_accounting.py', 'consumer_accounting.c', 'anchor_inventory.py')


def require(ok, label):
    if not ok:
        raise AssertionError(label)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def sha(value):
    return hashlib.sha256(value).hexdigest()


def read(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, 'BUNDLE_DUPLICATE_KEY ' + key)
            result[key] = value
        return result
    return json.loads(Path(path).read_text(), object_pairs_hook=unique)


def write(path, value):
    Path(path).write_bytes(canonical(value) + b'\n')


def outside(path):
    path = path.resolve()
    require(not path.is_relative_to(ROOT), 'OUTPUT_OUTSIDE_REPOSITORY')
    path.mkdir(parents=True, exist_ok=True)
    return path


def seal(directory):
    files = {str(p.relative_to(directory)): sha(p.read_bytes()) for p in directory.rglob('*')
             if p.is_file() and p != directory / 'bundle.json'}
    document = dict(format=FORMAT, baseline=OA.PIN, files=files)
    document['sha256'] = sha(canonical(document))
    write(directory / 'bundle.json', document)
    return document['sha256']


def validate_bundle(directory):
    document = read(directory / 'bundle.json')
    claimed = document.pop('sha256')
    require(document['format'] == FORMAT and document['baseline'] == OA.PIN, 'BUNDLE_FORMAT_PIN')
    require(sha(canonical(document)) == claimed, 'BUNDLE_MANIFEST_DIGEST')
    paths = list(directory.rglob('*'))
    require(not any(p.is_symlink() for p in paths), 'BUNDLE_SYMLINK')
    actual = {str(p.relative_to(directory)) for p in paths
              if p.is_file() and p != directory / 'bundle.json'}
    require(actual == set(document['files']), 'BUNDLE_FILE_INVENTORY')
    for name, digest in document['files'].items():
        path = (directory / name).resolve()
        require(path.is_relative_to(directory.resolve()) and not (directory / name).is_symlink(), 'BUNDLE_PATH')
        require(sha(path.read_bytes()) == digest, 'BUNDLE_FILE_DIGEST ' + name)
    return claimed


def inventory_receipts(directory):
    stamp = read(directory / 'inventory-complete.json')
    require(stamp['baseline'] in ('S', OA.PIN), 'INVENTORY_PIN')
    for field, name in (('runner_sha256', 'anchor_inventory.py'), ('helper_sha256', 'ordinary_product.py'),
                        ('boundary_source_sha256', 'boundary_source.py')):
        require(stamp[field] == sha((HERE / name).read_bytes()), 'INVENTORY_RUNNER_IDENTITY ' + name)
    for name, digest in stamp['sha256'].items():
        require(sha((directory / name).read_bytes()) == digest, 'INVENTORY_RECEIPT_DIGEST ' + name)
    owners = read(directory / 'key-owners.json')
    require(owners['counts']['missing'] == owners['counts']['multiply_assigned'] == 0, 'INVENTORY_OWNERS')
    require(len(owners['keys']) == owners['counts']['keys'], 'INVENTORY_OWNER_POPULATION')
    populations = {r['population'] for r in owners['keys'].values()}
    require({'P6.product', 'P3.runner-local', 'P6.runner-local', 'G1.supplementary'} <= populations,
            'ADDITIONAL_INVENTORY_POPULATIONS')
    recipes = read(directory / 'recipes.json')
    for population, recipe in (('P6.product', 'omitted-WINDOW_CUT'),
                               ('P6.product', 'subtraction-of-published-answers')):
        require(any(r['population'] == population and r['recipe'] == recipe for r in recipes),
                'ADDITIONAL_INVENTORY_RECIPE ' + recipe)
    return stamp


def replay(row, original, translations=None, *, target):
    """Capture every ordered edit at application time, including derived edits.

    Two original identities may share a candidate location only if the frozen
    originals already shared that identity. The caller reconciles across rows.
    """
    edits = row['edits']
    proposed = edits if translations is None else translations
    require(len(edits) == len(proposed), 'PATCH_RECEIPT_COMPLETE ' + row['id'])
    prefix, source = '', original
    if row.get('scope') == 'external':
        prefix, separator, source = original.partition('/* Private, call-scoped disk tables.')
        require(separator, 'EXTERNAL_RECIPE_SCOPE ' + row['id'])
        prefix += separator
    receipts = []
    for index, (old, edit) in enumerate(zip(edits, proposed)):
        require(edit.get('original_node', index) == index, 'PATCH_RECEIPT_ORDER ' + row['id'])
        require(edit['target'] == old['target'], 'PATCH_RECEIPT_TARGET ' + row['id'])
        if edit['target'] != target:
            # These edits remain bound to the frozen original adapter receipt;
            # changing one requires a new separately owned reference.
            require(edit['anchor'] == old['anchor'] and edit['replacement'] == old['replacement'],
                    'ADAPTER_RECEIPT_IDENTITY ' + row['id'])
            receipts.append(dict(order=index, target=edit['target'], adapter=True,
                                 original_identity=sha(canonical(old))))
            continue
        anchor, replacement = edit['anchor'], edit['replacement']
        require(source.count(anchor) == 1, 'PATCH_LOCATION_UNIQUE ' + row['id'])
        offset = source.index(anchor)
        code = executable_text(source)
        first = next((i for i, c in enumerate(anchor) if not c.isspace()), None)
        require(first is not None and not code[offset+first].isspace(),
                'EXECUTABLE_PATCH_LOCATION ' + row['id'])
        function = authority(source, offset + first)
        old_function = authority(original, original.find(old['anchor'])) if original.count(old['anchor']) == 1 else None
        require(function is not None or old_function is None, 'PATCH_AUTHORITY ' + row['id'])
        before = sha(source.encode())
        source = source.replace(anchor, replacement, edit.get('replacement_limit', edit.get('limit', 1)))
        receipts.append(dict(order=index, target=target, original_identity=sha(canonical(old)),
                             original_anchor=sha(old['anchor'].encode()),
                             candidate_anchor=sha(anchor.encode()), function=function,
                             offset=offset, input_sha256=before, output_sha256=sha(source.encode())))
    return prefix + source, receipts


def reconcile_inventory(bundle, wrows, arows):
    """Join original recipes to H's existing ordered nodes before any build."""
    expected = {}
    for node in read(bundle / 'inventory/patch-receipts.json'):
        if node['kind'] != 'patch' or node.get('population') not in ('P2.manifest', 'P3.manifest', 'G1.supplementary'):
            continue
        if node['target'] not in ('src/core/pure_waits.c', 'src/core/pure_accounting.c'):
            continue
        family = 'G1.supplementary' if node['population'] == 'G1.supplementary' else node['population'].split('.')[0]
        key = (node['target'], family + ':' + node['recipe'])
        expected.setdefault(key, []).append(node)
    actual = {}
    for family, rows, target in (('W', wrows, 'src/core/pure_waits.c'),
                                 ('A', arows, 'src/core/pure_accounting.c')):
        for row in rows:
            source = row['source'] if row['source'] == 'G1.supplementary' else row['source'].split('.')[0]
            if source not in ('P2', 'P3', 'G1.supplementary'):
                continue
            key = (target, source + ':' + row.get('recipe', row.get('name')))
            require(key in expected and key not in actual, 'ORDERED_RECIPE_POPULATION ' + repr(key))
            nodes = sorted(expected[key], key=lambda n: n['id'])
            edits = [e for e in row['edits'] if e['target'] == Path(target).name]
            require(len(nodes) == len(edits), 'ORDERED_RECEIPT_COMPLETE ' + repr(key))
            for node, edit in zip(nodes, edits):
                require(base64.b64decode(node['before']).decode() == edit['anchor'] and
                        base64.b64decode(node['after']).decode() == edit['replacement'] and
                        node['limit'] == edit.get('replacement_limit', edit.get('limit', -1)),
                        'ORDERED_RECEIPT_BYTES ' + repr(key))
            row['inventory_nodes'] = [n['id'] for n in nodes]
            actual[key] = row['inventory_nodes']
    require(set(actual) == set(expected), 'ORDERED_RECIPE_POPULATION')
    write(bundle / 'ordered-reconciliation.json', [dict(target=k[0], recipe=k[1], nodes=v)
                                                   for k, v in sorted(actual.items())])
    print(f'BOUNDARY_RECONCILIATION keys={len(actual)} ordered_receipt_differences=0', flush=True)


def reconcile_locations(rows):
    locations = {}
    for row in rows:
        for node in row.get('applied_receipts', []):
            if node.get('adapter'):
                continue
            successor = (node['target'], node['function'], node['candidate_anchor'])
            original = (node['target'], node['original_anchor'])
            require(successor not in locations or locations[successor] == original,
                    'ORIGINAL_ANCHOR_COLLISION ' + row['id'])
            locations[successor] = original


def witness_value(cell):
    """Only semantic output/status/token fields, preserving witness boundaries."""
    witnesses = []
    for witness in cell.get('per_witness', []):
        values = []
        for value in witness['comparisons']:
            values.append({key: value[key] for key in ('new_sha256', 'new_execution')})
            for key in ('new_items', 'input_unchanged', 'source_token_new', 'token_differences'):
                if key in value:
                    values[-1][key] = value[key]
        witnesses.append(dict(identity=witness['identity'], schema=witness['schema'],
                              input_sha256=witness.get('input_sha256'), comparisons=values,
                              accounting=witness.get('accounting')))
    return witnesses


def equivalent(reference, candidate, label):
    require(reference['built'] == candidate['built'], 'BUILD_CLASSIFICATION ' + label)
    if not reference['built']:
        return
    require(reference['reached'] == candidate['reached'], 'MUTATION_REACH ' + label)
    require(reference.get('successful_execution', reference.get('execution_ok')) ==
            candidate.get('successful_execution', candidate.get('execution_ok')), 'EXECUTION_CLASSIFICATION ' + label)
    require(reference.get('original_named_difference') == candidate.get('original_named_difference'),
            'ORIGINAL_NAMED_ASSERTION ' + label)
    require(reference.get('original_named_assertion') == candidate.get('original_named_assertion'),
            'ORIGINAL_ASSERTION_IDENTITY ' + label)
    for before, after in zip(reference.get('per_witness', []), candidate.get('per_witness', [])):
        for old, new in zip(before['comparisons'], after['comparisons']):
            if 'input_unchanged' in old:
                require('input_unchanged' in new and old['input_unchanged'] == new['input_unchanged'],
                        'INPUT_IMMUTABILITY_ASSERTION ' + label)
    require(witness_value(reference) == witness_value(candidate), 'MUTATED_OUTPUT_EQUIVALENCE ' + label)
    # Consumer receipts use a different, explicitly named schema.
    if 'schema' in reference:
        require('input_unchanged' in candidate, 'INPUT_IMMUTABILITY_ASSERTION ' + label)
        for key in ('schema', 'witness_sha256', 'new_sha256', 'source_token_equal', 'input_unchanged'):
            require(reference.get(key) == candidate.get(key), 'CONSUMER_EQUIVALENCE ' + key + ' ' + label)
        require(candidate['invocations'] > 0, 'CONSUMER_INVOCATION ' + label)


def compare(reference, measured, translations):
    require(set(reference['recipes']) == set(measured['recipes']), 'RECIPE_POPULATION')
    reconcile_locations(list(measured['recipes'].values()))
    for key, old in reference['recipes'].items():
        new = measured['recipes'][key]
        for route, cell in old.get('routes', {}).items():
            require(route in new['routes'], 'ROUTE_POPULATION ' + key)
            equivalent(cell, new['routes'][route], key + '/' + route)
            if cell['built']:
                old_receipts = old.get('applied_receipts', [])
                new_receipts = new.get('applied_receipts', [])
                require(len(old_receipts) == len(new_receipts), 'PATCH_RECEIPT_COMPLETE ' + key)
                for before, after in zip(old_receipts, new_receipts):
                    function = before.get('function')
                    if function and cell.get('function_coverage', {}).get(function, {}).get('executable_body_lines'):
                        require(new['routes'][route].get('function_coverage', {}).get(after['function'], {}).get('executable_body_lines'),
                                'EXECUTABLE_PATCH_COVERAGE ' + key + '/' + route)
        for route, cell in old.get('consumers', {}).items():
            require(route in new['consumers'], 'CONSUMER_ROUTE_POPULATION ' + key)
            equivalent(cell, new['consumers'][route], key + '/consumer-' + route)
        if old.get('consumer_required'):
            for route in ('batch', 'external'):
                cell = new['consumers'][route]
                require(cell['built'] and cell['reached'] and cell['killed'], 'CONSUMER_REQUIRED ' + key)
        if 'native' in old:
            require(new.get('native') == old['native'] and all(new['native'][k] for k in ('built', 'reached', 'killed')),
                    'NATIVE_ORIGINAL_PREDICATE ' + key)
        if translations.get(key, {}).get('shared'):
            batch, external = new['routes']['batch'], new['routes']['external']
            require(batch.get('successful_execution', batch.get('execution_ok')) and
                    external.get('successful_execution', external.get('execution_ok')), 'SHARED_EXECUTION ' + key)
            # Full stream schemas match across routes; descriptors stay separate.
            require([w['comparisons'] for w in witness_value(batch)] ==
                    [w['comparisons'] for w in witness_value(external)], 'SHARED_MUTATED_OUTPUT ' + key)
            require(batch.get('original_named_difference') and external.get('original_named_difference'),
                    'SHARED_NAMED_ASSERTION ' + key)


def packet_inventory(p3):
    fixtures = {p.stem: read(p) for p in sorted((ROOT / 'contracts/pure-accounting-v1/scenarios').glob('*.json'))}
    packets = [(n, OA.packet(f)) for n, f in fixtures.items()]
    for pair in p3.CASES.feature_pairs():
        packets += [(f['id'], OA.packet(f)) for f in pair]
    return fixtures, packets


def inspect_shared(work, candidate, translations, wrows, packets, wshared, ashared, through='G1'):
    import w_reach as WR
    import a_reach as AR
    claims = translations.get('__claims__', {})
    proofs = {}
    for family, filename in (('W', 'pure_waits.c'), ('A', 'pure_accounting.c')):
        source = OA.show(candidate, 'src/core/' + filename).decode()
        present = definitions(source)
        deleted = set(claims.get(family, {}).get('deleted', []))
        deleted.update(name for name in DELETED[family] if name not in present)
        shared = set(claims.get(family, {}).get('shared', []))
        # A later dispatch supplies its slice as trusted CLI input. Candidate
        # translation data cannot omit any function required by that slice.
        for slice_name in SHARED:
            if slice_name.startswith(family) and LANDING.index(slice_name) <= LANDING.index(through):
                shared.update(SHARED[slice_name].split())
                deleted.update(RETIRED[slice_name].split())
        for name in deleted:
            require(name in DELETED[family], 'UNKNOWN_DELETED_FUNCTION ' + name)
            shared.update(DELETED[family][name].split())
        if not (shared or deleted):
            proofs[family] = dict(shared=[], deleted=[], external_only=True)
            continue
        directory = work / ('inspection-' + family);directory.mkdir()
        path = directory / filename;path.write_text(source)
        if family == 'W':
            binary = WR.W.link_head(directory, wshared, path,
                                    ('-fprofile-instr-generate', '-fcoverage-mapping'))
            witnesses = {}
            for row in wrows:
                for _, payload in row['_witnesses']:
                    witnesses.setdefault(sha(payload), payload)
            profiles = []
            for index, payload in enumerate(witnesses.values()):
                profile = directory / (str(index) + '.profraw');profiles.append(profile)
                WR.W.run(binary, payload, route='external',
                         env=dict(os.environ, LLVM_PROFILE_FILE=str(profile)))
            counts = WR.coverage_lines(binary, profiles, path, directory)
            from boundary_source import function_coverage
            coverage = function_coverage(source, counts)
            compiler, flags = wshared[:2]
        else:
            binary = OA.build(directory / 'build', candidate=candidate, macro='1',
                              reach=True, coverage=True, shared=ashared)
            cell = AR.route_measure(binary, 'external', packets, directory / 'external-only')
            coverage = cell['external_function_coverage']
            build = read(binary.parent / 'build-inventory.json')
            compiler, flags = build['compiler'], build['flags']
        obj = directory / 'unoptimized.o'
        OA.compile_command(compiler + flags + ['-O0', '-c', str(path), '-o', str(obj)])
        names = {line.split()[-1] for line in subprocess.check_output(['nm', str(obj)], text=True).splitlines()
                 if line.split()}
        require_shared(source, coverage, shared, deleted, names)
        proofs[family] = dict(shared=sorted(shared), deleted=sorted(deleted), external_only=True,
                              authority_coverage={name: coverage[name] for name in shared},
                              inspection_optimization='-O0', symbols=sorted(names), source_sha256=sha(source.encode()))
    return proofs


def worker(args):
    """Run only from the sealed S tree's frozen harness, under the parent lock."""
    import w_reach as WR
    import a_reach as AR
    import consumer_accounting as C
    if args.role == 'controls':
        runtime_controls(args, WR.W, C)
        return
    freeze = args.role == 'freeze'
    spec_path = args.bundle / 'spec.json'
    translations = read(args.translations) if args.translations else {}
    require(not freeze or not translations, 'FREEZE_ORIGINAL_RECIPES_ONLY')
    with tempfile.TemporaryDirectory(prefix='pgwt-g1-execute-') as name:
        work = Path(name)
        capture = work / 'capture';capture.mkdir()
        if freeze:
            wrows, p2, p3 = WR.inventory(capture)
            WR.make_payloads(wrows, p2, p3)
            shared_dir = work / 'w-shared';shared_dir.mkdir()
            shared = WR.W.build_shared(shared_dir, '0', 'w_reach.c')
            WR.extra_witnesses(work, wrows, p2, shared[3])
            acapture = work / 'a-capture';acapture.mkdir()
            arows, _ = AR.inventory(acapture)
            AR.consumer_population(arows)
            reconcile_inventory(args.bundle, wrows, arows)
            spec_w = []
            for row in wrows:
                value = {k: v for k, v in row.items() if not k.startswith('_')}
                value['witness_packets'] = [[identity, base64.b64encode(data).decode()]
                                            for identity, data in row['_witnesses']]
                for key in ('_fixture', '_frozen_counts'):
                    if key in row:
                        value[key] = row[key]
                spec_w.append(value)
            write(spec_path, dict(W=spec_w, A=arows, original_candidate=args.original_candidate))
        else:
            spec = read(spec_path)
            wrows, arows = spec['W'], spec['A']
            p2 = OA.module(ROOT / 'tests/test_pipeline_p2.py', 'g1_check_p2')
            p3 = OA.module(ROOT / 'tests/test_pipeline_p3.py', 'g1_check_p3')
            shared_dir = work / 'w-shared';shared_dir.mkdir()
            shared = WR.W.build_shared(shared_dir, '1', 'w_reach.c')
        results = {}
        if not freeze:
            for row in wrows:
                row['_witnesses'] = [(n, base64.b64decode(data)) for n, data in row.pop('witness_packets')]
                row['_payload'] = b''.join(data for _, data in row['_witnesses'])
        refs = p3.references()
        original_w = OA.show(OA.PIN if freeze else args.candidate, 'src/core/pure_waits.c').decode()
        WR.SUBROUTES = WR.W.ROUTES if freeze else (*WR.W.ROUTES, 'external')
        for index, row in enumerate(wrows):
            key = 'W:' + row['id']
            directory = work / ('W-' + str(index));directory.mkdir()
            path = directory / 'pure_waits.c'
            if row.get('capture_error'):
                changed, receipts = original_w, []
            else:
                changed, receipts = replay(row, original_w, translations.get(key, {}).get('edits'), target='pure_waits.c')
            if row['source'] == 'P3':
                changed = p3.statement_lines(changed)
            path.write_text('void pgwt_p2_mutant_reached(void);\nextern void pgwt_a_mutant_reached(void);\n' + changed)
            row['_path'] = path
            cells = WR.measure(row, shared, p3, refs, args.out)
            results[key] = dict(routes=cells, applied_receipts=receipts)
            print('BOUNDARY_EXECUTED ' + key, flush=True)
        fixtures, packets = packet_inventory(p3)
        for row in arows:
            if row['source'].startswith('P3') or row['source'] == 'G1.supplementary':
                fixture = p3.witness(dict(name=row['recipe'], witness=row['witness']), fixtures)
                packet = OA.packet(fixture)
                if not any(data == packet for _, data in packets):
                    packets.append((str(row['witness']), packet))
        ashared = work / 'a-shared'
        OA.build(ashared, candidate=OA.PIN if freeze else args.candidate, macro='0' if freeze else '1',
                 reach=True, coverage=True)
        cshared = work / 'consumer-shared'
        C.build(cshared, OA.PIN if freeze else args.candidate, coverage=True, external=not freeze)
        heap_baseline = C.build(work / 'heap-original', OA.PIN, heap_fixture=True, external=False)
        for index, row in enumerate(arows):
            key = 'A:' + row['id']
            directory = work / ('A-' + str(index));directory.mkdir()
            if row['source'] == 'P6.local':
                continue
            u4 = row['scope'] == 'external'
            revision = (args.original_candidate if u4 else OA.PIN) if freeze else args.candidate
            original = OA.show(revision, 'src/core/pure_accounting.c').decode()
            changed, receipts = replay(row, original, translations.get(key, {}).get('edits'), target='pure_accounting.c')
            routes = ('external',) if u4 else OA.ROUTES if freeze else AR.ROUTES
            measured = dict(routes={}, consumers={}, applied_receipts=receipts,
                            consumer_required=row.get('consumer_required', False))
            try:
                binary = OA.build(directory, candidate=revision, macro='1' if u4 or not freeze else '0',
                                  accounting=changed, reach=True, coverage=True, shared=None if u4 else ashared)
            except RuntimeError as error:
                for route in routes:
                    measured['routes'][route] = dict(built=False, reached=False, killed=False, reason='build failure', diagnostic=str(error))
                results[key] = measured
                continue
            for route in routes:
                measured['routes'][route] = AR.route_measure(binary, route, packets, directory / route)
            if row['source'].startswith('P3') or row['source'] == 'G1.supplementary':
                fixture = p3.witness(dict(name=row['recipe'], witness=row['witness']), fixtures)
                consumer = C.build(directory / 'consumer', revision, changed,
                                   shared=None if row.get('heap_fixture') else cshared,
                                   coverage=True, external=not freeze,
                                   heap_fixture=row.get('heap_fixture', False))
                for route in ('batch',) if freeze else ('batch', 'external'):
                    measured['consumers'][route] = C.measure(consumer, route, fixture, row, p3, refs,
                                                           directory / ('consumer-' + route), oracle=heap_baseline)
                    cell = measured['consumers'][route]
                    measured['routes'][route].update(original_named_assertion=cell['original_named_assertion'],
                                                     original_named_difference=cell['original_named_difference'])
                    if row['source'] == 'G1.supplementary' and route == 'batch':
                        require(cell['execution_ok'] and cell['reached'] and cell['killed'],
                                'SUPPLEMENTARY_NAMED_ASSERTION ' + row['id'])
            results[key] = measured
            print('BOUNDARY_EXECUTED ' + key, flush=True)
        native_rows = [r for r in arows if r['source'] == 'P6.local']
        native_revision = args.original_candidate if freeze else args.candidate
        native_tree = work / 'native-tree'
        extract(native_revision, native_tree, prefixes=('src/core/',))
        shutil.copytree(ROOT / 'tests', native_tree / 'tests')
        native_work = work / 'native';native_work.mkdir()
        previous_root = AR.ROOT
        try:
            AR.ROOT = native_tree
            AR.measure_native(native_rows, native_work, native_revision)
        finally:
            AR.ROOT = previous_root
        for row in native_rows:
            key = 'A:' + row['id']
            original = OA.show(native_revision, 'src/core/pure_accounting.c').decode()
            _, receipts = replay(row, original, translations.get(key, {}).get('edits'), target='pure_accounting.c')
            value = row['native']
            results[key] = dict(routes={}, applied_receipts=receipts,
                                native={k: value[k] for k in ('built', 'reached', 'killed', 'witness', 'original_named_assertion')})
        proofs = {} if freeze else inspect_shared(work, args.candidate, translations, wrows, packets, shared, ashared,
                                                  through=args.through)
        write(args.out / 'execution.json', dict(recipes=results, function_inspection=proofs))


def execute(bundle, out, candidate, *, role, translations=None, original_candidate=None, through='G1'):
    git_dir = subprocess.check_output(['git', 'rev-parse', '--absolute-git-dir'], cwd=ROOT, text=True).strip()
    env = dict(os.environ, GIT_DIR=git_dir, GIT_WORK_TREE=str(bundle / 'tree'))
    command = [sys.executable, '-B', str(bundle / 'tree/tests/pipeline_p6/boundary_gate.py'),
               '--_worker', '--role', role, '--bundle', str(bundle), '--out', str(out),
               '--candidate', candidate, '--original-candidate', original_candidate or candidate, '--through', through]
    if translations:
        command += ['--translations', str(translations)]
    subprocess.run(command, env=env, check=True)


def freeze(args):
    require(args.baseline in ('S', OA.PIN), 'FREEZE_PIN')
    require(args.inventory is not None, 'FREEZE_INVENTORY_REQUIRED')
    inventory_receipts(args.inventory)
    require(not list(args.out.iterdir()), 'FREEZE_DESTINATION_MUST_BE_EMPTY')
    tree = args.out / 'tree'
    hashes = extract(OA.PIN, tree)
    # New transport declarations are build inputs, never S implementations.
    for path in (ROOT / 'src/core').glob('*.h'):
        target = tree / 'src/core' / path.name
        if not target.exists():
            target.write_bytes(path.read_bytes())
    for name in SNAPSHOT:
        target = tree / 'tests/pipeline_p6' / name
        target.write_bytes((HERE / name).read_bytes())
    # Keep the original S runners when present. New auxiliary loaders needed
    # by G1 are frozen with the harness rather than imported from a later tree.
    for path in HERE.iterdir():
        target = tree / 'tests/pipeline_p6' / path.name
        if path.suffix in ('.py', '.c') and not target.exists():
            target.write_bytes(path.read_bytes())
    shutil.copytree(args.inventory, args.out / 'inventory')
    write(args.out / 'source-identities.json', hashes)
    reference = args.out / 'reference';reference.mkdir()
    execute(args.out, reference, OA.PIN, role='freeze', original_candidate=OA.revision(args.candidate))
    digest = seal(args.out)
    print(f'BOUNDARY_FREEZE PASS path={args.out} sha256={digest}', flush=True)


def check(args):
    require(args.reference is not None and args.all, 'CHECK_REFERENCE_ALL_REQUIRED')
    digest = validate_bundle(args.reference)
    for name in ('boundary_gate.py', 'boundary_source.py'):
        require(sha((HERE / name).read_bytes()) ==
                sha((args.reference / 'tree/tests/pipeline_p6' / name).read_bytes()), 'FROZEN_VERIFIER_IDENTITY ' + name)
    translations = read(args.translations) if args.translations else {}
    execute(args.reference, args.out, OA.revision(args.candidate), role='check', translations=args.translations,
            original_candidate=read(args.reference / 'spec.json')['original_candidate'], through=args.through)
    reference = read(args.reference / 'reference/execution.json')
    measured = read(args.out / 'execution.json')
    compare(reference, measured, translations)
    if args.controls:
        controls(reference, measured, translations)
        execute(args.reference, args.out, OA.revision(args.candidate), role='controls')
        # A qualification must not silently omit the supplementary A3a
        # population. These receipts are a prerequisite even before any heap
        # duplicate is retired by a later slice.
        for name in ('heap-retain-expired', 'heap-reverse-priority', 'multiplicity-decrement'):
            key = 'A:G1.supplementary:' + name
            require(key in reference['recipes'] and key in measured['recipes'],
                    'SUPPLEMENTARY_CONTROL_RECEIPT_REQUIRED ' + name)
    print(f'BOUNDARY_CHECK PASS reference_sha256={digest} recipes={len(measured["recipes"])}', flush=True)


def controls(reference, measured, translations):
    """Corrupt independent receipt copies and exercise the real predicates."""
    def red(name, assertion, action):
        try:
            action()
        except AssertionError as error:
            require(str(error).startswith(assertion), 'CONTROL_UNRELATED ' + name + ': ' + str(error))
            print(f'BOUNDARY_CONTROL RED name={name} assertion={assertion}', flush=True)
        else:
            raise AssertionError('BOUNDARY_CONTROL_SURVIVED ' + name)
    with tempfile.TemporaryDirectory(prefix='pgwt-g1-bundle-control-') as name:
        directory = Path(name)
        (directory / 'receipt.json').write_text('{}\n')
        seal(directory)
        validate_bundle(directory)
        (directory / 'receipt.json').write_text('{"changed":true}\n')
        red('tampered-frozen-bundle', 'BUNDLE_FILE_DIGEST', lambda: validate_bundle(directory))
    key = next(k for k in reference['recipes'] if k == 'W:P2:M02')
    for name, field, value, assertion in (
        ('substituted-candidate-output', 'new_sha256', '0'*64, 'MUTATED_OUTPUT_EQUIVALENCE'),
    ):
        changed = copy.deepcopy(measured)
        cell = changed['recipes'][key]['routes']['batch']
        if field == 'reached':
            cell[field] = value
        else:
            cell['per_witness'][0]['comparisons'][0][field] = value
        red(name, assertion, lambda: compare(reference, changed, translations))
    row = dict(id='control', edits=[dict(target='x.c', anchor='return 1;', replacement='return 2;')])
    source = 'int f(void) { return 1; }\n'
    red('anchor-moved-into-comment', 'EXECUTABLE_PATCH_LOCATION', lambda: replay(
        row, 'int f(void) { /* return 1; */ return 0; }\n', target='x.c'))
    for name, edits in (('missing-edit', []), ('duplicated-edit', row['edits']*2)):
        red(name, 'PATCH_RECEIPT_COMPLETE', lambda edits=edits: replay(row, source, edits, target='x.c'))
    dynamic = dict(id='dynamic-control', edits=row['edits'] + [dict(
        target='x.c', anchor='return 2;', replacement='return 3;', original_node=1)])
    red('omitted-dynamically-generated-edit', 'PATCH_RECEIPT_COMPLETE',
        lambda: replay(dynamic, source, dynamic['edits'][:1], target='x.c'))
    accounting_key = next(k for k, r in reference['recipes'].items()
                          if k.startswith('A:P3') and r.get('routes', {}).get('batch', {}).get('per_witness'))
    changed = copy.deepcopy(measured)
    del changed['recipes'][accounting_key]['routes']['batch']['per_witness'][0]['comparisons'][0]['input_unchanged']
    red('lost-input-immutability-assertion', 'INPUT_IMMUTABILITY_ASSERTION',
        lambda: compare(reference, changed, translations))
    red('omitted-shared-function-coverage', 'EXTERNAL_AUTHORITY_COVERAGE',
        lambda: require_shared(source, {}, ['f'], [], set()))
    red('duplicate-definition', 'DELETED_SOURCE_DEFINITION',
        lambda: require_shared(source, {}, [], ['f'], set()))
    red('duplicate-object-symbol', 'DELETED_OBJECT_SYMBOL',
        lambda: require_shared('int g(void) { return 1; }', {}, [], ['f'], {'_f'}))
    duplicated = [dict(id='first', applied_receipts=[dict(target='x.c', function='f',
                   candidate_anchor='same', original_anchor='one')]),
                  dict(id='second', applied_receipts=[dict(target='x.c', function='f',
                   candidate_anchor='same', original_anchor='two')])]
    red('collapsed-original-identities', 'ORIGINAL_ANCHOR_COLLISION', lambda: reconcile_locations(duplicated))
    duplicated[1]['applied_receipts'][0]['original_anchor'] = 'one'
    reconcile_locations(duplicated)
    print('BOUNDARY_CONTROL PASS name=legitimate-shared-anchor', flush=True)


def runtime_controls(args, W, consumer):
    with tempfile.TemporaryDirectory(prefix='pgwt-g1-controls-') as name:
        directory = Path(name)
        W.retained_controls(directory, ['unset', '0', '1'])
        OA.retained_controls(directory, ['unset', '0', '1'])
        OA.controls(directory)
        import w_reach as WR
        # Compile and execute a real uncalled successor. Raw text occurrence,
        # a definition, or coverage of main/f cannot satisfy body coverage.
        source = directory / 'dead-successor.c'
        text = ('int f(void) { return 1; }\nint successor(void) { return 7; }\n'
                'int main(void) { return f()!=1; }\n')
        source.write_text(text)
        binary = directory / 'dead-successor'
        import shlex
        OA.compile_command(shlex.split(os.environ.get('CC') or 'clang') +
            ['-std=c11', '-O0', '-Wall', '-Wextra', '-Werror', '-pedantic',
             '-fprofile-instr-generate', '-fcoverage-mapping', str(source), '-o', str(binary)])
        profile = directory / 'dead.profraw'
        subprocess.run([str(binary)], env=dict(os.environ, LLVM_PROFILE_FILE=str(profile)), check=True)
        counts = WR.coverage_lines(binary, profile, source, directory)
        from boundary_source import function_coverage
        bodies = function_coverage(text, counts)
        require(bodies['f']['executable_body_lines'], 'CONTROL_BASELINE_COVERAGE')
        try:
            require(bodies['successor']['executable_body_lines'], 'EXECUTABLE_PATCH_COVERAGE')
        except AssertionError as error:
            require(str(error) == 'EXECUTABLE_PATCH_COVERAGE', 'CONTROL_UNRELATED dead-successor')
            print('BOUNDARY_CONTROL RED name=anchor-in-uncalled-function '
                  'built=1 reached=0 assertion=EXECUTABLE_PATCH_COVERAGE', flush=True)
        else:
            raise AssertionError('BOUNDARY_CONTROL_SURVIVED anchor-in-uncalled-function')
        spec = read(args.bundle / 'spec.json')
        row = copy.deepcopy(next(r for r in spec['W'] if r['id'] == 'P2:M02'))
        row['_witnesses'] = [(n, base64.b64decode(data)) for n, data in row.pop('witness_packets')]
        source_text = OA.show(OA.PIN, 'src/core/pure_waits.c').decode()
        proposed = copy.deepcopy(row['edits'])
        proposed[0]['replacement'] = '        pgwt_p2_mutant_reached();o.kind="point";\n' + proposed[0]['anchor']
        wrong, receipts = replay(row, source_text, proposed, target='pure_waits.c')
        wd = directory / 'wrong-replacement';wd.mkdir()
        path = wd / 'pure_waits.c';path.write_text('void pgwt_p2_mutant_reached(void);\n' + wrong)
        row['_path'] = path
        shared = W.build_shared(wd, '0', 'w_reach.c')
        previous_routes = WR.SUBROUTES
        try:
            WR.SUBROUTES = ('batch',)
            p3 = OA.module(ROOT / 'tests/test_pipeline_p3.py', 'g1_unrelated_assertion')
            measured = WR.measure(row, shared, p3, p3.references(), directory)['batch']
        finally:
            WR.SUBROUTES = previous_routes
        require(measured['built'] and measured['reached'] and measured['successful_execution'] and
                measured['differences'] > 0, 'CONTROL_BASELINE_UNRELATED_FAULT')
        reference = read(args.bundle / 'reference/execution.json')['recipes']['W:P2:M02']['routes']['batch']
        try:
            equivalent(reference, measured, 'altered-replacement')
        except AssertionError as error:
            require(str(error).startswith('ORIGINAL_NAMED_ASSERTION'), 'CONTROL_UNRELATED ' + str(error))
            print('BOUNDARY_CONTROL RED name=altered-replacement-unrelated-failure '
                  'built=1 reached=1 assertion=ORIGINAL_NAMED_ASSERTION', flush=True)
        else:
            raise AssertionError('BOUNDARY_CONTROL_SURVIVED altered-replacement-unrelated-failure')
        p3 = OA.module(ROOT / 'tests/test_pipeline_p3.py', 'g1_missing_consumer')
        fixture = read(next((ROOT / 'contracts/pure-accounting-v1/scenarios').glob('02-*.json')))
        binary = consumer.build(directory / 'missing-consumer', args.candidate)
        previous = os.environ.get('PGWT_G1_CONTROL_NO_CONSUMER')
        try:
            os.environ['PGWT_G1_CONTROL_NO_CONSUMER'] = '1'
            try:
                consumer.run(binary, 'external', fixture, p3)
            except RuntimeError as error:
                require(str(error) == 'CONSUMER_INVOCATION', 'CONTROL_UNRELATED missing-consumer: ' + str(error))
                print('BOUNDARY_CONTROL RED name=missing-consumer-invocation assertion=CONSUMER_INVOCATION', flush=True)
            else:
                raise AssertionError('BOUNDARY_CONTROL_SURVIVED missing-consumer-invocation')
        finally:
            if previous is None:
                os.environ.pop('PGWT_G1_CONTROL_NO_CONSUMER', None)
            else:
                os.environ['PGWT_G1_CONTROL_NO_CONSUMER'] = previous


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--freeze', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--baseline', default=OA.PIN)
    parser.add_argument('--candidate', default='HEAD')
    parser.add_argument('--inventory', type=Path)
    parser.add_argument('--reference', type=Path)
    parser.add_argument('--translations', type=Path)
    parser.add_argument('--all', action='store_true')
    parser.add_argument('--through', choices=['G1', *SHARED], default='G1',
                        help='trusted dispatch slice; require every authority/deletion through this slice')
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--_worker', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--bundle', type=Path, help=argparse.SUPPRESS)
    parser.add_argument('--role', choices=('freeze', 'check', 'controls'), help=argparse.SUPPRESS)
    parser.add_argument('--original-candidate', help=argparse.SUPPRESS)
    args = parser.parse_args()
    args.out = outside(args.out)
    started = time.monotonic()
    if args._worker:
        worker(args)
    else:
        require(args.freeze != args.check, 'SELECT_FREEZE_OR_CHECK')
        require(not args.freeze or not args.translations, 'FREEZE_ORIGINAL_RECIPES_ONLY')
        (freeze if args.freeze else check)(args)
    print(f'BOUNDARY_ELAPSED seconds={time.monotonic()-started:.3f}', flush=True)


if __name__ == '__main__':
    try:
        main()
    except (AssertionError, KeyError, ValueError, OSError, RuntimeError, subprocess.SubprocessError) as error:
        print('BOUNDARY_ERROR ' + str(error), file=sys.stderr, flush=True)
        sys.exit(1)
