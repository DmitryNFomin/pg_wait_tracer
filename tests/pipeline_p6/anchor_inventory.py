#!/usr/bin/env python3
"""Executable, pinned patch inventory; no compilation or mutant-kill claims.

Temporary S runners execute their actual patch functions. For mixed numerical
and patch suites, a backwards slice retains source writes, their dependencies,
branches, loops and unique-anchor guards, removing numerical execution. Every
replace/write site is audited against that execution; an uncovered source-write
or patch site aborts. New mutation mechanisms require explicit instrumentation.
Receipt DAGs cover generated strings, ordered extra edits, normalization and
whole-source substitutions. Candidate enforcement reads the live working tree.
"""
import argparse
import ast
import base64
from collections import defaultdict
import copy
import functools
import hashlib
import importlib
import importlib.machinery
import inspect
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ordinary_product import extract, outside, sha
from boundary_source import authority, final_owner, LANDING, supplementary_faults

SOURCES = tuple(f'tests/test_pipeline_p{n}.py' for n in (2, 3, 6)) + tuple(
    f'tests/pipeline_p{n}/mutants.py' for n in (2, 3, 6)) + tuple(
    f'tests/pipeline_p6/{name}.py' for name in
    ('contract_mutants', 'frontier', 'product_edits', 'concurrency', 'catalog_scale', 'migration',
     'qualification_shapes'))
ACTIVE = None
U4_OWNERS = {'A.lost_sources': 'A1c', 'A.W_order': 'A1c', 'A.winner': 'A3b',
             'A.identity': 'A4a', 'A.endpoint': 'A4a'}


def require(condition, assertion):
    if not condition:
        raise AssertionError(assertion)


def encoded(text):
    return base64.b64encode(text.encode()).decode()


def register_definitions(namespace, filename):
    """Keep declaration provenance alongside the actual application site."""
    seen = set()
    def visit(value):
        if not isinstance(value, (dict, list, tuple)) or id(value) in seen:
            return
        seen.add(id(value))
        if isinstance(value, dict):
            if 'name' in value and ('before' in value or 'edits' in value):
                ACTIVE.definition_sources[id(value)] = (value, filename)
            for child in value.values():
                visit(child)
        else:
            for child in value:
                visit(child)
    visit(namespace)


class Text(str):
    def __new__(cls, value, node):
        obj = super().__new__(cls, value)
        obj.node = node
        return obj

    def __add__(self, value):
        return ACTIVE.derive('concatenate', str(self) + str(value), (self, value))

    def __radd__(self, value):
        return ACTIVE.derive('concatenate', str(value) + str(self), (value, self))

    def __getitem__(self, index):
        return ACTIVE.derive('slice', super().__getitem__(index), (self,))


class SourceBytes(bytes):
    def __new__(cls, value, text):
        obj = super().__new__(cls, value)
        obj.text = text
        return obj

    def decode(self, *args, **kwargs):
        return self.text


def metadata(context):
    result = dict(ACTIVE.context)
    for key in ('definition', 'd', 'base'):
        value = context.get(key)
        if isinstance(value, dict) and ('name' in value or 'row' in value):
            field = value.get('assertion') or value.get('field') or value.get('fields') or value.get('mode')
            if not field and value.get('match'):
                field = value['match'].__name__
            if not field and value.get('rule'):
                field = value['rule'].get('fields') or value['rule'].get('mode')
            result.update(recipe=value.get('name', value.get('row')),
                          witness=value.get('witness', result.get('witness', 'runner-local')),
                          asserted_field=field or result.get('asserted_field', 'runner-local'))
            declaration = ACTIVE.definition_sources.get(id(value))
            result['definition_source'] = declaration[1] if declaration and declaration[0] is value else result['recipe_source']
            break
    for key in ('assertion', 'label', 'name'):
        value = context.get(key)
        if isinstance(value, str):
            result.setdefault(key, value)
            if key == 'assertion':
                result['asserted_field'] = value
    if 'control_assertion' in result:
        result['asserted_field'] = result['control_assertion']
    result.setdefault('definition_source', result.get('recipe_source'))
    return result


def read(path, mode, *args, _site, **kwargs):
    ACTIVE.visited.add(tuple(_site))
    data = getattr(Path(path), mode)(*args, **kwargs)
    if mode == 'read_bytes':
        return data
    origin = ACTIVE.origin(Path(path), data)
    return ACTIVE.leaf(data, origin) if origin else data


def replace(value, *args, _site, _context, _literal=False, **kwargs):
    site = tuple(_site)
    ACTIVE.visited.add(site)
    if not isinstance(value, Text):
        origin = ACTIVE.by_hash.get(sha(str(value).encode()))
        if origin:
            value = ACTIVE.leaf(str(value), origin)
    result = str(value).replace(*args, **kwargs)
    if not isinstance(value, Text):
        ACTIVE.construction.add(site)
        return result
    before, after = args[:2]
    count = args[2] if len(args) > 2 else kwargs.get('count', -1)
    parent = ACTIVE.nodes[value.node]
    origin = parent['target']
    baseline = ACTIVE.baselines.get(origin)
    parents = [value.node] + [item.node for item in (before, after) if isinstance(item, Text)]
    row = dict(kind='patch', parents=parents, target=origin, site=list(site),
               before=encoded(str(before)), after=encoded(str(after)), limit=count,
               occurrences=str(value).count(str(before)),
               baseline_occurrences=baseline.count(str(before)) if baseline is not None else None,
               input_sha256=sha(str(value).encode()), output_sha256=sha(result.encode()),
               dynamic=not _literal, **metadata(_context))
    return ACTIVE.add(result, row)


def write(path, mode, value, *args, _site, _context, **kwargs):
    ACTIVE.visited.add(tuple(_site))
    target = Path(path)
    require(not target.resolve().is_relative_to(ROOT), 'INVENTORY_WRITE_INSIDE_REPOSITORY ' + str(target))
    if target.suffix not in ('.c', '.h', '.py'):
        ACTIVE.non_source_writes.add(tuple(_site))
        return getattr(target, mode)(value, *args, **kwargs)
    if isinstance(value, SourceBytes):
        value = value.decode()
    text = value.decode() if isinstance(value, bytes) else str(value)
    if not isinstance(value, Text):
        known = ACTIVE.by_hash.get(sha(text.encode()))
        origin = ACTIVE.path_origins.get(target.resolve())
        if origin is None and 'src/core/' + target.name in ACTIVE.baselines:
            origin = 'src/core/' + target.name
        if known:
            value = ACTIVE.leaf(text, known)
        elif origin and text != ACTIVE.baselines[origin]:
            # Only explicitly sourced historical substitutions can arrive as
            # raw bytes; uninstrumented construction is never called a receipt.
            commands = [getattr(item, 'args', None) for item in _context.values()]
            historical = next((command for command in commands if isinstance(command, list) and
                               command[:2] == ['git', 'show']), None)
            require(historical is not None, 'UNRECORDED_MUTATION_PATH ' + repr(_site))
            value = ACTIVE.add(text, dict(kind='whole-source-substitution', parents=[], target=origin,
                before=encoded(ACTIVE.baselines[origin]), after=encoded(text),
                baseline_occurrences=None, occurrences=None, command=historical,
                site=list(_site), **metadata(_context)))
        elif origin:
            value = ACTIVE.leaf(text, origin)
        else:
            # A generated transport/header is recorded in its own population;
            # it has no original-file anchor to enforce.
            value = ACTIVE.add(text, dict(kind='generated-source', parents=[], target=str(target.name),
                                          site=list(_site), **metadata(_context)))
    ACTIVE.verify(value.node)
    node = ACTIVE.nodes[value.node]
    # A historical whole-file control is a write substitution, not a string
    # lookup. Record its full bytes/hash without inventing a protected anchor
    # that the original runner never searched for.
    destination = ACTIVE.path_origins.get(target.resolve())
    if destination is None and 'src/core/' + target.name in ACTIVE.baselines:
        destination = 'src/core/' + target.name
    if destination in ACTIVE.baselines and str(value) != ACTIVE.baselines[destination] and (
            node['kind'] == 'historical-source' or destination != node['target']):
        value = ACTIVE.add(str(value), dict(kind='whole-source-substitution', parents=[value.node],
            target=destination, before=encoded(ACTIVE.baselines[destination]), after=encoded(str(value)),
            baseline_occurrences=None, occurrences=None, site=list(_site), **metadata(_context)))
        node = ACTIVE.nodes[value.node]
    # A recipe may construct several source variants before choosing their
    # output paths (concurrency's variants dictionary is one example). Bind
    # patch events to actual source-write applications, rather than counting a
    # helper's temporary recipe label as a second recipe.
    application = dict(build_variant=target.parent.name, **metadata(_context))
    for identifier in ancestry(ACTIVE, value.node):
        patch = ACTIVE.nodes[identifier]
        if patch['kind'] not in ('patch', 'whole-source-substitution'):
            continue
        if (patch.get('population'), patch.get('suite')) != (application['population'], application['suite']):
            continue
        applications = patch.setdefault('applications', [])
        if application not in applications:
            applications.append(application)
    ACTIVE.writes.append(dict(node=value.node, target=node['target'], site=list(_site),
                             output_sha256=sha(text.encode()), **metadata(_context)))
    ACTIVE.latest_writes[(node['target'], sha(text.encode()))] = value.node
    ACTIVE.path_origins[target.resolve()] = node['target']
    return getattr(target, mode)(text.encode() if mode == 'write_bytes' else text, *args, **kwargs)


def copyfile(source, destination, *args, _site, **kwargs):
    ACTIVE.visited.add(tuple(_site))
    data = Path(source).read_bytes()
    origin = ACTIVE.origin(Path(source), data.decode())
    parents = []
    if origin:
        ACTIVE.path_origins[Path(destination).resolve()] = origin
        parents.append(ACTIVE.leaf(data.decode(), origin).node)
    result = shutil.copyfile(source, destination, *args, **kwargs)
    require(Path(destination).read_bytes() == data, 'COPY_RECEIPT_BYTES ' + str(_site))
    ACTIVE.copies.append(dict(source=origin or str(Path(source).name),
                              destination=str(Path(destination).name), parents=parents,
                              sha256=sha(data), site=list(_site), **metadata({})))
    return result


class Instrument(ast.NodeTransformer):
    def __init__(self, filename):
        self.filename = filename

    def visit_Call(self, node):
        self.generic_visit(node)
        if not isinstance(node.func, ast.Attribute):
            return node
        name = node.func.attr
        if name in ('replace', 'read_text', 'read_bytes', 'write_text', 'write_bytes', 'copyfile'):
            site = ast.Constant((self.filename, node.lineno, name))
            original = node.func.value
            node.func = ast.Attribute(ast.Name('_ai', ast.Load()),
                'replace' if name == 'replace' else 'read' if name.startswith('read_') else
                'write' if name.startswith('write_') else 'copyfile', ast.Load())
            if name != 'copyfile':
                node.args.insert(0, original)
                if name != 'replace':
                    node.args.insert(1, ast.Constant(name))
            node.keywords.append(ast.keyword('_site', site))
            if name in ('replace', 'write_text', 'write_bytes'):
                node.keywords.append(ast.keyword('_context', ast.Call(ast.Name('locals', ast.Load()), [], [])))
            if name == 'replace':
                node.keywords.append(ast.keyword('_literal', ast.Constant(isinstance(node.args[1], ast.Constant))))
        return node


class Inventory:
    def __init__(self, root):
        self.root = root
        self.baselines = {}
        self.by_hash = {}
        self.path_origins = {}
        self.nodes = {}
        self.contents = {}
        self.writes = []
        self.copies = []
        self.recipes = []
        self.visited = set()
        self.construction = set()
        self.non_source_writes = set()
        self.context = {}
        self.definition_sources = {}
        self.leaves = {}
        self.latest_writes = {}
        for path in sorted(root.rglob('*')):
            if path.is_file() and path.suffix in ('.c', '.h', '.py'):
                relative = str(path.relative_to(root))
                text = path.read_text()
                self.baselines[relative] = text
                self.by_hash[sha(text.encode())] = relative
                self.path_origins[path.resolve()] = relative

    def origin(self, path, text):
        return self.path_origins.get(path.resolve()) or self.by_hash.get(sha(text.encode()))

    def add(self, text, row):
        identifier = len(self.nodes)
        row['id'] = identifier
        row.setdefault('output_sha256', sha(text.encode()))
        self.nodes[identifier] = row
        self.contents[identifier] = str(text)
        return Text(text, identifier)

    def leaf(self, text, origin):
        # A re-read must retain its patch lineage, not reset to a baseline leaf.
        key = (origin, sha(text.encode()))
        if key in self.latest_writes:
            return Text(text, self.latest_writes[key])
        if key not in self.leaves:
            self.leaves[key] = self.add(text, dict(kind='source-read', parents=[], target=origin)).node
        return Text(text, self.leaves[key])

    def derive(self, kind, text, values):
        parents = [value.node for value in values if isinstance(value, Text)]
        require(parents, 'UNRECORDED_TRANSFORM ' + kind)
        target = self.nodes[parents[0]]['target']
        return self.add(text, dict(kind=kind, parents=parents, target=target))

    def verify(self, identifier, seen=None):
        seen = set() if seen is None else seen
        if identifier in seen:
            return
        require(identifier in self.nodes, 'PATCH_RECEIPT_MISSING node=' + str(identifier))
        seen.add(identifier)
        row = self.nodes[identifier]
        for parent in row['parents']:
            self.verify(parent, seen)
        if row['kind'] == 'patch':
            before, after = (base64.b64decode(row[key]).decode() for key in ('before', 'after'))
            original = self.contents[row['parents'][0]]
            require(original.replace(before, after, row['limit']) == self.contents[identifier],
                    'PATCH_RECEIPT_BYTES node=' + str(identifier))
        require(sha(self.contents[identifier].encode()) == row['output_sha256'],
                'PATCH_RECEIPT_DIGEST node=' + str(identifier))


def loads(node):
    return {item.id for item in ast.walk(node) if isinstance(item, ast.Name) and isinstance(item.ctx, ast.Load)}


def stores(node):
    return {item.id for item in ast.walk(node) if isinstance(item, ast.Name) and isinstance(item.ctx, ast.Store)}


def attribute_calls(node, names):
    return any(isinstance(item, ast.Call) and (
                   isinstance(item.func, ast.Attribute) and item.func.attr in names or
                   isinstance(item.func, ast.Name) and item.func.id in names)
               for item in ast.walk(node))


def slice_block(statements, needed=None):
    """Backward data/control slice of patch construction, not a manifest walk."""
    needed = set() if needed is None else set(needed)
    output = []
    for original in reversed(statements):
        node = copy.deepcopy(original)
        keep = False
        if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            keep = bool(stores(node) & needed) or attribute_calls(node, {'write_text', 'write_bytes'})
            if keep:
                needed.difference_update(stores(node))
        elif isinstance(node, ast.Expr):
            keep = attribute_calls(node, {'write_text', 'write_bytes'})
            keep |= bool(loads(node) & needed) and attribute_calls(node, {'copyfile', 'mkdir', 'sources'})
            # Definition.update and other in-place construction operations.
            if isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute):
                receiver = node.value.func.value
                keep |= isinstance(receiver, ast.Name) and receiver.id in needed and node.value.func.attr in (
                    'update', 'append', 'extend')
            # Preserve the runner's actual unique-anchor assertions.
            keep |= attribute_calls(node, {'count'}) and attribute_calls(node, {'require', 'equal'})
        elif isinstance(node, ast.If):
            body, left = slice_block(node.body, needed)
            other, right = slice_block(node.orelse, needed)
            guard = attribute_calls(node.test, {'count'}) and any(isinstance(n, ast.Raise) for n in node.body)
            if body or other or guard:
                node.body = body or (node.body if guard else [ast.Pass()])
                node.orelse = other
                needed |= left | right | loads(node.test)
                keep = True
        elif isinstance(node, (ast.For, ast.While)):
            # A fixed point retains dependencies carried between iterations.
            loop_needed = set(needed)
            while True:
                body, dependencies = slice_block(node.body, loop_needed)
                updated = loop_needed | dependencies
                if updated == loop_needed:
                    break
                loop_needed = updated
            if body:
                node.body = body
                node.orelse = []
                needed |= loop_needed
                if isinstance(node, ast.For):
                    needed.difference_update(stores(node.target))
                    needed |= loads(node.iter)
                else:
                    needed |= loads(node.test)
                keep = True
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            bound = {alias.asname or (alias.name.split('.')[0] if isinstance(node, ast.Import) else alias.name)
                     for alias in node.names}
            keep = bool(bound & needed)
            if keep:
                needed.difference_update(bound)
        elif isinstance(node, ast.With):
            body, dependencies = slice_block(node.body, needed)
            if body:
                node.body = body
                needed |= dependencies
                keep = True
        elif isinstance(node, ast.Try):
            body, dependencies = slice_block(node.body, needed)
            if body:
                # Exception handlers belong to the semantic harness, not patch
                # execution: inventory errors must propagate, never be swallowed.
                output[:0] = body
                needed |= dependencies
            continue
        if keep:
            needed |= loads(node) if not isinstance(node, (ast.If, ast.For, ast.While)) else set()
            output.insert(0, node)
    return output, needed


def probe_function(module, name, filename, *, sliced=True, nested=None):
    tree = ast.parse((ACTIVE.root / filename).read_text())
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    if nested:
        node = next(n for n in ast.walk(node) if isinstance(n, ast.FunctionDef) and n.name == nested)
    node = copy.deepcopy(node)
    node.name = '_inventory_probe'
    node.decorator_list = []
    if sliced:
        node.body, _ = slice_block(node.body)
    node.body.append(ast.Return(ast.Call(ast.Name('locals', ast.Load()), [], [])))
    program = Instrument(filename).visit(ast.Module(body=[node], type_ignores=[]))
    namespace = dict(vars(module), _ai=sys.modules[__name__])
    exec(compile(ast.fix_missing_locations(program), str(ACTIVE.root / filename), 'exec'), namespace)
    return namespace['_inventory_probe'], namespace


def normalize(function):
    @functools.wraps(function)
    def wrapped(value, *args, **kwargs):
        start = len(ACTIVE.nodes)
        result = function(value, *args, **kwargs)
        if isinstance(value, Text):
            target = ACTIVE.nodes[value.node]['target']
            trace = tuple(Text(ACTIVE.contents[key], key) for key in range(start, len(ACTIVE.nodes))
                          if ACTIVE.nodes[key]['target'] == target)
            return ACTIVE.derive('normalization:' + function.__name__, result, (value,) + trace)
        return result
    return wrapped


def exercise(inventory, work):
    """Execute every recipe's real patch application, without C compilation."""
    root = inventory.root
    sys.path.insert(0, str(root / 'tests'))
    original_loader = importlib.machinery.SourceFileLoader.source_to_code
    original_run = subprocess.run
    original_check_output = subprocess.check_output

    def loader(self, data, path, *, _optimize=-1):
        relative = str(Path(path).relative_to(root)) if Path(path).is_relative_to(root) else ''
        if relative not in SOURCES:
            return original_loader(self, data, path, _optimize=_optimize)
        tree = Instrument(relative).visit(ast.parse(data, filename=path))
        tree.body.insert(0, ast.Import(names=[ast.alias('anchor_inventory_runtime', '_ai')]))
        tree.body.append(ast.Expr(ast.Call(ast.Attribute(ast.Name('_ai', ast.Load()),
            'register_definitions', ast.Load()), [ast.Call(ast.Name('globals', ast.Load()), [], []),
                                                ast.Constant(relative)], [])))
        return compile(ast.fix_missing_locations(tree), path, 'exec', optimize=_optimize)

    def patch_only_run(command, *args, **kwargs):
        if isinstance(command, list) and command[:2] == ['git', 'show']:
            result = original_run(command, *args, **kwargs)
            if result.returncode == 0 and result.stdout:
                result.stdout = historical(command, result.stdout)
            return result
        # Only the contract transport constructors reach a compile boundary.
        # Unknown commands are refused, not treated as successful execution.
        require(isinstance(command, list) and '-std=c11' in command,
                'UNRECORDED_EXECUTION_PATH ' + repr(command))
        return SimpleNamespace(returncode=0, stdout='', stderr='', args=command)

    def patch_only_check_output(command, *args, **kwargs):
        require(isinstance(command, list) and command[:2] == ['git', 'show'],
                'UNRECORDED_EXECUTION_PATH ' + repr(command))
        data = original_check_output(command, *args, **kwargs)
        return historical(command, data)

    def historical(command, data):
        text = data.decode() if isinstance(data, bytes) else data
        target = command[-1].split(':', 1)[1]
        value = inventory.add(text, dict(kind='historical-source', parents=[], target=target,
                              command=command, **inventory.context))
        return SourceBytes(data, value) if isinstance(data, bytes) else value

    def no_build(directory, *args, **kwargs):
        return Path(directory) / 'driver'

    number = 0

    def invoke(function, recipe_context, *args, expected_invalid=False, **kwargs):
        nonlocal number
        number += 1
        inventory.context = recipe_context
        start = len(inventory.nodes)
        status = 'applied'
        try:
            function(*args, **kwargs)
        except Exception as error:
            if not expected_invalid or 'ANCHOR' not in str(error).upper():
                raise
            status = 'expected-bad-anchor'
        inventory.recipes.append(dict(**recipe_context, status=status,
            nodes=list(range(start, len(inventory.nodes)))))

    def context(population, source, recipe, definition=None):
        definition = definition or {}
        return dict(population=population, recipe_source=source, recipe=recipe,
                    suite=population + '/' + recipe,
                    witness=definition.get('witness', 'runner-local'),
                    asserted_field=definition.get('field', definition.get('assertion', 'runner-local')))

    sys.modules['anchor_inventory_runtime'] = sys.modules[__name__]
    importlib.machinery.SourceFileLoader.source_to_code = loader
    subprocess.run = patch_only_run
    subprocess.check_output = patch_only_check_output
    try:
        p2 = importlib.import_module('test_pipeline_p2')
        p3 = importlib.import_module('test_pipeline_p3')
        p6 = importlib.import_module('test_pipeline_p6')
        m2 = p2.module(root / 'tests/pipeline_p2/mutants.py', 'inventory_p2_mutants')
        m3 = p3.module(root / 'tests/pipeline_p3/mutants.py', 'inventory_p3_mutants')
        for track, unavailable in (
                (2, [dict(name=name, reason=reason) for name, reason in m2.UNEXPRESSIBLE.items()]),
                (3, m3.NOT_EXPRESSED)):
            for definition in unavailable:
                row = context(f'P{track}.without-patch', f'tests/pipeline_p{track}/mutants.py',
                              definition['name'], definition)
                inventory.recipes.append(dict(**row, status='no-existing-patch',
                    reason=definition['reason'], nodes=[]))
        p2.build = p3.build = no_build
        p3.statement_lines = normalize(p3.statement_lines)
        for track, runner, manifest, definitions in (
                (2, p2, m2, m2.MUTANTS + m2.EXTRA_MUTANTS),
                (3, p3, m3, m3.MUTANTS + m3.PRODUCT)):
            for definition in definitions:
                ctx = context(f'P{track}.manifest', f'tests/pipeline_p{track}/mutants.py',
                              definition['name'], definition)
                directory = work / ('recipe-' + str(number))
                invoke(runner.mutate, ctx, directory, definition, *(() if track == 2 else (None,)))
        # Retained P6 ports construct replacements conditionally inside the
        # runner. Execute those functions, including all helper-generated edits.
        contract = importlib.import_module('pipeline_p6.contract_mutants')
        contract.generated_c = normalize(contract.generated_c)
        for family, parent, definitions, runner in (
                ('WM', 'waits_suite', m2.MUTANTS, p2),
                ('AM', 'accounting_suite', m3.MUTANTS, p3)):
            function, namespace = probe_function(contract, parent,
                'tests/pipeline_p6/contract_mutants.py', sliced=False, nested='mutate')
            namespace.update(p2=p2, p3=p3, compiler='clang')
            for definition in definitions:
                ctx = context('P6.retained-' + family, 'tests/pipeline_p6/contract_mutants.py',
                              definition['name'], definition)
                invoke(function, ctx, work / ('recipe-' + str(number)), definition,
                       *(() if family == 'WM' else (None,)))
        # P2 local negative controls use mutate(), including extra/generated
        # patches. Their source-invalid controls are retained as such.
        p2.mutant_run = lambda directory, definitions, *args: [
            p2.mutate(directory / definition['name'], definition) for definition in definitions]
        tree = ast.parse((root / 'tests/test_pipeline_p2.py').read_text())
        self_function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'self_test')
        declared = next(n.value for n in self_function.body if isinstance(n, ast.Assign) and
                        any(isinstance(t, ast.Name) and t.id == 'controls' for t in n.targets))
        p2_markers = {name: marker for name, _, marker in ast.literal_eval(declared)}
        for name in ('noop', 'bad-anchor', 'duplicate-anchor', 'build', 'crash', 'unreachable',
                     'unrelated', 'source-token', 'partial-output'):
            ctx = context('P2.runner-controls', 'tests/test_pipeline_p2.py', name)
            ctx['control_assertion'] = p2_markers[name]
            # mutate/ mutant_run are side-effect calls in this function; use
            # the full control and stop immediately after each patch build.
            class FinishedPatch(Exception):
                pass
            def stop_build(*args, **kwargs):
                raise FinishedPatch()
            p2.build = stop_build
            control_work = work / ('control-' + str(number));control_work.mkdir()
            def control():
                try:
                    p2.control(control_work, name, {}, {}, {}, None, None, work / 'driver')
                except FinishedPatch:
                    pass
            invoke(control, ctx, expected_invalid=name in ('bad-anchor', 'duplicate-anchor'))
            p2.build = no_build
        # Actual lambda recipes from P3's self-test, rather than a second list
        # of its anchor strings. Numerical setup is stubbed only for discovery.
        tree = ast.parse((root / 'tests/test_pipeline_p3.py').read_text())
        function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'self_test')
        function = copy.deepcopy(function)
        stop = next(i for i, n in enumerate(function.body) if isinstance(n, ast.Assign) and
                    any(isinstance(t, ast.Name) and t.id == 'markers' for t in n.targets))
        function.body = function.body[:stop + 1] + [ast.Return(ast.Tuple(
            [ast.Name('controls', ast.Load()), ast.Name('markers', ast.Load())], ast.Load()))]
        function.name = '_self_recipes'
        namespace = dict(vars(p3), _ai=sys.modules[__name__])
        namespace.update(witness=lambda *a: {}, reference=lambda *a: ({}, {}, []),
                         run=lambda *a, **k: [dict(stats=dict(calls=[100] * 8))])
        program = Instrument('tests/test_pipeline_p3.py').visit(ast.Module(body=[function], type_ignores=[]))
        exec(compile(ast.fix_missing_locations(program), str(root / 'tests/test_pipeline_p3.py'), 'exec'), namespace)
        candidates, p3_markers = namespace['_self_recipes'](work, work / 'driver', {}, {}, None)
        for name, _, call in candidates:
            if 'candidate' not in call.__code__.co_names and 'candidate' not in call.__code__.co_freevars:
                continue
            ctx = context('P3.runner-controls', 'tests/test_pipeline_p3.py', name)
            ctx['control_assertion'] = p3_markers[name]
            p3.build = stop_build
            def control():
                try:
                    call()
                except FinishedPatch:
                    pass
            invoke(control, ctx, expected_invalid=name in ('bad-anchor', 'duplicate-anchor'))
        p3.build = no_build
        # Mixed source/numerical functions: execute the source dependency slice
        # for every local flag variant. No full-size numerical corpus is run.
        modules = [(p2, 'tests/test_pipeline_p2.py', ('scale_test', 'build')),
                   (p3, 'tests/test_pipeline_p3.py', ('migration_evidence',)),
                   (p6, 'tests/test_pipeline_p6.py', None)]
        for module, filename, selection in modules:
            tree = ast.parse((root / filename).read_text())
            for node in tree.body:
                if not isinstance(node, ast.FunctionDef) or node.name == 'main' or (
                        node.name == 'self_test' and module is not p6):
                    continue
                if selection is not None and node.name not in selection:
                    continue
                if not attribute_calls(node, {'write_text', 'write_bytes'}):
                    continue
                function, _ = probe_function(module, node.name, filename)
                variants = ([{'regression': None, 'quadratic': True},
                             {'regression': 'interval-pruning'}, {'regression': 'failure-lower-bound'}]
                            if node.name == 'scale_test' else [{'masks': False}, {'masks': True}]
                            if node.name == 'indexed_scale' else [{'context': False}, {'context': True}]
                            if node.name == 'a_append_scale' else [{}])
                for variant in variants:
                    directory = work / ('local-' + str(number));directory.mkdir()
                    values = dict(work=directory, directory=directory, binary=directory / 'driver',
                                  compiler='clang', controls=True, stream=None, waits=None, refs=None,
                                  fixtures={}, seed=202612026, total=4096, generated=4096, jobs=1,
                                  args=SimpleNamespace(controls=True, seed=202612026, generated=4096,
                                      round=1, jobs=1, range_evidence=True, append_diff=True,
                                      random_append=True, frontier_edits=True, product_edits=True),
                                  samples=[], old_new=True, timing=False)
                    values.update(variant)
                    parameters = inspect.signature(function).parameters
                    kwargs = {key: values[key] for key, parameter in parameters.items() if key in values}
                    ctx = context(f'P{2 if module is p2 else 3 if module is p3 else 6}.runner-local',
                                  filename, node.name + ':' + json.dumps(variant, sort_keys=True))
                    invoke(function, ctx, **kwargs)
        # P6 main's patch blocks are inside an ordinary TemporaryDirectory.
        # Extract that body with explicit supplied work/args, retaining every
        # write site's original location and every patch-order branch.
        tree = ast.parse((root / 'tests/test_pipeline_p6.py').read_text())
        main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
        body = next(n for n in ast.walk(main) if isinstance(n, ast.With) and
                    any(isinstance(s, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'work'
                        for t in s.targets) for s in n.body))
        synthetic = copy.deepcopy(main)
        synthetic.name = '_main_patches'
        synthetic.args = ast.arguments(posonlyargs=[], args=[ast.arg('work'), ast.arg('args')],
                                       kwonlyargs=[], kw_defaults=[], defaults=[])
        synthetic.body, _ = slice_block(body.body[1:])
        namespace = dict(vars(p6), _ai=sys.modules[__name__])
        program = Instrument('tests/test_pipeline_p6.py').visit(ast.Module(body=[synthetic], type_ignores=[]))
        exec(compile(ast.fix_missing_locations(program), str(root / 'tests/test_pipeline_p6.py'), 'exec'), namespace)
        directory = work / 'main-patches';directory.mkdir()
        invoke(namespace['_main_patches'], context('P6.runner-local', 'tests/test_pipeline_p6.py', 'main-controls'),
               directory, SimpleNamespace(controls=True, append_diff=True, random_append=True,
                   frontier_edits=True, product_edits=True, range_evidence=True))
        # Remaining mixed suites use the same slicing machinery. Whole-source
        # historical substitutions are recorded independently of skip-release.
        for name, function_name in (('frontier', 'suite'), ('concurrency', 'suite'),
                                    ('catalog_scale', 'suite'), ('migration', 'native_control'),
                                    ('migration', 'build_native'), ('migration', 'captured_suite'),
                                    ('qualification_shapes', 'dense_pair_audit'),
                                    ('qualification_shapes', 'horizon_audit')):
            module = importlib.import_module('pipeline_p6.' + name)
            filename = 'tests/pipeline_p6/' + name + '.py'
            function, _ = probe_function(module, function_name, filename, sliced=function_name != 'build_native')
            directory = work / (name + '-' + function_name)
            if function_name != 'build_native':
                directory.mkdir()
            values = dict(work=directory, binary=directory / 'driver', compiler='clang', build=no_build,
                          controls=True, jobs=[], p3=p3, p2=p2, root=root, path=directory / 'capture.sqlite3',
                          args=SimpleNamespace(jobs=1, controls=True), ordered_groups=None, refs=None)
            kwargs = {key: values[key] for key in inspect.signature(function).parameters if key in values}
            ctx = context('P6.' + name, filename, function_name)
            if name == 'qualification_shapes':
                ctx['asserted_field'] = 'FULL_AUDIT'
            invoke(function, ctx, **kwargs)
        product = importlib.import_module('pipeline_p6.product_edits')
        for definition in product.SEMANTIC + [product.NO_TRUNCATE, product.PUBLICATION, product.UNCHARGED]:
            invoke(product.build_edit, context('P6.product', 'tests/pipeline_p6/product_edits.py', definition['name']),
                   work, 'clang', no_build, definition)
    finally:
        importlib.machinery.SourceFileLoader.source_to_code = original_loader
        subprocess.run = original_run
        subprocess.check_output = original_check_output


def enforce(inventory, candidate=ROOT, overrides=None):
    anchors = {}
    for node in inventory.nodes.values():
        if node['kind'] not in ('patch', 'whole-source-substitution') or node['baseline_occurrences'] != 1:
            continue
        anchor = base64.b64decode(node['before']).decode()
        anchors[(node['target'], anchor)] = node
    for (target, anchor), node in anchors.items():
        path = candidate / target
        text = (overrides or {}).get(target, path.read_text())
        actual = text.count(anchor)
        require(actual == 1, f'ANCHOR_UNIQUE target={target} actual={actual} '
                f'recipe={node["recipe"]} sha256={sha(anchor.encode())}')
    return anchors


def supplementary_inventory(inventory, work):
    """Append G1's new controls to H's existing ordered application DAG."""
    target = 'src/core/pure_accounting.c'
    for name, witness, before, after in supplementary_faults():
        inventory.context = dict(population='G1.supplementary',
            recipe_source='tests/pipeline_p6/boundary_source.py', recipe=name,
            suite='G1.supplementary/' + name, witness=witness,
            asserted_field='segment' if name == 'heap-reverse-priority' else 'classes')
        start = len(inventory.nodes)
        source = inventory.leaf(inventory.baselines[target], target)
        require(source.count(before) == 1, 'SUPPLEMENTARY_ANCHOR ' + name)
        site = ('tests/pipeline_p6/anchor_inventory.py', supplementary_inventory.__code__.co_firstlineno, 'replace')
        changed = replace(source, before, after, 1, _site=site, _context={})
        directory = work / ('supplementary-' + name);directory.mkdir()
        write(directory / 'pure_accounting.c', 'write_text', changed, _site=site, _context={})
        inventory.recipes.append(dict(**inventory.context, status='applied',
                                      nodes=list(range(start, len(inventory.nodes)))))


def controls(inventory, anchors):
    # Select the actual P3 source-token receipt by recipe name. Never embed a
    # second copy of its literal anchor in a new product or harness source.
    (target, anchor), _ = next((key, row) for key, row in anchors.items()
        if row.get('population') == 'P3.runner-controls' and row.get('recipe') == 'CONTROL-source-token')
    text = (ROOT / target).read_text()
    for name, changed in (('delete-anchor', text.replace(anchor, '/* removed */', 1)),
                          ('duplicate-source-token', text + '\n' + anchor + '\n')):
        try:
            enforce(inventory, overrides={target: changed})
        except AssertionError as error:
            require(str(error).startswith('ANCHOR_UNIQUE '), 'INVENTORY_CONTROL_UNRELATED ' + str(error))
            print(f'INVENTORY_CONTROL {name} RED assertion={error}', flush=True)
        else:
            raise AssertionError('INVENTORY_CONTROL_SURVIVED ' + name)
    receipt = next(node for node in inventory.nodes.values() if node['kind'] == 'patch' and node['dynamic'] and
                   node.get('population') == 'P2.manifest' and node['recipe'].startswith('M48') and
                   any(write['node'] >= node['id'] and write['target'] == node['target'] for write in inventory.writes))
    dependent = next(write for write in inventory.writes if receipt['id'] in ancestry(inventory, write['node']))
    del inventory.nodes[receipt['id']]
    try:
        inventory.verify(dependent['node'])
    except AssertionError as error:
        require(str(error).startswith('PATCH_RECEIPT_MISSING '), 'INVENTORY_CONTROL_UNRELATED ' + str(error))
        print('INVENTORY_CONTROL omitted-dynamic-receipt RED assertion=' + str(error), flush=True)
    else:
        raise AssertionError('INVENTORY_CONTROL_SURVIVED omitted-dynamic-receipt')
    finally:
        inventory.nodes[receipt['id']] = receipt


def ancestry(inventory, identifier):
    result, pending = set(), [identifier]
    while pending:
        identifier = pending.pop()
        if identifier not in result:
            result.add(identifier)
            pending.extend(inventory.nodes[identifier]['parents'])
    return result


def populations(inventory, out):
    groups = defaultdict(list)
    for node in inventory.nodes.values():
        if node['kind'] in ('patch', 'whole-source-substitution'):
            for kind, key in (('target', node['target']), ('source', node['recipe_source']),
                              ('definition_source', node.get('definition_source', node['recipe_source'])),
                              ('population', node['population'])):
                groups[(kind, key)].append(node)
    rows = []
    for (kind, key), nodes in sorted(groups.items()):
        recipes = {key for node in nodes for key in recipe_keys(node)}
        anchors = {(n['target'], n['before']) for n in nodes if n['kind'] == 'patch'}
        row = dict(group=kind, name=key, recipes=len(recipes), patch_operations=len(nodes), unique_anchors=len(anchors))
        rows.append(row)
        print('INVENTORY_POPULATION ' + json.dumps(row, sort_keys=True), flush=True)
    (out / 'populations.json').write_text(json.dumps(rows, indent=2, sort_keys=True) + '\n')
    denominators = {}
    for label, population, target, expected in (
            ('W.P2', 'P2.manifest', 'src/core/pure_waits.c', 127),
            ('W.P3', 'P3.manifest', 'src/core/pure_waits.c', 5),
            ('A.P3', 'P3.manifest', 'src/core/pure_accounting.c', 163)):
        selected = [node for node in inventory.nodes.values() if node['kind'] == 'patch' and
                    node.get('population') == population and node['target'] == target]
        keys = sorted({node['recipe'] for node in selected})
        denominators[label] = dict(target=target, recipes=keys, recipe_count=len(keys),
                                   patch_operations=len(selected), reconciliation_expectation=expected,
                                   status='MATCH' if len(keys) == expected else 'DISCREPANCY')
        print(f'DENOMINATOR {label} recipes={len(keys)} patch_operations={len(selected)} '
              f'expectation={expected} {denominators[label]["status"]}', flush=True)
    # These stable keys are the join population for W0/A0's separately measured
    # built/reached/killed route cells. Inventory cannot manufacture those cells.
    (out / 'denominators.json').write_text(json.dumps(denominators, indent=2, sort_keys=True) + '\n')
    return rows


def recipe_keys(node):
    applications = node.get('applications', [])
    require(applications, 'PATCH_APPLICATION_MISSING ' + json.dumps({key: node.get(key) for key in
            ('id', 'target', 'site', 'population', 'suite', 'recipe')}, sort_keys=True))
    return {(node['population'], node['suite'], application['build_variant']) for application in applications}


def reconcile_u4(owners, policy=None):
    """U4 has M-only patches; its H keys must still bind the frozen policy."""
    rows = {key: row for key, row in owners.items() if row['population'] == 'U4.external'}
    expected = {json.dumps(('U4.external', 'U4.external/' + name, 'M.external'),
                           separators=(',', ':')): owner for name, owner in U4_OWNERS.items()}
    require({key: row['owner'] for key, row in rows.items()} == expected, 'U4_LEDGER_POLICY')
    for key, row in rows.items():
        population, suite, variant = json.loads(key)
        require(row.get('suite') == suite and row.get('build_variant') == variant and
                row.get('matrix_key') == 'A:U4.external:' + suite.split('/', 1)[1], 'U4_LEDGER_POLICY')
    if policy is not None:
        bindings = {key: row for key, row in policy.items() if key.startswith('A:U4.external:')}
        require(set(bindings) == {'A:U4.external:' + name for name in U4_OWNERS}, 'U4_LEDGER_POLICY')
        for key, row in rows.items():
            binding = bindings.get(row['matrix_key'], {})
            require(binding.get('owner') == row['owner'] and binding.get('inventory_keys') == [key],
                    'U4_LEDGER_POLICY')
    return rows


def u4_owners():
    # Reuse A's actual U4 recipe application capture. There is no S patch or
    # synthetic S DAG node: the separately frozen M receipt is authoritative.
    import a_reach as AR
    import ordinary_accounting as OA
    with tempfile.TemporaryDirectory(prefix='pgwt-u4-inventory-') as name:
        rows = AR.external_applications(Path(name), OA.show(OA.U4, 'src/core/pure_accounting.c').decode())
    result = {}
    for row in rows:
        name = row['recipe']
        key = json.dumps(('U4.external', 'U4.external/' + name, 'M.external'), separators=(',', ':'))
        require(name in U4_OWNERS and key not in result, 'U4_LEDGER_POLICY')
        result[key] = dict(owner=U4_OWNERS[name], population='U4.external',
            suite='U4.external/' + name, build_variant='M.external', ordered_nodes=[],
            original_anchor_identities=[], matrix_key='A:' + row['id'],
            original_external_recipe=row, reference_route='routes/external')
    reconcile_u4(result)
    return result


def ordered_owners(inventory, out):
    """Expand the existing application inventory; never re-declare recipes.

    Shared anchor identities are legal. Each ordered application node still
    has exactly one final owner, selected in the adopted landing order.
    Normalized retained ports inherit their original manifest's assignment.
    """
    groups = defaultdict(list)
    manifest = {}
    for node in inventory.nodes.values():
        if node['kind'] not in ('patch', 'whole-source-substitution'):
            continue
        for key in recipe_keys(node):
            groups[key].append(node)
        if node.get('population') in ('P2.manifest', 'P3.manifest'):
            target = node['target']
            if target not in ('src/core/pure_waits.c', 'src/core/pure_accounting.c'):
                continue
            original = inventory.baselines[target]
            anchor = base64.b64decode(node['before']).decode()
            function = authority(original, original.find(anchor)) if original.count(anchor) == 1 else None
            family = 'W' if target.endswith('pure_waits.c') else 'A'
            manifest.setdefault((family, node['recipe']), set()).add(function)
    inherited = {key: final_owner(key[0], functions - {None}, key[1]) for key, functions in manifest.items()}
    result = {}
    for key, nodes in sorted(groups.items()):
        candidates = []
        for node in nodes:
            family = ('W' if node['target'].endswith('pure_waits.c') else
                      'A' if node['target'].endswith('pure_accounting.c') else None)
            if family and (family, node['recipe']) in inherited:
                candidates.append(inherited[(family, node['recipe'])])
        population, suite, variant = key
        require(population in {'P2.manifest', 'P3.manifest', 'P2.runner-controls', 'P3.runner-controls',
            'P2.runner-local', 'P3.runner-local', 'G1.supplementary', 'P6.product', 'P6.runner-local',
            'P6.retained-WM', 'P6.retained-AM', 'P6.frontier', 'P6.concurrency', 'P6.catalog_scale',
            'P6.migration', 'P6.qualification_shapes'}, 'OWNER_UNKNOWN_POPULATION ' + population)
        # Additional populations have explicit continuing E1 ownership in 2c.
        if not candidates:
            owner = ('A3a' if population == 'G1.supplementary' else
                     'A4b' if population in ('P6.catalog_scale', 'P6.migration') or 'migration_evidence' in suite else
                     'E1' if population.startswith('P6.') else 'G1')
            if population == 'P2.runner-local':
                owner = ('W1a' if 'failure-lower-bound' in suite else
                         'W1b' if 'interval-pruning' in suite else 'W3b')
            if population == 'P2.runner-controls':
                owner = 'W3b' if any(s in suite for s in ('source-token', 'partial-output')) else 'W1a'
            if population == 'P3.runner-controls':
                owner = 'A4b' if 'join' in suite else 'A1c' if 'source-token' in suite else 'A1a'
        else:
            owner = max(candidates, key=LANDING.index)
        require(owner in LANDING, 'OWNER_MISSING ' + repr(key))
        encoded_key = json.dumps(key, separators=(',', ':'))
        require(encoded_key not in result, 'OWNER_MULTIPLY_ASSIGNED ' + encoded_key)
        result[encoded_key] = dict(owner=owner, population=population, suite=suite,
            build_variant=variant, ordered_nodes=[n['id'] for n in sorted(nodes, key=lambda n: n['id'])],
            original_anchor_identities=[dict(target=n['target'], sha256=sha(base64.b64decode(n['before'])))
                                        for n in sorted(nodes, key=lambda n: n['id'])])
    result.update(u4_owners())
    reconcile_u4(result)
    counts = dict(keys=len(result), owners=len({r['owner'] for r in result.values()}),
                  missing=0, multiply_assigned=0)
    require(result, 'OWNER_EMPTY')
    path = out / 'key-owners.json'
    path.write_text(json.dumps(dict(counts=counts, keys=result), sort_keys=True, indent=2) + '\n')
    print('INVENTORY_OWNERS path=' + str(path) + ' ' + ' '.join(f'{k}={v}' for k, v in counts.items()), flush=True)
    return result


def audit_sites(inventory, out):
    """Fail closed on uncovered patch/write paths; no best-effort inventory."""
    missing = []
    for filename in SOURCES:
        tree = ast.parse((inventory.root / filename).read_text())
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            if node.func.attr in ('replace', 'write_text', 'write_bytes'):
                site = (filename, node.lineno, node.func.attr)
                if site not in inventory.visited:
                    missing.append(site)
    require(not missing, 'UNRECORDED_MUTATION_PATH sites=' + json.dumps(missing))
    applied = defaultdict(list)
    for identifier, node in inventory.nodes.items():
        if 'site' in node:
            applied[tuple(node['site'])].append(identifier)
    audited = [dict(site=list(site), receipt_nodes=applied[site],
                    replacement_construction=site in inventory.construction,
                    non_source_fixture_write=site in inventory.non_source_writes)
               for site in sorted(inventory.visited)]
    (out / 'site-audit.json').write_text(json.dumps(audited, indent=2, sort_keys=True) + '\n')
    return len(inventory.visited)


def reconcile(inventory, paths, baseline, out):
    """Join independently measured W0/A0 cells to S's actual ordered edits."""
    expected = defaultdict(list)
    for node in sorted(inventory.nodes.values(), key=lambda row: row['id']):
        if node['kind'] != 'patch' or node.get('population') not in ('P2.manifest', 'P3.manifest'):
            continue
        if node['target'] not in ('src/core/pure_waits.c', 'src/core/pure_accounting.c'):
            continue
        suite = node['population'].split('.')[0]
        key = (node['target'], suite + ':' + node['recipe'])
        expected[key].append((base64.b64decode(node['before']).decode(),
                              base64.b64decode(node['after']).decode(), node['limit']))
    reports = []
    for path in paths:
        data = json.loads(path.read_text())
        require(data.get('baseline') == baseline, 'REACH_BASELINE ' + str(path))
        rows = data.get('recipes')
        require(isinstance(rows, dict) and rows, 'REACH_RECIPES ' + str(path))
        family = 'W' if 'population_by_source' in data else 'A'
        target = 'src/core/pure_waits.c' if family == 'W' else 'src/core/pure_accounting.c'
        routes = ('batch', 'external', 'retained_evaluate', 'retained_candidate', 'retained_call') if family == 'W' else (
            'batch', 'external', 'retained_region', 'retained_observation')
        wanted = {key[1]: edits for key, edits in expected.items() if key[0] == target}
        manifest, additional = {}, []
        for identifier, row in rows.items():
            source = row.get('source', '').split('.')[0]
            name = row.get('name', row.get('recipe'))
            if source not in ('P2', 'P3'):
                cells = row.get('cells', row.get('routes', {}))
                require(set(cells) == set(routes), 'REACH_ROUTE_POPULATION ' + identifier)
                additional.append(dict(id=identifier, source=row.get('source'),
                    reason='additional population outside the pinned P2/P3 manifest denominator',
                    cells={route: {key: cell[key] for key in ('built', 'reached', 'killed', 'applicable', 'reason')
                                   if key in cell} for route, cell in cells.items()}))
                continue
            key = source + ':' + name
            require(key not in manifest, 'REACH_RECIPE_DUPLICATE ' + key)
            edits = row.get('edits', [])
            manifest[key] = (identifier, row, [(edit['anchor'], edit['replacement'],
                edit.get('limit', edit.get('replacement_limit', -1))) for edit in edits
                if Path(edit['target']).name == Path(target).name])

        def compare_keys(actual):
            missing, extra = sorted(wanted.keys() - actual.keys()), sorted(actual.keys() - wanted.keys())
            require(not missing and not extra, 'REACH_RECIPE_POPULATION ' + json.dumps(
                dict(family=family, missing=missing, extra=extra), sort_keys=True))

        def compare_edits(actual):
            compare_keys(actual)
            for key, edits in wanted.items():
                require(edits == actual[key][2], 'REACH_PATCH_BYTES ' + family + ' ' + key)

        compare_edits(manifest)
        totals = {route: dict(population=len(manifest), built=0, reached=0, killed=0) for route in routes}
        non_applicable = []
        for key, (identifier, row, _) in manifest.items():
            cells = row.get('cells', row.get('routes', {}))
            require(set(cells) == set(routes), 'REACH_ROUTE_POPULATION ' + key)
            for route, cell in cells.items():
                for field in ('built', 'reached', 'killed'):
                    require(type(cell.get(field)) is bool, 'REACH_CELL_TYPE ' + key + '/' + route + '/' + field)
                    totals[route][field] += cell[field]
                require(not cell['killed'] or cell['built'] and cell['reached'], 'REACH_INVALID_KILL ' + key + '/' + route)
                reason = cell.get('reason', '')
                if cell.get('applicable') is False or reason.startswith('not applicable:'):
                    require(bool(reason), 'REACH_NON_APPLICABLE_REASON ' + key + '/' + route)
                    non_applicable.append(dict(recipe=identifier, route=route, reason=reason))
        for item in additional:
            for route, cell in item['cells'].items():
                for field in ('built', 'reached', 'killed'):
                    require(type(cell.get(field)) is bool, 'REACH_CELL_TYPE ' + item['id'] + '/' + route + '/' + field)
                reason = cell.get('reason', '')
                if cell.get('applicable') is False or reason.startswith('not applicable:'):
                    require(bool(reason), 'REACH_NON_APPLICABLE_REASON ' + item['id'] + '/' + route)
                    non_applicable.append(dict(recipe=item['id'], route=route, reason=reason, population='additional'))
        # Structural RED controls modify only independent receipt copies.
        first = next(iter(manifest))
        changed = dict(manifest);del changed[first]
        try:
            compare_keys(changed)
        except AssertionError as error:
            require(str(error).startswith('REACH_RECIPE_POPULATION '), 'REACH_CONTROL_UNRELATED')
            print(f'RECONCILE_CONTROL {family} dropped-recipe RED assertion=REACH_RECIPE_POPULATION', flush=True)
        else:
            raise AssertionError('REACH_CONTROL_SURVIVED dropped-recipe')
        changed = {key: (identifier, row, list(edits)) for key, (identifier, row, edits) in manifest.items()}
        identifier, row, edits = changed[first]
        require(edits, 'REACH_CONTROL_NO_PATCH')
        edits[0] = (edits[0][0], edits[0][1] + '\n/* receipt control */', edits[0][2])
        try:
            compare_edits(changed)
        except AssertionError as error:
            require(str(error).startswith('REACH_PATCH_BYTES '), 'REACH_CONTROL_UNRELATED')
            print(f'RECONCILE_CONTROL {family} altered-receipt RED assertion=REACH_PATCH_BYTES', flush=True)
        else:
            raise AssertionError('REACH_CONTROL_SURVIVED altered-receipt')
        report = dict(family=family, input=str(path), input_sha256=sha(path.read_bytes()), baseline=baseline,
                      manifest_recipes=len(manifest), additional=additional, routes=totals,
                      non_applicable=non_applicable, candidate=data.get('candidate'),
                      policy='all build/reach/kill gaps retained; no semantic outcome is inferred by H')
        reports.append(report)
        print(f'REACH_RECONCILIATION {family} manifest_recipes={len(manifest)} additional={len(additional)} '
              f'ordered_patch_differences=0 non_applicable_cells={len(non_applicable)} PASS', flush=True)
    (out / 'reach-reconciliation.json').write_text(json.dumps(reports, indent=2, sort_keys=True) + '\n')


def cached_reconcile(args, out):
    stamp = json.loads((out / 'inventory-complete.json').read_text())
    require(stamp['baseline'] == args.baseline, 'INVENTORY_CACHE_BASELINE')
    for name in ('baseline-hashes.json', 'patch-receipts.json'):
        require(sha((out / name).read_bytes()) == stamp['sha256'][name], 'INVENTORY_CACHE_RECEIPT ' + name)
    require(sha(Path(__file__).read_bytes()) == stamp['runner_sha256'], 'INVENTORY_CACHE_RUNNER')
    require(sha(Path(__file__).with_name('ordinary_product.py').read_bytes()) == stamp['helper_sha256'],
            'INVENTORY_CACHE_HELPER')
    hashes = json.loads((out / 'baseline-hashes.json').read_text())
    for path in SOURCES:
        data = subprocess.check_output(['git', 'show', args.baseline + ':' + path], cwd=ROOT)
        require(sha(data) == hashes[path], 'INVENTORY_CACHE_SOURCE ' + path)
    nodes = json.loads((out / 'patch-receipts.json').read_text())
    inventory = SimpleNamespace(nodes={node['id']: node for node in nodes})
    unique = len(enforce(inventory))
    print(f'ANCHOR_ENFORCEMENT baseline={args.baseline} candidate=HEAD unique={unique} '
          'missing=0 duplicated=0 PASS cached_receipts=verified', flush=True)
    reconcile(inventory, args.reconcile, args.baseline, out)


def main():
    global ACTIVE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', required=True)
    parser.add_argument('--exercise-all', action='store_true')
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--enforce', action='store_true', help='explicit spelling; enforcement is always run')
    parser.add_argument('--reconcile', type=Path, nargs='+', help='W0/A0 reach JSON; may reuse a completed --out')
    args = parser.parse_args()
    if not args.exercise_all and not args.reconcile:
        parser.error('select --exercise-all or --reconcile')
    out = outside(args.out)
    try:
        if not args.exercise_all:
            cached_reconcile(args, out)
            return 0
        (out / 'inventory-complete.json').unlink(missing_ok=True)
        runner_sha256 = sha(Path(__file__).read_bytes())
        helper_sha256 = sha(Path(__file__).with_name('ordinary_product.py').read_bytes())
        with tempfile.TemporaryDirectory(prefix='pgwt-anchor-inventory-') as name:
            root = Path(name).resolve() / 'S'
            hashes = extract(args.baseline, root)
            (out / 'baseline-hashes.json').write_text(json.dumps(hashes, indent=2, sort_keys=True) + '\n')
            ACTIVE = inventory = Inventory(root)
            work = Path(name).resolve() / 'patches';work.mkdir()
            # The extracted runners retain read-only access to historical git
            # objects through the original worktree's git-dir, never a clone.
            os.environ['GIT_DIR'] = subprocess.check_output(['git', 'rev-parse', '--absolute-git-dir'], cwd=ROOT,
                                                            text=True).strip()
            os.environ['GIT_WORK_TREE'] = str(root)
            exercise(inventory, work)
            supplementary_inventory(inventory, work)
            sites = audit_sites(inventory, out)
            for receipt in inventory.writes:
                inventory.verify(receipt['node'])
            rows = populations(inventory, out)
            ordered_owners(inventory, out)
            anchors = enforce(inventory)
            print(f'ANCHOR_ENFORCEMENT baseline={args.baseline} candidate=HEAD unique={len(anchors)} '
                  'missing=0 duplicated=0 PASS', flush=True)
            if args.controls:
                controls(inventory, anchors)
            if args.reconcile:
                reconcile(inventory, args.reconcile, args.baseline, out)
            for filename, values in (('patch-receipts.json', [inventory.nodes[key] for key in sorted(inventory.nodes)]),
                                     ('write-receipts.json', inventory.writes), ('copy-receipts.json', inventory.copies),
                                     ('recipes.json', inventory.recipes)):
                (out / filename).write_text(json.dumps(values, indent=2, sort_keys=True) + '\n')
            stamp = dict(baseline=args.baseline, runner_sha256=runner_sha256, helper_sha256=helper_sha256,
                boundary_source_sha256=sha(Path(__file__).with_name('boundary_source.py').read_bytes()),
                u4_runner_sha256=sha(Path(__file__).with_name('a_reach.py').read_bytes()),
                u4_helper_sha256=sha(Path(__file__).with_name('ordinary_accounting.py').read_bytes()),
                sha256={name: sha((out / name).read_bytes()) for name in (
                    'baseline-hashes.json', 'patch-receipts.json', 'write-receipts.json',
                    'copy-receipts.json', 'recipes.json', 'key-owners.json')})
            (out / 'inventory-complete.json').write_text(json.dumps(stamp, indent=2, sort_keys=True) + '\n')
            keys = {key for node in inventory.nodes.values() if node['kind'] in ('patch', 'whole-source-substitution')
                    for key in recipe_keys(node)}
            print(f'ANCHOR_INVENTORY PASS recipes={len(keys)} exercises={len(inventory.recipes)} writes={len(inventory.writes)} '
                  f'audited_sites={sites} patch_only=1 built_reached_killed=not_measured receipts={out}', flush=True)
        return 0
    except (AssertionError, OSError, subprocess.SubprocessError) as error:
        print('ANCHOR_INVENTORY FAIL ' + str(error), file=sys.stderr, flush=True)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
