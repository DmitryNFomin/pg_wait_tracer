"""Frozen native retained build milestones, without advancing E1 execution."""
import ast
import base64
import copy
import os
from pathlib import Path
import shutil

import boundary_policy as POLICY
import ordinary_accounting as OA


def build_pass(bundle, work, candidate, through, owners, nodes, translations):
    families = [family for family, milestone in (('WM', 'W3b'), ('AM', 'A4b'))
                if POLICY.due(milestone, through)]
    if not families:
        return {}
    from ordinary_product import extract
    tree = work / 'tree'
    extract(candidate, tree, prefixes=('src/core/',))
    shutil.copytree(bundle / 'tree/tests', tree / 'tests')
    shutil.copytree(bundle / 'tree/contracts', tree / 'contracts')
    p2 = OA.module(tree / 'tests/test_pipeline_p2.py', 'g1_retained_p2')
    p3 = OA.module(tree / 'tests/test_pipeline_p3.py', 'g1_retained_p3')
    contract = OA.module(bundle / 'tree/tests/pipeline_p6/contract_mutants.py', 'g1_retained_builds')
    contract.ROOT = tree
    results = {}
    for family in families:
        population = 'P6.retained-' + family
        keys = {key: value for key, value in owners.items() if value['population'] == population}
        POLICY.require(len(keys) == (138 if family == 'WM' else 169), 'RETAINED_BUILD_POPULATION ' + population)
        manifest = OA.module(tree / ('tests/pipeline_p2/mutants.py' if family == 'WM' else
                                   'tests/pipeline_p3/mutants.py'), 'g1_retained_manifest_' + family)
        definitions = {d['name']: d for d in manifest.MUTANTS}
        # Extract the original nested applicator intact. Its build helper is
        # the original normalized native transport, with all warning guards.
        program = ast.parse((bundle / 'tree/tests/pipeline_p6/contract_mutants.py').read_text())
        outer = next(n for n in program.body if isinstance(n, ast.FunctionDef) and
                     n.name == ('waits_suite' if family == 'WM' else 'accounting_suite'))
        function = copy.deepcopy(next(n for n in ast.walk(outer) if isinstance(n, ast.FunctionDef) and n.name == 'mutate'))
        namespace = dict(vars(contract), p2=p2, p3=p3, compiler=os.environ.get('CC') or 'clang')
        exec(compile(ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[])),
                     str(bundle / 'tree/tests/pipeline_p6/contract_mutants.py'), 'exec'), namespace)
        for number, (key, owner) in enumerate(sorted(keys.items())):
            name = owner['suite'].split('/', 1)[1]
            POLICY.require(name in definitions, 'RETAINED_BUILD_IDENTITY ' + key)
            edits = translations.get('__inventory__', {}).get(key)
            changed, used = {}, set()
            if edits is not None:
                POLICY.require(len(edits) == len(owner['ordered_nodes']), 'INVENTORY_ORDERED_RECEIPT_COMPLETE ' + key)
                for identifier, edit in zip(owner['ordered_nodes'], edits):
                    node = nodes[identifier]
                    POLICY.require(edit['original_node'] == identifier and edit['target'] == node['target'],
                                   'INVENTORY_ORDERED_RECEIPT_IDENTITY ' + key)
                    old = tuple(base64.b64decode(node[field]).decode() for field in ('before', 'after'))
                    if (edit['anchor'], edit['replacement']) != old:
                        identity = (Path(node['target']).name, *old, node.get('limit', -1))
                        POLICY.require(identity not in changed, 'RETAINED_TRANSLATION_AMBIGUOUS ' + key)
                        changed[identity] = (identifier, edit)

            class Source(str):
                def __new__(cls, text, target):
                    value = super().__new__(cls, text);value.target = target;return value
                def __add__(self, value):
                    return Source(str(self) + str(value), self.target)
                def __radd__(self, value):
                    return Source(str(value) + str(self), self.target)
                def count(self, before, *args):
                    anchors = {edit['anchor'] for identity, (_, edit) in changed.items()
                               if identity[0] == self.target and identity[1] == before}
                    POLICY.require(len(anchors) <= 1, 'RETAINED_TRANSLATION_AMBIGUOUS ' + key)
                    return str(self).count(next(iter(anchors)) if anchors else before, *args)
                def replace(self, before, after, count=-1):
                    match = changed.get((self.target, before, after, count))
                    if match:
                        identifier, edit = match
                        POLICY.require(identifier not in used, 'RETAINED_DUPLICATE_EDIT ' + key)
                        used.add(identifier)
                        before, after = edit['anchor'], edit['replacement']
                    return Source(str(self).replace(before, after, count), self.target)

            directory = work / (family + '-' + str(number))
            original_read = Path.read_text
            def read(path, *args, **kwargs):
                text = original_read(path, *args, **kwargs)
                return Source(text, path.name) if path.is_relative_to(directory) else text
            try:
                Path.read_text = read
                binary = namespace['mutate'](directory, definitions[name], *(() if family == 'WM' else (None,)))
            finally:
                Path.read_text = original_read
            POLICY.require(used == {identifier for identifier, _ in changed.values()},
                           'RETAINED_MISSING_EDIT ' + key)
            POLICY.require(Path(binary).is_file(), 'RETAINED_BUILD ' + key)
            results[key] = dict(built=True, original_predicate='build-only',
                               ordered_nodes=owner['ordered_nodes'], execution_stage='E1')
            print('BOUNDARY_RETAINED_BUILD PASS key=' + key, flush=True)
    return results
