#!/usr/bin/env python3
"""Independent executable differential rig for pipeline P0 round 1."""

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
import hashlib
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
                                  first_difference, loads, request, run_candidate)


ROOT = Path(__file__).resolve().parents[1]
WORKER = ROOT / 'tests/pipeline_p0/candidate_reference.py'


def command(tree, reach=None, control=None):
    value = [sys.executable, '-I', '-B', str(WORKER), '--reference-tree', str(tree)]
    if reach is not None:
        value += ['--reach-file', str(reach)]
    if control is not None:
        value += ['--control', control]
    return value


def pairs(candidate, jobs, observe=None):
    """Stream bounded pairs; the oracle never receives candidate responses."""
    expected_queue = queue.Queue(maxsize=3)
    def requests():
        for req, expected, metadata in jobs:
            expected_queue.put((expected, metadata))
            yield req
    count = 0
    for actual in run_candidate(candidate, requests()):
        expected, metadata = expected_queue.get(timeout=10)
        equal(expected, actual, 'complete.' + actual['id'])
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


def generated_jobs(frozen, refs, seed, count, coverage):
    histories = cases.generate(frozen.fixtures, seed, count)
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
            refs.clear()
            context = refs.F.Snapshot(prefix)
            selections = ['current']
            if context.terminal or context.final is not None:
                selections.append('finished')
            if si == len(ends) - 1:
                selections += [s for s in context.selectors() if type(s) is int]
            for selector in selections:
                req = f_request(fixture, prefix, selector, source + ':F:' + str(si) + ':' + str(selector))
                yield req, expected_response(req, f_result(context, fixture, selector)), (history, 'F')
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
    if stage == 'F':
        objects = [result['observation'], *result['figures']]
        for obj in objects:
            coverage['statuses'][history.family][obj['status']] += 1
        observation = result['observation']
        if 'live_checkpoint_warning' in observation:
            coverage['warnings'] += 1
            if history.family == cases.CLASSES[15]:
                coverage['class16_warnings'] += 1
        if (history.family == cases.CLASSES[8]
                and observation['certificate_reason'] == 'RETROACTIVE_EVIDENCE'):
            coverage['closures'].add(bool(history.variant & 1))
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
                sources = [len(o['source_seqs']) for lt in result['lifetimes']
                           for o in lt['observations'] if o['timing_source'] == 'store_probe']
                if history.sources not in sources:
                    raise Difference(history.name + ': long provenance source count')
                coverage['deep_sources'].add(history.sources)
            if history.text_length:
                coverage['deep_text'].add(history.text_length)
        if stage == 'actual-A':
            retained = coverage['actual'].pop(history.name)
            if semantic_witness(history, retained['S'], retained['W'], result):
                coverage['deep'][history.family] += 1
    elif stage == 'K' and response['id'].endswith(':close'):
        coverage['completed'] += 1
        if coverage['completed'] % 72 == 0:
            print(f'GENERATED_PROGRESS histories={coverage["completed"]} class={history.family}', flush=True)
    elif stage == 'K' and history.family == cases.CLASSES[15]:
        if result['last_clean'] and result['last_clean']['checkpoint'] == 3:
            equal(None if history.variant & 4 else 200, result['split_checked_through'],
                  'generated stopped latch cannot reopen at baseline')
            coverage['latch_stops'] += 1


def semantic_witness(history, stream, waits, accounting):
    """Require a successful relevant semantic path, rather than a class label.

    Probe pids start at 4000; they cannot satisfy a class's main-evidence check.
    K necessarily refuses historical address gaps, so those classes additionally
    exercise the admitted actual S/W/A path, without dropping K/F refusals.
    """
    if stream['status'] != 'VALID' or waits['status'] != 'VALID':
        return False
    raw_lives = [lt for lt in stream['lifetimes'] if lt['pid'] < 1000]
    raw = [r for lt in raw_lives for r in lt['observations']]
    observations = [o for lt in waits['lifetimes'] if lt['pid'] < 1000 for o in lt['observations']]
    successful = [a for a in accounting.values() if a['status'] == 'OK']
    qualifications = {q for a in successful for lt in a['lifetimes'] if lt['pid'] < 1000
                      for q in lt['qualifications']}
    family = cases.CLASSES.index(history.family)
    if family == 0:
        return (any(o['kind'] == 'point' for o in observations)
                and any(o['timing_source'] == 'kernel_call' for o in observations))
    if family == 1:
        return any('store_call_overlap' in o['notes'] and o['ownership'] == 'unknown'
                   for o in observations)
    if family == 2:
        return any(lt['lifetime_index'] > 0 for lt in raw_lives)
    if family == 3:
        stamps = Counter(r['end'] if r['kind'] in {20, 22, 53, 54, 61, 62, 63, 66, 68}
                         else r['ts'] for r in raw)
        if history.tie_records:
            equal(4096, sum(r['pid'] == 777 for r in raw), 'all tied records retained')
        return max(stamps.values(), default=0) > 1
    if family == 4:
        return bool(observations)  # admitted control; refusals checked separately
    if family == 5:
        return any(r['kind'] == 71 for r in stream['run']['records'])
    if family == 6:
        return any('ambiguous_entry_failure' in o['notes'] for o in observations)
    if family == 7:
        return (any(o['timing_source'] == 'store_probe' and len(o['source_seqs']) == history.sources
                    for o in observations)
                and any(o['timing_source'] == 'kernel_call' and len(o['source_seqs']) == history.sources
                        for o in observations))
    if family == 8:
        return (any(r['kind'] == 60 and r['val'] & 255 == 4 for r in raw)
                and any(r['kind'] == 61 for r in raw))
    if family == 9:
        return any(r['kind'] == 68 and any(s['kind'] == 1 and s['flags'] & 64
                   and r['ts'] <= s['ts'] < r['end'] for s in raw) for r in raw)
    if family == 10:
        return ('CALL_OVERLAP' in qualifications and any(r['kind'] == 62 for r in raw)
                and any(r['kind'] == 63 for r in raw) and not observations)
    if family == 11:
        return any(o['duration_ns'] == 0 and o['ownership'] == 'kernel' for o in observations)
    if family == 12:
        return ('SNAPSHOT_CONFLICT' in qualifications or any(
            x is not y and x['ts'] == y['ts'] and x['pre0'] == y['pre0']
            for x in raw for y in raw))
    if family == 13:
        return 'OFFCPU_EXCEEDS_SEGMENT' in qualifications and any(r['pre1'] == cases.U64 for r in raw)
    if family == 14:
        return any(o['timing_source'] == 'store_probe' and o['start'] is None for o in observations)
    return len(raw_lives) >= 3 and not observations


def coverage_report(coverage):
    equal(1152, len(coverage['grid']), 'coverage Cartesian histories')
    equal({31, 32, 33, 4096}, coverage['text_lengths'], 'coverage text lengths')
    equal({1, 2, 4096}, coverage['sources'], 'coverage provenance lengths')
    equal(4096, coverage['tie_records'], 'coverage tie stress')
    equal({31, 32, 33, 4096}, coverage['deep_text'], 'successful long-text paths')
    equal({1, 2, 4096}, coverage['deep_sources'], 'successful long-provenance paths')
    equal({False, True}, coverage['closures'], 'anchored/unanchored old kind-61 closure paths')
    if not all(coverage[key] for key in ('warnings', 'class16_warnings', 'retractions',
                                       'silent_advances', 'latch_stops')):
        raise Difference('zero warning, silent-boundary or split-latch coverage')
    for family, reason in [(cases.CLASSES[3], 'LIFETIME_AMBIGUOUS'),
                           (cases.CLASSES[4], 'SEQUENCE_DUPLICATE')]:
        if not coverage['refusals'][(family, reason)]:
            raise Difference('missing deliberate refusal: ' + family + '/' + reason)
    statuses = sorted({s for counts in coverage['statuses'].values() for s in counts})
    print('COVERAGE class histories deep ' + ' '.join(statuses), flush=True)
    for family in cases.CLASSES:
        equal(72, coverage['histories'][family], 'history class count: ' + family)
        if not coverage['deep'][family]:
            raise Difference('zero successful deep-path coverage: ' + family)
        values = [str(coverage['statuses'][family][s]) for s in statuses]
        print('COVERAGE ' + family + ' 72 ' + str(coverage['deep'][family]) + ' ' + ' '.join(values), flush=True)
    print('COVERAGE text_lengths=31,32,33,4096 sources=1,2,4096 tie_records=4096 chunk_bytes=97 candidate_buffer_records=32', flush=True)
    print('GENERATED histories=1152 differences=0', flush=True)


def fault_request(fault, frozen, refs):
    if fault.witness == 'span-crossing-exit':
        fixture = dict(id='span-crossing-exit', description='A span crosses its raw-ts lifetime exit',
                       inputs=dict(writer_close_status='OK', writer_write_errors=0), records=[
                           cases.point(1, 5, 1), dict(kind=20, pid=7, seq=2, flags=16, ts=10, end=30, val=1),
                           cases.point(50, 20, 3), cases.point(32, 40, 1),
                           dict(kind=78, flags=16, ts=100, end=100, pre1=100)])
        return stream_request(refs, fixture, 'S', fault.name)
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


def exercise_fault(fault, clean, scratch, frozen, refs):
    tree = mutants.apply(fault, clean, scratch / fault.name)
    reach = scratch / (fault.name + '.reached')
    req = fault_request(fault, frozen, refs)
    expected = Evaluator(refs).evaluate(req)
    responses = list(run_candidate(command(tree, reach), [req]))
    if not reach.is_file():
        raise InfrastructureError(fault.name + ': unreachable mutation')
    reached = [loads(line) for line in reach.read_text().splitlines()]
    if not any(row == {'id': req['id'], 'fault': fault.name} for row in reached):
        raise InfrastructureError(fault.name + ': named separating case not reached')
    actual = responses[0]
    equal('OK', actual['exec'], fault.name + ': computation completed')
    detail = first_difference(expected['result'], actual['result'])
    if detail is None:
        return False, 'survived'
    path = mutants.ASSERTION_PATHS[fault.name]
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
    # A kill requires a complete-object difference from a computational copy,
    # successful import/exit, and the intended branch in this exact request.
    print('FAULT ' + fault.name + ' witness=' + req['source_id'] +
          ' assertion=' + fault.assertion + ' FAIL ' + intended, flush=True)
    return True, detail


def faults_suite(clean, scratch, frozen, refs):
    killed = survived = 0
    for fault in mutants.FAULTS:
        caught, _ = exercise_fault(fault, clean, scratch, frozen, refs)
        killed += caught
        survived += not caught
    print(f'FAULTS killed={killed} survived={survived} invalid=0', flush=True)
    if survived or killed != 16:
        raise Difference('planted fault survived')


def self_tests(clean, scratch, frozen, refs):
    req = fault_request(mutants.FAULTS[0], frozen, refs)
    expected = Evaluator(refs).evaluate(req)
    passed = 0
    def prescribed(name, job, outcome):
        nonlocal passed
        path = scratch / ('self-control-' + name + '.json')
        path.write_text(dumps(job), encoding='utf-8')
        child = subprocess.run([sys.executable, '-I', '-B', str(Path(__file__).resolve()),
                                '--control-job', str(path)], capture_output=True,
                               text=True, timeout=30)
        actual = child.returncode
        equal(outcome, actual, 'self-test prescribed outcome: ' + name)
        diagnostics = {
            'noop_survives': 'no-op mutation survived its complete-object assertion',
            'wrong_expected_field': 'WRONG_EXPECTED_FIELD',
            'empty_corpus': 'empty differential corpus',
            'missing_duplicate_anchors': 'missing and duplicate anchors both rejected',
            'syntax_build_failure': 'SyntaxError',
            'crash': 'deliberate child crash',
            'unreachable_mutation': 'mutation did not reach its named case',
            'hidden_refusal_payload': 'refusal_has_no_payload',
        }
        if name in diagnostics and diagnostics[name] not in child.stderr:
            raise Difference('self-test failed for an unrelated reason: ' + name + ': ' + child.stderr[-1000:])
        passed += 1
        print(f'CONTROL {name} child_exit={actual} PASS', flush=True)
    def compare_job(tree=clean, expected_value=expected, control=None):
        return dict(kind='compare', command=command(tree, control=control),
                    requests=[req], expected=[expected_value])
    prescribed('clean_candidate', compare_job(), 0)
    noop = replace(mutants.FAULTS[0], name='noop', anchor="return invalid(reason)",
                   replacement="return invalid(reason)  # deliberate no-op")
    noop_tree = mutants.apply(noop, clean, scratch / 'control-noop')
    # A semantic no-op survives, so the child mutation check must exit 1.
    noop_job = compare_job(noop_tree)
    noop_job['kind'] = 'survival'
    prescribed('noop_survives', noop_job, 1)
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
    fault = replace(mutants.FAULTS[0], name='unreachable', anchor="if kind == 65:",
                    replacement="if kind == 65 and (__p0_hit__('unreachable') or True):")
    tree = mutants.apply(fault, clean, scratch / 'unreachable')
    reach = scratch / 'unreachable.reached'
    job = compare_job(tree)
    job.update(kind='unreachable', command=command(tree, reach), reach=str(reach))
    prescribed('unreachable_mutation', job, 2)
    prescribed('hidden_refusal_payload', compare_job(control='hidden-payload'), 1)
    equal(9, passed, 'self-test control denominator')
    print('SELF_TEST controls=9 passed=9', flush=True)


def control_child(path):
    """An actual subprocess exit is checked by the parent for every control."""
    job = loads(Path(path).read_text(encoding='utf-8'))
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
    if job['kind'] == 'survival':
        raise Difference('no-op mutation survived its complete-object assertion')
    if job['kind'] == 'unreachable':
        if not Path(job['reach']).exists():
            raise InfrastructureError('mutation did not reach its named case')
        raise Difference('unreachable control unexpectedly reached')
    return 0


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all', action='store_true')
    parser.add_argument('--control-job', help=argparse.SUPPRESS)
    parser.add_argument('--seed', type=int, default=202612020)
    parser.add_argument('--generated', type=int, default=1152)
    parser.add_argument('--checkpoint-reference', default='contracts/pure-checkpoint-v1/reference')
    parser.add_argument('--checkpoint-scenarios', default='contracts/pure-checkpoint-v1/scenarios')
    parser.add_argument('--asof-reference', default='contracts/pure-asof-v1/reference')
    parser.add_argument('--asof-answers', default='contracts/pure-asof-v1/oracle-v1')
    parser.add_argument('--asof-scenarios', default='contracts/pure-asof-v1/scenarios')
    parser.add_argument('--recordings-list')
    parser.add_argument('--checkpoint-root')
    parser.add_argument('--section', choices=('anchors', 'derived', 'generated', 'faults', 'self-test'),
                        help='development subset; never prints unexecuted Done lines')
    return parser.parse_args()


def main():
    start = time.monotonic()
    args = parse_args()
    if args.control_job:
        return control_child(args.control_job)
    if args.all and args.section:
        raise InfrastructureError('--all and --section are mutually exclusive')
    # Validate all external locations before creating scratch or printing success.
    frozen = Frozen(ROOT, args)
    if args.recordings_list or args.checkpoint_root:
        for name, value in [('--recordings-list', args.recordings_list), ('--checkpoint-root', args.checkpoint_root)]:
            if value and not Path(value).exists():
                raise InfrastructureError(name + ': supplied path is missing')
        raise InfrastructureError('optional replay is outside P0 round 1; no replay was run')
    print('SKIP recordings replay: --recordings-list not supplied', flush=True)
    print('SKIP kept checkpoint replay: --checkpoint-root not supplied', flush=True)
    timings = {}
    with tempfile.TemporaryDirectory(prefix='pgwt-pipeline-p0-') as name:
        scratch = Path(name)
        clean = frozen.copy_tree(scratch / 'expected', readonly=True)
        candidate = frozen.copy_tree(scratch / 'candidate')
        refs = References(clean)
        def part(name, function):
            now = time.monotonic()
            function()
            timings[name] = time.monotonic() - now
            print(f'TIMING {name} seconds={timings[name]:.3f}', flush=True)
        # References are always qualified before generated inputs or mutations.
        part('anchors', lambda: pairs(command(candidate), anchor_jobs(frozen, refs)))
        selected = args.section
        if selected in (None, 'derived'):
            part('derived', lambda: derived_suite(frozen, refs))
        if selected in (None, 'generated'):
            coverage = dict(histories=Counter(), statuses=defaultdict(Counter), deep=Counter(),
                            grid=set(), text_lengths=set(), sources=set(), tie_records=0, completed=0,
                            actual={}, refusals=Counter(), deep_sources=set(), deep_text=set(),
                            warnings=0, class16_warnings=0, retractions=0, closures=set(),
                            silent_advances=0, latch_stops=0)
            part('generated', lambda: pairs(command(candidate),
                generated_jobs(frozen, refs, args.seed, args.generated, coverage),
                lambda response, metadata: observe_generated(coverage, response, metadata)))
            coverage_report(coverage)
        if selected in (None, 'faults'):
            part('faults', lambda: faults_suite(clean, scratch, frozen, refs))
        if selected in (None, 'self-test'):
            part('self-test', lambda: self_tests(clean, scratch, frozen, refs))
        frozen.verify_unchanged()
        for stage, filename in MODULES.items():
            equal(HASHES[stage], hashlib.sha256((clean / filename).read_bytes()).hexdigest(),
                  'expected computational copy unchanged: ' + filename)
    elapsed = time.monotonic() - start
    dominant = max(timings, key=timings.get)
    print(f'WALL_CLOCK seconds={elapsed:.3f} exceeds_300={str(elapsed > 300).lower()} dominant={dominant}', flush=True)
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
