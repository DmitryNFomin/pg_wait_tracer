"""G1 consumer adapter: pinned W/transport, candidate A, original P3 assertions.

This module extends a_reach; it is not a second recipe inventory. The caller
supplies the executed ordered edit receipt and the original complete witness.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

import ordinary_accounting as OA


def build(work, candidate, source=None, *, coverage=False, shared=None, external=True, heap_fixture=False,
          other_edits=()):
    work.mkdir(parents=True, exist_ok=True)
    flags = ['-std=c11', '-O0', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic',
             '-DPGWT_ACCOUNTING_TEST', '-DPGWT_P6_EXTERNAL_BUILD=' + str(int(external)),
             '-I' + str(work), '-I' + str(OA.ROOT / 'src/core')]
    flags += shlex.split(os.environ.get('CFLAGS', ''))
    if heap_fixture:
        flags += ['-DPGWT_G1_HEAP_FIXTURE=1']
    if coverage:
        flags += ['-fprofile-instr-generate', '-fcoverage-mapping']
    cc = shlex.split(os.environ.get('CC') or 'clang')
    objects = []
    headers = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', candidate, 'src/core'],
                                      cwd=OA.ROOT, text=True).splitlines()
    for path in headers:
        if path.endswith('.h'):
            (work / Path(path).name).write_bytes(OA.show(candidate, path))
    for name in ('adapter.c', 'driver.c'):
        (work / name).write_bytes(OA.show(OA.PIN, 'tests/pipeline_p3/' + name))
    # M59 deliberately changes both the C predicate and the request encoder.
    # Execute every original extra edit, just as P3.mutate does; the unedited
    # encoder would reject the equal-edge window before the C fault can run.
    adapters = {}
    for edit in other_edits:
        target = edit['target']
        OA.require(target in ('request_adapter.py', 'adapter.c', 'driver.c'),
                   'CONSUMER_ADAPTER_TARGET ' + target)
        if target not in adapters:
            if target == 'request_adapter.py':
                adapters[target] = OA.show(OA.PIN, 'tests/test_pipeline_p3.py').decode()
            else:
                adapters[target] = (work / target).read_text()
        text = adapters[target]
        count = text.count(edit['anchor'])
        root_binding = target == 'request_adapter.py' and edit['anchor'] == 'ROOT = Path(__file__).resolve().parents[1]'
        OA.require(count == edit['occurrences'] and (count == 1 or root_binding and count == 2),
                   'CONSUMER_ADAPTER_ANCHOR ' + target)
        adapters[target] = text.replace(edit['anchor'], edit['replacement'], edit['replacement_limit'])
    for target, text in adapters.items():
        if target.endswith('.py'):
            compile(text, str(work / target), 'exec')
        (work / target).write_text(text)
    OA.require(not adapters.keys() & {'adapter.c', 'driver.c'} or shared is None,
               'CONSUMER_ADAPTER_SHARED_OBJECT')
    sources = [('pure_stream', OA.PIN), ('pure_waits', OA.PIN), ('pure_sort', candidate)]
    for name, revision in sources:
        obj = (shared or work) / (name + '.o')
        if shared is None:
            path = work / (name + '.c')
            path.write_bytes(OA.show(revision, 'src/core/' + name + '.c'))
            OA.compile_command(cc + flags + ['-c', str(path), '-o', str(obj)])
        objects.append(obj)
    path = work / 'candidate-accounting.c'
    source = source if source is not None else OA.show(candidate, 'src/core/pure_accounting.c').decode()
    path.write_text('void pgwt_a_mutant_reached(void);\n' + source)
    obj = work / 'accounting.o'
    OA.compile_command(cc + flags + ['-c', str(path), '-o', str(obj)])
    objects.append(obj)
    obj = (shared or work) / 'consumer.o'
    if shared is None:
        path = work / 'consumer.c'
        path.write_bytes((OA.HERE / 'consumer_accounting.c').read_bytes())
        OA.compile_command(cc + flags + ['-c', str(path), '-o', str(obj)])
    objects.append(obj)
    binary = work / 'consumer'
    OA.compile_command(cc + flags + list(map(str, objects)) + ['-o', str(binary)])
    return binary


def run(binary, route, fixture, p3, *, profile=None, inspect=False):
    # One request is a whole witness, including all its lifetime/query windows.
    with tempfile.TemporaryDirectory(prefix='pgwt-g1-consumer-') as name:
        directory = Path(name)
        receipt = directory / 'invocations'
        env = dict(os.environ, PGWT_G1_CONSUMER_ROUTE=route,
                   PGWT_G1_SCRATCH=name, PGWT_G1_INVOCATIONS=str(receipt))
        local_profile = directory / 'consumer.profraw'
        env['LLVM_PROFILE_FILE'] = str(profile or local_profile)
        adapter = binary.parent / 'request_adapter.py'
        encoder = OA.module(adapter, 'g1_original_request_adapter') if adapter.exists() else p3
        payload = encoder.request_bytes(fixture, 1073741824, {}, inspect)
        result = subprocess.run([str(binary)], input=payload, capture_output=True,
                                timeout=1800, env=env)
        OA.require(result.returncode == 0 and not result.stderr,
                   'CONSUMER_EXECUTION (not a kill): ' + result.stderr.decode(errors='replace'))
        OA.require(receipt.is_file(), 'CONSUMER_INVOCATION')
        preparation, invocations, wakes, transport_errors = map(int, receipt.read_text().split())
        # A failed preparation/wake can legitimately prevent query. A
        # skipped consumer after successful transport must fail its own
        # assertion before parsing the driver's unfinished JSON stream.
        OA.require(invocations > 0 or transport_errors > 0, 'CONSUMER_INVOCATION')
        values = [json.loads(line) for line in result.stdout.splitlines()]
        OA.require(len(values) == 1, 'CONSUMER_COMPLETE_WITNESS')
        successful = values[0]['exec'] == 'OK'
        OA.require(not successful or invocations > 0, 'CONSUMER_INVOCATION')
        OA.require(invocations == len(fixture['windows']) if successful else
                   0 <= invocations <= len(fixture['windows']), 'CONSUMER_QUERY_POPULATION')
        OA.require(wakes in (0, 1) and preparation >= 0, 'CONSUMER_WAKE_POPULATION')
        receipt.unlink()
        local_profile.unlink(missing_ok=True)
        OA.require(not list(directory.iterdir()), 'CONSUMER_CLEANUP')
    return values[0], invocations


def measure(binary, route, fixture, row, p3, refs, directory, *, oracle=None):
    directory.mkdir(parents=True, exist_ok=True)
    heap = row.get('heap_fixture', False)
    value, invocations = run(binary, route, fixture, p3, profile=directory / 'consumer.profraw', inspect=heap)
    if heap:
        OA.require(oracle is not None, 'HEAP_ORIGINAL_RUNNER_REQUIRED')
        clean, _ = run(oracle, 'batch', fixture, p3, inspect=True)
        OA.require(clean['exec'] == 'OK' and all(clean['checks'].values()), 'HEAP_BASELINE')
        # Native item tag 6 is the original segment schema, before query.
        wanted = [v for v in clean['prepared'] if v['tag'] == 6]
        actual = [v for v in value['prepared'] if v['tag'] == 6] if value['prepared'] else []
        OA.require(wanted, 'HEAP_SEGMENT_POPULATION')
    else:
        wanted = p3.reference(fixture, refs)[2]
        actual = value['result']
    successful = value['exec'] == 'OK'
    reached = value['stats']['mutant_reached'] is True
    field = row['original_assertion']
    unchanged = value['checks']['input_unchanged']
    token = value['checks']['source_identity_preserved']
    OA.require(type(unchanged) is bool and type(token) is bool, 'CONSUMER_ASSERTION_SCHEMA')
    difference = (actual != wanted if heap else not unchanged if field == 'input_unchanged' else
                  p3.projection(actual, field) != p3.projection(wanted, field))
    canonical = json.dumps(actual, sort_keys=True, separators=(',', ':')).encode()
    return dict(built=True, reached=reached, killed=successful and reached and difference,
                execution_ok=successful, original_named_assertion=field,
                original_named_difference=difference, source_token_equal=token,
                input_unchanged=unchanged, invocations=invocations,
                new_sha256=hashlib.sha256(canonical).hexdigest(),
                schema='A.native.segment.v1' if heap else 'P3.query.result.v1', witness=row['witness'],
                witness_sha256=hashlib.sha256(p3.canonical(fixture).encode()).hexdigest(),
                reason='execution failure, never a kill' if not successful else
                       'original named assertion' if reached and difference else 'consumer gap')


def retained_export(work, candidate, row, shared, *, source=None, mutant_source=None):
    """Measure the separate A1c refusal obligation, never a full-route kill."""
    source = OA.show(candidate, 'src/core/pure_accounting.c').decode() if source is None else source
    flags = ['-std=c11', '-O0', '-Wall', '-Wextra', '-Werror', '-pedantic',
             '-I' + str(OA.ROOT / 'src/core')]
    compiler = shlex.split(os.environ.get('CC') or 'clang')
    oracle_shared = work / 'oracle-shared'
    build(oracle_shared, OA.PIN, coverage=True, external=False)
    def build_run(label, text, macro, multi=False):
        directory = work / (label + '-' + macro);directory.mkdir(parents=True)
        (directory / 'candidate-accounting.c').write_text(text)
        path = directory / 'export.c';path.write_bytes((OA.HERE / 'retained_export.c').read_bytes())
        binary = directory / 'export'
        selected = oracle_shared if label == 'S' else shared
        mode = [] if macro == 'unset' else ['-DPGWT_P6_EXTERNAL_BUILD=' + macro]
        command = compiler + ['-I' + str(selected)] + flags + mode + (['-DPGWT_G1_MULTI=1'] if multi else []) + [str(path)]
        command += [str(selected / (name + '.o')) for name in ('pure_stream', 'pure_waits', 'pure_sort')]
        # Shared consumer objects carry coverage instrumentation.
        OA.compile_command(command + ['-fprofile-instr-generate', '-o', str(binary)])
        result = {}
        for mode in ('one',) if multi else ('zero', 'one'):
            run = subprocess.run([str(binary), mode], capture_output=True, text=True, check=True,
                                 env=dict(os.environ, LLVM_PROFILE_FILE=str(directory / (mode + '.profraw'))))
            OA.require(not run.stderr, 'RETAINED_EXPORT_DIAGNOSTIC')
            result[mode] = json.loads(run.stdout)
        return result
    changed = mutant_source
    if changed is None:
        changed = source
        for edit in row['edits']:
            OA.require(changed.count(edit['anchor']) == 1, 'RETAINED_EXPORT_ORIGINAL_M71_EDIT')
            changed = changed.replace(edit['anchor'], edit['replacement'], edit['replacement_limit'])
    details = []
    for macro in ('unset', '0', '1'):
        original = build_run('S', OA.show(OA.PIN, 'src/core/pure_accounting.c').decode(), macro)
        clean = build_run('candidate', source, macro)
        multi = build_run('multi', changed, macro, True)['one']
        details.append(dict(macro=macro, original=original, candidate=clean, multi=multi))
    return dict(zero_unchanged=all(d['candidate']['zero'] == d['original']['zero'] for d in details),
                one_unchanged=all(d['candidate']['one'] == d['original']['one'] for d in details),
                multi_refused=all(d['multi']['rc'] != 0 and not d['multi']['published'] for d in details),
                error_propagated=all(d['multi']['rc'] != 0 for d in details),
                released=all(d['multi']['released'] for d in details),
                input_unchanged=all(d['multi']['input_unchanged'] for d in details), details=details)
