#!/usr/bin/env python3
"""Frozen P6 boundary receipts and mutation equivalence.

Freeze is an S execution, never a candidate-recipe translation. Check invokes
the frozen harness in a child process; candidate translations are data only.
A bundle is accepted only after every file and its manifest digest validate.
All builds, profiles and generated source files stay outside the checkout.
"""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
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
import boundary_policy as POLICY
from anchor_inventory import reconcile_u4
from boundary_source import authority, definitions, executable_text, require_shared, DELETED, SHARED, RETIRED, LANDING
from ordinary_product import extract

FORMAT = 'P6.G1.boundary.v2'
G1_CORE_PIN = '31b53b4f7737f0ff50ac0f9a3786fa096cf3e62e'
SNAPSHOT = ('boundary_gate.py', 'boundary_source.py', 'boundary_policy.py', 'boundary_retained.py', 'boundary_work.py', 'ordinary_product.py',
            'boundary_owner_controls.py',
            'ordinary_waits.py', 'ordinary_waits.c', 'w_reach.py', 'w_reach.c',
            'ordinary_accounting.py', 'ordinary_accounting.c', 'a_reach.py', 'a_reach.c',
            'consumer_accounting.py', 'consumer_accounting.c', 'retained_export.c', 'anchor_inventory.py')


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
    path = Path(path)
    pending = path.with_name(path.name + '.writing')
    pending.write_bytes(canonical(value) + b'\n')
    pending.replace(path)


def toolchain():
    compiler = shlex.split(os.environ.get('CC') or 'clang')
    version = subprocess.check_output(compiler + ['--version'], text=True)
    return dict(compiler=compiler, version=version, cflags=shlex.split(os.environ.get('CFLAGS', '')),
                python=sys.version, platform=sys.platform)


def outside(path):
    path = path.resolve()
    require(not path.is_relative_to(ROOT), 'OUTPUT_OUTSIDE_REPOSITORY')
    path.mkdir(parents=True, exist_ok=True)
    return path


def reference_output(reference, output):
    require(not output.resolve().is_relative_to(reference.resolve()), 'REFERENCE_OUTPUT_OVERLAP')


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
                        ('boundary_source_sha256', 'boundary_source.py'),
                        ('u4_runner_sha256', 'a_reach.py'), ('u4_helper_sha256', 'ordinary_accounting.py')):
        require(stamp[field] == sha((HERE / name).read_bytes()), 'INVENTORY_RUNNER_IDENTITY ' + name)
    for name, digest in stamp['sha256'].items():
        require(sha((directory / name).read_bytes()) == digest, 'INVENTORY_RECEIPT_DIGEST ' + name)
    owners = read(directory / 'key-owners.json')
    reconcile_u4(owners['keys'])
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
    edits = row.get('ordered_edits', row['edits'])
    proposed = edits if translations is None else translations
    require(len(edits) == len(proposed), 'PATCH_RECEIPT_COMPLETE ' + row['id'])
    prefix, source = '', original
    if row.get('scope') == 'external' and translations is None:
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
    inventory = read(bundle / 'inventory/patch-receipts.json')
    for node in inventory:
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
            if source in ('P2', 'P3'):
                # Reconcile the original extra edits as well as core edits.
                # M59 includes the original request-module ROOT binding and
                # its numerical window-encoding fault, in that exact order.
                extras = [e for e in row.get('ordered_edits', row['edits']) if e['target'] != Path(target).name]
                extra_nodes = sorted([n for n in inventory if n['kind'] == 'patch' and
                    n.get('population') == source + '.manifest' and n.get('recipe') == row.get('recipe', row.get('name'))
                    and n['target'] != target], key=lambda n: n['id'])
                require(len(extras) == len(extra_nodes), 'ORDERED_ADAPTER_RECEIPT_COMPLETE ' + repr(key))
                for node, edit in zip(extra_nodes, extras):
                    before, after = (base64.b64decode(node[field]).decode() for field in ('before', 'after'))
                    extra_target = ('tests/test_pipeline_p3.py' if edit['target'] == 'request_adapter.py' else
                                    'src/core/' + edit['target'] if edit['target'].startswith('pure_') else
                                    'tests/pipeline_p' + source[-1] + '/' + edit['target'])
                    require(node['target'] == extra_target, 'ORDERED_ADAPTER_RECEIPT_TARGET ' + repr(key))
                    require(before == edit['anchor'] and node['limit'] == edit.get('replacement_limit', edit.get('limit', -1)),
                            'ORDERED_ADAPTER_RECEIPT_BYTES ' + repr(key))
                    root = edit['target'] == 'request_adapter.py' and before == 'ROOT = Path(__file__).resolve().parents[1]'
                    if root:
                        require(after.startswith('ROOT = Path(') and
                                edit['replacement'] == 'ROOT = Path(' + repr(str(ROOT)) + ')',
                                'ORDERED_ADAPTER_ROOT_BINDING ' + repr(key))
                    else:
                        require(after == edit['replacement'], 'ORDERED_ADAPTER_RECEIPT_BYTES ' + repr(key))
                row['adapter_inventory_nodes'] = [n['id'] for n in extra_nodes]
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
                    'ORIGINAL_ANCHOR_COLLISION ' + row.get('id', repr(successor)))
            locations[successor] = original


def inventory_evidence(bundle, candidate, translations, spec):
    """Preserve every H population, including receipts not executed until E1.

    This extends H's ordered DAG rather than re-declaring its recipes. Matrix
    translations supply successors for shared original anchors; other ordered
    nodes can be translated only by their frozen H key and node identity.
    """
    nodes = {n['id']: n for n in read(bundle / 'inventory/patch-receipts.json')}
    owners = read(bundle / 'inventory/key-owners.json')['keys']
    require(owners == spec['owners'], 'FROZEN_OWNER_MAP')
    proposed = translations.get('__inventory__', {})
    require(set(proposed) <= set(owners), 'INVENTORY_TRANSLATION_POPULATION')
    successors = {}
    for family, rows in (('W', spec['W']), ('A', spec['A'])):
        for row in rows:
            key = family + ':' + row['id']
            old = row.get('ordered_edits', row['edits'])
            new = translations.get(key, {}).get('edits', old)
            require(len(old) == len(new), 'PATCH_RECEIPT_COMPLETE ' + key)
            for before, after in zip(old, new):
                if before['target'] not in ('pure_waits.c', 'pure_accounting.c'):
                    continue
                identity = ('src/core/' + before['target'], before['anchor'])
                require(identity not in successors or successors[identity] == after['anchor'],
                        'INVENTORY_ANCHOR_MAPPING_AMBIGUOUS ' + key)
                successors[identity] = after['anchor']
    sources, evidence, lexical, bodies = {}, {}, {}, {}
    def function(revision, target, text, offset):
        identity = (revision, target)
        if identity not in bodies:
            bodies[identity] = [row for rows in definitions(text).values() for row in rows]
            lexical[identity] = executable_text(text)
        found = [row['name'] for row in bodies[identity] if row['body'] <= offset < row['end']]
        return found[0] if len(found) == 1 else None
    for key, owner in owners.items():
        ordered = owner['ordered_nodes']
        replacements = proposed.get(key)
        if replacements is not None:
            require(len(replacements) == len(ordered), 'INVENTORY_ORDERED_RECEIPT_COMPLETE ' + key)
        receipts = []
        for index, identifier in enumerate(ordered):
            require(identifier in nodes, 'INVENTORY_ORDERED_RECEIPT_MISSING ' + key)
            node = nodes[identifier]
            replacement = replacements[index] if replacements is not None else None
            if replacement is not None:
                require(replacement.get('original_node') == identifier and replacement['target'] == node['target'],
                        'INVENTORY_ORDERED_RECEIPT_IDENTITY ' + key)
            before = base64.b64decode(node['before']).decode()
            anchor = (replacement['anchor'] if replacement is not None else
                      successors.get((node['target'], before), before))
            receipt = dict(node=identifier, original_sha256=sha(canonical(node)), kind=node['kind'],
                           target=node['target'], original_anchor=sha(before.encode()),
                           candidate_anchor=sha(anchor.encode()))
            if node['kind'] == 'patch' and node['baseline_occurrences'] == 1:
                target = node['target']
                if target not in sources:
                    sources[target] = OA.show(candidate, target).decode()
                source = sources[target]
                require(source.count(anchor) == 1, 'INVENTORY_EXECUTABLE_ANCHOR_UNIQUE ' + key)
                offset = source.index(anchor)
                first = next((i for i, c in enumerate(anchor) if not c.isspace()), None)
                original_source = OA.show(OA.PIN, target).decode()
                original_offset = original_source.find(before)
                old_first = next((i for i, c in enumerate(before) if not c.isspace()), 0)
                # H also owns header/transport/string construction receipts;
                # retain those predicates rather than treating them as code.
                original_function = function(OA.PIN, target, original_source, original_offset)
                candidate_function = function(candidate, target, source, offset)
                original_code = lexical[(OA.PIN, target)]
                code = lexical[(candidate, target)]
                if target.endswith('.c') and original_function is not None and \
                        not original_code[original_offset+old_first].isspace():
                    require(first is not None and not code[offset+first].isspace(),
                            'INVENTORY_EXECUTABLE_ANCHOR ' + key)
                receipt.update(function=candidate_function, live=True)
            else:
                # Derived/normalised nodes and historical whole-file controls
                # keep their actual original predicate and ordered dependency.
                receipt['live'] = False
            receipts.append(receipt)
        milestone = ('W3b' if owner['population'] == 'P6.retained-WM' else
                     'A4b' if owner['population'] == 'P6.retained-AM' else owner['owner'])
        evidence[key] = dict(owner=owner['owner'], ordered_receipts=receipts,
                             build_stage=milestone, execution_stage='E1' if
                             owner['population'].startswith('P6.retained-') else owner['owner'])
    require(len(evidence) == len(owners), 'INVENTORY_OBLIGATION_POPULATION')
    return evidence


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


def equivalent(reference, candidate, label, *, statuses=True):
    if statuses:
        require(reference['built'] == candidate['built'], 'BUILD_CLASSIFICATION ' + label)
    if not reference['built']:
        return
    POLICY.witness_population(reference, candidate, label)
    if statuses:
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


def compare_recipe(key, original, frozen, measured, obligation, through, translation):
    # Only edit data comes from a translation. Owner/stage/applicability and
    # shared/pending flags never participate in this per-recipe landing rule.
    POLICY.owner_row(key, obligation, frozen, original, measured, through, equivalent)
    before, after = frozen.get('applied_receipts', []), measured.get('applied_receipts', [])
    require(len(before) == len(after), 'PATCH_RECEIPT_COMPLETE ' + key)
    for a, b in zip(before, after):
        require(a['order'] == b['order'] and a['original_identity'] == b['original_identity'],
                'PATCH_RECEIPT_ORDER ' + key)
    proposed = translation.get('edits')
    if proposed is not None:
        require(len(proposed) == len(after), 'PATCH_RECEIPT_COMPLETE ' + key)
        for edit, receipt in zip(proposed, after):
            require(edit['target'] == receipt['target'], 'PATCH_RECEIPT_TARGET ' + key)
            if not receipt.get('adapter'):
                require(sha(edit['anchor'].encode()) == receipt['candidate_anchor'],
                        'PATCH_RECEIPT_LOCATION ' + key)
    for route, cell in frozen.get('routes', {}).items():
        if cell['built']:
            for a, b in zip(before, after):
                function = a.get('function')
                if function and cell.get('function_coverage', {}).get(function, {}).get('executable_body_lines'):
                    require(measured['routes'][route].get('function_coverage', {}).get(b['function'], {}).get('executable_body_lines'),
                            'EXECUTABLE_PATCH_COVERAGE ' + key + '/' + route)


def compare(reference, measured, translations, *, g1=None, policy=None, through=None):
    POLICY.stage(through)
    require(g1 is not None and policy is not None, 'FROZEN_OWNER_POLICY_REQUIRED')
    require(set(reference['recipes']) == set(measured['recipes']), 'RECIPE_POPULATION')
    require(set(policy) == set(measured['recipes']) == set(g1['recipes']), 'IDENTITY_MAPPING_POPULATION')
    POLICY.pending_set(policy, g1['recipes'])
    POLICY.build_gaps(g1['recipes'])
    POLICY.retained_export(measured['retained_export'], through)
    old_ledger, new_ledger = g1['inventory_obligations'], measured['inventory_obligations']
    require(set(old_ledger) == set(new_ledger), 'INVENTORY_OBLIGATION_POPULATION')
    expected_builds = set()
    for key, old in old_ledger.items():
        new = new_ledger[key]
        require(all(old[field] == new.get(field) for field in ('owner', 'build_stage', 'execution_stage')),
                'FROZEN_INVENTORY_PREDICATE ' + key)
        before, after = old['ordered_receipts'], new['ordered_receipts']
        require(len(before) == len(after), 'INVENTORY_ORDERED_RECEIPT_COMPLETE ' + key)
        for a, b in zip(before, after):
            require(all(a[field] == b.get(field) for field in
                        ('node', 'original_sha256', 'kind', 'target', 'original_anchor')),
                    'INVENTORY_ORDERED_RECEIPT_IDENTITY ' + key)
        population = json.loads(key)[0]
        if population in ('P6.retained-WM', 'P6.retained-AM') and POLICY.due(old['build_stage'], through):
            expected_builds.add(key)
    builds = measured.get('retained_builds', {})
    require(set(builds) == expected_builds and all(c.get('built') is True and
            c.get('original_predicate') == 'build-only' and c.get('execution_stage') == 'E1' for c in builds.values()),
            'RETAINED_BUILD_POPULATION')
    reconcile_locations(list(measured['recipes'].values()))
    for key, old in reference['recipes'].items():
        compare_recipe(key, old, g1['recipes'][key], measured['recipes'][key], policy[key],
                       through, translations.get(key, {}))


def packet_inventory(p3):
    fixtures = {p.stem: read(p) for p in sorted((ROOT / 'contracts/pure-accounting-v1/scenarios').glob('*.json'))}
    packets = [(n, OA.packet(f)) for n, f in fixtures.items()]
    for pair in p3.CASES.feature_pairs():
        packets += [(f['id'], OA.packet(f)) for f in pair]
    return fixtures, packets


def inspect_shared(work, candidate, translations, wrows, packets, wshared, ashared, through='G1'):
    import w_reach as WR
    import a_reach as AR
    proofs = {}
    for family, filename in (('W', 'pure_waits.c'), ('A', 'pure_accounting.c')):
        source = OA.show(candidate, 'src/core/' + filename).decode()
        present = definitions(source)
        deleted, shared = set(), set()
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
    candidate_sources = {family: OA.show(args.candidate, 'src/core/pure_' + name + '.c').decode()
                         for family, name in (('W', 'waits'), ('A', 'accounting'))}
    if not freeze:
        POLICY.structure(candidate_sources, args.through)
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
            owners = read(args.bundle / 'inventory/key-owners.json')['keys']
            obligations = POLICY.bind([('W', r) for r in wrows] + [('A', r) for r in arows], owners)
            write(spec_path, dict(W=spec_w, A=arows, original_candidate=args.original_candidate,
                                 owners=owners, obligations=obligations, landing=LANDING,
                                 retirement=RETIRED, authorities=SHARED))
        else:
            spec = read(spec_path)
            wrows, arows = spec['W'], spec['A']
            p2 = OA.module(ROOT / 'tests/test_pipeline_p2.py', 'g1_check_p2')
            p3 = OA.module(ROOT / 'tests/test_pipeline_p3.py', 'g1_check_p3')
            shared_dir = work / 'w-shared';shared_dir.mkdir()
            shared = WR.W.build_shared(shared_dir, '1', 'w_reach.c')
            require(set(translations) <= set(spec['obligations']) | {'__claims__', '__inventory__'}, 'TRANSLATION_UNKNOWN_IDENTITY')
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
            cells = WR.measure(row, shared, p3, refs, args.out, clean_source=original_w)
            results[key] = dict(routes=cells, applied_receipts=receipts,
                                compiled_source_sha256=sha(path.read_bytes()))
            print('BOUNDARY_EXECUTED ' + key, flush=True)
        import boundary_work
        for key, receipt in boundary_work.measure(work / 'work-controls', OA.PIN if freeze else args.candidate,
                                                  wrows, translations).items():
            results[key]['work'] = receipt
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
        guard_row = next(r for r in arows if r['recipe'] == 'M71.thread-hits-as-waits')
        guard_source, _ = replay(guard_row,
            OA.show(OA.PIN if freeze else args.candidate, 'src/core/pure_accounting.c').decode(),
            translations.get('A:' + guard_row['id'], {}).get('edits'), target='pure_accounting.c')
        retained = C.retained_export(work / 'retained-export', OA.PIN if freeze else args.candidate,
                  guard_row, cshared, mutant_source=AR.statement_lines(guard_source))
        if not freeze:
            POLICY.retained_export(retained, args.through)
        heap_baseline = C.build(work / 'heap-original', OA.PIN, heap_fixture=True, external=False)
        clean_witnesses = set()
        for index, row in enumerate(arows):
            key = 'A:' + row['id']
            directory = work / ('A-' + str(index));directory.mkdir()
            if row['source'] == 'P6.local':
                continue
            u4 = row['scope'] == 'external'
            revision = (args.original_candidate if u4 else OA.PIN) if freeze else args.candidate
            original = OA.show(revision, 'src/core/pure_accounting.c').decode()
            changed, receipts = replay(row, original, translations.get(key, {}).get('edits'), target='pure_accounting.c')
            changed = AR.statement_lines(changed)
            ready = not freeze and POLICY.due(spec['obligations'][key]['owner'], args.through)
            routes = (('batch', 'external') if ready else ('external',)) if u4 else OA.ROUTES if freeze else AR.ROUTES
            measured = dict(routes={}, consumers={}, applied_receipts=receipts,
                            consumer_required=row.get('consumer_required', False))
            try:
                binary = OA.build(directory, candidate=revision, macro='1' if u4 or not freeze else '0',
                                  accounting=changed, reach=True, coverage=True, shared=None if u4 else ashared)
                measured['build_inventory'] = read(directory / 'build-inventory.json')
                measured['compiled_source_sha256'] = sha((directory / 'candidate-accounting.c').read_bytes())
            except RuntimeError as error:
                for route in routes:
                    measured['routes'][route] = dict(built=False, reached=False, killed=False, reason='build failure', diagnostic=str(error))
                results[key] = measured
                continue
            for route in routes:
                measured['routes'][route] = AR.route_measure(binary, route, packets, directory / route)
                if u4:
                    cell = measured['routes'][route]
                    cell.update(original_named_assertion=row['original_assertion'],
                                original_named_difference=cell['differences'] > 0 or
                                not cell['source_token_equal'] or not cell['input_unchanged'])
            if row['source'].startswith('P3') or row['source'] == 'G1.supplementary':
                fixture = p3.witness(dict(name=row['recipe'], witness=row['witness']), fixtures)
                consumer = C.build(directory / 'consumer', revision, changed,
                                   shared=None if row.get('heap_fixture') else cshared,
                                   coverage=True, external=not freeze,
                                   heap_fixture=row.get('heap_fixture', False), other_edits=row.get('other_edits', ()))
                for route in ('batch',) if freeze else ('batch', 'external'):
                    identity = (sha(p3.canonical(fixture).encode()), route)
                    if not row.get('heap_fixture') and identity not in clean_witnesses:
                        clean, _ = C.run(cshared / 'consumer', route, fixture, p3)
                        require(clean['exec'] == 'OK' and clean['result'] == p3.reference(fixture, refs)[2]
                                and all(clean['checks'].values()), 'CONSUMER_BASELINE ' + row['id'] + '/' + route)
                        clean_witnesses.add(identity)
                    measured['consumers'][route] = C.measure(consumer, route, fixture, row, p3, refs,
                                                           directory / ('consumer-' + route), oracle=heap_baseline)
                    cell = measured['consumers'][route]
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
        shutil.copytree(ROOT / 'contracts', native_tree / 'contracts')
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
        tree_id = subprocess.check_output(['git', 'rev-parse', args.candidate + '^{tree}'], cwd=ROOT, text=True).strip()
        spec = read(spec_path)
        ledger = inventory_evidence(args.bundle, args.candidate, translations, spec)
        import boundary_retained
        retained_builds = boundary_retained.build_pass(args.bundle, work / 'retained-builds', args.candidate,
            args.through, spec['owners'], {n['id']: n for n in read(args.bundle / 'inventory/patch-receipts.json')},
            translations) if not freeze else {}
        write(args.out / 'execution.json', dict(recipes=results, function_inspection=proofs,
              candidate=OA.revision(args.candidate), candidate_tree=tree_id, through=args.through,
              retained_export=retained, inventory_obligations=ledger, retained_builds=retained_builds,
              shared_builds=dict(W=dict(compiler=shared[0], flags=shared[1]),
                                A=read(ashared / 'build-inventory.json'))))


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
    for name in ('pure_waits.c', 'pure_accounting.c'):
        path = 'src/core/' + name
        require(OA.show(args.candidate, path) == OA.show(G1_CORE_PIN, path), 'FREEZE_UNCHANGED_M ' + name)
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
    import boundary_owner_controls as OWNER
    (tree / 'tests/pipeline_p6' / OWNER.FIXTURE).write_bytes((HERE / OWNER.FIXTURE).read_bytes())
    # Keep the original S runners when present. New auxiliary loaders needed
    # by G1 are frozen with the harness rather than imported from a later tree.
    for path in HERE.iterdir():
        target = tree / 'tests/pipeline_p6' / path.name
        if path.suffix in ('.py', '.c') and not target.exists():
            target.write_bytes(path.read_bytes())
    shutil.copytree(args.inventory, args.out / 'inventory')
    write(args.out / 'source-identities.json', hashes)
    write(args.out / 'toolchain.json', toolchain())
    write(args.out / 'assertion-identities.json', {path: digest for path, digest in hashes.items()
          if path.startswith('contracts/') or path in ('tests/test_pipeline_p2.py', 'tests/test_pipeline_p3.py',
          'tests/pipeline_p6/mutants.py', 'tests/pipeline_p6/cases.py')})
    reference = args.out / 'reference';reference.mkdir()
    # S references and G1 measurements serve different purposes. The former
    # pin fault meaning; the latter pin every pre-owner success and gap.
    g1 = args.out / 'g1';g1.mkdir()
    # Once the original S inventory is atomically published, both complete
    # executions are independent. They keep separate processes, work trees,
    # profiles and outputs. Both consume only the original S inventory.
    with ThreadPoolExecutor(max_workers=2) as pool:
        original_run = pool.submit(execute, args.out, reference, OA.PIN,
                                   role='freeze', original_candidate=OA.revision(args.candidate))
        while not (args.out / 'spec.json').is_file():
            if original_run.done():
                original_run.result()
                raise AssertionError('FREEZE_ORIGINAL_SPEC_REQUIRED')
            time.sleep(0.05)
        candidate_run = pool.submit(execute, args.out, g1, OA.revision(args.candidate),
                                    role='g1', through='G1')
        original_run.result()
        candidate_run.result()
    spec = read(args.out / 'spec.json')
    original = read(reference / 'execution.json')
    measured = read(g1 / 'execution.json')
    compare(original, measured, {}, g1=measured, policy=spec['obligations'], through='G1')
    owner = OWNER.owner_fixture(sys.modules[__name__], tree / 'tests/pipeline_p6')
    write(args.out / 'owner-stage-provenance.json', owner['provenance'])
    clean = OWNER.clean_consumers(sys.modules[__name__], spec)
    write(args.out / 'clean-consumers.json', clean)
    audit = OWNER.satisfiability(sys.modules[__name__], spec, original, measured, owner['recipes'], clean)
    write(args.out / 'owner-satisfiability.json', audit)
    write(args.out / 'u4-ledger.json', u4_receipts(spec, measured))
    digest = seal(args.out)
    print(f'BOUNDARY_FREEZE PASS path={args.out} sha256={digest}', flush=True)


def check(args):
    POLICY.stage(args.through)
    require(args.reference is not None, 'CHECK_REFERENCE_ALL_REQUIRED')
    reference_output(args.reference, args.out)
    digest = validate_bundle(args.reference)
    require(read(args.reference / 'toolchain.json') == toolchain(), 'FROZEN_TOOLCHAIN_IDENTITY')
    for name in ('boundary_gate.py', 'boundary_source.py', 'boundary_policy.py', 'boundary_retained.py',
                 'boundary_work.py', 'boundary_owner_controls.py', 'boundary_owner_w1a.json.xz'):
        require(sha((HERE / name).read_bytes()) ==
                sha((args.reference / 'tree/tests/pipeline_p6' / name).read_bytes()), 'FROZEN_VERIFIER_IDENTITY ' + name)
    spec = read(args.reference / 'spec.json')
    frozen_reference_binding(spec, args.reference)
    require(args.all, 'CHECK_REFERENCE_ALL_REQUIRED')
    g1 = read(args.reference / 'g1/execution.json')
    require(read(args.reference / 'u4-ledger.json') == u4_receipts(spec, g1), 'U4_ORIGINAL_M_RECEIPT')
    translations = read(args.translations) if args.translations else {}
    execute(args.reference, args.out, OA.revision(args.candidate), role='check', translations=args.translations,
            original_candidate=read(args.reference / 'spec.json')['original_candidate'], through=args.through)
    reference = read(args.reference / 'reference/execution.json')
    measured = read(args.out / 'execution.json')
    spec = read(args.reference / 'spec.json')
    g1 = read(args.reference / 'g1/execution.json')
    require(measured['candidate'] == OA.revision(args.candidate) and measured['through'] == args.through,
            'CANDIDATE_STAGE_BINDING')
    compare(reference, measured, translations, g1=g1, policy=spec['obligations'], through=args.through)
    if args.controls:
        started = time.monotonic()
        import boundary_owner_controls as OWNER
        owner = OWNER.owner_fixture(sys.modules[__name__], args.reference / 'tree/tests/pipeline_p6')
        require(read(args.reference / 'owner-stage-provenance.json') == owner['provenance'],
                'OWNER_FIXTURE_PROVENANCE')
        clean = read(args.reference / 'clean-consumers.json')
        audit = OWNER.satisfiability(sys.modules[__name__], spec, reference, g1, owner['recipes'], clean)
        require(audit == read(args.reference / 'owner-satisfiability.json'), 'SATISFIABILITY_REPORT_PARITY')
        write(args.out / 'owner-satisfiability.json', audit)
        OWNER.controls(sys.modules[__name__], spec, reference, g1, owner['recipes'], clean, audit)
        relocated_reference_control(args)
        u4_controls(spec, g1)
        controls(reference, measured, translations, g1=g1, policy=spec['obligations'], through=args.through)
        sources = {family: OA.show(spec['original_candidate'], 'src/core/pure_' + name + '.c').decode()
                   for family, name in (('W', 'waits'), ('A', 'accounting'))}
        POLICY.controls(spec['obligations'], g1['recipes'], sources)
        execute(args.reference, args.out, OA.revision(args.candidate), role='controls',
                translations=args.translations, through=args.through)
        # A qualification must not silently omit the supplementary A3a
        # population. These receipts are a prerequisite even before any heap
        # duplicate is retired by a later slice.
        for name in ('heap-retain-expired', 'heap-reverse-priority', 'multiplicity-decrement'):
            key = 'A:G1.supplementary:' + name
            require(key in reference['recipes'] and key in measured['recipes'],
                    'SUPPLEMENTARY_CONTROL_RECEIPT_REQUIRED ' + name)
        print(f'BOUNDARY_CONTROLS_ELAPSED seconds={time.monotonic()-started:.3f}', flush=True)
    require(validate_bundle(args.reference) == digest, 'FROZEN_REFERENCE_CHANGED')
    print(f'BOUNDARY_CHECK PASS reference_sha256={digest} recipes={len(measured["recipes"])}', flush=True)


def frozen_reference_binding(spec, reference):
    """Bind replayed request-module imports to the validated reference tree."""
    expected = 'ROOT = Path(' + repr(str((reference / 'tree').resolve())) + ')'
    bindings = 0
    for family in ('W', 'A'):
        for row in spec[family]:
            for field in ('ordered_edits', 'other_edits'):
                for edit in row.get(field, ()):
                    if (edit['target'] == 'request_adapter.py' and
                            edit['anchor'] == 'ROOT = Path(__file__).resolve().parents[1]'):
                        bindings += 1
                        require(edit['replacement'] == expected, 'FROZEN_REFERENCE_RELOCATED')
    require(bindings > 0, 'FROZEN_REFERENCE_RELOCATED')


def relocated_reference_control(args):
    """A byte-identical relocated bundle must fail before worker dispatch."""
    frozen_reference_binding(read(args.reference / 'spec.json'), args.reference)
    print('BOUNDARY_CONTROL PASS name=relocated-reference-original-positive', flush=True)
    with tempfile.TemporaryDirectory(prefix='pgwt-g1-relocated-reference-') as name:
        directory = Path(name)
        relocated = directory / 'reference'
        shutil.copytree(args.reference, relocated)
        digest = validate_bundle(relocated)
        require(digest == validate_bundle(args.reference), 'CONTROL_RELOCATED_BUNDLE_DIGEST')
        print('BOUNDARY_CONTROL PASS name=relocated-reference-copy-valid sha256=' + digest, flush=True)
        copied = copy.copy(args)
        copied.reference, copied.out = relocated, directory / 'check'
        copied.all, copied.controls = True, False
        executed = []
        original_execute = globals()['execute']
        def unexpected_execution(*unused_args, **unused_kwargs):
            executed.append(True)
            raise AssertionError('BOUNDARY_CONTROL_SURVIVED relocated-reference-original-present')
        try:
            # A dispatch sentinel makes guard removal fail promptly, before
            # an expensive recipe run, and proves rejection precedes dispatch.
            globals()['execute'] = unexpected_execution
            try:
                check(copied)
            except AssertionError as error:
                if executed:
                    raise
                require(str(error) == 'FROZEN_REFERENCE_RELOCATED',
                        'CONTROL_UNRELATED relocated-reference-original-present: ' + str(error))
                print('BOUNDARY_CONTROL RED name=relocated-reference-original-present '
                      'assertion=FROZEN_REFERENCE_RELOCATED BOUNDARY_EXECUTED=0', flush=True)
            else:
                raise AssertionError('BOUNDARY_CONTROL_SURVIVED relocated-reference-original-present')
        finally:
            globals()['execute'] = original_execute


def u4_receipts(spec, g1):
    rows = reconcile_u4(spec['owners'], spec['obligations'])
    result = {}
    recipes = {row['id']: row for row in spec['A'] if row['source'] == 'U4.external'}
    for key, row in rows.items():
        original = row['original_external_recipe']
        captured = recipes.get(original['id'], {})
        require(all(original[field] == captured.get(field) for field in
                    ('ordered_edits', 'capture_baseline', 'capture_baseline_sha256',
                     'applied_sha256', 'witness', 'original_assertion')), 'U4_ORIGINAL_RECIPE')
        result[key] = dict(owner=row['owner'], matrix_key=row['matrix_key'],
            original_M_external_receipt=g1['recipes'][row['matrix_key']]['routes']['external'])
    return result


def u4_controls(spec, g1):
    for name in ('missing', 'extra', 'different-owner', 'policy-owner', 'policy-missing', 'policy-extra'):
        changed = copy.deepcopy(spec)
        rows = reconcile_u4(changed['owners'], changed['obligations'])
        key, row = next(iter(rows.items()))
        if name == 'missing':
            del changed['owners'][key]
        elif name == 'extra':
            changed['owners'][key + '-extra'] = row
        elif name == 'different-owner':
            changed['owners'][key]['owner'] = 'A4b'
        elif name == 'policy-owner':
            changed['obligations'][row['matrix_key']]['owner'] = 'A4b'
        elif name == 'policy-missing':
            del changed['obligations'][row['matrix_key']]
        else:
            changed['obligations'][row['matrix_key'] + '-extra'] = changed['obligations'][row['matrix_key']]
        try:
            u4_receipts(changed, g1)
        except AssertionError as error:
            require(str(error) == 'U4_LEDGER_POLICY', 'CONTROL_UNRELATED U4-' + name + ': ' + str(error))
            print('BOUNDARY_CONTROL RED name=U4-ledger-' + name + ' assertion=U4_LEDGER_POLICY', flush=True)
        else:
            raise AssertionError('BOUNDARY_CONTROL_SURVIVED U4-' + name)
    require(len(u4_receipts(spec, g1)) == 5, 'U4_LEDGER_POLICY')
    print('BOUNDARY_CONTROL PASS name=U4-ledger-policy-positive', flush=True)


def controls(reference, measured, translations, *, g1, policy, through):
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
        red('reference-output-overlap', 'REFERENCE_OUTPUT_OVERLAP',
            lambda: reference_output(directory, directory / 'candidate-output'))
        reference_output(directory, directory.with_name(directory.name + '-candidate-output'))
        print('BOUNDARY_CONTROL PASS name=reference-output-isolation-positive', flush=True)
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
        red(name, assertion, lambda: compare(reference, changed, translations, g1=g1, policy=policy, through=through))
    # Coverage is deliberately outside semantic receipt parity. Remove it
    # from a real measured route that the frozen recipe proves executable,
    # so only compare_recipe's production coverage guard can reject it.
    coverage_key, coverage_route = next(
        (key, route)
        for key, row in g1['recipes'].items()
        for route, cell in row.get('routes', {}).items()
        if cell.get('built') and any(
            node.get('function') and cell.get('function_coverage', {}).get(
                node['function'], {}).get('executable_body_lines')
            for node in row.get('applied_receipts', [])))
    original = reference['recipes'][coverage_key]
    frozen = g1['recipes'][coverage_key]
    candidate = measured['recipes'][coverage_key]
    obligation = policy[coverage_key]
    translation = translations.get(coverage_key, {})
    compare_recipe(coverage_key, original, frozen, candidate, obligation, through, translation)
    print('BOUNDARY_CONTROL PASS name=executable-patch-coverage-positive', flush=True)
    uncovered = copy.deepcopy(candidate)
    uncovered['routes'][coverage_route]['function_coverage'] = {}
    red('anchor-in-uncalled-function', 'EXECUTABLE_PATCH_COVERAGE', lambda:
        compare_recipe(coverage_key, original, frozen, uncovered, obligation, through, translation))
    for owner in ('A3a', 'A3b'):
        target = next(k for k, v in policy.items() if v['owner'] == owner and v['semantic'] and
                      g1['recipes'][k].get('consumers', {}).get('batch', {}).get('killed') and
                      not g1['recipes'][k]['consumers']['external'].get('killed'))
        original, frozen = reference['recipes'][target], g1['recipes'][target]
        for metadata in ({}, {'shared': False}):
            red('R7-candidate-shared-bypass-' + owner + '-' + str(bool(metadata)), 'OWNER_EXTERNAL_KILL',
                lambda metadata=metadata: compare_recipe(target, original, frozen, frozen, policy[target], owner, metadata))
        repaired = copy.deepcopy(frozen)
        for group in ('consumers', 'routes'):
            repaired[group]['external'] = copy.deepcopy(repaired[group]['batch'])
        compare_recipe(target, original, frozen, repaired, policy[target], owner, {'shared': False})
        print('BOUNDARY_CONTROL PASS name=R7-' + owner + '-positive', flush=True)
    transitions = [(key, owner, 'R' + str(index), 'OWNER_EXTERNAL_KILL')
                   for index, (key, owner) in enumerate(POLICY.PENDING.items(), 1)]
    transitions += [('A:P3.contract:M48.' + suffix, 'A2a', 'R8-' + suffix, 'OWNER_BUILD')
                    for suffix in ('first', 'last')]
    for target, owner, name, assertion in transitions:
        original, frozen = reference['recipes'][target], g1['recipes'][target]
        red(name + '-landing-rule', assertion,
            lambda: compare_recipe(target, original, frozen, frozen, policy[target], owner, {'shared': False}))
        # A repaired receipt reproduces the actual S mutation, including its
        # original named kill. Historical G1 failures are not expected output
        # after their owner. Structure/coverage are independently gated.
        repaired = copy.deepcopy(original)
        for group in ('routes', 'consumers'):
            repaired[group]['external'] = copy.deepcopy(repaired[group]['batch'])
        compare_recipe(target, original, frozen, repaired, policy[target], owner, {'shared': False})
        print('BOUNDARY_CONTROL PASS name=' + name + '-landing-rule-positive', flush=True)
    for name, assertion, mutate in (
        ('R5-missing-witness', 'WITNESS_POPULATION',
         lambda r: r['routes']['batch']['per_witness'].pop()),
        ('R5-missing-ordered-edit', 'PATCH_RECEIPT_COMPLETE',
         lambda r: r['applied_receipts'].pop()),
    ):
        changed = copy.deepcopy(measured)
        mutate(changed['recipes'][key])
        red(name, assertion, lambda: compare(reference, changed, translations, g1=g1, policy=policy, through=through))
    changed = copy.deepcopy(measured)
    changed['inventory_obligations'].pop(next(iter(changed['inventory_obligations'])))
    red('missing-additional-inventory-key', 'INVENTORY_OBLIGATION_POPULATION',
        lambda: compare(reference, changed, translations, g1=g1, policy=policy, through=through))
    print('BOUNDARY_CONTROL PASS name=R5-witness-and-ordered-edit-positive', flush=True)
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
        lambda: compare(reference, changed, translations, g1=g1, policy=policy, through=through))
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
    originals = {}
    for key, row in measured['recipes'].items():
        for node in row.get('applied_receipts', []):
            if not node.get('adapter'):
                originals.setdefault((node['target'], node['original_anchor']), set()).add(key)
    require(any(len(keys) > 1 for keys in originals.values()), 'LEGITIMATE_SHARED_ANCHOR_FROZEN_INVENTORY')
    reconcile_locations(list(measured['recipes'].values()))
    print('BOUNDARY_CONTROL PASS name=actual-frozen-shared-anchor-positive', flush=True)


def runtime_controls(args, W, consumer):
    with tempfile.TemporaryDirectory(prefix='pgwt-g1-controls-') as name:
        directory = Path(name)
        candidate_tree = directory / 'candidate-tree'
        extract(args.candidate, candidate_tree, prefixes=('src/core/',))
        W.CORE = candidate_tree / 'src/core'
        W.retained_controls(directory, ['unset', '0', '1'])
        OA.retained_controls(directory, ['unset', '0', '1'], candidate=args.candidate)
        OA.controls(directory, candidate=args.candidate)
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
        require_shared(text, bodies, ['f'], [], set())
        print('BOUNDARY_CONTROL PASS name=external-authority-body-coverage-positive', flush=True)
        try:
            require_shared(text, bodies, ['successor'], [], set())
        except AssertionError as error:
            require(str(error).startswith('EXTERNAL_AUTHORITY_COVERAGE'), 'CONTROL_UNRELATED dead-successor')
            print('BOUNDARY_CONTROL RED name=uncalled-successor-authority '
                  'built=1 reached=0 assertion=EXTERNAL_AUTHORITY_COVERAGE', flush=True)
        else:
            raise AssertionError('BOUNDARY_CONTROL_SURVIVED uncalled-successor-authority')
        same_line = 'int f(void) { return 1; } int successor(void) { return 7; }\n'
        same_coverage = function_coverage(same_line, {1: 1})
        try:
            require_shared(same_line, same_coverage, ['successor'], [], set())
        except AssertionError as error:
            require(str(error).startswith('EXTERNAL_AUTHORITY_COVERAGE'), 'CONTROL_UNRELATED same-line-authority')
            print('BOUNDARY_CONTROL RED name=uncalled-authority-on-wrapper-line '
                  'assertion=EXTERNAL_AUTHORITY_COVERAGE', flush=True)
        else:
            raise AssertionError('BOUNDARY_CONTROL_SURVIVED same-line-authority')
        spec = read(args.bundle / 'spec.json')
        import boundary_owner_controls as OWNER
        OWNER.executed_work(sys.modules[__name__], args, spec, directory)
        # Build the actual pending faults in temporary renamed-duplicate
        # fixtures. Passing old-name absence checks alone cannot discharge
        # either owner: the external consumer still has to observe the fault.
        import a_reach as AR
        p3 = OA.module(ROOT / 'tests/test_pipeline_p3.py', 'g1_owner_controls')
        fixtures = {p.stem: read(p) for p in (ROOT / 'contracts/pure-accounting-v1/scenarios').glob('*.json')}
        baseline = OA.show(spec['original_candidate'], 'src/core/pure_accounting.c').decode()
        frozen = read(args.bundle / 'g1/execution.json')['recipes']
        guard_row = next(r for r in spec['A'] if r['recipe'] == 'M71.thread-hits-as-waits')
        guard_shared = directory / 'export-shared'
        consumer.build(guard_shared, spec['original_candidate'], coverage=True)
        export = consumer.retained_export(directory / 'unguarded-export', spec['original_candidate'],
                                          guard_row, guard_shared)
        try:
            POLICY.retained_export(export, 'A1c')
        except AssertionError as error:
            require(str(error) == 'A1C_RETAINED_EXPORT', 'CONTROL_UNRELATED retained-export')
            print('BOUNDARY_CONTROL RED name=A1c-real-retained-multi-count assertion=A1C_RETAINED_EXPORT', flush=True)
        else:
            raise AssertionError('BOUNDARY_CONTROL_SURVIVED retained-export')
        anchor = '    int rc=observation(&p,PGWT_WAITS_UPSERT,o);'
        require(baseline.count(anchor) == 1, 'RETAINED_EXPORT_GUARD_FIXTURE_ANCHOR')
        guarded = baseline.replace(anchor, anchor + '\n    if (!rc && p.counts.n>1) rc=-4;', 1)
        export = consumer.retained_export(directory / 'guarded-export', spec['original_candidate'],
                                          guard_row, guard_shared, source=guarded)
        POLICY.retained_export(export, 'A1c')
        print('BOUNDARY_CONTROL PASS name=A1c-real-retained-multi-count-positive', flush=True)
        for number, (key, owner) in enumerate(POLICY.PENDING.items(), 1):
            row = next(r for r in spec['A'] if 'A:' + r['id'] == key)
            changed, _ = replay(row, baseline, target='pure_accounting.c')
            for name in RETIRED[owner].split():
                changed = re.sub(r'\b' + name + r'\b', name + '_g1_renamed', changed)
            changed = AR.statement_lines(changed)
            root = directory / ('R' + str(number))
            binary = consumer.build(root, spec['original_candidate'], changed, coverage=True,
                                    other_edits=row.get('other_edits', ()))
            names = {line.split()[-1].removeprefix('_') for line in
                     subprocess.check_output(['nm', str(root / 'accounting.o')], text=True).splitlines() if line.split()}
            require_shared(changed, {}, [], RETIRED[owner].split(), names)
            fixture = p3.witness(dict(name=row['recipe'], witness=row['witness']), fixtures)
            cells = {route: consumer.measure(binary, route, fixture, row, p3, p3.references(), root / route)
                     for route in ('batch', 'external')}
            require(cells['batch']['killed'] and all(c['execution_ok'] for c in cells.values()),
                    'OWNER_CONTROL_BASELINE ' + key)
            try:
                POLICY.consumer_gate(key, owner, frozen[key]['consumers'], cells, owner)
            except AssertionError as error:
                require(str(error).startswith('OWNER_EXTERNAL_KILL'), 'CONTROL_UNRELATED ' + str(error))
                print(f'BOUNDARY_CONTROL RED name=R{number}-compiled-renamed-duplicate '
                      f'built=1 execution_ok=1 reached={int(cells["external"]["reached"])} '
                      f'assertion={error}', flush=True)
            else:
                raise AssertionError('BOUNDARY_CONTROL_SURVIVED compiled-renamed-duplicate ' + key)
            cells['external'] = copy.deepcopy(cells['batch'])
            POLICY.consumer_gate(key, owner, frozen[key]['consumers'], cells, owner)
            print(f'BOUNDARY_CONTROL PASS name=R{number}-compiled-renamed-duplicate-positive', flush=True)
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
    parser.add_argument('--through',
                        help='trusted dispatch slice; require every authority/deletion through this slice')
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--_worker', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--bundle', type=Path, help=argparse.SUPPRESS)
    parser.add_argument('--role', choices=('freeze', 'g1', 'check', 'controls'), help=argparse.SUPPRESS)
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
