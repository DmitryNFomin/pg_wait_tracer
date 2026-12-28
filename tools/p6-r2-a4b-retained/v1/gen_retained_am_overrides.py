#!/usr/bin/env python3
"""Derive retained-AM inventory overrides by replaying a committed applicator.

No override text is supplied by this program. Candidate builds run with their
real helpers and warning guards; this is a scratch preparation tool, not a gate
or a source-equivalence checker. All candidate inputs come from git objects.
Run with python -B; ROOT is a read-only frozen boundary bundle.
"""
import argparse
import ast
import base64
import copy
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

sys.dont_write_bytecode = True
CONTRACT = 'tests/pipeline_p6/contract_mutants.py'
TRANSLATIONS = 'tests/pipeline_p6/boundary_translations.json'
POPULATION = 'P6.retained-AM'
SUPPORTED = {'src/core/' + name for name in
             ('pure_accounting.c', 'pure_waits.c', 'pure_stream.c')}


class Refusal(RuntimeError):
    pass


def require(condition, key, rule, detail=''):
    if not condition:
        raise Refusal(f'{key}: {rule}' + (f': {detail}' if detail else ''))


def git(repo, *args):
    """Accept a work tree or a bare/.git directory, never ambient git state."""
    repo = Path(repo).resolve()
    command = (['git', '-C', str(repo)] if (repo / '.git').exists() else
               ['git', '--git-dir=' + str(repo)])
    env = dict(os.environ)
    for name in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR',
                 'GIT_OBJECT_DIRECTORY', 'GIT_ALTERNATE_OBJECT_DIRECTORIES'):
        env.pop(name, None)
    return subprocess.check_output(command + list(args), env=env)


def load_json(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise Refusal(f'{key}: DUPLICATE_JSON_KEY')
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)


def dump(value):
    value = dict(value)
    if '__inventory__' in value:
        value['__inventory__'] = dict(sorted(value['__inventory__'].items()))
    return (json.dumps(value, indent=2) + '\n').encode()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def applicator(text):
    """Extract the nested function intact, as frozen boundary_retained does.

    Locate the actual source edit by its AST operands, not a shifted line
    number. Refuse an unfamiliar applicator instead of recording other string
    construction, ports or generated_c's later normalization.
    """
    program = ast.parse(text)
    outer, = [n for n in program.body if isinstance(n, ast.FunctionDef)
              and n.name == 'accounting_suite']
    function, = [n for n in ast.walk(outer) if isinstance(n, ast.FunctionDef)
                 and n.name == 'mutate']
    calls = [n for n in ast.walk(function) if isinstance(n, ast.Call)
             and isinstance(n.func, ast.Attribute) and n.func.attr == 'replace'
             and isinstance(n.func.value, ast.Name) and n.func.value.id == 'source'
             and len(n.args) >= 2 and isinstance(n.args[0], ast.Name)
             and n.args[0].id == 'anchor' and isinstance(n.args[1], ast.Name)
             and n.args[1].id == 'replacement']
    require(len(calls) == 1, '<applicator>', 'SOURCE_REPLACE_SITE_UNIQUE', str(len(calls)))
    return copy.deepcopy(function), calls[0].lineno


def successors(spec, translations):
    """The same matrix-anchor relation used by boundary_gate.inventory_evidence."""
    result = {}
    for family in ('W', 'A'):
        for row in spec[family]:
            key = family + ':' + row['id']
            old = row.get('ordered_edits', row['edits'])
            new = translations.get(key, {}).get('edits', old)
            require(len(old) == len(new), key, 'PATCH_RECEIPT_COMPLETE')
            for before, after in zip(old, new):
                if before['target'] not in ('pure_waits.c', 'pure_accounting.c'):
                    continue
                identity = ('src/core/' + before['target'], before['anchor'])
                require(identity not in result or result[identity] == after['anchor'],
                        key, 'INVENTORY_ANCHOR_MAPPING_AMBIGUOUS')
                result[identity] = after['anchor']
    return result


def replay(namespace, function, line, tree, work, keys, definitions, hook):
    exec(compile(ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[])),
                 str(tree / CONTRACT), 'exec'), namespace)
    mutate = namespace['mutate']
    for number, (key, owner) in enumerate(sorted(keys.items())):
        name = owner['suite'].split('/', 1)[1]
        require(name in definitions, key, 'RETAINED_BUILD_IDENTITY', name)
        directory = work / ('AM-' + str(number))
        calls = []

        class Source(str):
            def __new__(cls, text, target):
                value = super().__new__(cls, text)
                value.target = target
                return value

            def __add__(self, value):
                return Source(str(self) + str(value), self.target)

            def __radd__(self, value):
                return Source(str(value) + str(self), self.target)

            def replace(self, before, after, count=-1):
                caller = sys._getframe(1)
                if (caller.f_code is mutate.__code__ and caller.f_lineno == line
                        and caller.f_locals['target'].is_relative_to(directory)):
                    calls.append((self.target, before, after, count))
                return Source(str(self).replace(before, after, count), self.target)

        original_read = Path.read_text

        def read(path, *args, **kwargs):
            text = original_read(path, *args, **kwargs)
            # Preserve the input origin even for the request adapter template:
            # mutate reads test_pipeline_p3.py outside destination, then writes
            # request_adapter.py inside it. Frozen receipts name that origin.
            # The caller/target test above admits only edits to mutant files.
            return Source(text, path.name)

        try:
            Path.read_text = read
            binary = mutate(directory, definitions[name], None)
            require(Path(binary).is_file(), key, 'CANDIDATE_BUILD_MISSING')
        except Refusal:
            raise
        except Exception as error:
            raise Refusal(f'{key}: CANDIDATE_MUTATE_RAISED: {error}') from error
        finally:
            Path.read_text = original_read
            if directory.exists():
                shutil.rmtree(directory)
        if hook:
            calls = hook('calls', key=key, calls=calls)
        yield key, owner, calls


def derive(args, *, test_hook=None):
    """Return validated output bytes and report, with no published output.

    test_hook is an explicit Python-only refusal-control seam: 'calls' may
    return a corrupted recorded list and 'source' may return a scratch source
    copy. It is never enabled by CLI/environment and cannot change final text.
    """
    root = Path(args.root).resolve()
    revision = args.rev
    # Resolve once using git show, so every later show/archive uses one commit.
    revision = git(args.repo, 'show', '-s', '--format=%H', revision + '^{commit}').decode().strip()
    original = git(args.repo, 'show', revision + ':' + TRANSLATIONS)
    baseline = load_json(original)
    require(dump(baseline) == original, '<translations>', 'REV_SERIALIZATION_BYTE_IDENTITY')
    start = load_json(Path(args.existing).read_bytes()) if args.existing else baseline
    spec = load_json((root / 'spec.json').read_bytes())
    owners = load_json((root / 'inventory/key-owners.json').read_bytes())['keys']
    require(owners == spec['owners'], '<bundle>', 'FROZEN_OWNER_MAP')
    inventory = load_json((root / 'inventory/patch-receipts.json').read_bytes())
    nodes = {n['id']: n for n in inventory}
    require(len(nodes) == len(inventory), '<bundle>', 'FROZEN_NODE_IDS_UNIQUE')
    keys = {k: v for k, v in owners.items() if v['population'] == POPULATION}
    require(len(keys) == 169, '<bundle>', 'RETAINED_BUILD_POPULATION', str(len(keys)))
    require(set(start.get('__inventory__', {})) <= set(owners),
            '<translations>', 'INVENTORY_TRANSLATION_POPULATION')
    matrix = successors(spec, start)
    _, frozen_line = applicator((root / 'tree' / CONTRACT).read_text())
    site = [CONTRACT, frozen_line, 'replace']
    sources = {}
    generated, rows = {}, []
    # Keep compiler intermediates beside the requested scratch output; clean
    # them on both success and refusal. No source comes from the working tree.
    with tempfile.TemporaryDirectory(prefix='retained-am-', dir=Path(args.out).resolve().parent) as temp:
        work = Path(temp)
        tree = work / 'tree'
        tree.mkdir()
        archive = git(args.repo, 'archive', revision, 'src/core',
                      'tests/test_pipeline_p3.py', 'tests/pipeline_modes.py',
                      'tests/pipeline_p3', 'tests/pipeline_p6', 'tests/pure_stream')
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            # Only regular files/directories from the pinned tree are needed.
            for member in tar.getmembers():
                path = Path(member.name)
                require(not path.is_absolute() and '..' not in path.parts
                        and (member.isfile() or member.isdir()),
                        '<archive>', 'REGULAR_REPOSITORY_PATH', member.name)
            tar.extractall(tree)
        sys.path.insert(0, str(tree / 'tests'))
        try:
            p3 = module(tree / 'tests/test_pipeline_p3.py', 'candidate_p3')
            contract = module(tree / CONTRACT, 'candidate_contract')
            contract.ROOT = tree
            manifest = module(tree / 'tests/pipeline_p3/mutants.py', 'candidate_manifest')
            definitions = {d['name']: d for d in manifest.MUTANTS}
            require(len(definitions) == len(manifest.MUTANTS), '<manifest>', 'UNIQUE_SUITE_NAMES')
            function, line = applicator((tree / CONTRACT).read_text())
            namespace = dict(vars(contract), p3=p3, compiler=os.environ.get('CC') or 'clang')
            for key, owner, calls in replay(namespace, function, line, tree, work,
                                             keys, definitions, test_hook):
                ordered = [nodes[i] for i in owner['ordered_nodes']]
                paired = [n for n in ordered if n['site'] == site]
                require(len(calls) == len(paired), key, 'RECORDED_CALL_COUNT',
                        f'recorded={len(calls)} paired={len(paired)}')
                entries = {n['id']: dict(target=n['target'],
                           anchor=base64.b64decode(n['before'], validate=True).decode(),
                           replacement=base64.b64decode(n['after'], validate=True).decode(),
                           original_node=n['id'], replacement_limit=n.get('limit', -1)) for n in ordered}
                changed, anchors, replacement_only, targets = [], 0, 0, set()
                identities, anchor_map = set(), {}
                for node, (target, before, after, limit) in zip(paired, calls):
                    require(target == Path(node['target']).name, key, 'RECORDED_TARGET',
                            f'node={node["id"]} recorded={target} frozen={node["target"]}')
                    require(limit == node.get('limit', -1), key, 'RECORDED_LIMIT',
                            f'node={node["id"]} recorded={limit} frozen={node.get("limit", -1)}')
                    entry = entries[node['id']]
                    old_before, old_after = entry['anchor'], entry['replacement']
                    entry.update(anchor=before, replacement=after)
                    if (before, after) == (old_before, old_after):
                        continue
                    require(node['target'] in SUPPORTED, key, 'UNSUPPORTED_CHANGED_TARGET', node['target'])
                    identity = (target, old_before, old_after, limit)
                    require(identity not in identities, key, 'CHANGED_NODE_IDENTITY_COLLISION', str(node['id']))
                    identities.add(identity)
                    anchor_id = (target, old_before)
                    require(anchor_id not in anchor_map or anchor_map[anchor_id] == before,
                            key, 'CHANGED_ANCHOR_AMBIGUOUS', str(node['id']))
                    anchor_map[anchor_id] = before
                    if before != old_before:
                        anchors += 1
                        if node['kind'] == 'patch' and node['baseline_occurrences'] == 1:
                            path = node['target']
                            if path not in sources:
                                sources[path] = git(args.repo, 'show', revision + ':' + path).decode()
                            source = sources[path]
                            if test_hook:
                                source = test_hook('source', key=key, node=node, anchor=before, source=source)
                            require(source.count(before) == 1, key, 'CHANGED_LIVE_ANCHOR_UNIQUE',
                                    f'node={node["id"]} target={path} occurrences={source.count(before)}')
                        successor = matrix.get((node['target'], old_before))
                        require(successor is None or before == successor, key,
                                'MATRIX_SUCCESSOR_MISMATCH', str(node['id']))
                    else:
                        replacement_only += 1
                    changed.append(node['id'])
                    targets.add(node['target'])
                if changed:
                    generated[key] = [entries[i] for i in owner['ordered_nodes']]
                rows.append(dict(key=key, ordered_nodes=len(ordered), paired_nodes=len(paired),
                                 changed_nodes=len(changed), anchor_changes=anchors,
                                 replacement_only_changes=replacement_only, targets=','.join(sorted(targets))))
                print(f'GENERATED {key} paired={len(paired)} changed={len(changed)}', flush=True)
        finally:
            sys.path.pop(0)
    for key in sorted(keys):
        existing = start.get('__inventory__', {})
        if key in existing:
            require(key in generated and existing[key] == generated[key], key,
                    'EXISTING_AM_ENTRY_NOT_REPRODUCIBLE')
    result = copy.deepcopy(start)
    result.setdefault('__inventory__', {}).update(generated)
    fields = ('key', 'ordered_nodes', 'paired_nodes', 'changed_nodes',
              'anchor_changes', 'replacement_only_changes', 'targets')
    totals = {field: sum(row[field] for row in rows) for field in fields[1:-1]}
    totals.update(keys=len(rows), written_keys=len(generated))
    report = '\t'.join(fields) + '\n'
    report += ''.join('\t'.join(str(row[field]) for field in fields) + '\n' for row in rows)
    report += '# revision=' + revision + '\n'
    report += ''.join(f'# {field}={value}\n' for field, value in totals.items())
    return dump(result), report.encode(), totals


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rev', required=True)
    parser.add_argument('--repo', required=True)
    parser.add_argument('--root', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--existing')
    parser.add_argument('--report')
    args = parser.parse_args(argv)
    try:
        require(not args.report or Path(args.report).resolve() != Path(args.out).resolve(),
                '<output>', 'DISTINCT_OUTPUT_PATHS')
        output, report, totals = derive(args)
        # All refusal predicates have passed before either output is touched.
        Path(args.out).write_bytes(output)
        if args.report:
            Path(args.report).write_bytes(report)
    except Exception as error:
        print('REFUSED ' + str(error), file=sys.stderr)
        return 1
    print('TOTALS ' + json.dumps(totals, sort_keys=True), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
