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


def build(work, candidate, source=None, *, coverage=False, shared=None, external=True, heap_fixture=False):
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
        payload = p3.request_bytes(fixture, 1073741824, {}, inspect)
        result = subprocess.run([str(binary)], input=payload, capture_output=True,
                                timeout=1800, env=env)
        OA.require(result.returncode == 0 and not result.stderr,
                   'CONSUMER_EXECUTION (not a kill): ' + result.stderr.decode(errors='replace'))
        OA.require(receipt.is_file(), 'CONSUMER_INVOCATION')
        preparation, invocations, wakes = map(int, receipt.read_text().split())
        OA.require(invocations > 0, 'CONSUMER_INVOCATION')
        values = [json.loads(line) for line in result.stdout.splitlines()]
        OA.require(len(values) == 1, 'CONSUMER_COMPLETE_WITNESS')
        OA.require(invocations == len(fixture['windows']), 'CONSUMER_QUERY_POPULATION')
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
                reason='original named assertion' if successful and reached and difference else 'consumer gap')
