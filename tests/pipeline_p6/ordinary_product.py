#!/usr/bin/env python3
"""P0: complete ordinary P6 product responses and per-case work versus a pin.

Run with check-lock.sh. --all invokes the unchanged P6 --all selection on both
trees (hours); --cases accepts comma-separated P6 selection names, e.g.
limit-diagnostic,resource-foundation,step1. Corpus sizes are never reduced. --baseline-receipts reuses only validated S;
HEAD always executes. --receipt-cache-self-test replays a full fresh pair and
checks cache rejection controls without re-running qualification.
The executable proxy tees streams, including interactive Popen protocols and
isolated candidate workers. It captures clean P6 builds, not fault-injected
source builds. Suite assertions still run normally. Receipts stay outside the
repository; temporary extracted sources are removed even on failure.
"""
import argparse
from collections import Counter
import hashlib
import importlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import uuid

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
COMPACT = 'receipt-set.json'
H_ARCHIVE = Path('/Users/dmitryfomin/pgwt-cache/p0-all-h-ae245ed7-S/all/S')
PIN = 'ecdcb1546e0d12ee3e1993dde15e38b14a32f5b0'
ORACLE_PINS = {
    'src/core/pure_life.c': '1efccb59a422f190a35aac8a982b13b707309adbec9af7863290fbb1e7030d3a',
    'src/core/pure_waits.c': '4b8e2b1630612d35217245727f0f9a0b6376a6a4d74a1a2b07cdeb1aaf76b9c7',
    'src/core/pure_accounting.c': '93b92e43ccf09dd71468a07da085b28f41ffe2df49486c305633afd551aa8555',
    'src/core/pure_sort.c': '36242684cd485ab5524c4e7f60b6ed558f927451c0b0105a892db38590018cbd',
    'src/core/pure_waits.h': '84a101da094a03ce6674ef910361705e4de49d382aec1f599b6c0e98d8ecb773',
    'src/core/pure_accounting.h': 'dab1133f003fd553946fa0b488d4d3c7ebcfd8ec37031ca4ec548a5b4b01a861',
    'src/core/pure_sort.h': '5efcc41057641c5ba67f143e64fc27d188cf9a54c9d6a36b602c79cc7732308c',
}


def require(condition, assertion):
    if not condition:
        raise AssertionError(assertion)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def driver_body(driver, destination):
    driver = Path(driver).resolve()
    text = driver.read_text()
    before = 'int main(int argc, char **argv)'
    require(text.count(before) == 1, 'P0_DRIVER_MAIN_ANCHOR')
    text = text.replace(before, 'int p0_ordinary_main(int argc, char **argv)', 1)
    # Keep every include rooted in the selected tree when this body is included
    # from the common P0 wrapper, whose own directory belongs to HEAD.
    text = re.sub(r'^#include "([^"]+)"',
                  lambda match: '#include ' + json.dumps(str(driver.parent / match[1])), text,
                  flags=re.MULTILINE)
    Path(destination).write_text(text)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, 'P0_CACHE_DUPLICATE_JSON_KEY ' + key)
            result[key] = value
        return result
    try:
        return json.loads(Path(path).read_text(), object_pairs_hook=unique)
    except (OSError, ValueError) as error:
        raise AssertionError('P0_CACHE_MISS ' + str(path) + ' ' + str(error)) from error


def normalized(data, tree, work):
    # Generated include paths and compile flags contain ephemeral extraction
    # directories. Bind their contents and roles, not those directory names.
    for path, replacement in ((work, '<work>'), (tree, '<tree>'), (ROOT, '<harness>')):
        for spelling in {str(path), str(Path(path).resolve())}:
            data = data.replace(spelling.encode(), replacement.encode())
    return data


def proxy_launcher(work):
    command = [sys.executable, '-B', str(Path(__file__).resolve()), '_proxy',
               str(Path(work) / 'driver.capture.json'), str(Path(work) / 'driver.native')]
    return '#!/bin/sh\nexec ' + shlex.join(command) + ' "$@"\n'


def build_identity(tree, work, command):
    tree, work = Path(tree), Path(work)
    generated = {}
    for path in sorted(work.iterdir()):
        if path.suffix in ('.c', '.h', '.inc', '.o') and path.is_file():
            generated[path.name] = sha(normalized(path.read_bytes(), tree, work))
    return dict(command=[normalized(str(arg).encode(), tree, work).decode() for arg in command],
                launcher_sha256=sha(normalized(proxy_launcher(work).encode(), tree, work)),
                generated=generated)


def compiler_identity():
    command = shlex.split(os.environ.get('CC') or 'clang')
    path = shutil.which(command[0])
    require(path is not None, 'P0_CACHE_COMPILER_IDENTITY missing compiler')
    return dict(command=command, path=str(Path(path).resolve()), sha256=file_sha(path),
                version=subprocess.check_output([*command, '--version'], text=True),
                cflags=os.environ.get('CFLAGS', ''),
                python=dict(path=sys.executable, sha256=file_sha(sys.executable), version=sys.version))


def tree_identities(tree):
    result = dict(source={}, runner={}, fixture={})
    for relative in ('src/core', 'tests', 'contracts'):
        for path in sorted((Path(tree) / relative).rglob('*')):
            name = path.relative_to(tree).as_posix()
            if (not path.is_file() or '__pycache__' in path.parts or
                    name.startswith(('tests/results/', 'tests/web_snapshots/'))):
                continue
            kind = ('source' if path.suffix in ('.c', '.h') else
                    'runner' if path.suffix in ('.py', '.sh') else 'fixture')
            result[kind][name] = file_sha(path)
    result['runner']['<harness>/ordinary_product.py'] = file_sha(__file__)
    result['source']['<harness>/ordinary_product.c'] = file_sha(Path(__file__).with_suffix('.c'))
    return result


def identity_worker(tree, recipes, output):
    """Regenerate build inputs through S's own runner, never its qualification.

    Only historical native objects are compiled. The product link command is
    captured without execution, just as on the fresh capture path.
    """
    tree = Path(tree).resolve()
    sys.path.insert(0, str(tree / 'tests'))
    p6 = importlib.import_module('test_pipeline_p6')
    from pipeline_p6 import migration
    identities = []
    for recipe in read_json(recipes):
        require(recipe in ('ordinary', 'migration'), 'P0_CACHE_BUILD_RECIPE ' + str(recipe))
        with tempfile.TemporaryDirectory(prefix='pgwt-p0-identity-') as name:
            work = Path(name) / 'build'
            captured = []
            original = subprocess.run
            def capture(command, *args, **kwargs):
                driver = str(tree / 'tests/pipeline_p6/driver.c')
                if isinstance(command, list) and driver in command:
                    body = work / 'p0_driver.inc'
                    driver_body(driver, body)
                    command = list(command)
                    command[command.index(driver)] = str(Path(__file__).with_suffix('.c'))
                    command += ['-DP0_P6_DRIVER=' + json.dumps(str(body)), '-I' + str(Path(driver).parent)]
                    captured.append(build_identity(tree, work, command))
                    return subprocess.CompletedProcess(command, 0, '', '')
                return original(command, *args, **kwargs)
            subprocess.run = capture
            try:
                if recipe == 'migration':
                    migration.build_native(work, os.environ.get('CC') or 'clang', p6.P3, p6.build, tree)
                else:
                    work.mkdir()
                    p6.build(work, os.environ.get('CC') or 'clang')
            finally:
                subprocess.run = original
            require(len(captured) == 1, 'P0_CACHE_BUILD_CAPTURE')
            identities.append(captured[0])
    Path(output).write_text(canonical(identities))
    return 0


def current_builds(tree, recipes, environment):
    with tempfile.TemporaryDirectory(prefix='pgwt-p0-identities-') as name:
        request, response = Path(name) / 'recipes.json', Path(name) / 'identities.json'
        request.write_text(canonical(recipes))
        command = [sys.executable, '-B', str(Path(__file__).resolve()), '_identity-worker',
                   str(tree), str(request), str(response)]
        subprocess.run(command, cwd=tree, env=environment, check=True, capture_output=True, text=True)
        return read_json(response)


def request_token(row):
    # The UUID names one receipt file. This logical token is stable across
    # independent runs; lists retain multiplicity and canonical comparison order.
    return json.dumps([row['builder'], row['command'], row['input_sha256']], sort_keys=True)


def product(row):
    return {key: row[key] for key in ('exit', 'stdout_sha256', 'stderr_sha256', 'files')}


def ordered_receipts(directory):
    return sorted(((path.stem, read_json(path)) for path in directory.glob('*.json')
                   if path.name != COMPACT),
                  key=lambda item: (item[1]['capture_order'], item[0]))


def seal(document):
    return sha(canonical({key: value for key, value in document.items() if key != 'sha256'}).encode())


def export_receipts(directory, *, label, revision, baseline, case, macro, tree, environment):
    entries, builds = [], {}
    for order, (receipt, row) in enumerate(ordered_receipts(directory)):
        manifest = read_json(row['inputs'])
        identity = manifest['identity']
        build_key = sha(canonical(identity).encode())
        recipe = 'migration' if row['builder'] == '-DPGWT_P6_MIGRATION' else 'ordinary'
        require(row['builder'] in ('', '-DPGWT_P6_MIGRATION'), 'P0_CACHE_BUILD_RECIPE')
        builds[build_key] = dict(recipe=recipe, identity=identity)
        entries.append(dict(receipt=receipt, token=request_token(row), case=row['case'], order=order,
                            product=product(row), totals=row['totals'], build=build_key,
                            receipt_sha256=file_sha(directory / (receipt + '.json')),
                            work_sha256=file_sha(directory / (receipt + '.work'))))
    document = dict(format=1, side=label, revision=revision, baseline=baseline, macro=macro,
                    case=case, request_count=len(entries), inventory=entries, identities=tree_identities(tree),
                    compiler=compiler_identity_for(environment), builds=builds)
    document['inventory_sha256'] = sha(canonical(entries).encode())
    document['sha256'] = seal(document)
    (directory / COMPACT).write_text(canonical(document) + '\n')


def compiler_identity_for(environment):
    # No global environment mutation: the worker records the effective flags.
    result = compiler_identity()
    result['cflags'] = environment.get('CFLAGS', '')
    return result


def cache_directory(directory, case):
    directory = Path(directory).resolve()
    for candidate in (directory, directory / case / 'S', directory / 'all' / 'S'):
        if (candidate / COMPACT).is_file():
            return candidate
    raise AssertionError('P0_CACHE_MISS ' + str(directory))


def validate_receipts(directory, document):
    entries = document['inventory']
    names = [entry['receipt'] for entry in entries]
    require(len(names) == len(set(names)), 'P0_CACHE_DUPLICATED_REQUEST')
    require(all(re.fullmatch(r'[0-9a-f]{32}', name) for name in names), 'P0_CACHE_RECEIPT_NAME')
    require(len(entries) == document['request_count'], 'P0_CACHE_OMITTED_REQUEST inventory count')
    actual = {path.stem for path in directory.glob('*.json') if path.name != COMPACT}
    require(set(names) <= actual, 'P0_CACHE_OMITTED_REQUEST missing receipt')
    require(actual <= set(names), 'P0_CACHE_EXTRA_REQUEST')
    require([entry['order'] for entry in entries] == list(range(len(entries))), 'P0_CACHE_REQUEST_ORDER')
    require(all(entry['case'] in (document['case'], 'step1') and
                entry['case'] == read_json(directory / (entry['receipt'] + '.json'))['case']
                for entry in entries), 'P0_CACHE_REQUEST_CASE')
    result = {}
    for entry in entries:
        name = entry['receipt']
        path = directory / (name + '.json')
        row = read_json(path)
        require(entry['product'] == product(row), 'P0_CACHE_PRODUCT_FIELD ' + name)
        require(entry['totals'] == row['totals'], 'P0_CACHE_WORK_TOTAL ' + name)
        require(entry['token'] == request_token(row), 'P0_CACHE_REQUEST_TOKEN ' + name)
        require(file_sha(path) == entry['receipt_sha256'], 'P0_CACHE_TAMPERED_RECEIPT ' + name)
        for channel in ('stdout', 'stderr'):
            stream = directory / (name + '.' + channel)
            require(stream.is_file() and file_sha(stream) == row[channel + '_sha256'],
                    'P0_CACHE_TAMPERED_RECEIPT ' + name + '.' + channel)
            row[channel] = str(stream)
        work = directory / (name + '.work')
        require(work.is_file() and file_sha(work) == entry['work_sha256'], 'P0_CACHE_TAMPERED_RECEIPT ' + name + '.work')
        totals = {'hooks.' + key: value for key, value in read_json(work).items()}
        require(len(totals) == 12 and all(type(value) is int for value in totals.values()) and
                totals == row['totals'], 'P0_CACHE_WORK_TOTAL ' + name)
        manifest = Path(row['inputs'])
        # Receipts are portable: only the build UUID, not its old absolute path,
        # selects the manifest next to the compact set.
        manifest = directory / 'builds' / manifest.parent.name / 'inputs.json'
        require(manifest.is_file() and file_sha(manifest) == row['inputs_sha256'],
                'P0_CACHE_TAMPERED_RECEIPT build ' + name)
        saved = read_json(manifest)
        require(entry['build'] in document['builds'] and
                saved['identity'] == document['builds'][entry['build']]['identity'],
                'P0_CACHE_SOURCE_IDENTITY build ' + name)
        for item in saved['generated_inputs'].values():
            generated = manifest.parent / Path(item['receipt']).name
            require(generated.is_file() and file_sha(generated) == item['sha256'],
                    'P0_CACHE_TAMPERED_RECEIPT generated ' + name)
        result.setdefault(entry['token'], []).append(row)
    require(sha(canonical(entries).encode()) == document['inventory_sha256'], 'P0_CACHE_INVENTORY_DIGEST')
    require(result, 'P0_CACHE_MISS empty inventory')
    require(set(document['builds']) == {entry['build'] for entry in entries}, 'P0_CACHE_EXTRA_BUILD')
    for values in result.values():
        values.sort(key=lambda row: json.dumps([row['exit'], row['stdout_sha256'], row['stderr_sha256'], row['files']]))
    return result


def _load_cache(directory, baseline, macro, tree, environment, case):
    require(baseline == PIN, 'P0_CACHE_ONLY_S')
    directory = cache_directory(directory, case)
    document = read_json(directory / COMPACT)
    require(document['side'] == 'S', 'P0_CACHE_BASELINE_SIDE')
    require(document['baseline'] == baseline and document['revision'] == baseline, 'P0_CACHE_BASELINE_REVISION')
    require(document['format'] == 1 and document['macro'] == macro, 'P0_CACHE_MACRO')
    require(document['case'] in (case, 'all'), 'P0_CACHE_REQUEST_CASE')
    identities = tree_identities(tree)
    for kind in ('source', 'runner', 'fixture'):
        require(document['identities'][kind] == identities[kind], 'P0_CACHE_' + kind.upper() + '_IDENTITY')
    require(document['compiler'] == compiler_identity_for(environment), 'P0_CACHE_COMPILER_IDENTITY')
    builds = list(document['builds'].values())
    expected = current_builds(tree, [item['recipe'] for item in builds], environment)
    for item, identity in zip(builds, expected):
        require(item['identity'] == identity, 'P0_CACHE_SOURCE_IDENTITY generated/flags')
    result = validate_receipts(directory, document)
    require(document['sha256'] == seal(document), 'P0_CACHE_SET_DIGEST')
    return result, document


def load_cache(directory, baseline, macro, tree, environment, case):
    try:
        return _load_cache(directory, baseline, macro, tree, environment, case)
    except (KeyError, TypeError, ValueError, AttributeError, IndexError) as error:
        raise AssertionError('P0_CACHE_SCHEMA ' + str(error)) from error
    except (OSError, subprocess.SubprocessError) as error:
        raise AssertionError('P0_CACHE_IDENTITY_RECOMPUTE ' + str(error)) from error


def build_inputs(tree, work, command, receipts):
    """Retain generated bytes and a conservative source/header dependency set."""
    tree, work = Path(tree), Path(work)
    directory = Path(receipts) / 'builds' / uuid.uuid4().hex
    directory.mkdir(parents=True)
    tree_files = {}
    for relative in ('src/core', 'tests'):
        for path in sorted((tree / relative).rglob('*')):
            if path.suffix not in ('.c', '.h') or not path.is_file():
                continue
            name = path.relative_to(tree).as_posix()
            if not name.startswith(('tests/results/', 'tests/web_snapshots/')):
                tree_files[name] = file_sha(path)
    direct = {str(Path(arg)): file_sha(arg) for arg in command
              if Path(arg).is_absolute() and Path(arg).is_file() and
              Path(arg).suffix in ('.c', '.h', '.o')}
    generated = {}
    for name in ('life_counter.h', 'life_remove.c', 'p0_driver.inc'):
        path = work / name
        require(path.is_file(), 'P0_GENERATED_INPUT_MISSING ' + name)
        saved = directory / name
        shutil.copyfile(path, saved)
        generated[name] = dict(original=str(path), receipt=str(saved), sha256=file_sha(saved))
    manifest = directory / 'inputs.json'
    manifest.write_text(json.dumps(dict(identity=build_identity(tree, work, command), command=command, direct_inputs=direct,
        tree_sources_and_headers=tree_files, generated_inputs=generated,
        policy='conservative tree source/header superset plus direct objects and generated bytes'),
        indent=2, sort_keys=True) + '\n')
    return str(manifest), file_sha(manifest)


def outside(path):
    path = Path(path).resolve()
    require(not path.is_relative_to(ROOT), 'P0_OUTSIDE_REPOSITORY ' + str(path))
    path.mkdir(parents=True, exist_ok=True)
    return path


def extract(revision, destination, prefixes=('src/core/', 'tests/', 'contracts/')):
    """Every baseline byte is obtained with git show REV:path, never HEAD."""
    paths = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', revision], cwd=ROOT,
                                    text=True).splitlines()
    hashes = {}
    for relative in paths:
        if not relative.startswith(prefixes) or relative.startswith(('tests/results/', 'tests/web_snapshots/')):
            continue
        data = subprocess.check_output(['git', 'show', revision + ':' + relative], cwd=ROOT)
        path = destination / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        hashes[relative] = sha(data)
    if revision == PIN:
        require(all(hashes.get(path) == digest for path, digest in ORACLE_PINS.items()), 'PINNED_SOURCE_HASHES')
    return hashes


def proxy(configuration, actual, arguments):
    """An on-disk executable boundary works in spawn and sanitized workers."""
    config = json.loads(Path(configuration).read_text())
    receipts = Path(config['receipts'])
    token = uuid.uuid4().hex
    capture_order = time.time_ns()
    stdout_path, stderr_path = receipts / (token + '.stdout'), receipts / (token + '.stderr')
    input_hash = hashlib.sha256()
    errors = []
    work_path = receipts / (token + '.work')
    environment = dict(os.environ, PGWT_P0_WORK_FILE=str(work_path))
    before = {arg: (Path(arg).stat().st_mtime_ns, Path(arg).stat().st_size)
              for arg in arguments if Path(arg).is_file()}
    child = subprocess.Popen([actual, *arguments], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, env=environment)

    def feed():
        try:
            while True:
                block = os.read(0, 65536)
                if not block:
                    break
                input_hash.update(block)
                child.stdin.write(block)
                child.stdin.flush()
        except BrokenPipeError:
            pass
        except BaseException as error:
            errors.append(repr(error))
        finally:
            try:
                child.stdin.close()
            except BrokenPipeError:
                pass

    def tee(source, path, descriptor):
        try:
            with path.open('wb') as output:
                while True:
                    block = os.read(source.fileno(), 65536)
                    if not block:
                        break
                    output.write(block)
                    view = memoryview(block)
                    while view:
                        view = view[os.write(descriptor, view):]
        except BaseException as error:
            errors.append(repr(error))

    incoming = threading.Thread(target=feed, daemon=True)
    outgoing = [threading.Thread(target=tee, args=args) for args in
                ((child.stdout, stdout_path, 1), (child.stderr, stderr_path, 2))]
    incoming.start()
    for thread in outgoing:
        thread.start()
    status = child.wait()
    for thread in outgoing:
        thread.join()
    # A protocol child exits after consuming EOF. Native no-input modes may
    # leave feed blocked on an inherited terminal; they intentionally hash no input.
    if not arguments or arguments == ['--p6-fast'] or arguments[0] in (
            '--p6-compare', '--p6-w-resume', '--p6-live', '--p6-range-evidence',
            '--p6-life-history', '--p6-append-history'):
        incoming.join(timeout=10)
        require(not incoming.is_alive(), 'P0_PROXY_INPUT_NOT_CLOSED')
    require(not errors, 'P0_PROXY_STREAM ' + repr(errors))
    require(work_path.is_file(), 'P0_WORK_RECEIPT_MISSING')
    hook_totals = json.loads(work_path.read_text())
    require(len(hook_totals) == 12 and all(type(value) is int for value in hook_totals.values()),
            'P0_WORK_RECEIPT_SCHEMA')
    files = {}
    for arg in arguments:
        for output in (Path(arg), Path(arg + '.bytes')):
            if output.is_file():
                stat = output.stat()
                if before.get(str(output)) != (stat.st_mtime_ns, stat.st_size):
                    files[output.name] = dict(bytes=stat.st_size, sha256=file_sha(output))
    normalized = [arg if not Path(arg).is_absolute() else '<file>/' + Path(arg).name for arg in arguments]
    row = dict(case=os.environ.get('PGWT_P0_CASE', config['selection']), capture_order=capture_order,
               command=normalized, input_sha256=input_hash.hexdigest(), exit=status,
               stdout_sha256=file_sha(stdout_path), stderr_sha256=file_sha(stderr_path),
               stdout=str(stdout_path), stderr=str(stderr_path), files=files,
               totals={'hooks.' + key: value for key, value in hook_totals.items()},
               builder=config['builder'], binary_sha256=config['binary_sha256'],
               compile_command=config['compile_command'], inputs=config['inputs'],
               inputs_sha256=config['inputs_sha256'])
    (receipts / (token + '.json')).write_text(json.dumps(row, sort_keys=True) + '\n')
    return status if status >= 0 else 128 - status


def suite_worker(tree, receipts, selection):
    tree = str(Path(tree).resolve())
    receipts = str(Path(receipts).resolve())
    sys.path.insert(0, str(Path(tree) / 'tests'))
    p6 = importlib.import_module('test_pipeline_p6')
    build = p6.build
    captured = 0

    def instrument(work, compiler, extra='', life_source=None, accounting_source=None, objects=()):
        nonlocal captured
        if life_source is not None or accounting_source is not None:
            return build(work, compiler, extra, life_source, accounting_source, objects)
        original_run = subprocess.run
        compile_commands = []

        def compile_capture(command, *args, **kwargs):
            driver = str(Path(tree) / 'tests/pipeline_p6/driver.c')
            if isinstance(command, list) and driver in command:
                body = Path(work) / 'p0_driver.inc'
                driver_body(driver, body)
                command = list(command)
                command[command.index(driver)] = str(Path(__file__).with_suffix('.c'))
                command += ['-DP0_P6_DRIVER=' + json.dumps(str(body)), '-I' + str(Path(driver).parent)]
                compile_commands.append(list(map(str, command)))
            return original_run(command, *args, **kwargs)

        subprocess.run = compile_capture
        try:
            binary = build(work, compiler, extra, life_source, accounting_source, objects)
        finally:
            subprocess.run = original_run
        actual = binary.with_name(binary.name + '.native')
        require(len(compile_commands) == 1, 'P0_COMPILER_DRIVER_CAPTURE')
        binary_sha256 = file_sha(binary)
        inputs, inputs_sha256 = build_inputs(tree, work, compile_commands[0], receipts)
        binary.rename(actual)
        configuration = binary.with_name(binary.name + '.capture.json')
        configuration.write_text(json.dumps(dict(selection=selection, receipts=receipts, builder=extra,
            binary_sha256=binary_sha256, compile_command=compile_commands[0],
            inputs=inputs, inputs_sha256=inputs_sha256)))
        binary.write_text(proxy_launcher(work))
        binary.chmod(0o700)
        captured += 1
        return binary

    p6.build = instrument
    original_step1 = p6.step1
    def marked_step1(*args, **kwargs):
        previous = os.environ.get('PGWT_P0_CASE')
        os.environ['PGWT_P0_CASE'] = 'step1'
        try:
            return original_step1(*args, **kwargs)
        finally:
            if previous is None:
                os.environ.pop('PGWT_P0_CASE', None)
            else:
                os.environ['PGWT_P0_CASE'] = previous
    p6.step1 = marked_step1
    sys.argv = [str(Path(tree) / 'tests/test_pipeline_p6.py'), '--' + selection]
    contracts = Path(tree) / 'contracts'
    for flag, relative in (
            ('checkpoint-reference', 'pure-checkpoint-v1/reference'),
            ('checkpoint-scenarios', 'pure-checkpoint-v1/scenarios'),
            ('asof-reference', 'pure-asof-v1/reference'),
            ('asof-answers', 'pure-asof-v1/oracle-v1'),
            ('asof-scenarios', 'pure-asof-v1/scenarios')):
        sys.argv += ['--' + flag, str(contracts / relative)]
    # P0 totals are per named suite case; original sizes, independent answers,
    # self-tests and internal controls remain the suite's responsibility.
    status = p6.main()
    require(captured > 0, 'P0_NO_PRODUCT_BUILD ' + selection)
    return status


def rows(directory):
    result = {}
    for path in sorted(directory.glob('*.json')):
        if path.name == COMPACT:
            continue
        row = json.loads(path.read_text())
        key = json.dumps([row['builder'], row['command'], row['input_sha256']], sort_keys=True)
        # Compare multiplicities too. Parallel scheduling does not define order.
        result.setdefault(key, []).append(row)
    require(result, 'P0_NO_PRODUCT_RECEIPTS ' + str(directory))
    for values in result.values():
        values.sort(key=lambda row: json.dumps([row['exit'], row['stdout_sha256'], row['stderr_sha256'], row['files']]))
    return result


def compare(before, after, *, work_equal):
    require(before.keys() == after.keys(), 'P0_CASE_POPULATION')
    for key in before:
        require(len(before[key]) == len(after[key]), 'P0_CASE_MULTIPLICITY ' + key)
        for old, new in zip(before[key], after[key]):
            if work_equal:
                require(old['totals'] == new['totals'], 'P0_WORK_TOTAL ' + key)
            for field in ('exit', 'stdout_sha256', 'stderr_sha256', 'files'):
                require(old[field] == new[field], 'P0_PRODUCT_FIELD ' + field + ' ' + key)


def controls(before, after):
    import copy
    for name in ('product-field', 'work-counter'):
        changed = copy.deepcopy(after)
        target = next(row for values in changed.values() for row in values if row['totals'])
        assertion = 'P0_PRODUCT_FIELD' if name == 'product-field' else 'P0_WORK_TOTAL'
        if name == 'product-field':
            # Change one actual response field while preserving its work ledger.
            found = None
            for candidate in (row for values in changed.values() for row in values):
                for channel in ('stdout', 'stderr'):
                    with Path(candidate[channel]).open('rb') as stream:
                        prefix = stream.read(65536)
                    found = re.search(rb'"(?P<field>[^"\\]+)"\s*:\s*'
                        rb'(?P<value>"(?:\\.|[^"\\])*"|true|false|null|-?\d+(?:\.\d+)?'
                        rb'(?:[eE][+-]?\d+)?)(?=\s*[,}])', prefix)
                    replacement = b'"P0_CHANGED_FIELD"'
                    if found is None:
                        found = re.search(rb'\b(?P<field>[A-Za-z][A-Za-z0-9_.-]*)='
                                          rb'(?P<value>[^\s]+)', prefix)
                        replacement = b'P0_CHANGED_FIELD'
                    if found is not None:
                        target = candidate
                        break
                if found is not None:
                    break
            require(found is not None, 'P0_CONTROL_NO_PRODUCT_FIELD')
            product_field = found['field'].decode('utf-8', errors='replace')
            altered = prefix[:found.start('value')] + replacement + prefix[found.end('value'):]
            digest = hashlib.sha256(altered)
            with Path(target[channel]).open('rb') as stream:
                stream.seek(len(prefix))
                for block in iter(lambda: stream.read(1024 * 1024), b''):
                    digest.update(block)
            target[channel + '_sha256'] = digest.hexdigest()
        else:
            target = next(row for values in changed.values() for row in values if any(row['totals'].values()))
            counter = next(key for key, value in target['totals'].items() if value > 0)
            target['totals'][counter] += 1
        try:
            compare(before, changed, work_equal=True)
        except AssertionError as error:
            require(str(error).startswith(assertion), 'P0_CONTROL_UNRELATED ' + str(error))
            detail = ' counter=' + counter if name == 'work-counter' else ' field=' + product_field
            print(f'P0_CONTROL {name} RED assertion={assertion} compiled=1 response_captured=1' + detail, flush=True)
        else:
            raise AssertionError('P0_CONTROL_SURVIVED ' + name)


def select_cached(cached, document, case):
    if document['case'] == case:
        return cached
    require(document['case'] == 'all' and case == 'step1', 'P0_CACHE_MISS case ' + case)
    wanted = Counter(entry['token'] for entry in document['inventory'] if entry['case'] == case)
    require(wanted, 'P0_CACHE_MISS case inventory ' + case)
    # Token duplicates in the full run may belong to other cases. Select by
    # the recorded case, retaining exactly its multiplicity.
    selected = {}
    for token, values in cached.items():
        group = [row for row in values if row['case'] == case]
        if group:
            selected[token] = group
    require(Counter({key: len(values) for key, values in selected.items()}) == wanted,
            'P0_CACHE_CASE_INVENTORY')
    return selected


def work_totals(receipts):
    totals = Counter()
    for values in receipts.values():
        for row in values:
            totals.update(row['totals'])
    return dict(totals)


def comparator_result(before, after):
    compare(before, after, work_equal=True)
    return dict(inventory={key: len(values) for key, values in before.items()}, differences=0,
                baseline_totals=work_totals(before), candidate_totals=work_totals(after))


def receipt_cache_self_test(reference, out, started):
    import copy
    directory = cache_directory(reference, 'all')
    metadata = read_json(directory / COMPACT)
    require(metadata['case'] == 'all', 'P0_CACHE_SELF_TEST_FULL_REFERENCE')
    environment = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    environment.setdefault('PYTHONHASHSEED', '0')
    require('PGWT_P6_EXTERNAL_BUILD' not in environment.get('CFLAGS', ''), 'P0_MACRO_CONFLICT')
    environment['CFLAGS'] = environment.get('CFLAGS', '') + ' -DPGWT_P6_EXTERNAL_BUILD=0'
    environment['GIT_DIR'] = subprocess.check_output(['git', 'rev-parse', '--absolute-git-dir'], cwd=ROOT, text=True).strip()
    with tempfile.TemporaryDirectory(prefix='pgwt-p0-cache-tree-') as name:
        tree = Path(name) / 'baseline'
        extract(PIN, tree)
        environment['GIT_WORK_TREE'] = str(tree)
        cached, _ = load_cache(directory, PIN, '0', tree, environment, 'all')
        fresh, candidate = rows(directory), rows(directory.parent / 'HEAD')
        # HEAD is only read here to replay the fresh comparator. It cannot be
        # returned by load_cache, and normal cached runs always execute HEAD.
        validate_receipts(directory.parent / 'HEAD', read_json(directory.parent / 'HEAD' / COMPACT))
        result = comparator_result(fresh, candidate)
        require(result['candidate_totals'] == read_json(directory.parent / 'work-totals.json'),
                'P0_CACHE_FRESH_WORK_TOTALS')
        require(result == comparator_result(cached, candidate), 'P0_CACHE_FRESH_COMPARATOR')
        require(len(result['baseline_totals']) == len(result['candidate_totals']) == 12, 'P0_CACHE_COUNTER_POPULATION')
        (out / 'comparator-result.json').write_text(canonical(result) + '\n')
        print('P0_CACHE cached-equals-fresh PASS differences=0 requests=' +
              str(sum(result['inventory'].values())) + ' named_counters=12 inventory_sha256=' +
              sha(canonical(result['inventory']).encode()) + ' totals_sha256=' +
              sha(canonical(result['candidate_totals']).encode()), flush=True)
        historical = rows(H_ARCHIVE)
        differences = []
        for token in sorted(fresh.keys() | historical.keys()):
            left, right = historical.get(token, []), fresh.get(token, [])
            if len(left) != len(right):
                differences.append((token, 'multiplicity', len(left), len(right)))
                continue
            for index, (old, new) in enumerate(zip(left, right)):
                for field in ('exit', 'stdout_sha256', 'stderr_sha256', 'files', 'totals'):
                    if old[field] != new[field]:
                        differences.append((token, str(index) + ':' + field, old[field], new[field]))
        for difference in differences:
            print('P0_CACHE H-archive DIFFERENCE ' + canonical(difference), flush=True)
        require(not differences, 'P0_CACHE_H_ARCHIVE_DIFFERENCE')
        print('P0_CACHE H-archive PASS differences=0 requests=' + str(sum(map(len, fresh.values()))) +
              ' tokens_multiplicity_product_digests_work_counters=identical', flush=True)
        tests = [('product-field', 'P0_CACHE_PRODUCT_FIELD'),
                 ('work-total', 'P0_CACHE_WORK_TOTAL'),
                 ('omitted-request', 'P0_CACHE_OMITTED_REQUEST'),
                 ('duplicated-request', 'P0_CACHE_DUPLICATED_REQUEST'),
                 ('source-identity', 'P0_CACHE_SOURCE_IDENTITY'),
                 ('compiler-identity', 'P0_CACHE_COMPILER_IDENTITY'),
                 ('fixture-identity', 'P0_CACHE_FIXTURE_IDENTITY'),
                 ('tampered-receipt', 'P0_CACHE_TAMPERED_RECEIPT'),
                 ('candidate-as-baseline', 'P0_CACHE_BASELINE_SIDE')]
        for control, assertion in tests:
            # Large stdout streams are hard-linked and never written. All
            # mutable metadata is copied, so a RED cannot corrupt the reference.
            with tempfile.TemporaryDirectory(prefix=control + '-', dir=out) as name:
                altered = Path(name) / 'S'
                source = directory.parent / 'HEAD' if control == 'candidate-as-baseline' else directory
                def copy_artifact(old, new):
                    if Path(old).suffix in ('.stdout', '.stderr'):
                        os.link(old, new)
                    else:
                        shutil.copyfile(old, new)
                    return new
                shutil.copytree(source, altered, copy_function=copy_artifact)
                changed = copy.deepcopy(read_json(altered / COMPACT))
                target = changed['inventory'][0]
                if control == 'product-field':
                    target['product']['exit'] += 1
                elif control == 'work-total':
                    key = next(iter(target['totals']))
                    target['totals'][key] += 1
                elif control == 'omitted-request':
                    changed['inventory'].pop()
                elif control == 'duplicated-request':
                    changed['inventory'].append(copy.deepcopy(target))
                elif control in ('source-identity', 'fixture-identity'):
                    kind = control.split('-')[0]
                    key = next(iter(changed['identities'][kind]))
                    changed['identities'][kind][key] = '0' * 64
                elif control == 'compiler-identity':
                    changed['compiler']['version'] += ' changed'
                elif control == 'tampered-receipt':
                    receipt = altered / (target['receipt'] + '.json')
                    row = read_json(receipt)
                    row['tampered'] = True
                    receipt.write_text(canonical(row))
                (altered / COMPACT).write_text(canonical(changed))
                try:
                    load_cache(altered, PIN, '0', tree, environment, 'all')
                except AssertionError as error:
                    require(str(error).startswith(assertion), 'P0_CACHE_CONTROL_UNRELATED ' + control + ' ' + str(error))
                    print('P0_CACHE_CONTROL ' + control + ' RED assertion=' + assertion, flush=True)
                else:
                    raise AssertionError('P0_CACHE_CONTROL_SURVIVED ' + control)
        print(f'P0_CACHE_SELF_TEST PASS elapsed_s={time.monotonic()-started:.3f}', flush=True)
    return 0


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '_identity-worker':
        return identity_worker(*sys.argv[2:])
    if len(sys.argv) > 1 and sys.argv[1] == '_proxy':
        return proxy(sys.argv[2], sys.argv[3], sys.argv[4:])
    if len(sys.argv) > 1 and sys.argv[1] == '_suite-worker':
        return suite_worker(*sys.argv[2:])
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline')
    parser.add_argument('--baseline-receipts', type=Path)
    parser.add_argument('--receipt-cache-self-test', action='store_true')
    parser.add_argument('--reference', type=Path)
    parser.add_argument('--macro', choices=('0',))
    parser.add_argument('--work-equal', action='store_true')
    parser.add_argument('--controls', action='store_true')
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument('--all', action='store_true')
    selection.add_argument('--cases', nargs='+')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    if not args.receipt_cache_self_test and not (args.baseline and args.macro and (args.all or args.cases)):
        parser.error('--baseline, --macro and --all or --cases are required')
    if args.receipt_cache_self_test and (not args.reference or not args.out):
        parser.error('--receipt-cache-self-test requires --reference and --out')
    started = time.monotonic()
    out = outside(args.out or tempfile.mkdtemp(prefix='pgwt-p0-receipts-'))
    try:
        if args.receipt_cache_self_test:
            return receipt_cache_self_test(args.reference, out, started)
        cases = ['all'] if args.all else [case for group in args.cases for case in group.split(',')]
        source = (ROOT / 'tests/test_pipeline_p6.py').read_text()
        allowed = set(re.findall(r"parser.add_argument\('--([a-z0-9-]+)', action='store_true'", source))
        # Keep selection errors loud, rather than silently accepting a typo.
        require(all(case in allowed and case not in ('self-test', 'long', 'controls') for case in cases),
                'P0_UNKNOWN_OR_NONPRODUCT_CASE ' + repr(cases))
        with tempfile.TemporaryDirectory(prefix='pgwt-p0-tree-') as name:
            baseline = Path(name).resolve() / 'baseline'
            hashes = extract(args.baseline, baseline)
            (out / 'baseline-hashes.json').write_text(json.dumps(hashes, indent=2, sort_keys=True) + '\n')
            environment = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
            environment.setdefault('PYTHONHASHSEED', '0')
            require('PGWT_P6_EXTERNAL_BUILD' not in environment.get('CFLAGS', ''), 'P0_MACRO_CONFLICT')
            environment['CFLAGS'] = environment.get('CFLAGS', '') + ' -DPGWT_P6_EXTERNAL_BUILD=0'
            environment['GIT_DIR'] = subprocess.check_output(['git', 'rev-parse', '--absolute-git-dir'], cwd=ROOT,
                                                             text=True).strip()
            for case in cases:
                timings = {}
                for label, tree in (('S', baseline), ('HEAD', ROOT)):
                    environment['GIT_WORK_TREE'] = str(tree)
                    if label == 'S' and args.baseline_receipts:
                        began = time.monotonic()
                        cached, cached_document = load_cache(args.baseline_receipts, args.baseline, args.macro,
                                                             baseline, environment, case)
                        timings[label] = time.monotonic() - began
                        (out / case).mkdir(parents=True, exist_ok=True)
                        (out / case / 'S').symlink_to(cache_directory(args.baseline_receipts, case), target_is_directory=True)
                        continue
                    directory = out / case / label
                    directory.mkdir(parents=True)
                    environment['GIT_WORK_TREE'] = str(tree)
                    command = [sys.executable, '-B', str(Path(__file__).resolve()), '_suite-worker',
                               str(tree), str(directory), case]
                    began = time.monotonic()
                    with (out / case / (label + '.log')).open('wb') as log:
                        result = subprocess.run(command, cwd=tree, env=environment,
                                                stdout=log, stderr=subprocess.STDOUT)
                    timings[label] = time.monotonic() - began
                    require(result.returncode == 0, f'P0_SUITE_EXIT case={case} tree={label} '
                            f'exit={result.returncode} log={out / case / (label + ".log")}')
                    export_receipts(directory, label=label, revision=args.baseline if label == 'S' else
                                    subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                                    baseline=args.baseline, case=case, macro=args.macro, tree=tree, environment=environment)
                new = rows(out / case / 'HEAD')
                if args.baseline_receipts:
                    old = select_cached(cached, cached_document, case)
                else:
                    old = rows(out / case / 'S')
                compare(old, new, work_equal=args.work_equal)
                totals = Counter()
                for values in new.values():
                    for row in values:
                        totals.update(row['totals'])
                (out / case / 'work-totals.json').write_text(json.dumps(dict(totals), indent=2, sort_keys=True) + '\n')
                print(f'P0_CASE {case} differences=0 requests={sum(map(len,new.values()))} '
                      f'named_counters={len(totals)} S_seconds={timings["S"]:.3f} '
                      f'HEAD_seconds={timings["HEAD"]:.3f} PASS', flush=True)
                if args.controls:
                    controls(old, new)
            print(f'P0 PASS baseline={args.baseline} macro=0 cases={len(cases)} '
                  f'work_equal={int(args.work_equal)} elapsed_s={time.monotonic()-started:.3f} receipts={out}', flush=True)
        return 0
    except (AssertionError, OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as error:
        print('P0 RED ' + str(error), file=sys.stderr, flush=True)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
