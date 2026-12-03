#!/usr/bin/env python3
"""Stateless differential pipeline rig, feature controls and fault separation (P0 round 4)."""

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
import hashlib
import os
from pathlib import Path
import queue
import shutil
import subprocess
import sys
import tempfile
import time

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from pipeline_p0 import cases, mutants
from pipeline_p0.oracle import Evaluator, Frozen, References, HASHES, MODULES, asof_batch
from pipeline_p0.protocol import (Difference, InfrastructureError, dumps, equal,
                                  first_difference, loads, request, run_candidate, equal_wire)


ROOT = Path(__file__).resolve().parents[1]
WORKER = ROOT / 'tests/pipeline_p0/candidate_reference.py'


def command(tree, reach=None, control=None):
    value = [sys.executable, '-I', '-B', str(WORKER), '--reference-tree', str(tree)]
    if reach is not None:
        value += ['--reach-file', str(reach)]
    if control is not None:
        value += ['--control', control]
    return value


def pairs(candidate, jobs, observe=None, mask_unresolved=False):
    """Stream bounded pairs; the oracle never receives candidate responses."""
    expected_queue = queue.Queue(maxsize=3)
    def requests():
        for req, expected, metadata in jobs:
            expected_queue.put((expected, metadata))
            yield req
    count = 0
    for actual in run_candidate(candidate, requests()):
        expected, metadata = expected_queue.get(timeout=10)
        compared = actual
        if mask_unresolved and metadata is not None and metadata[1] == 'unresolved-F':
            from pipeline_p0.round2_runtime import without_unresolved
            compared, _ = without_unresolved(actual)
        equal_wire(expected, compared, 'complete.' + actual['id'])
        if observe:
            observe(actual, metadata)
        count += 1
    if not count:
        raise Difference('empty differential corpus')
    return count


def expected_response(req, result):
    return dict(id=req['id'], exec='OK', result=result,
                checks=dict(input_unchanged=True, source_identity_preserved=True,
                            refusal_has_no_payload=True))


def stream_request(refs, fixture, stage, identifier=None):
    raw, _ = refs.stream_fixture(fixture)
    if raw is None:
        return None
    return request(identifier or stage + ':' + fixture['id'], stage, raw,
                   source_id=fixture['id'], writer=fixture['inputs'],
                   windows=fixture.get('windows') if stage == 'A' else None)


def f_request(fixture, raw, selector, identifier):
    return request(identifier, 'F', raw, op='project', source_id=fixture['id'],
                   selector=selector, windows=fixture['windows'],
                   disposition=fixture.get('source_disposition', 'unknown'))


def f_result(context, fixture, selector):
    # Snapshot's class belongs to the one isolated F module in this interpreter.
    module = sys.modules[type(context).__module__]
    return asof_batch(module, context, fixture, selector)


def anchor_jobs(frozen, refs):
    counts = Counter()
    evaluator = Evaluator(refs)
    for stage in 'SWA':
        seen = set()
        for fixture in frozen.fixtures[stage]:
            refs.clear()
            raw, stream = refs.stream_fixture(fixture)
            waits = refs.W.reconstruct(stream)
            if stage == 'S':
                answers = {fixture['id']: stream}
            elif stage == 'W':
                answers = {fixture['id']: waits}
            else:
                before = dumps([stream, waits])
                answers = {frozen.names[stage][fixture['id']] + '/' + str(i): refs.A.evaluate(
                    stream, waits, window, fixture['id'], i)
                    for i, window in enumerate(fixture['windows'])}
                equal(before, dumps([stream, waits]), 'anchor A nonmutation')
            for key, actual in answers.items():
                if key not in frozen.expected[stage]:
                    raise InfrastructureError('missing frozen anchor: ' + stage + '/' + key)
                equal(frozen.expected[stage][key], actual, 'frozen.' + stage + '.' + key)
                counts[stage] += 1
                seen.add(key)
            req = stream_request(refs, fixture, stage)
            if req is not None:
                yield req, evaluator.evaluate(req), None
            else:
                # S section 11 rejects logical types before serialization. No
                # boolean, missing writer field, or out-of-width integer is
                # coerced into a byte-only candidate request.
                equal({'status': 'INVALID', 'reason': 'MALFORMED_INPUT'}, stream,
                      'fixture adapter malformed-input boundary')
        equal(set(frozen.expected[stage]), seen, stage + ' complete anchor inventory')
    f_seen = set()
    observations = figures = 0
    for fixture in frozen.fixtures['F']:
        refs.clear()
        answers, contexts = refs.F.evaluate_fixture(fixture)
        for key, answer in answers.items():
            token = (fixture['id'], key)
            if token not in frozen.answers[0]:
                raise InfrastructureError('missing F frozen answer: ' + repr(token))
            for author in frozen.answers:
                equal(author[token], answer, 'frozen.F.' + fixture['id'] + '.' + key)
                oracle = refs.F.oracle_answer(contexts[answer['snapshot_index']], fixture,
                    answer['snapshot_index'], answer['checkpoint'], answer.get('window_index'))
                equal(author[token], oracle, 'frozen.F.oracle_projector.' + fixture['id'] + '.' + key)
            observations += 'window_index' not in answer
            figures += 'window_index' in answer
            f_seen.add(token)
            counts['F'] += 1
        for si, context in enumerate(contexts):
            if context.data is None:
                # F R02 malformed fixtures have no byte representation. Their
                # complete null-selector O/Q objects were checked above.
                continue
            for selector in context.selectors():
                req = f_request(fixture, context.data, selector,
                                'F:' + fixture['id'] + ':' + str(si) + ':' + str(selector))
                result = f_result(context, fixture, selector)
                yield req, expected_response(req, result), None
    equal(set(frozen.answers[0]), f_seen, 'F complete anchor inventory')
    equal(dict(S=178, W=95, A=212, F=655), dict(counts), 'anchor denominators')
    equal([201, 454], [observations, figures], 'F O/Q denominators')
    print('ANCHORS S=178 W=95 A=212 F=655 differences=0', flush=True)


def derived_suite(frozen, refs):
    count = 0
    for fixture in frozen.fixtures['F']:
        refs.clear()
        _, contexts = refs.F.evaluate_fixture(fixture)
        for si, context in enumerate(contexts):
            refs.derived_check(context.data, context, 'derived.' + fixture['id'] + '.' + str(si))
        count += 1
    equal(83, count, 'derived scenario denominator')
    print('DERIVED scenarios=83 differences=0', flush=True)


def boundaries(data):
    end = int.from_bytes(data[12:16], 'little')
    result = [end]
    while end < len(data):
        end += int.from_bytes(data[end:end + 4], 'little')
        result.append(end)
    equal(len(data), end, 'generator frame boundary')
    return result


def chunks(length, size=97):
    return [size] * (length // size) + ([length % size] if length % size else [])


def input_manifest(histories, encoder, phase):
    from pipeline_p0 import round2_cases as corpus
    rows, sizes, classes = [], {}, defaultdict(list)
    for history, raw in cases.encoded_histories(histories, encoder):
        row = history.name + ':' + hashlib.sha256(raw).hexdigest() + '\n'
        rows.append(row)
        classes[history.family].append(row)
        sizes[history.name] = len(raw)
    def digest(lines):
        return hashlib.sha256(''.join(sorted(lines, key=lambda row: row.split(':', 1)[0])).encode()).hexdigest()
    existing = digest([row for family in corpus.CLASSES[:22] for row in classes[family]])
    equal('1f6c24db2e546e0a404feced18615ea6e66319277885d6c81de58d97ce543f01',
          existing, 'unchanged round-three byte corpus')
    equal(2870, sum(len(classes[c]) for c in corpus.CLASSES[:22]), 'round-three inventory')
    print(f'ROUND3_{phase.upper()} histories=2870 sha256={existing}', flush=True)
    hashes = {}
    for family in corpus.CLASSES:
        hashes[family] = digest(classes[family])
        print(f'CORPUS_CLASS phase={phase} id={corpus.class_number(family)} family={family} histories={len(classes[family])} sha256={hashes[family]}', flush=True)
    return digest(rows), hashes, sizes


def generated_jobs(frozen, refs, seed, count, coverage, histories=None, long=False):
    one_corpus = histories is None
    histories = cases.generate(frozen.fixtures, seed, count) if one_corpus else histories
    for history, data in cases.encoded_histories(histories, refs.K.fixture_bytes):
        fixture, source = history.fixture, history.name
        if history.sources == 4096 or history.tie_records == 4096:
            print(f'GENERATED_STRESS history={source} tie_records={history.tie_records} sources={history.sources}', flush=True)
        coverage['histories'][history.family] += 1
        coverage['grid'].add((history.family, history.raw_relation, history.stamp_relation, history.variant))
        if history.text_length:
            coverage['text_lengths'].add(history.text_length)
        if history.sources:
            coverage['sources'].add(history.sources)
        coverage['tie_records'] = max(coverage['tie_records'], history.tie_records)
        req = request(source + ':reset', 'K', op='reset', source_id=source)
        refs.clear()
        yield req, expected_response(req, refs.K.read_bytes(b'')), (history, 'K')
        old = 0
        ends = boundaries(data)
        for si, end in enumerate(ends):
            prefix, chunk = data[:end], data[old:end]
            req = request(source + ':K:' + str(si), 'K', chunk, op='append',
                          source_id=source, chunk_sizes=chunks(len(chunk)))
            refs.clear()
            expected = refs.K.read_bytes(prefix)
            yield req, expected_response(req, expected), (history, 'K')
            if not long and (history.sources == 4096 or history.tie_records == 4096):
                old = end
                continue
            refs.clear()
            context = refs.F.Snapshot(prefix)
            selections = ['current']
            if context.terminal or context.final is not None:
                selections.append('finished')
            if si == len(ends) - 1:
                selections += [s for s in context.selectors() if type(s) is int]
            req = f_request(fixture, prefix, selections, source + ':F:' + str(si) + ':batch')
            yield req, expected_response(req, f_result(context, fixture, selections)), (history, 'F')
            old = end
        # Actual accepted DATA plus actual FINAL evidence, separately from any
        # selected checkpoint. These exercise W/A even on deliberate K refusals.
        refs.clear()
        k = refs.K.read_bytes(data)
        from pipeline_p0 import derived
        records, _, writer = derived.walk(data, k, refs.K)
        actual = derived.build(records, writer=writer)
        for stage in 'SWA':
            req = request(source + ':actual:' + stage, stage, actual['raw'], source_id=source,
                          writer=dict(writer_close_status=writer[0], writer_write_errors=writer[1]),
                          windows=fixture['windows'] if stage == 'A' else None,
                          chunk_sizes=chunks(len(actual['raw'])))
            result = Evaluator(refs).evaluate(req)
            yield req, result, (history, 'actual-' + stage)
        req = request(source + ':close', 'K', op='close', source_id=source)
        refs.clear()
        yield req, expected_response(req, refs.K.read_bytes(b'')), (history, 'K')
    # Independent point equality, rather than impossible ts != end point probes.
    if not one_corpus:
        return
    yield from point_equality_jobs(refs)


def point_equality_jobs(refs):
    for fixture in cases.equality_witnesses():
        data = refs.K.fixture_bytes(fixture)
        req = request(fixture['id'], 'K', data)
        refs.clear()
        expected = refs.K.read_bytes(data)
        equal([], expected['cut']['process_records'], 'point equality strict cut')
        yield req, expected_response(req, expected), None


def observe_generated(coverage, response, metadata):
    if metadata is None:
        return
    history, stage = metadata
    result = response['result']
    if stage == 'F' and 'selections' in result:
        for selection in result['selections']:
            observe_generated(coverage, dict(response, result=selection), metadata)
        return
    if stage == 'F':
        objects = [result['observation'], *result['figures']]
        for obj in objects:
            coverage['statuses'][history.family][obj['status']] += 1
        observation = result['observation']
        if 'live_checkpoint_warning' in observation:
            coverage['warnings'] += 1
            if history.family == cases.CLASSES[15]:
                coverage['class16_warnings'] += 1
        if history.family == cases.CLASSES[15] and observation['certificate_reason'] == 'LATE_RECORD':
            coverage['retractions'] += 1
        if (history.family == cases.CLASSES[15] and observation['status'] == 'OK'
                and observation['boundary_ns'] == 600):
            for figure in result['figures']:
                if figure['status'] == 'OK':
                    for lt in figure['lifetimes']:
                        if lt['pid'] in (7, 8, 9):
                            equal(600, lt['coverage']['end_ns'], 'silent lifetime boundary advances')
                            coverage['silent_advances'] += 1
    elif stage.startswith('actual-'):
        items = result.values() if stage == 'actual-A' else [result]
        for obj in items:
            coverage['statuses'][history.family][stage[-1] + ':' + obj['status']] += 1
        if stage == 'actual-S':
            coverage['actual'][history.name] = {'S': result}
            if result.get('reason'):
                coverage['refusals'][(history.family, result['reason'])] += 1
        if stage == 'actual-W':
            coverage['actual'][history.name]['W'] = result
        if stage == 'actual-W' and result['status'] == 'VALID':
            if history.sources:
                for timing in ('store_probe', 'kernel_call'):
                    sources = [len(o['source_seqs']) for lt in result['lifetimes']
                               for o in lt['observations'] if o['timing_source'] == timing]
                    if history.sources not in sources:
                        raise Difference(history.name + ': long provenance source count: ' + timing)
                coverage['deep_sources'].add(history.sources)
            if history.text_length:
                coverage['deep_text'].add(history.text_length)
        if stage == 'actual-A':
            coverage['actual'].pop(history.name)
    elif stage == 'K' and response['id'].endswith(':close'):
        coverage['completed'] += 1
        if coverage['completed'] % 72 == 0:
            print(f'GENERATED_PROGRESS histories={coverage["completed"]} class={history.family}', flush=True)
    elif stage == 'K' and history.family == cases.CLASSES[15]:
        if result['last_clean'] and result['last_clean']['checkpoint'] == 3:
            equal(None if history.variant & 4 else 200, result['split_checked_through'],
                  'generated stopped latch cannot reopen at baseline')
            coverage['latch_stops'] += 1


def fault_request(fault, frozen, refs):
    if fault.witness == 'late-W-minus-one':
        from pipeline_p0.round2_cases import round4_histories
        h = next(h for h in round4_histories() if h.family == 'late_span_watermark_boundary'
                 and h.raw_relation == 0 and h.stamp_relation == -1)
        return request(fault.name, 'K', refs.K.fixture_bytes(h.fixture['container']), source_id=h.name)
    if fault.witness == 'count-before-stop':
        from pipeline_p0.round2_cases import round4_histories
        h = next(h for h in round4_histories() if h.family == 'final_point_count_before_stop'
                 and h.raw_relation == -1)
        return f_request(h.fixture, refs.K.fixture_bytes(h.fixture['container']), 'finished', fault.name)
    if fault.witness == 'exit-plus-one':
        fixture = dict(id='exit-plus-one', description='successor at exit plus one', inputs=dict(writer_close_status='OK', writer_write_errors=0),
                       records=[cases.point(1, 5, 1), cases.point(50, 20, 2),
                                cases.point(32, 21, 1, val=83886081),
                                dict(kind=78, flags=16, ts=100, end=100, pre1=100)])
        return stream_request(refs, fixture, 'S', fault.name)
    if fault.witness == 'span-crossing-exit':
        fixture = dict(id='span-crossing-exit', description='A span crosses its raw-ts lifetime exit',
                       inputs=dict(writer_close_status='OK', writer_write_errors=0), records=[
                           cases.point(1, 5, 1), dict(kind=20, pid=7, seq=2, flags=16, ts=10, end=30, val=1),
                           cases.point(50, 20, 3), cases.point(32, 40, 1),
                           dict(kind=78, flags=16, ts=100, end=100, pre1=100)])
        return stream_request(refs, fixture, 'S', fault.name)
    if fault.witness.startswith(('w', 'f')):
        from pipeline_p0.round2_cases import witness
        fixture = witness(fault.witness)
        if fault.stage == 'A':
            return stream_request(refs, fixture, 'A', fault.name)
        raw = refs.K.fixture_bytes(fixture['container'])
        return f_request(fixture, raw, 1 if fault.name.startswith(('N1_', 'N1b_')) else 2, fault.name)
    fixture = cases.find(frozen.fixtures, fault.stage, fault.witness)
    if fault.stage in 'SWA':
        return stream_request(refs, fixture, fault.stage, fault.name)
    if fault.stage == 'K':
        raw = refs.K.fixture_bytes(fixture)
        return request(fault.name, 'K', raw, source_id=fixture['id'])
    raw = refs.K.fixture_bytes(fixture['container'])
    selector = ('finished' if fault.name in {'F_blind_finished_restoration', 'F_suppressed_warning'}
                else 2 if fault.name in {'F_omitted_preservation', 'F_frozen_silent_boundary'} else 'current')
    return f_request(fixture, raw, selector, fault.name)


def exercise_fault(fault, clean, scratch, frozen, refs, injected=None):
    tree = mutants.apply(fault, clean, scratch / fault.name)
    reach = scratch / (fault.name + '.reached')
    if injected:
        requests, expecteds, override_path, control = injected
    else:
        req = fault_request(fault, frozen, refs)
        requests, expecteds, override_path, control = [req], [Evaluator(refs).evaluate(req)], None, None
    responses = list(run_candidate(command(tree, reach, control), requests))
    if not reach.is_file():
        raise InfrastructureError(fault.name + ': unreachable mutation')
    reached = [loads(line) for line in reach.read_text().splitlines()]
    caught, last_detail = False, 'survived'
    for req, expected, actual in zip(requests, expecteds, responses):
        if actual['exec'] != 'OK':
            raise InfrastructureError(fault.name + ': computation completed: ' + actual['exec'])
        detail = first_difference(expected['result'], actual['result'])
        if detail is None:
            continue
        if not any(row == {'id': req['id'], 'fault': fault.name} for row in reached):
            raise InfrastructureError(fault.name + ': named separating case not reached: ' + req['id'])
        path = override_path if override_path is not None else mutants.ASSERTION_PATHS[fault.name]
        def at(value):
            for field in path:
                if type(value) is dict and field not in value:
                    return {'absent': True}
                try:
                    value = value[field]
                except (TypeError, IndexError):
                    raise InfrastructureError(fault.name + ': unrelated rejection before intended assertion')
            return value
        intended = first_difference(at(expected['result']), at(actual['result']),
                                    '$.' + '.'.join(map(str, path)))
        if intended is None:
            raise InfrastructureError(fault.name + ': unrelated object difference: ' + detail)
        # A kill requires successful execution and reach in this exact request.
        print('FAULT ' + fault.name + ' witness=' + req['source_id'] +
              ' assertion=' + fault.assertion + ' FAIL ' + intended, flush=True)
        caught, last_detail = True, detail
    return caught, last_detail


def faults_suite(clean, scratch, frozen, refs, faults=None, injected=None):
    killed = survived = invalid = 0
    if faults is None:
        equal(24, len(mutants.FAULTS), 'planted fault inventory')
    faults = mutants.FAULTS if faults is None else faults
    for fault in faults:
        try:
            caught, _ = exercise_fault(fault, clean, scratch, frozen, refs, injected)
        except InfrastructureError:
            invalid += 1
            print(f'FAULTS killed={killed} survived={survived} invalid={invalid}', flush=True)
            raise
        killed += caught
        survived += not caught
    print(f'FAULTS killed={killed} survived={survived} invalid={invalid}', flush=True)
    if survived or killed != len(faults):
        raise Difference('planted fault survived')


def self_tests(clean, scratch, frozen, refs):
    req = fault_request(mutants.FAULTS[0], frozen, refs)
    expected = Evaluator(refs).evaluate(req)
    passed = 0
    def prescribed(name, job, outcome):
        nonlocal passed
        path = scratch / ('self-control-' + name + '.json')
        from pipeline_p0 import protocol
        job['expected_root'] = str(protocol.EXPECTED_ROOT) if protocol.EXPECTED_ROOT is not None else None
        path.write_text(dumps(job), encoding='utf-8')
        child = subprocess.run([sys.executable, '-I', '-B', str(Path(__file__).resolve()),
                                '--control-job', str(path)], capture_output=True,
                               text=True, timeout=30)
        actual = child.returncode
        equal(outcome, actual, 'self-test prescribed outcome: ' + name)
        diagnostics = {
            'noop_survives': 'planted fault survived',
            'wrong_expected_field': 'WRONG_EXPECTED_FIELD',
            'int_bool_comparison': 'type int != bool',
            'float_int_comparison': 'type float != int',
            'empty_corpus': 'empty differential corpus',
            'missing_duplicate_anchors': 'missing and duplicate anchors both rejected',
            'syntax_build_failure': 'SyntaxError',
            'crash': 'deliberate child crash',
            'unreachable_mutation': 'unreachable mutation',
            'unrelated_difference': 'unrelated object difference',
            'broken_fault': 'mutation syntax failure',
            'hidden_refusal_payload': 'refusal_has_no_payload',
            'fault_runtime_crash': 'deliberate fault crash',
            'fault_execution_status': 'computation completed: LIMIT',
            'per_request_reach': 'named separating case not reached',
            'intended_path_rejection': 'unrelated rejection before intended assertion',
            'separation_two_in_one': 'insufficient generated separation',
            'separation_one_in_two': 'insufficient generated separation',
            'separation_three_in_one': 'insufficient generated separation',
            'separation_two_in_two': 'insufficient generated separation',
            'separation_unrelated': 'insufficient generated separation',
            'separation_unreached': 'separating request not reached',
        }
        if name in diagnostics and diagnostics[name] not in child.stderr:
            raise Difference('self-test failed for an unrelated reason: ' + name + ': ' + child.stderr[-1000:])
        passed += 1
        print(f'CONTROL {name} child_exit={actual} PASS', flush=True)
    def compare_job(tree=clean, expected_value=expected, control=None):
        return dict(kind='compare', command=command(tree, control=control),
                    requests=[req], expected=[expected_value])
    prescribed('clean_candidate', compare_job(), 0)
    typed = loads(dumps(expected))
    typed['checks']['input_unchanged'] = 1
    prescribed('int_bool_comparison', compare_job(expected_value=typed), 1)
    typed_req = stream_request(refs, cases.find(frozen.fixtures, 'W', '08'), 'W', 'typed-protocol')
    typed_expected = Evaluator(refs).evaluate(typed_req)
    typed_expected['result']['lifetimes'][0]['pid'] = float(typed_expected['result']['lifetimes'][0]['pid'])
    prescribed('float_int_comparison', dict(kind='compare', command=command(clean),
               requests=[typed_req], expected=[typed_expected]), 1)
    def fault_job(fault, path=('reason',)):
        return dict(kind='fault-suite', tree=str(clean), scratch=str(scratch / ('injected-' + fault.name)),
                    fault=dict(vars(fault)), requests=[req], expected=[expected], assertion_path=list(path))
    noop = replace(mutants.FAULTS[0], name='noop', anchor="return invalid(reason)",
                   replacement="return invalid((__p0_hit__('noop') or reason))")
    prescribed('noop_survives', fault_job(noop), 1)
    unreachable = replace(noop, name='unreachable', anchor="if kind == 65:",
                          replacement="if kind == 65 and (__p0_hit__('unreachable') or True):")
    prescribed('unreachable_mutation', fault_job(unreachable), 2)
    crashing = replace(noop, name='fault_crash',
        replacement="return invalid((__p0_hit__('fault_crash') or (_ for _ in ()).throw(RuntimeError('deliberate fault crash'))))")
    prescribed('fault_runtime_crash', fault_job(crashing), 2)
    status_fault = replace(noop, name='fault_status',
        replacement="return invalid((__p0_hit__('fault_status') or reason))")
    status_job = fault_job(status_fault, ())
    status_job['control'] = 'execution-status'
    prescribed('fault_execution_status', status_job, 2)
    # The first request reaches a no-op branch; the second does not. Its
    # deliberately wrong expected field may never qualify using the first hit.
    two = replace(noop, name='two_requests', anchor="if kind == 65:",
        replacement="if kind == 65 and (__p0_hit__('two_requests') or True):")
    fixture = dict(id='reach-only-first', description='reached request', inputs=dict(writer_close_status='OK', writer_write_errors=0),
                   records=[dict(kind=65, pid=7, seq=1, flags=24, ts=100, val=1),
                            dict(kind=78, flags=16, ts=200, end=200, pre1=200)])
    first_req = stream_request(refs, fixture, 'S', 'reach-only-first')
    first_expected = Evaluator(refs).evaluate(first_req)
    second_expected = loads(dumps(expected))
    second_expected['result']['reason'] = 'UNREACHED_WRONG_EXPECTED'
    two_job = fault_job(two)
    two_job.update(requests=[first_req, req], expected=[first_expected, second_expected])
    prescribed('per_request_reach', two_job, 2)

    unrelated = replace(noop, name='unrelated',
                        anchor="return {'status': 'INVALID', 'reason': reason}",
                        replacement="return {'status': 'INVALID', 'reason': reason, 'unrelated': __p0_hit__('unrelated')}")
    prescribed('unrelated_difference', fault_job(unrelated), 2)
    broken = replace(noop, name='broken', replacement='def broken(:')
    prescribed('broken_fault', fault_job(broken), 2)
    bad = loads(dumps(expected))
    bad['result']['reason'] = 'WRONG_EXPECTED_FIELD'
    prescribed('wrong_expected_field', compare_job(expected_value=bad), 1)
    empty_job = compare_job()
    empty_job.update(requests=[], expected=[])
    prescribed('empty_corpus', empty_job, 1)
    prescribed('missing_duplicate_anchors', dict(kind='bad-anchors', tree=str(clean),
                                                scratch=str(scratch)), 2)
    tree = scratch / 'control-syntax'
    shutil.copytree(clean, tree)
    path = tree / 'waits.py'
    path.chmod(0o644)
    path.write_text('def broken(:\n')
    prescribed('syntax_build_failure', compare_job(tree), 2)
    prescribed('crash', compare_job(control='crash'), 2)
    prescribed('hidden_refusal_payload', compare_job(control='hidden-payload'), 1)
    # A semantic refusal replaces the intended nested value with null. It must
    # be an invalid experiment, never a kill via an artificial absent sentinel.
    rejected = replace(noop, name='path_rejection',
                       replacement="return invalid((__p0_hit__('path_rejection') or None))")
    prescribed('intended_path_rejection', fault_job(rejected, ('reason', 0)), 2)

    from pipeline_p0 import round2_cases as corpus
    cutoff = next(f for f in mutants.FAULTS if f.name == 'K_inclusive_W')
    members = []
    for v in range(4):
        for family in corpus.CLASSES[:2]:
            name = 'separation-control-' + family + '-' + str(v)
            f = corpus.fixture(name, [corpus.data(corpus.store(1, 200, pid=7 + v)),
                                      corpus.cut(200), corpus.cut(400)])
            members.append(cases.History(name, family, 0, 0, v, f))
    def separation_job(label, fault=cutoff, histories=members, expected_counts=None):
        return dict(kind='separation', tree=str(clean),
                    scratch=str(scratch / ('separation-control-' + label)),
                    fault=vars(fault), histories=[vars(h) for h in histories],
                    expected_counts=expected_counts)
    prescribed('separation_two_in_one', separation_job('two-in-one', histories=members[::2][:2]), 1)
    prescribed('separation_one_in_two', separation_job('one-in-two', histories=members[:2]), 1)
    prescribed('separation_three_in_one', separation_job('three-in-one', histories=members[::2][:3]), 1)
    prescribed('separation_two_in_two', separation_job('two-in-two', histories=members[:4]), 1)
    # Real cutoff differences at cut.process_records cannot qualify as a split
    # latch difference. A blanket intended=True makes this child wrongly pass.
    unrelated_cutoff = replace(cutoff, name='K_split_latch_reopening',
        replacement=cutoff.replacement.replace(cutoff.name, 'K_split_latch_reopening'))
    prescribed('separation_unrelated', separation_job('unrelated', unrelated_cutoff), 1)
    unreached_cutoff = replace(cutoff,
        replacement="if f['kind'] in S.PROCESS and S.observation_stamp(f) <= w:")
    prescribed('separation_unreached', separation_job('unreached', unreached_cutoff), 2)
    # There is a fourth pair after the exact stopping point. This checks the
    # production rule_met as well as report, including weakened early stops.
    prescribed('separation_rule_met', separation_job('rule-met', expected_counts=[3, 3]), 0)
    equal(24, passed, 'self-test control denominator')
    print('SELF_TEST controls=24 passed=24 separation_controls=7 intended_rejection=PASS', flush=True)


def control_child(path):
    """An actual subprocess exit is checked by the parent for every control."""
    job = loads(Path(path).read_text(encoding='utf-8'))
    from pipeline_p0 import protocol
    protocol.EXPECTED_ROOT = Path(job['expected_root']) if job.get('expected_root') else None
    if job['kind'] == 'separation':
        from pipeline_p0 import round2_runtime as runtime, separation, round2_cases as corpus
        scratch = Path(job['scratch'])
        scratch.mkdir()
        runtime.REFERENCE = References(job['tree'])
        runtime.CANDIDATE = Path(job['tree'])
        fault = mutants.Fault(**job['fault'])
        histories = [cases.History(**h) for h in job['histories']]
        result = separation.fault_shard((fault, histories, str(scratch / 'shard'),
                                        str(scratch / 'cache'), False, True, False))
        separation.report([result], [fault])
        if job['expected_counts'] is not None:
            equal(job['expected_counts'], [len(result[1].get(c, ())) for c in corpus.CLASSES[:2]],
                  'separation exact stopping counts')
        return 0
    if job['kind'] == 'fault-suite':
        scratch = Path(job['scratch'])
        scratch.mkdir()
        faults_suite(Path(job['tree']), scratch, None, None,
                     [mutants.Fault(**job['fault'])],
                     (job['requests'], job['expected'], tuple(job['assertion_path']), job.get('control')))
        return 0
    if job['kind'] == 'bad-anchors':
        noop = replace(mutants.FAULTS[0], name='control', replacement='pass')
        for suffix, anchor in [('missing', 'THIS_ANCHOR_IS_ABSENT'), ('duplicate', 'import ')]:
            try:
                mutants.apply(replace(noop, name=suffix, anchor=anchor), Path(job['tree']),
                              Path(job['scratch']) / suffix)
            except InfrastructureError as error:
                if 'anchor count=' in str(error) and 'required=1' in str(error):
                    continue
                raise
            raise Difference('invalid anchor accepted: ' + suffix)
        raise InfrastructureError('missing and duplicate anchors both rejected')
    jobs = [(req, expected, None) for req, expected in zip(job['requests'], job['expected'])]
    pairs(job['command'], jobs)
    return 0


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all', action='store_true')
    parser.add_argument('--long', action='store_true', help='stress as-of stages and exhaustive fault separation')
    parser.add_argument('--control-job', help=argparse.SUPPRESS)
    parser.add_argument('--seed', type=int, default=202612020)
    parser.add_argument('--generated', type=int, default=1152)
    parser.add_argument('--jobs', type=int, default=8)
    parser.add_argument('--sample-per-class', type=int, help='balanced generated-only subset for serial/sharded comparison')
    parser.add_argument('--separation-sample', action='store_true', help='development sample, never a full qualification')
    parser.add_argument('--checkpoint-reference', default='contracts/pure-checkpoint-v1/reference')
    parser.add_argument('--checkpoint-scenarios', default='contracts/pure-checkpoint-v1/scenarios')
    parser.add_argument('--asof-reference', default='contracts/pure-asof-v1/reference')
    parser.add_argument('--asof-answers', default='contracts/pure-asof-v1/oracle-v1')
    parser.add_argument('--asof-scenarios', default='contracts/pure-asof-v1/scenarios')
    parser.add_argument('--recordings-list')
    parser.add_argument('--checkpoint-root')
    parser.add_argument('--section', choices=('anchors', 'derived', 'generated', 'faults', 'self-test', 'witnesses', 'separation'),
                        help='development subset; never prints unexecuted Done lines')
    return parser.parse_args()


def main():
    start = time.monotonic()
    args = parse_args()
    if args.control_job:
        return control_child(args.control_job)
    if args.all and (args.separation_sample or args.sample_per_class is not None):
        raise InfrastructureError('--all requires the complete corpus')
    if args.sample_per_class is not None and (args.sample_per_class < 1 or args.section != 'generated'):
        raise InfrastructureError('--sample-per-class requires a positive count and --section generated')
    if args.all and args.section:
        raise InfrastructureError('--all and --section are mutually exclusive')
    # Validate all external locations before creating scratch or printing success.
    frozen = Frozen(ROOT, args)
    if args.recordings_list or args.checkpoint_root:
        for name, value in [('--recordings-list', args.recordings_list), ('--checkpoint-root', args.checkpoint_root)]:
            if value and not Path(value).exists():
                raise InfrastructureError(name + ': supplied path is missing')
        raise InfrastructureError('optional replay is outside P0; no replay was run')
    print('INTERPRETER version=' + sys.version.split()[0], flush=True)
    print(f'RUNTIME_LOAD jobs={args.jobs} cpus={os.cpu_count()} averages={os.getloadavg()}', flush=True)
    print('SKIP recordings replay: --recordings-list not supplied', flush=True)
    print('SKIP kept checkpoint replay: --checkpoint-root not supplied', flush=True)
    timings = {}
    if args.jobs < 1:
        raise InfrastructureError('--jobs must be positive')
    with tempfile.TemporaryDirectory(prefix='pgwt-p0-oracle-holder-') as holder, \
         tempfile.TemporaryDirectory(prefix='pgwt-p0-oracle-', dir=holder) as oracle_name, \
         tempfile.TemporaryDirectory(prefix='pgwt-p0-candidate-') as name:
        scratch = Path(name)
        clean = frozen.copy_tree(Path(oracle_name) / 'expected', readonly=True)
        from pipeline_p0 import protocol
        protocol.EXPECTED_ROOT = Path(oracle_name).resolve()
        candidate = frozen.copy_tree(scratch / 'candidate')
        refs = References(clean)
        def part(name, function):
            now = time.monotonic()
            function()
            timings[name] = time.monotonic() - now
            print(f'TIMING {name} seconds={timings[name]:.3f} load_average={os.getloadavg()[0]:.3f}', flush=True)
        # References are always qualified before generated inputs or mutations.
        part('anchors', lambda: pairs(command(candidate), anchor_jobs(frozen, refs)))
        selected = args.section
        if selected in (None, 'derived'):
            part('derived', lambda: derived_suite(frozen, refs))
        unresolved = 0
        if selected in (None, 'witnesses'):
            from pipeline_p0.round2_runtime import witness_suite
            part('witnesses', lambda: witness_suite(candidate, frozen, refs))
        if selected in (None, 'generated'):
            from pipeline_p0 import round2_cases, round2_runtime
            import multiprocessing
            from concurrent.futures import ProcessPoolExecutor
            part('point-equality', lambda: pairs(command(candidate), point_equality_jobs(refs)))
            originals = cases.generate(frozen.fixtures, args.seed, args.generated)
            def old_hash():
                digest = hashlib.sha256()
                for _, data in cases.encoded_histories(cases.generate(frozen.fixtures, args.seed, args.generated), refs.K.fixture_bytes):
                    digest.update(data)
                return digest.hexdigest()
            before = old_hash()
            equal('496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9', before,
                  'unchanged round-one byte corpus')
            print('ROUND1_BEFORE histories=1152 sha256=' + before, flush=True)
            histories = originals + round2_cases.probe_variants(originals) + round2_cases.frontier() + round2_cases.separation_extensions(frozen.fixtures) + round2_cases.chunk_histories()
            histories += round2_cases.round4_histories()
            equal(len(histories), len({h.name for h in histories}), 'distinct history names')
            full_hash, class_hashes, sizes = input_manifest(histories, refs.K.fixture_bytes, 'before')
            changed = [i + 1 for i, family in enumerate(round2_cases.CLASSES[:22])
                       if class_hashes[family] != round2_cases.ROUND2_CLASS_HASHES[family]]
            equal([2, 3, 4, 6, 9, 12, 13, 17, 18], changed, 'only authorised class byte changes')
            print('ROUND2_TO_ROUND3_CHANGED classes=' + ','.join(map(str, changed)), flush=True)
            print(f'CORPUS_SHA256 histories={len(histories)} sha256={full_hash}', flush=True)
            complete_histories = histories
            round2_runtime.assign_stream_modes(histories, sizes)
            print('ASOF_STRESS histories=4 mode=' + ('included' if args.long else 'long-only') + ' default_stages=S,W,A,K', flush=True)
            if args.sample_per_class is not None:
                selected_histories = []
                for family in round2_cases.CLASSES:
                    members = [h for h in histories if h.family == family]
                    selected_histories += sorted(members, key=lambda h: (sizes[h.name], h.name))[:args.sample_per_class]
                histories = selected_histories
                print(f'SUBSET_SCOPE histories={len(histories)} per_class={args.sample_per_class}', flush=True)
            shards = round2_runtime.split_histories(histories, args.jobs, long=args.long)
            shard_count = len(shards)
            def run_generated():
                with ProcessPoolExecutor(max_workers=min(args.jobs, shard_count, os.cpu_count() or 1), mp_context=multiprocessing.get_context('spawn'),
                        initializer=round2_runtime.initialize,
                        initargs=(str(ROOT), args, str(clean), str(candidate))) as pool:
                    reports = list(pool.map(round2_runtime.generated_shard, shards))
                return round2_runtime.merge_reports(reports, len(histories), full=args.sample_per_class is None)
            now = time.monotonic()
            unresolved, corpus_hash = run_generated()
            timings['generated'] = time.monotonic() - now
            print(f'TIMING generated seconds={timings["generated"]:.3f} load_average={os.getloadavg()[0]:.3f}', flush=True)
            after_full, after_classes, _ = input_manifest(complete_histories, refs.K.fixture_bytes, 'after')
            equal(full_hash, after_full, 'complete byte corpus before/after')
            equal(class_hashes, after_classes, 'per-class byte corpus before/after')
            print('CORPUS_EXISTING_UNCHANGED histories=2870 classes=22 PASS', flush=True)
            after = old_hash()
            equal(before, after, 'round-one byte corpus before/after')
            print('ROUND1_AFTER histories=1152 sha256=' + after, flush=True)
        if selected in (None, 'faults'):
            part('faults', lambda: faults_suite(clean, scratch, frozen, refs))
        if selected in (None, 'separation'):
            from pipeline_p0 import round2_cases, round2_runtime, separation
            import multiprocessing
            from concurrent.futures import ProcessPoolExecutor
            originals = cases.generate(frozen.fixtures, args.seed, args.generated)
            history_set = originals + round2_cases.probe_variants(originals) + round2_cases.frontier() + round2_cases.separation_extensions(frozen.fixtures) + round2_cases.chunk_histories() + round2_cases.round4_histories()
            if args.separation_sample:
                history_set = [h for h in history_set if h.raw_relation == h.stamp_relation == 0]
                print(f'SEPARATION_SCOPE development_sample histories={len(history_set)}', flush=True)
            else:
                print(f'SEPARATION_SCOPE {"exhaustive" if args.long else "stop_at_rule"} histories={len(history_set)} F=final-prefix-all-windows', flush=True)
            # A fault's default scan is deterministic and independent of --jobs.
            # Parallelism is across faults; --long additionally shards histories.
            shards_by_stage = {stage: round2_runtime.split_histories(history_set, args.jobs, stage)
                               if args.long else [separation.ordered_histories(history_set)]
                               for stage in 'SWAKF'}
            cache = Path(oracle_name) / 'answer-cache'
            cache.mkdir(exist_ok=True)
            tasks = [(fault, shard, str(scratch / ('separation-' + fault.name + '-' + str(i))),
                      str(cache), i == 0, not args.long, selected is None)
                     for fault in mutants.FAULTS for i, shard in enumerate(shards_by_stage[fault.stage])]
            def run_separation():
                with ProcessPoolExecutor(max_workers=min(args.jobs, len(tasks), os.cpu_count() or 1), mp_context=multiprocessing.get_context('spawn'),
                        initializer=round2_runtime.initialize,
                        initargs=(str(ROOT), args, str(clean), str(candidate))) as pool:
                    results = list(pool.map(separation.fault_shard, tasks))
                separation.report(results)
                if selected is None:
                    print('SEPARATION_CACHE final_prefix=PASS expected_only=true', flush=True)
            part('separation', run_separation)
        if selected in (None, 'self-test'):
            part('self-test', lambda: self_tests(candidate, scratch, frozen, refs))
        frozen.verify_unchanged()
        for stage, filename in MODULES.items():
            equal(HASHES[stage], hashlib.sha256((clean / filename).read_bytes()).hexdigest(),
                  'expected computational copy unchanged: ' + filename)
    elapsed = time.monotonic() - start
    print(f'ELAPSED seconds={elapsed:.3f} jobs={args.jobs} load_average={os.getloadavg()[0]:.3f}', flush=True)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Difference as error:
        print('FAIL: ' + str(error), file=sys.stderr)
        sys.exit(1)
    except (InfrastructureError, OSError, ValueError, ImportError, KeyError) as error:
        print('ERROR: ' + str(error), file=sys.stderr)
        sys.exit(2)
    except Exception as error:
        print('ERROR: unexpected infrastructure failure: ' + type(error).__name__ + ': ' + str(error), file=sys.stderr)
        sys.exit(2)
