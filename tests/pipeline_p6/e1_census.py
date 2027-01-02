#!/usr/bin/env python3
"""Static macro-1 census of native P6 recipes; no runtime-kill claims.

Retained recipes run their actual nested applicators and transport constructors.
Clean and patched C occupy identical paths under an external temporary tree.
Line-location directives are removed; comparisons preserve every C token
and literal, disregarding only whitespace between lexical tokens.
"""
import argparse
import ast
from collections import Counter, defaultdict
import copy
import difflib
import hashlib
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
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tests'))


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def patched(source, edits):
    for edit in edits:
        before, after = edit[:2]
        count = edit[2] if len(edit) > 2 else 1
        require(source.count(before) == count, 'E1_CENSUS BAD_ANCHOR ' + repr(before[:100]))
        source = source.replace(before, after)
    return source


class Census:
    def __init__(self, out, macro):
        self.out = out
        self.cc = shlex.split(os.environ.get('CC') or 'clang')
        self.macro = macro
        self.rows = []
        (out / 'patches').mkdir()
        self.command_log = (out / 'commands.jsonl').open('w')
        self.result_log = (out / 'recipes.jsonl').open('w')

    def preprocess(self, path, *, flags=()):
        command = self.cc + ['-E', '-std=c11', '-DPGWT_P6_EXTERNAL_BUILD=' + self.macro,
            '-I' + str(path.parent), '-I' + str(CORE), '-I' + str(HERE)] + list(flags) + [str(path)]
        # Includes can change between sides; cache only complete preprocessor
        # outputs after invocation, never by the main file's hash alone.
        result = subprocess.run(command, capture_output=True, text=True, timeout=120)
        self.command_log.write(json.dumps(dict(argv=command, exit=result.returncode)) + '\n')
        self.command_log.flush()
        require(result.returncode == 0, 'E1_CENSUS PREPROCESS_ERROR ' + shlex.join(command) + '\n' + result.stderr)
        text = ''.join(line for line in result.stdout.splitlines(keepends=True)
                       if not re.match(r'^\s*#\s+\d+\s+"', line))
        # Compiler line padding and statement formatting do not change C
        # tokens. Preserve literal contents and all punctuator/number tokens.
        tokens = re.findall(r'''(?:u8|[uUL])?"(?:\\.|[^"\\])*"|(?:[uUL])?'(?:\\.|[^'\\])*'|(?:[0-9]|\.[0-9])(?:(?:[eEpP][+-])|[\w.])*|[A-Za-z_$][\w$]*|>>=|<<=|\.\.\.|->|\+\+|--|<<|>>|<=|>=|==|!=|&&|\|\||\*=|/=|%=|\+=|-=|&=|\^=|\|=|##|\S''', text)
        return json.dumps(tokens, ensure_ascii=False, separators=(',', ':'))

    def record(self, population, name, files, *, assertion='native checker', flags=(), non_c=False, reason=None):
        results = []
        for path, clean, changed in files:
            path.write_text(clean)
            before = self.preprocess(path, flags=flags)
            path.write_text(changed)
            after = self.preprocess(path, flags=flags)
            results.append(dict(source=path.name, clean_sha256=digest(before),
                patched_sha256=digest(after), patch_sha256=digest(changed), active=before != after))
        classification = 'ACTIVE' if any(r['active'] for r in results) else 'NON-C' if non_c else 'DEAD'
        patch = ''.join(''.join(difflib.unified_diff(clean.splitlines(keepends=True), changed.splitlines(keepends=True),
                            fromfile='clean/' + path.name, tofile='patched/' + path.name))
                        for path, clean, changed in files)
        patch_file = self.out / 'patches' / (str(len(self.rows)) + '.diff')
        patch_file.write_text(patch)
        row = dict(population=population, id=name, classification=classification, files=results,
                   patch_file=str(patch_file), patch_sha256=digest(patch),
                   assertion=assertion, disposition='runtime reach required' if classification == 'ACTIVE' else
                   'Python-only; runtime reach required' if classification == 'NON-C' else
                   reason or 'not applicable at selected macro; changed C excluded by preprocessing')
        self.rows.append(row)
        self.result_log.write(json.dumps(row, sort_keys=True) + '\n'); self.result_log.flush()
        print('E1_CENSUS_RECIPE ' + json.dumps(row, sort_keys=True), flush=True)
        return row

    def tree_record(self, population, name, directory, clean, changed, *, flags=(), non_c=False):
        # Every TU sees all of that side's headers/includes, at the same paths.
        outputs = []
        for side in (clean, changed):
            for path in directory.iterdir():
                if path.is_file(): path.unlink()
            for name_, text in side.items():
                (directory / name_).write_text(text)
            values = {}
            for filename in ('driver.c', 'pure_stream.c', 'pure_waits.c', 'pure_accounting.c', 'pure_life.c'):
                values[filename] = digest(self.preprocess(directory / filename, flags=flags))
            outputs.append(values)
        files = [dict(source=n, clean_sha256=outputs[0][n], patched_sha256=outputs[1][n],
                      active=outputs[0][n] != outputs[1][n]) for n in outputs[0]]
        classification = 'ACTIVE' if any(r['active'] for r in files) else 'NON-C' if non_c else 'DEAD'
        patch = ''.join(''.join(difflib.unified_diff(clean.get(n, '').splitlines(keepends=True), changed.get(n, '').splitlines(keepends=True),
                            fromfile='clean/' + n, tofile='patched/' + n)) for n in sorted(set(clean) | set(changed)))
        patch_file = self.out / 'patches' / (str(len(self.rows)) + '.diff')
        patch_file.write_text(patch)
        row = dict(population=population, id=name, classification=classification, files=files,
                   patch_file=str(patch_file), patch_sha256=digest(patch), assertion='native retained assertion',
                   disposition='runtime reach required' if classification == 'ACTIVE' else
                   'Python-only; runtime reach required' if non_c else
                   'not applicable at selected macro; recipe changes only preprocessor-excluded C')
        self.rows.append(row); self.result_log.write(json.dumps(row, sort_keys=True) + '\n'); self.result_log.flush()
        print('E1_CENSUS_RECIPE ' + json.dumps(row, sort_keys=True), flush=True)
        return row


def snapshot(directory):
    return {p.name: p.read_text() for p in directory.iterdir() if p.suffix in ('.c', '.h', '.py')}


def retained(census, work):
    contract = load(HERE / 'contract_mutants.py', 'e1_census_contract')
    p2 = load(ROOT / 'tests/test_pipeline_p2.py', 'e1_census_p2')
    p3 = load(ROOT / 'tests/test_pipeline_p3.py', 'e1_census_p3')
    program = ast.parse((HERE / 'contract_mutants.py').read_text())
    native_run = subprocess.run
    commands = []
    def capture(command, **kwargs):
        commands.append(list(command))
        return types.SimpleNamespace(returncode=0, stdout='', stderr='')
    for family, runner, parent, builder, filename in (
        ('WM', p2, 'waits_suite', contract.waits_build, 'pipeline_p2'),
        ('AM', p3, 'accounting_suite', contract.accounting_build, 'pipeline_p3')):
        manifest = load(ROOT / 'tests' / filename / 'mutants.py', 'e1_census_' + family)
        outer = next(n for n in program.body if isinstance(n, ast.FunctionDef) and n.name == parent)
        function = copy.deepcopy(next(n for n in ast.walk(outer) if isinstance(n, ast.FunctionDef) and n.name == 'mutate'))
        namespace = dict(vars(contract), p2=p2, p3=p3, compiler=os.environ.get('CC') or 'clang')
        exec(compile(ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[])),
                     str(HERE / 'contract_mutants.py'), 'exec'), namespace)
        clean_dir = work / ('clean-' + family)
        try:
            subprocess.run = capture
            runner.sources(clean_dir)
            if family == 'WM':
                for name_ in ('pure_waits.c', 'adapter.c'):
                    path = clean_dir / name_
                    path.write_text('void pgwt_p2_mutant_reached(void);\n' + path.read_text())
            builder(clean_dir, os.environ.get('CC') or 'clang', p3)
        finally:
            subprocess.run = native_run
        clean_base = snapshot(clean_dir)
        for number, definition in enumerate(manifest.MUTANTS):
            directory = work / ('retained-' + family + '-' + str(number))
            try:
                subprocess.run = capture
                namespace['mutate'](directory, definition, *(() if family == 'WM' else (None,)))
            finally:
                subprocess.run = native_run
            changed = snapshot(directory)
            clean = dict(clean_base)
            if family == 'AM':
                # Preserve prototype placement through the same constructor,
                # before its statement formatter and adapter/include rewrites.
                shutil.rmtree(clean_dir)
                runner.sources(clean_dir)
                for edit in [definition] + definition.get('extra', []):
                    target = clean_dir / edit.get('filename', 'pure_accounting.c')
                    if target.suffix == '.c':
                        target.write_text('extern void pgwt_a_mutant_reached(void);\n' + target.read_text())
                try:
                    subprocess.run = capture
                    builder(clean_dir, os.environ.get('CC') or 'clang', p3)
                finally:
                    subprocess.run = native_run
                clean = snapshot(clean_dir)
            flags = ['-DPGWT_ACCOUNTING_TEST'] if family == 'AM' else []
            if family == 'AM': flags += ['-include', str(directory / 'life_counter.h')]
            non_c = any(name_.endswith('.py') and text != clean.get(name_)
                        for name_, text in changed.items())
            row = census.tree_record('retained-' + family, definition['name'], directory,
                                     clean, changed, flags=flags, non_c=non_c)
            if family == 'AM' and definition.get('filename') == 'pure_waits.c' and definition.get('field') == 'counts':
                duplicate = dict(row, population='five-count')
                census.rows.append(duplicate); census.result_log.write(json.dumps(duplicate) + '\n')
            shutil.rmtree(directory)
        unavailable = ([dict(name=n, reason=r) for n, r in manifest.UNEXPRESSIBLE.items()]
                       if family == 'WM' else manifest.NOT_EXPRESSED)
        for definition in unavailable:
            row = dict(population='retained-' + family, id=definition['name'], classification='NON-C',
                       files=[], assertion='native not-expressed accounting', disposition=definition['reason'])
            census.rows.append(row); census.result_log.write(json.dumps(row) + '\n')
            print('E1_CENSUS_RECIPE ' + json.dumps(row, sort_keys=True), flush=True)
        shutil.rmtree(clean_dir)


def direct(census, work):
    from pipeline_p6 import frontier, product_edits, mutants
    hooks = load(ROOT / 'tests/pipeline_build_hooks.py', 'e1_census_hooks')
    directory = work / 'direct'; directory.mkdir()
    def record(population, name, filename, edits, assertion='native checker'):
        source = (CORE / filename).read_text()
        changed = patched(source, edits)
        return census.record(population, name, [(directory / filename, source, changed)], assertion=assertion, flags=('-DPGWT_ACCOUNTING_TEST',))
    for definition in frontier.EDITS:
        before, after = definition['before'], definition['after']
        edits = list(zip(before, after)) if isinstance(before, list) else [(before, after)]
        record('frontier', definition['row'], 'pure_life.c', edits, definition.get('mode', 'representation'))
    for definition in product_edits.SEMANTIC + [product_edits.NO_TRUNCATE, product_edits.PUBLICATION, product_edits.UNCHARGED]:
        filename = 'pure_accounting.c' if definition['kind'] == 'accounting' else 'pure_life.c'
        record('product', definition['name'], filename, definition['edits'])
    native = ast.parse((ROOT / 'tests/test_pipeline_p6.py').read_text())
    owner = next(n for n in native.body if isinstance(n, ast.FunctionDef) and n.name == 'existing_product_edits')
    existing_names = ast.literal_eval(next(n.value for n in owner.body if isinstance(n, ast.Return)))
    found = set()
    for key, definition in vars(mutants).items():
        if not isinstance(definition, dict) or 'name' not in definition:
            continue
        edits = definition.get('edits', [(definition.get('before'), definition.get('after'))])
        result = record('named-work', definition['name'], 'pure_life.c', edits)
        short = definition['name'].removeprefix('PRODUCT-')
        if short in existing_names:
            found.add(short)
            duplicate = dict(result, population='product')
            census.rows.append(duplicate); census.result_log.write(json.dumps(duplicate) + '\n')
    require(found == existing_names, 'E1_CENSUS existing product inventory omitted')
    source = (CORE / 'pure_life.c').read_text()
    for name, before, after, label, distinct in hooks.definitions(6, source):
        changed = hooks.replace_once(source, before, after)
        clean = source
        if distinct:
            clean, changed = hooks.distinct_errors(clean), hooks.distinct_errors(changed)
        census.record('build-hooks', name, [(directory / 'pure_life.c', clean, changed)], assertion=label, flags=('-DPGWT_ACCOUNTING_TEST',))


def focused(census, work):
    # Reuse the repository's audited backward dependency slicer. Reclassify
    # compiler endpoints as source-write endpoints, so its retained slice
    # executes recipe construction without numerical runs or compilation.
    sys.path.insert(0, str(HERE))
    from anchor_inventory import slice_block
    directory = work / 'focused'; directory.mkdir()
    class Capture:
        def __init__(self):
            self.function = ''
            self.population = ''
            self.number = 0
        def write_text(self, destination, *args, **kwargs):
            if kwargs.get('macro', '1') != '1':
                return Path(destination) / 'driver'
            source = kwargs.get('accounting') or kwargs.get('source')
            source_path = source if isinstance(source, Path) else None
            if source_path is not None:
                source = source_path.read_text()
            if source is None and len(args) >= 2 and isinstance(args[1], str):
                source = args[1]
            pair = kwargs.get('mutant') or kwargs.get('shared_mutant')
            filename = ('pure_waits.c' if self.population == 'focused-waits' else
                        'pure_life_build.c' if self.population == 'focused-life-build' else 'pure_accounting.c')
            if pair is not None:
                before = (CORE / filename).read_text()
                source = patched(before, [pair])
            if source is not None and isinstance(source, str) and ('#include' in source or pair is not None):
                if filename == 'pure_accounting.c' and 'PGWT_PURE_LIFE_BUILD' in source:
                    filename = 'pure_life_build.c'
                before = (CORE / filename).read_text()
                if source != before:
                    label = self.function + '/' + (source_path.stem if source_path else Path(destination).name)
                    target = directory / filename
                    if self.population == 'focused-life-build':
                        census.record(self.population + '-bare', label, [(target, before, source)],
                                      reason='not applicable in the observer-free object; PGWT_LB_FAMILY metadata is compiled out')
                        hook = directory / 'life-build-hooks.h'
                        hook.write_text((HERE / 'rebuild_memory_hooks.h').read_text() +
                            '\nvoid p6_lb_family(const void *, const char *, unsigned, __UINT64_TYPE__, int);\n'
                            '#define PGWT_LB_FAMILY(e,n,t,c,b) p6_lb_family(e,n,t,c,b)\n'
                            'void p6_lb_mutant_reached(void);\n')
                        census.record(self.population + '-observed', label, [(target, before, source)],
                            flags=('-include', str(hook), '-include', str(HERE / 'rebuild_memory_product.h')))
                    else:
                        census.record(self.population, label, [(target, before, source)],
                                      flags=('-DPGWT_ACCOUNTING_TEST',))
                    self.number += 1
            result = Path(destination) / 'driver'
            return (result, None) if self.population == 'focused-life-build' else result
    capture = Capture()
    class Endpoints(ast.NodeTransformer):
        def visit_Assert(self, node):
            if any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'count'
                   for n in ast.walk(node.test)):
                return ast.Expr(ast.Call(ast.Name('require', ast.Load()),
                    [node.test, node.msg or ast.Constant('E1_CENSUS focused unique-anchor assertion')], []))
            return node
        def visit_Call(self, node):
            node = self.generic_visit(node)
            if (isinstance(node.func, ast.Attribute) and node.func.attr == 'build' or
                isinstance(node.func, ast.Name) and node.func.id == 'build'):
                node.func = ast.Attribute(ast.Name('census_capture', ast.Load()), 'write_text', ast.Load())
            return node
    for filename, names, population in (
        ('external_life_build.py', ('mutants',), 'focused-life-build'),
        ('external_waits.py', ('semantic_kills', 'publication_token_kill'), 'focused-waits'),
        ('external_accounting.py', ('kills', 'a1a_controls', 'a1b_controls', 'a1c_controls',
          'a2a_controls', 'a2b_controls', 'a3a_controls', 'a3b_controls', 'a4a_controls',
          'a4b_controls', 'a3b_retained_winner_control'), 'focused-accounting')):
        mod = load(HERE / filename, 'e1_census_focus_' + population)
        original_module = mod.module
        def module(path, name):
            imported = original_module(path, name)
            if hasattr(imported, 'show'):
                original_show = imported.show
                def show(candidate, target, _show=original_show):
                    return (ROOT / target).read_bytes() if str(candidate) in ('HEAD', revision) else _show(candidate, target)
                imported.show = show
            return imported
        revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
        program = ast.parse((HERE / filename).read_text())
        for name in names:
            function = copy.deepcopy(next(n for n in program.body if isinstance(n, ast.FunctionDef) and n.name == name))
            function = Endpoints().visit(function)
            function.body, _ = slice_block(function.body)
            namespace = dict(vars(mod), census_capture=capture, module=module, require=require)
            exec(compile(ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[])),
                         str(HERE / filename), 'exec'), namespace)
            child = directory / name; child.mkdir(exist_ok=True)
            capture.function, capture.population = name, population
            kwargs = {'work': child, 'baseline': child / 'clean-driver',
                      'baseline_binary': child / 'clean-driver', 'sanitize': False,
                      'reuse': None, 'scratch': child}
            import inspect
            arguments = {key: kwargs[key] for key in inspect.signature(namespace[name]).parameters if key in kwargs}
            namespace[name](**arguments)


def native_inventory():
    """Read required sizes from native checkers and their recipe declarations.

    This is independent of Census.rows and the record/capture filters. Literal
    inventories here are AST nodes in the native modules, never copied counts.
    """
    p2 = load(ROOT / 'tests/pipeline_p2/mutants.py', 'e1_inventory_wm')
    p3 = load(ROOT / 'tests/pipeline_p3/mutants.py', 'e1_inventory_am')
    hooks = load(ROOT / 'tests/pipeline_build_hooks.py', 'e1_inventory_hooks')
    def program(path):
        return ast.parse(path.read_text())
    def function(path, name):
        return next(n for n in program(path).body if isinstance(n, ast.FunctionDef) and n.name == name)
    def literal_size(function_, variable):
        node = next(n.value for n in function_.body if isinstance(n, ast.Assign) and
                    any(isinstance(t, ast.Name) and t.id == variable for t in n.targets))
        require(isinstance(node, (ast.Tuple, ast.List, ast.Dict)), 'E1_CENSUS native literal inventory ' + variable)
        return len(node.keys if isinstance(node, ast.Dict) else node.elts)
    def loop_size(function_, target):
        node = next(n.iter for n in function_.body if isinstance(n, ast.For) and ast.unparse(n.target) == target)
        return len(node.elts)
    def required_length(path, variable, function_name=None):
        values = []
        for node in ast.walk(function(path, function_name) if function_name else program(path)):
            if isinstance(node, ast.Compare) and any(isinstance(n, ast.Call) and
                isinstance(n.func, ast.Name) and n.func.id == 'len' and
                any(isinstance(a, ast.Name) and a.id == variable for a in n.args) for n in ast.walk(node)):
                values += [n.value for n in node.comparators if isinstance(n, ast.Constant) and type(n.value) is int]
        require(len(values) == 1, 'E1_CENSUS native required size ' + variable)
        return values[0]
    life = function(HERE / 'external_life_build.py', 'mutants')
    waits = function(HERE / 'external_waits.py', 'semantic_kills')
    accounting = HERE / 'external_accounting.py'
    functions = {n.name: n for n in program(accounting).body if isinstance(n, ast.FunctionDef)}
    # Native singleton builds are separately located, so removing one from the
    # capture cannot silently shrink the expected population.
    def singleton(function_, marker):
        aliases = {t.id: n.value for n in function_.body if isinstance(n, ast.Assign)
                   for t in n.targets if isinstance(t, ast.Name)}
        def contains(node):
            nodes = list(ast.walk(node))
            nodes += [child for item in list(nodes) if isinstance(item, ast.Name) and item.id in aliases
                      for child in ast.walk(aliases[item.id])]
            return any(isinstance(a, ast.Constant) and a.value == marker for a in nodes)
        calls = [n for n in ast.walk(function_) if isinstance(n, ast.Call) and
                 (isinstance(n.func, ast.Attribute) and n.func.attr == 'build' or
                  isinstance(n.func, ast.Name) and n.func.id == 'build') and
                 contains(n)]
        require(len(calls) == 1, 'E1_CENSUS native singleton ' + marker)
        return len(calls)
    a = literal_size(functions['kills'], 'mutations')
    a += sum(literal_size(functions[n], 'names') for n in ('a1a_controls', 'a1b_controls', 'a1c_controls', 'a2a_controls'))
    # a1b: its reverse-raw-start singleton and the two feed mismatch recipes.
    a += singleton(functions['a1b_controls'], 'a1b-reverse-start')
    a += loop_size(functions['a1b_controls'], '(label, after)')
    # a2a's swap dictionary is an additional recipe in the native loop.
    swap = next(n.value for n in functions['a2a_controls'].body if isinstance(n, ast.Assign) and
                any(isinstance(t, ast.Name) and t.id == 'swap' for t in n.targets))
    require(isinstance(swap, ast.Call) and isinstance(swap.func, ast.Name) and swap.func.id == 'dict', 'E1_CENSUS native swap')
    a += 1
    a += sum(literal_size(functions[n], 'controls') for n in ('a2b_controls', 'a3a_controls'))
    a += sum(loop_size(functions[n], '(name, function)') for n in ('a3b_controls', 'a4a_controls'))
    a += literal_size(functions['a4b_controls'], 'patches') + singleton(functions['a4b_controls'], 'a4b-probe')
    retained = functions['a3b_retained_winner_control']
    macros = ast.literal_eval(next(n.iter for n in retained.body if isinstance(n, ast.For)))
    a += macros.count('1')
    w = literal_size(waits, 'changes')
    token = function(HERE / 'external_waits.py', 'publication_token_kill')
    w += singleton(token, 'W_SOURCE_TOKEN')
    lb = sum(literal_size(life, n) for n in ('edits', 'inventory_edits'))
    expected = {
        'retained-WM': required_length(ROOT / 'tests/test_pipeline_p2.py', 'definitions', 'mutants'),
        'retained-AM': sum(p3.VARIANT_COUNTS.values()),
        'five-count': sum(d.get('filename') == 'pure_waits.c' and d.get('field') == 'counts' for d in p3.MUTANTS),
        'frontier': required_length(HERE / 'frontier.py', 'selected'),
        'product': required_length(ROOT / 'tests/test_pipeline_p6.py', 'product_outcomes'),
        'named-work': sum(isinstance(n, ast.Assign) and isinstance(n.value, ast.Dict) and
                          any(isinstance(k, ast.Constant) and k.value == 'name' for k in n.value.keys)
                          for n in program(HERE / 'mutants.py').body),
        'build-hooks': hooks.MUTANT_COUNTS[6],
        'focused-life-build-bare': lb, 'focused-life-build-observed': lb,
        'focused-waits': w, 'focused-accounting': a,
    }
    require(len(p2.MUTANTS) + len(p2.UNEXPRESSIBLE) == expected['retained-WM'], 'E1_CENSUS native WM inventory')
    return expected


def check_inventory(rows, expected):
    actual = Counter(r['population'] for r in rows if r['population'] != 'controls')
    require(actual == Counter(expected), 'E1_CENSUS population inventory expected=' + repr(expected) + ' actual=' + repr(dict(actual)))


def classification(row, expected):
    require(row['classification'] == expected, 'E1_CENSUS control wrong classification ' + row['id'] +
            ' expected=' + expected + ' actual=' + row['classification'])


def controls(census, work):
    path = work / 'control.c'
    source = (CORE / 'pure_life.c').read_text()
    sensitive = []
    for name, anchor, expected in (
        ('macro-zero-arm', 'if (!rc) rc = pgwt_waits_evaluate_retained(&m->input, &cursor, &m->config.memory, &sink, &result, &m->store_zero);', 'DEAD'),
        ('macro-one-arm', 'rc = pgwt_waits_evaluate_external(&env, &m->input, &cursor, &sink, &result, &m->store_zero);', 'ACTIVE')):
        changed = patched(source, [(anchor, anchor.replace('&m->store_zero', 'NULL'))])
        row = census.record('controls', name, [(work / 'pure_life.c', source, changed)])
        print('E1_CENSUS_CONTROL macro=' + census.macro + ' name=' + name + ' classification=' + row['classification'], flush=True)
        sensitive.append((row, expected))
    failures = []
    for row, expected in sensitive:
        try:
            classification(row, expected)
        except AssertionError as error:
            failures.append(str(error))
            print('E1_CENSUS_CONTROL FAIL macro=' + census.macro + ' name=' + row['id'] +
                  ' assertion=' + str(error), flush=True)
            continue
        broken = dict(row, classification='ACTIVE' if expected == 'DEAD' else 'DEAD')
        try:
            classification(broken, expected)
        except AssertionError as error:
            print('E1_CENSUS_CONTROL RED name=' + row['id'] + ' assertion=' + str(error), flush=True)
        else:
            raise AssertionError('E1_CENSUS classification control survived')
    require(not failures, '; '.join(failures))
    for name, source, edits, expected in (
        ('excluded', '#if 0\nint e1 = 1;\n#endif\nint live = 1;\n', [('int e1 = 1;', 'int e1 = 2;')], 'DEAD'),
        ('arithmetic', 'int e1(int x) { return x + 1; }\n', [('x + 1', 'x + 2')], 'ACTIVE')):
        row = census.record('controls', name, [(path, source, patched(source, edits))])
        classification(row, expected)
        print('E1_CENSUS_CONTROL PASS name=' + name + ' classification=' + expected, flush=True)
    for source in ('int unique;\n', 'int anchor;\nint anchor;\n'):
        try:
            patched(source, [('int anchor;', 'int changed;')])
        except AssertionError as error:
            require('BAD_ANCHOR' in str(error), 'E1_CENSUS unrelated anchor control')
            print('E1_CENSUS_CONTROL RED name=bad-anchor assertion=BAD_ANCHOR', flush=True)
        else:
            raise AssertionError('E1_CENSUS bad-anchor survived')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--macro', choices=('0', '1'), default='1')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    require(not out.exists() and not out.is_relative_to(ROOT), 'E1_CENSUS out must be fresh and external')
    out.mkdir(parents=True)
    census = Census(out, args.macro)
    expected = native_inventory()
    try:
        with tempfile.TemporaryDirectory(prefix='e1-census-') as name:
            work = Path(name)
            controls(census, work)
            retained(census, work)
            direct(census, work)
            focused(census, work)
        check_inventory(census.rows, expected)
        broken = list(census.rows)
        del broken[next(i for i, row in enumerate(broken) if row['population'] == 'frontier')]
        try:
            check_inventory(broken, expected)
        except AssertionError as error:
            print('E1_CENSUS_CONTROL RED name=drop-recipe assertion=' + str(error), flush=True)
        else:
            raise AssertionError('E1_CENSUS dropped recipe survived')
        populations = defaultdict(Counter)
        for row in census.rows:
            if row['population'] != 'controls': populations[row['population']][row['classification']] += 1
        for population, totals in sorted(populations.items()):
            print('E1_CENSUS_POPULATION ' + json.dumps(dict(population=population, **totals), sort_keys=True), flush=True)
        totals = Counter(row['classification'] for row in census.rows if row['population'] != 'controls')
        rows = [r for r in census.rows if r['population'] != 'controls']
        # These are repeated views of one native recipe, not new recipes.
        # Equal patch text in different native checkers remains distinct.
        owners = {'five-count': 'retained-AM', 'product': 'named-work',
                  'focused-life-build-bare': 'focused-life-build',
                  'focused-life-build-observed': 'focused-life-build'}
        distinct = len({(owners.get(r['population'], r['population']), r['id']) for r in rows})
        (out / 'totals.json').write_text(json.dumps(dict(macro=args.macro, rows=len(rows),
            distinct_recipes=distinct, populations=populations, totals=totals), indent=2) + '\n')
        print('E1_CENSUS COMPLETE macro=' + args.macro + ' rows=' + str(len(rows)) + ' distinct_recipes=' + str(distinct) + ' ACTIVE=' + str(totals['ACTIVE']) + ' DEAD=' + str(totals['DEAD']) + ' NON-C=' + str(totals['NON-C']), flush=True)
        return 0
    finally:
        census.command_log.close(); census.result_log.close()


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (AssertionError, OSError, subprocess.SubprocessError) as error:
        print('E1_CENSUS_ERROR ' + str(error), file=sys.stderr)
        sys.exit(1)
