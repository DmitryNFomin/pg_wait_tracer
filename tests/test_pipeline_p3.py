#!/usr/bin/env python3
"""P3 accounting differential, preparation, mutation and resource qualification.

Exit 0: satisfied; 1: reached assertion/survivor; 2: infrastructure/build/crash.
All builds, mutation copies and native sessions are outside the checkout.
"""
import argparse
import copy
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import hashlib
import importlib.util
import json
import multiprocessing
import os
from pathlib import Path
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
# Hang detector only, not a budget: allow severe machine contention.
HANG_TIMEOUT = 1800
from pipeline_modes import execute_products, verify_modes, finish_mode

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / 'contracts/pure-accounting-v1'
MAX = 2**64-1
PINS = {
    'pure-stream-v1/reference/validate.py': '02229107c22a310ac04591457aa507c8038ec9882bc93ed1595a527b1c04470e',
    'pure-waits-v1/reference/waits.py': 'dfb6cc89da3b625f26a2bf96a3245e5dd786e08885d558c032a16de9d635772d',
    'pure-accounting-v1/reference/accounting.py': 'c372f336920617f04c572d9babe99c631c43fd69673b9cef56538ef9364eb0fb',
    'pure-accounting-v1/reference/stream_validate.py': '5e1b2b04c09b744c44fb5977f99a2c42a732b7fc1f5b66505fe67f23365f957f',
    'pure-accounting-v1/reference/waits.py': '639cd44c0794d46d37a9a4d4d5816925fa97753a061944bfaedb8c9de119fc71',
    'pure-stream-v1/expected.json': '4ccb59f1bb88f0c0457f35e179d4f16579ade064391a8cf883ed27873dee5c53',
    'pure-waits-v1/expected.json': '1f8291efff8c1dadee6f1d1d281371bc9c4b420ac1e493617b7f2ed7c5beca26',
    'pure-accounting-v1/expected.json': 'a40db10ee6d0277510f20789d79a262b32ca60f156a5b86e8e5f7f338333d820',
}


class Infrastructure(RuntimeError):
    pass


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


try:
    WIRE = module(ROOT / 'tests/pure_stream/cases.py', 'p3_wire')
    CASES = module(ROOT / 'tests/pipeline_p3/cases.py', 'p3_cases')
except (OSError, ImportError, SyntaxError, ValueError) as error:
    print('INFRASTRUCTURE IMPORT_ERROR: ' + str(error), flush=True)
    raise SystemExit(2)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def loads(raw):
    def unique(pairs):
        value = {}
        for key, child in pairs:
            if key in value:
                raise ValueError('duplicate JSON key: ' + key)
            value[key] = child
        return value
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def difference(a, b, path='$'):
    # Exact P0 typed comparison: bool/int, null/absent and list order matter.
    if type(a) is not type(b):
        return f'{path}: types {type(a).__name__}/{type(b).__name__}'
    if type(a) is dict:
        if a.keys() != b.keys():
            return f'{path}: keys {sorted(a.keys() ^ b.keys())}'
        for key in sorted(a):
            found = difference(a[key], b[key], path + '.' + str(key))
            if found:
                return found
    elif type(a) is list:
        if len(a) != len(b):
            return f'{path}: lengths {len(a)}/{len(b)}'
        for i, (x, y) in enumerate(zip(a, b)):
            found = difference(x, y, f'{path}[{i}]')
            if found:
                return found
    elif a != b:
        return f'{path}: {a!r}/{b!r}'
    return None


def equal(a, b, assertion):
    found = difference(a, b)
    require(found is None, assertion + ' ' + str(found))


def references():
    for path, digest in PINS.items():
        if hashlib.sha256((ROOT / 'contracts' / path).read_bytes()).hexdigest() != digest:
            raise Infrastructure('reference/answer identity changed: ' + path)
    stream = module(ROOT / 'contracts/pure-stream-v1/reference/validate.py', 'p3_stream_ref')
    old_s, old_w = sys.modules.get('stream_validate'), sys.modules.get('waits')
    sys.modules['stream_validate'] = stream
    try:
        waits = module(ROOT / 'contracts/pure-waits-v1/reference/waits.py', 'p3_waits_ref')
        sys.modules['waits'] = waits
        accounting = module(CONTRACT / 'reference/accounting.py', 'p3_accounting_ref')
    finally:
        for name, old in (('stream_validate', old_s), ('waits', old_w)):
            if old is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = old
    return stream, waits, accounting


def reference(fixture, refs):
    stream, waits, accounting = refs
    try:
        upstream = stream.validate_bytes(*stream.fixture_bytes(fixture))
    except stream.Malformed:
        upstream = stream.invalid('MALFORMED_INPUT')
    saved = canonical(upstream)
    observed, retained = waits.reconstruct_with_stream(upstream)
    before_w = canonical(observed)
    answers = [accounting.evaluate(upstream, observed, w, fixture['id'], i)
               for i, w in enumerate(fixture['windows'])]
    require(retained is upstream and canonical(upstream) == saved and canonical(observed) == before_w,
            'reference runtime input nonmutation/identity')
    return upstream, observed, answers


def load(refs, scenario_dir=None, qualify=True):
    stream, waits, _ = refs
    if qualify:
        for contract, count, evaluate in (
                ('pure-stream-v1', 178, lambda f: stream.validate_bytes(*stream.fixture_bytes(f))),
                ('pure-waits-v1', 95, lambda f: reference(dict(f, windows=[[0, MAX]]), refs)[1])):
            root = ROOT / 'contracts' / contract
            expected = json.loads((root / 'expected.json').read_text())
            paths = sorted((root / 'scenarios').glob('*.json'))
            require(len(paths) == len(expected) == count, 'empty/incomplete upstream corpus')
            for path in paths:
                fixture = json.loads(path.read_text())
                try:
                    result = evaluate(fixture)
                except stream.Malformed:
                    result = stream.invalid('MALFORMED_INPUT')
                equal(expected[path.stem], result, 'STOP frozen/reference disagreement ' + str(path))
    expected = json.loads((CONTRACT / 'expected.json').read_text())
    fixtures = {p.stem: json.loads(p.read_text()) for p in
                sorted((scenario_dir if scenario_dir is not None else CONTRACT / 'scenarios').glob('*.json'))}
    require(len(fixtures) == 90 and len(expected) == 212, 'empty/incomplete accounting corpus')
    answers = {}
    for name, fixture in fixtures.items():
        result = reference(fixture, refs)[2]
        for i, answer in enumerate(result):
            key = f'{name}/{i}'
            equal(expected[key], answer, 'STOP frozen/reference disagreement input=' + canonical(fixture))
        answers[name] = result
    require(sum(map(len, answers.values())) == 212, 'incomplete evaluation corpus')
    return fixtures, answers


def sources(directory):
    directory.mkdir()
    for name in ('pure_stream.c', 'pure_stream.h', 'pure_waits.c', 'pure_waits.h',
                 'pure_accounting.c', 'pure_accounting.h'):
        shutil.copyfile(ROOT / 'src/core' / name, directory / name)
    for name in ('driver.c', 'adapter.c'):
        shutil.copyfile(ROOT / 'tests/pipeline_p3' / name, directory / name)


def build(directory, shared=None, changed=None, cc=None):
    common = (shlex.split(cc or os.environ.get('CC') or 'cc') + ['-std=c11', '-O0' if changed else '-O2', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic',
              '-DPGWT_ACCOUNTING_TEST'] + shlex.split(os.environ.get('CFLAGS', '')) + ['-I' + str(directory)])
    objects = []
    for name in ('pure_stream', 'pure_waits', 'pure_accounting', 'driver'):
        obj = directory / (name + '.o')
        if shared is not None and changed is not None and name not in changed:
            obj = shared / (name + '.o')
        else:
            result = subprocess.run(common + ['-c', str(directory / (name + '.c')), '-o', str(obj)],
                                    capture_output=True, text=True, timeout=HANG_TIMEOUT)
            if result.returncode:
                raise Infrastructure('BUILD_ERROR (not a kill): ' + result.stdout + result.stderr)
        objects.append(str(obj))
    binary = directory / 'driver'
    result = subprocess.run(common + objects + ['-o', str(binary)], capture_output=True, text=True, timeout=HANG_TIMEOUT)
    if result.returncode:
        raise Infrastructure('BUILD_ERROR (not a kill): ' + result.stdout + result.stderr)
    return binary


def valid_window(w):
    return type(w) is list and len(w) == 2 and all(type(n) is int for n in w) and 0 <= w[0] < w[1] <= MAX


MUTANT_REACHED = False


def window_fields(w):
    return (True, w[0], w[1]) if valid_window(w) else (False, 0, 0)


def request_bytes(fixture, limit, controls, inspect):
    try:
        data, close, errors = WIRE.encode(fixture)
    except WIRE.Malformed:
        # Invalid logical input is faithfully represented by malformed framing;
        # even these results run through the C accounting refusal precedence.
        data, close, errors = b'\x00', 'OK', 0
    name = fixture['id'].encode()
    payload = bytearray(struct.pack('<BB14Q', ('OK', 'ERROR', 'UNKNOWN').index(close), errors is not None,
                                   errors or 0, len(data), limit, controls.get('alloc', MAX),
                                   controls.get('sink', MAX), controls.get('raw', MAX), controls.get('source', MAX),
                                   controls.get('feed', MAX), controls.get('session', MAX), controls.get('json', MAX),
                                   controls.get('code', 5), controls.get('mode', int(inspect)), len(fixture['windows']), len(name)))
    payload.extend(name)
    for window in fixture['windows']:
        payload.extend(struct.pack('<BQQ', *window_fields(window)))
    payload.extend(data)
    return payload


def run(binary, fixtures, *, limit=1073741824, inspect=False, injections=None, forward_diagnostics=False,
        allow_input_mutation=False, **controls):
    saved = canonical(fixtures)
    encoder = None
    if (binary.parent / 'request_adapter.py').exists():
        encoder = module(binary.parent / 'request_adapter.py', 'p3_mutant_request_adapter')
    encode = encoder.request_bytes if encoder is not None else request_bytes
    payload = b''.join(encode(f, limit, c, inspect) for f, c in
                       zip(fixtures, injections if injections is not None else [controls]*len(fixtures)))
    result = subprocess.run([str(binary)], input=payload, capture_output=True, timeout=HANG_TIMEOUT, cwd=binary.parent)
    if result.returncode:
        raise Infrastructure(f'CRASH/PROTOCOL exit={result.returncode} (not a kill): ' + result.stderr.decode(errors='replace'))
    diagnostics = result.stderr.decode(errors='replace')
    if any(not line.startswith('RESOURCE_LIMIT limit=') for line in diagnostics.splitlines()):
        raise Infrastructure('unexpected driver stderr: ' + diagnostics)
    if forward_diagnostics:
        sys.stderr.write(diagnostics)
    try:
        answers = [loads(line) for line in result.stdout.splitlines()]
    except (ValueError, UnicodeError) as error:
        raise Infrastructure('MALFORMED_OUTPUT') from error
    if len(answers) != len(fixtures):
        raise Infrastructure('MALFORMED_OUTPUT response count')
    for answer in answers:
        if set(answer) != {'exec', 'result', 'checks', 'stats', 'prepared'}:
            raise Infrastructure('MALFORMED_OUTPUT response keys')
        if encoder is not None and encoder.MUTANT_REACHED:
            answer['stats']['mutant_reached'] = True
        if allow_input_mutation:
            require(type(answer['checks']['input_unchanged']) is bool, 'malformed nonmutation check')
        equal(dict(input_unchanged=answer['checks']['input_unchanged'] if allow_input_mutation else True,
                   source_identity_preserved=True, refusal_has_no_payload=True),
              answer['checks'], 'IDENTITY/nonmutation/refusal')
        require(answer['stats']['used'] == 0, 'unreleased memory charge')
        require(answer['exec'] != 'OK' or answer['stats']['peak'] > 0, 'disabled allocation charging')
        require(answer['exec'] == 'OK' or answer['result'] is None, 'partial output on failure')
        if answer['exec'] == 'LIMIT':
            require('RESOURCE_LIMIT limit=' in diagnostics, 'missing loud limit refusal')
    require(saved == canonical(fixtures), 'logical adapter input mutation')
    return answers


def run_candidate(command, requests):
    """P0's unchanged JSONL object boundary; A evaluate uses this C adapter.

    The command is the compiled driver. Irrelevant fields remain null; the
    result uses P0's string window-index keys without changing any A object.
    """
    fields = set('id stage op source_id input_hex writer selector windows disposition allowance chunk_sizes'.split())
    for req in requests:
        if set(req) != fields or req['stage'] != 'A' or req['op'] != 'evaluate':
            raise Infrastructure('unsupported/malformed JSONL request')
        if any(type(req[key]) is not str or not req[key] for key in ('id', 'source_id')):
            raise Infrastructure('malformed JSONL identity')
        if req['selector'] is not None or req['disposition'] is not None:
            raise Infrastructure('irrelevant JSONL field')
        if (type(req['input_hex']) is not str or len(req['input_hex']) % 2 or
                any(c not in '0123456789abcdef' for c in req['input_hex'])):
            raise Infrastructure('malformed JSONL bytes')
        if type(req['writer']) is not dict or set(req['writer']) != {'writer_close_status', 'writer_write_errors'}:
            raise Infrastructure('malformed JSONL writer')
        if type(req['windows']) is not list or not req['windows']:
            raise Infrastructure('malformed JSONL windows')
        if req['allowance'] is not None and (type(req['allowance']) is not int or req['allowance'] <= 0):
            raise Infrastructure('malformed JSONL allowance')
        data = bytes.fromhex(req['input_hex'])
        sizes = req['chunk_sizes']
        if sizes is not None and (type(sizes) is not list or any(type(n) is not int or n <= 0 for n in sizes)
                                  or sum(sizes) != len(data)):
            raise Infrastructure('malformed JSONL chunk sizes')
        if len(data) % 64:
            records = None
        else:
            records = [dict(zip(WIRE.FIELDS, row)) for row in WIRE.WIRE.iter_unpack(data)]
        fixture = dict(id=req['source_id'], description='', inputs=req['writer'],
                       records=records, windows=req['windows'])
        answer = run(Path(command[0]), [fixture], limit=req['allowance'] or 1073741824, forward_diagnostics=True)[0]
        result = {str(i): v for i, v in enumerate(answer['result'])} if answer['exec'] == 'OK' else None
        yield dict(id=req['id'], exec=answer['exec'], result=result, checks=answer['checks'])


def compare(binary, fixtures, expected, label, inspect=False):
    answers = run(binary, fixtures, inspect=inspect)
    for fixture, wanted, actual in zip(fixtures, expected, answers):
        require(actual['exec'] == 'OK', label + ' execution refusal input=' + canonical(fixture) + ' result=' + canonical(actual))
        found = difference(wanted, actual['result'])
        require(found is None, label + ' input=' + canonical(fixture) + ' expected=' + canonical(wanted) +
                ' actual=' + canonical(actual) + ' difference=' + str(found))
    return answers


def check_prepared(fixture, result, refs):
    stream, waits, accounting = refs
    upstream, observed, _ = reference(fixture, refs)
    if upstream['status'] != 'VALID':
        equal([], result or [], 'invalid preparation payload')
        return
    stop = next(r['ts'] for r in upstream['run']['records'] if r['kind'] == 78)
    groups = []
    for item in result:
        if item['tag'] == 0:
            groups.append([])
        require(groups, 'preparation missing LIFE')
        groups[-1].append(item)
    require(len(groups) == len(upstream['lifetimes']), 'preparation lifetime count')
    for group, raw_life, wait_life in zip(groups, upstream['lifetimes'], observed['lifetimes']):
        prepared = accounting.prepare_lifetime(raw_life, wait_life, stop)
        by_tag = {i: [v for v in group if v['tag'] == i] for i in range(10)}
        equal(wait_life['observations'], [v['value'] for v in by_tag[1]], 'complete W object replay')
        equal(dict(pid=raw_life['pid'], index=raw_life['lifetime_index'], start=prepared['start'],
                   boundary=prepared['boundary'], exit=prepared['end_kind'] == 'exit'), group[0]['value'], 'LIFE envelope')
        supports = [{k: (list(v[k]) if k == 'interval' else v[k]) for k in
                     ('interval', 'word', 'cause', 'named', 'uncertain', 'unclassified')} for v in prepared['supports']]
        equal(supports, [v['value'] for v in by_tag[2]], 'original support records')
        equal([list(m) for m in prepared['masks']], [v['value'] for v in by_tag[3]], 'original mask records')
        equal([[t, p, s] for t, pairs in sorted(prepared['pairs'].items()) for p, s in sorted(pairs)],
              [v['value'] for v in by_tag[5]], 'distinct snapshot pairs')
        roles = {}
        def boundary(t, role):
            if prepared['start'] is not None and prepared['start'] <= t <= prepared['boundary']:
                roles[t] = roles.get(t, 0) | role
        if prepared['start'] is not None:
            boundary(prepared['start'], 1)
            boundary(prepared['boundary'], 1)
        for support in prepared['supports']:
            for t in support['interval']:
                boundary(t, 2)
        for mask in prepared['masks']:
            for t in mask:
                boundary(t, 4)
        for record in raw_life['observations']:
            if record['kind'] in (61, 68) or record['kind'] == 60 and record['val'] & 255 == 4:
                boundary(record['ts'], 8)
        for t in prepared['pairs']:
            boundary(t, 16)
        equal([[t, r] for t, r in sorted(roles.items())], [v['value'] for v in by_tag[4]], 'all evidence boundaries and roles')
        segments = []
        for s in prepared['segments']:
            value = {k: list(s[k]) if k == 'interval' else s[k] for k in ('interval', 'class', 'word', 'cause')}
            left, right = s['interval']
            before, after = prepared['pairs'].get(left, set()), prepared['pairs'].get(right, set())
            bits = int(s['class'] == 'uncovered') | (int(s['class'] == 'ownership_not_established') << 1)
            bits |= int(not before or not after) << 2
            bits |= int(len(before) > 1 or len(after) > 1) << 3
            failures = accounting.arithmetic(before, after, right-left)
            bits |= int('TOTAL_REGRESSION' in failures) << 4
            bits |= int('OFFCPU_EXCEEDS_SEGMENT' in failures) << 5
            cpu = rq = asleep = 0
            if len(before) == len(after) == 1 and not failures:
                p0, s0 = next(iter(before));p1, s1 = next(iter(after))
                rq, asleep = p1-p0, s1-s0
                cpu = right-left-rq-asleep
            value.update(reasons=bits, cpu=cpu, rq=rq, asleep=asleep)
            segments.append(value)
        equal(segments, [v['value'] for v in by_tag[6]],
              'window-independent segments')
        count_records = []
        for support in prepared['supports']:
            if 'observation' not in support:
                continue
            o = support['observation']
            category = stamp = None
            if o['kind'] in ('completed_kernel_call', 'store_wait') and o['end_status'] == 'observed':
                named = support['named'] and not any(accounting.overlap(support['interval'], mask) for mask in prepared['masks'])
                category, stamp = ('completed_waits' if named else 'unattributed_completions'), o['end']
            elif o['kind'] == 'point':
                category, stamp = 'point_events', o['observed_at']
            elif o['kind'] == 'unclassified_call':
                category, stamp = 'unclassified_calls', o['end']
            elif o['kind'] == 'open_at_stop':
                category, stamp = 'open_at_stop', stop
            elif o['kind'] == 'end_not_observed' or o['end_status'] == 'unobserved_bounded':
                category, stamp = 'ends_not_observed', o['end_upper']
            elif support['interrupted_at'] is not None:
                category, stamp = 'ends_not_observed', support['interrupted_at']
            if category is not None:
                count_records.append((stamp, o['id'], category, support['word']))
        equal([dict(stamp=t, category=c, word=w) for t, _, c, w in sorted(count_records, key=lambda x: x[:3])],
              [v['value'] for v in by_tag[7]], 'preselected count categories and stamps')
        equal([o_id for _, o_id, _, _ in sorted(count_records, key=lambda x: x[:3])],
              [v['observation_id'] for v in by_tag[7]], 'count provenance links')
        expected_rows = [dict(class_name='named_wait', cause=None, word=w) for w in prepared['words']]
        for c in accounting.OTHER_CLASSES:
            expected_rows.append(dict(class_name=c, cause=None, word=None))
            if c == 'ownership_not_established':
                expected_rows.extend(dict(class_name=c, cause=cause, word=word) for cause, word in prepared['keys'])
        equal([{('class' if k == 'class_name' else k): v for k, v in row.items()} for row in expected_rows],
              [v['value'] for v in by_tag[8]], 'whole-lifetime row catalogs')
        equal(prepared['qualifications'], [v['value'] for v in by_tag[9]], 'window-independent qualifications')


def zero_words(observed):
    """Words whose completed candidates all have zero duration in W results.

    This prevents an ordinary completion sharing a word from satisfying the
    zero-duration counter when a window excludes the zero-duration one.
    """
    result = []
    for life in observed.get('lifetimes', []):
        candidates = [o for o in life['observations'] if o['kind'] in ('completed_kernel_call', 'store_wait')
                      and type(o['word']) is int]
        result.append({o['word'] for o in candidates if o['duration_ns'] == 0} -
                      {o['word'] for o in candidates if o['duration_ns'] != 0})
    return result


def frozen(binary, fixtures, expected, refs):
    answers = compare(binary, list(fixtures.values()), list(expected.values()), 'ACCOUNTING', inspect=True)
    counters = coverage_counters(refs)
    for fixture, answer in zip(fixtures.values(), answers):
        check_prepared(fixture, answer['prepared'], refs)
        coverage(answer['result'], counters)
        add_zero_completions(answer['result'], zero_words(reference(fixture, refs)[1]), counters)
    print('FROZEN_COVERAGE gates=none ' + ' '.join(f'{k}={n}' for k, n in sorted(counters.items())), flush=True)
    print('ACCOUNTING scenarios=90 evaluations=212 differences=0', flush=True)
    return dict(zip(fixtures, answers))


def coverage(answers, counters):
    for answer in answers:
        if answer['status'] != 'OK':
            continue
        counters['wake:' + answer['missing_wake']['state']] += 1
        for life in answer['lifetimes']:
            for qual in life['qualifications']:
                counters['qualification:' + qual] += 1
            for category, count in life['counts']['observed'].items():
                counters['count:' + category] += count
            for row in life['classes']:
                if row['ns']:
                    counters['class:' + row['class']] += 1
                for child in row['subrows'] or []:
                    if child['ns']:
                        counters['cause:' + child['cause']] += 1
                for r in [row] + (row['subrows'] or []):
                    f = r['scheduler']
                    for reason in f['reasons']:
                        counters['reason:' + reason] += 1
                    kind = 'empty' if r['ns'] == 0 else 'full' if f['not_split_ns'] == 0 else 'partial' if f['split_ns'] else 'none'
                    counters['split:' + kind] += 1
                if row['class'] == 'named_wait':
                    if row['counts']['point_events'] and not row['ns']:
                        counters['points_without_occupation'] += 1
                    if not row['ns']:
                        counters['retained_zero_rows'] += 1


def coverage_counters(refs):
    from collections import Counter
    accounting = refs[2]
    names = (['class:' + c for c in ('named_wait',) + accounting.OTHER_CLASSES] +
             ['cause:' + c for c in accounting.CAUSES] +
             ['reason:' + r for r in ('UNCOVERED', 'OWNERSHIP_NOT_ESTABLISHED', 'MISSING_SNAPSHOT',
                                     'SNAPSHOT_CONFLICT', 'TOTAL_REGRESSION', 'OFFCPU_EXCEEDS_SEGMENT',
                                     'MISSING_WAKE_COUNTER', 'MULTIPLE_WAKE_COUNTERS', 'MISSING_WAKE', 'WINDOW_CUT')] +
             ['qualification:' + q for q in ('AFTER_STORE_DURING_ADDRESS_LOSS', 'CALL_OVERLAP',
                                            'EVIDENCE_AFTER_BOUNDARY', 'OFFCPU_EXCEEDS_SEGMENT',
                                            'SNAPSHOT_CONFLICT', 'STORE_CALL_OVERLAP', 'TOTAL_REGRESSION')] +
             ['count:' + c for c in ('completed_waits', 'point_events', 'unclassified_calls',
                                    'ends_not_observed', 'open_at_stop', 'unattributed_completions')] +
             ['wake:' + s for s in ('absent', 'zero', 'positive', 'multiple')] +
             ['split:' + s for s in ('empty', 'partial', 'full', 'none')] +
             ['zero_duration_completions', 'points_without_occupation', 'retained_zero_rows'])
    return Counter(dict.fromkeys(names, 0))


def require_coverage(counters):
    missing = [k for k, n in counters.items() if not n]
    print('GENERATED_COVERAGE ' + ' '.join(f'{k}={n}' for k, n in sorted(counters.items())), flush=True)
    require(not missing, 'missing generated result-derived coverage: ' + canonical(missing))


def add_zero_completions(actual, word_sets, counters):
    for a in actual:
        if a['status'] != 'OK':
            continue
        for life, words in zip(a['lifetimes'], word_sets):
            counters['zero_duration_completions'] += sum(row['counts']['completed_waits'] for row in life['classes']
                                                       if row['class'] == 'named_wait' and row['word'] in words)


def feature_checks(binary, refs, disabled=None):
    pairs = CASES.feature_pairs()
    flat = [f for pair in pairs for f in pair]
    answers = compare(binary, flat, [reference(f, refs)[2] for f in flat], 'FEATURE', inspect=True)
    if disabled is not None:
        answers[disabled*2] = copy.deepcopy(answers[disabled*2+1])
    def support(index, raw_ordinal):
        return next(v['value'] for v in answers[index]['prepared'] if v['tag'] == 2 and v['raw_ordinal'] == raw_ordinal)
    require(support(0, 0)['uncertain'] and not support(1, 0)['uncertain'],
            'feature coverage raw-anchor membership')
    equal([20, 25], support(2, 2)['interval'], 'feature coverage 67 predecessor span end')
    equal([10, 25], support(3, 2)['interval'], 'feature coverage 67 predecessor point')
    def counts(index):
        return answers[index]['result'][0]['lifetimes'][0]['counts']['observed']
    require(counts(4)['ends_not_observed'] > counts(5)['ends_not_observed'], 'feature coverage empty barriers')
    require(counts(6)['unattributed_completions'] == 1 and counts(6)['completed_waits'] == 0 and
            counts(7)['completed_waits'] == 1 and counts(7)['unattributed_completions'] == 0,
            'feature coverage original masks')
    print('FEATURES anchor_membership=PASS predecessor67=PASS empty_barriers=PASS original_masks=PASS', flush=True)


def hostile_relations(binary, refs, seed):
    from collections import Counter
    import random
    counters = Counter(dict.fromkeys(('multi_reason', 'three_reasons', 'conflict_null_word',
        'loss', 'named', 'unclassified', 'zero_occupation_completion', 'local_split_global_failure',
        'snapshot_conflict', 'window_cut', 'exterior'), 0))
    evaluations = 0
    for fixture in CASES.hostile_relations(seed):
        upstream, _, wanted = reference(fixture, refs)
        require(upstream['status'] == 'VALID', 'hostile relation admission '+canonical(upstream))
        permuted = copy.deepcopy(fixture)
        # Slice assignment is intentional: shuffle must affect the real input.
        process = permuted['records'][:-1]
        random.Random(seed + fixture['records'][-2]['end']).shuffle(process)
        permuted['records'][:-1] = process
        permuted_wanted = reference(permuted, refs)[2]
        equal(wanted, permuted_wanted, 'hostile physical permutation reference relation')
        for mode in (0, 8, 9, 10):
            answer = run(binary, [permuted], mode=mode)[0]
            require(answer['exec'] == 'OK', 'hostile source chunk execution')
            equal(wanted, answer['result'], 'HOSTILE complete object/chunk='+str(mode))
            evaluations += len(wanted)
        reverse = copy.deepcopy(fixture)
        reverse['windows'].reverse()
        reverse_wanted = reference(reverse, refs)[2]
        compare(binary, [reverse], [reverse_wanted], 'HOSTILE reverse windows')
        evaluations += len(reverse_wanted)
        for a in answer['result']:
            for life in a['lifetimes']:
                counters['exterior'] += life['coverage']['window_ns'] == 0 and life['coverage']['outside_envelope_ns'] > 0
                for row in life['classes']:
                    counters['loss'] += row['class'] == 'uncovered' and row['ns'] > 0
                    counters['named'] += row['class'] == 'named_wait' and row['ns'] > 0
                    counters['unclassified'] += row['class'] == 'unclassified_kernel_call' and row['ns'] > 0
                    counters['zero_occupation_completion'] += row['class'] == 'named_wait' and row['ns'] == 0 and row['counts']['completed_waits'] > 0
                    f = row['scheduler']
                    counters['multi_reason'] += len(f['reasons']) >= 2
                    counters['three_reasons'] += len(f['reasons']) >= 3
                    counters['snapshot_conflict'] += 'SNAPSHOT_CONFLICT' in f['reasons']
                    counters['window_cut'] += 'WINDOW_CUT' in f['reasons']
                    counters['local_split_global_failure'] += f['split_ns'] > 0 and any(q in life['qualifications'] for q in ('TOTAL_REGRESSION','OFFCPU_EXCEEDS_SEGMENT'))
                    for child in row['subrows'] or []:
                        counters['conflict_null_word'] += child['ns'] > 0 and child['cause'] == 'ownership_conflict' and child['word'] is None
    print('HOSTILE_COVERAGE ' + ' '.join(f'{k}={v}' for k,v in sorted(counters.items())), flush=True)
    require(all(counters.values()), 'missing hostile result coverage')
    print(f'HOSTILE streams=64 evaluations={evaluations} source_chunks=1,2,3,64 permutations=64 reverse_windows=64 differences=0', flush=True)


WORKER_REFERENCES = None


def oracle_worker_init():
    global WORKER_REFERENCES
    WORKER_REFERENCES = references()


def oracle_group(group):
    results = []
    for should_be_valid, fixture in group:
        upstream, observed, wanted = reference(fixture, WORKER_REFERENCES)
        if (upstream['status'] == 'VALID') != should_be_valid:
            raise Infrastructure('generator category admission input=' + canonical(fixture) + ' upstream=' + canonical(upstream))
        zeros = zero_words(observed) if should_be_valid else []
        results.append((wanted, zeros))
    return results


def differential(binary, seed, total, refs, *, sample=None, remove_class=None, features=True):
    counters = coverage_counters(refs)
    valid = invalid = 0
    seen = set()
    from collections import deque
    histories = iter(CASES.generated(seed, total) if sample is None else sample)
    def batch():
        group = []
        for _ in range(32):
            try:
                group.append(next(histories))
            except StopIteration:
                break
        return group
    # Independent reference evaluations run in deterministic shards. Neither
    # oracle workers nor their inputs receive candidate output or state.
    with ProcessPoolExecutor(max_workers=3, mp_context=multiprocessing.get_context('spawn'),
                             initializer=oracle_worker_init) as pool:
        pending = deque()
        for _ in range(8):
            group = batch()
            if group:
                pending.append((group, pool.submit(oracle_group, group)))
        while pending:
            group, future = pending.popleft()
            expected = future.result()
            fixtures = [f for _, f in group]
            for should_be_valid, fixture in group:
                valid += should_be_valid
                invalid += not should_be_valid
                data, close, errors = WIRE.encode(fixture)
                key = hashlib.sha256(data + canonical([close, errors]).encode()).digest()
                require(key not in seen, 'duplicate generated stream')
                seen.add(key)
            answers = compare(binary, fixtures, [r[0] for r in expected], 'GENERATED')
            for answer, (_, words) in zip(answers, expected):
                if remove_class is not None and any(row['class'] == remove_class and row['ns']
                        for a in answer['result'] for life in a['lifetimes'] for row in life['classes']):
                    continue
                coverage(answer['result'], counters)
                add_zero_completions(answer['result'], words, counters)
            group = batch()
            if group:
                pending.append((group, pool.submit(oracle_group, group)))
            if (valid+invalid) % 512 == 0:
                print(f'GENERATED progress={valid+invalid}/{total}', flush=True)
    expected_valid = total*7//8 if sample is None else sum(valid for valid, _ in sample)
    expected_invalid = total//8 if sample is None else len(sample)-expected_valid
    require(valid+invalid > 0 and valid == expected_valid and invalid == expected_invalid,
            'empty/incomplete generated corpus')
    require_coverage(counters)
    if features:
        feature_checks(binary, refs)
    if sample is None:
        print(f'GENERATED valid={valid} invalid={invalid} differences=0', flush=True)
        if total == 65536:
            print('GENERATED total=65536 differences=0', flush=True)
        print('COVERAGE required_zero=0', flush=True)
    else:
        print(f'COVERAGE_SAMPLE generated_streams={valid+invalid} required_zero=0', flush=True)
    return counters


def statement_lines(source):
    """Keep generated C statements on separate lines, including mutant bodies.

    This is lexical whitespace only; strings/comments/macros and for headers
    are preserved. GCC checks every computational copy with the clean flags.
    """
    import re
    tokens = re.findall(r"""^[ \t]*\#[^\n]*|/\*[\s\S]*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|.""",
                        source, re.MULTILINE | re.DOTALL)
    depth = 0
    out = []
    for token in tokens:
        if token == '(':
            depth += 1
        elif token == ')':
            depth -= 1
        out.append(token)
        if token == ';' and depth == 0:
            out.append('\n')
    return ''.join(out)


def mutate(directory, definition, shared):
    sources(directory)
    changed = set()
    for edit in [definition] + definition.get('extra', []):
        target = directory / edit.get('filename', 'pure_accounting.c')
        if target.name == 'request_adapter.py':
            source = Path(__file__).read_text().replace('ROOT = Path(__file__).resolve().parents[1]',
                                                       'ROOT = Path(' + repr(str(ROOT)) + ')', 1)
        else:
            source = target.read_text()
        before, after = edit['before'], edit['after']
        pairs = list(zip(before, after)) if isinstance(before, list) else [(before, after)]
        for anchor, replacement in pairs:
            if source.count(anchor) != 1:
                raise Infrastructure(f'{definition["name"]} BAD_ANCHOR count={source.count(anchor)} anchor={anchor!r}')
            source = source.replace(anchor, replacement, 1)
        if target.suffix == '.py':
            compile(source, str(target), 'exec')
            target.write_text(source)
        else:
            target.write_text(statement_lines('extern void pgwt_a_mutant_reached(void);\n' + source))
            changed.add('driver' if target.name == 'adapter.c' else target.stem)
    return build(directory, shared=shared, changed=changed)


def projection(answer, field):
    if field == 'schema':
        return answer
    found = []
    def walk(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key == field:
                    found.append(child)
                else:
                    walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)
    walk(answer)
    return found


def mutation_decision(definition, wanted, clean, actual):
    name = definition['name']
    if clean['exec'] != 'OK' or difference(wanted, clean['result']):
        raise Infrastructure(name + ' bad baseline (not a kill)')
    if actual['exec'] != 'OK':
        raise Infrastructure(name + ' unrelated execution refusal (not a kill): ' + canonical(actual))
    if actual['stats']['mutant_reached'] is not True:
        raise Infrastructure(name + ' UNREACHED (not a kill)')
    if definition['field'] == 'input_unchanged':
        equal(wanted, actual['result'], name + ' unrelated JSON difference (not a kill)')
        require(actual['checks']['input_unchanged'] is False, name + ' SURVIVED nonmutation assertion')
        print(f'{name} KILLED witness={definition["witness"]} assertion=input_unchanged complete_JSON=identical', flush=True)
        return
    if difference(wanted, actual['result']) is None:
        raise AssertionError(name + ' SURVIVED')
    if difference(projection(wanted, definition['field']), projection(actual['result'], definition['field'])) is None:
        raise Infrastructure(name + ' UNRELATED mutation difference (not a kill)')
    print(f'{name} KILLED witness={definition["witness"]} assertion={definition["field"]}', flush=True)


def witness(definition, fixtures):
    name = definition['witness']
    extra = {'overflow': CASES.overflow_delta, 'wake-local': CASES.wake_local,
             'oversized-window': CASES.oversized_window, 'post-boundary': CASES.post_boundary,
             'first67-earlier-span': CASES.first67_earlier_span, 'reason2-conflict': CASES.reason2_conflict}
    if name in extra:
        return extra[name]()
    if name == 'lexical':
        return CASES.lexical_words()
    if name == 'anchor':
        return CASES.feature_pairs()[0][0]
    if name == 'wide':
        return CASES.wide_sum()
    if name == 'exit-stamp':
        return CASES.exit_word_stamp()
    if name == 'reason3-end':
        return CASES.reason3_endpoint()
    keys = [k for k in fixtures if int(k.split('-')[0]) == name]
    if len(keys) != 1:
        raise Infrastructure('missing/duplicate mutant witness: ' + str(name))
    return fixtures[keys[0]]


def mutant_run(work, binary, definitions, fixtures, refs):
    from collections import deque
    remaining = iter(definitions)
    # Three compiler jobs reserve one of four child slots for the candidate.
    # Keep only three in flight; no expected-side evaluation or decision runs in a worker.
    with ThreadPoolExecutor(max_workers=3) as pool:
        pending = deque()
        def submit():
            definition = next(remaining, None)
            if definition is not None:
                pending.append((definition, pool.submit(mutate, work / definition['name'], definition, binary.parent)))
        for _ in range(3):
            submit()
        while pending:
            definition, future = pending.popleft()
            fixture = witness(definition, fixtures)
            upstream, _, wanted = reference(fixture, refs)
            if upstream['status'] != 'VALID':
                if not definition.get('upstream_invalid') or not all(a['status'] == 'INVALID_STREAM' for a in wanted):
                    raise Infrastructure(definition['name'] + ' rejected upstream witness')
            clean = compare(binary, [fixture], [wanted], 'MUTANT BASELINE')[0]
            candidate = future.result()
            actual = run(candidate, [fixture], allow_input_mutation=definition['field'] == 'input_unchanged')[0]
            mutation_decision(definition, wanted, clean, actual)
            if definition['name'] == 'X11.wrapping-delta-sum':
                fixture = CASES.overflow_delta(3)
                wanted = reference(fixture, refs)[2]
                clean = compare(binary, [fixture], [wanted], 'OVERFLOW BASELINE')[0]
                actual = run(candidate, [fixture])[0]
                mutation_decision(dict(definition, witness='overflow+3'), wanted, clean, actual)
            submit()
    return len(definitions)


def witness_checks(binary, fixtures, refs):
    definitions = module(ROOT / 'tests/pipeline_p3/mutants.py', 'p3_clean_witnesses')
    for definition in definitions.MUTANTS + definitions.PRODUCT:
        fixture = witness(definition, fixtures)
        compare(binary, [fixture], [reference(fixture, refs)[2]], 'MUTANT BASELINE')
        if definition['name'] == 'X11.wrapping-delta-sum':
            fixture = CASES.overflow_delta(3)
            compare(binary, [fixture], [reference(fixture, refs)[2]], 'OVERFLOW BASELINE')
    print('WITNESSES accounting overflow=2 all_configurations=PASS', flush=True)


def protocol_check(binary, fixtures, refs):
    fixture = witness(dict(witness=2), fixtures)
    wanted = reference(fixture, refs)[2]
    data, _, _ = WIRE.encode(fixture)
    req = dict(id='protocol-control', stage='A', op='evaluate', source_id=fixture['id'], input_hex=data.hex(),
               writer=fixture['inputs'], windows=fixture['windows'], selector=None, disposition=None,
               allowance=None, chunk_sizes=[len(data)])
    public = list(run_candidate([str(binary)], [req]))
    equal({str(i): value for i, value in enumerate(wanted)}, public[0]['result'], 'unchanged P0 A boundary')
    equal(set(('id', 'exec', 'result', 'checks')), set(public[0]), 'unchanged P0 response fields')
    print('PROTOCOL stage=A complete_objects=PASS mandatory_checks=PASS', flush=True)


def mutants(work, binary, fixtures, refs):
    definitions = module(ROOT / 'tests/pipeline_p3/mutants.py', 'p3_mutants')
    all_names = [m['name'] for m in definitions.MUTANTS + definitions.NOT_EXPRESSED]
    require(len(all_names) == len(set(all_names)), 'duplicate AM alternative')
    require({n.split('.')[0] for n in all_names} == {f'M{i:02}' for i in range(1, 92)}, 'missing AM ID')
    for number, total in definitions.VARIANT_COUNTS.items():
        require(sum(n.startswith(f'M{number:02}.') for n in all_names) == total,
                f'missing AM alternative M{number:02}')
    require(len(definitions.PRODUCT) == 11 and
            {m['name'].split('.')[0] for m in definitions.PRODUCT} == {f'X{i:02}' for i in range(1, 12)},
            'missing product mutant')
    def recipe(definition):
        return canonical([definition.get('filename', 'pure_accounting.c'), definition['before'],
                          definition['after'], definition.get('extra', [])])
    contract_recipes = {recipe(m) for m in definitions.MUTANTS}
    require(all(recipe(m) not in contract_recipes for m in definitions.PRODUCT),
            'product mutant duplicates a contract mutation recipe')
    killed = mutant_run(work, binary, definitions.MUTANTS, fixtures, refs)
    for definition in definitions.NOT_EXPRESSED:
        print(definition['name'] + ' NOT_EXPRESSED: ' + definition['reason'], flush=True)
    product_killed = mutant_run(work, binary, definitions.PRODUCT, fixtures, refs)
    print(f'AM_ACCOUNTING alternatives={len(all_names)} semantic_kills={killed} not_expressed={len(definitions.NOT_EXPRESSED)}', flush=True)
    print(f'MUTANTS ids=91 alternatives=ALL product={len(definitions.PRODUCT)} survived=0 invalid=0 not_expressed={len(definitions.NOT_EXPRESSED)}', flush=True)
    return killed + product_killed


def resources(binary, fixtures):
    api = subprocess.run([str(binary), '--api-test'], capture_output=True, text=True, timeout=HANG_TIMEOUT, cwd=binary.parent)
    require(api.returncode == 0 and api.stdout == 'API PASS\n' and not api.stderr, 'API/refusal callback bypass')
    chosen = [f for name, f in fixtures.items() if int(name.split('-')[0]) in (28, 33, 38, 69, 90)]
    chosen += [CASES.long_sources()]
    total_injections = 0
    calls = [0]*6
    for fixture in chosen:
        tested, counts = resource_fixture(binary, fixture)
        total_injections += tested
        calls = [a+b for a, b in zip(calls, counts)]
    require(all(calls), 'unexercised fault class')
    for mode in (2, 3, 4, 5, 6, 7):
        require(run(binary, [chosen[0]], mode=mode)[0]['exec'] == 'ARGUMENT',
                f'bad feed/selection mode={mode} was accepted')
    baseline = run(binary, [chosen[-1]])[0]
    short_sources = run(binary, [chosen[-1]], mode=8)[0]
    equal(baseline['result'], short_sources['result'], 'short nonempty source reads')
    print(f'RESOURCE_TOTAL witnesses={len(chosen)} injections={total_injections} malformed_feeds=6 short_reads=PASS', flush=True)
    print('RESOURCE PASS', flush=True)


def resource_fixture(binary, source):
    fixture = copy.deepcopy(source)
    fixture['windows'] = [[0, 40]]
    baseline = run(binary, [fixture])[0]
    require(baseline['exec'] == 'OK', 'resource baseline')
    peak = baseline['stats']['peak']
    require(run(binary, [fixture], limit=peak)[0]['exec'] == 'OK', 'exact-fit allowance')
    require(run(binary, [fixture], limit=peak-1)[0]['exec'] == 'LIMIT', 'one-byte-under allowance')
    controls = []
    for code, execution in ((1, 'LIMIT'), (2, 'OOM')):
        controls.extend((dict(alloc=i, code=code), execution) for i in range(baseline['stats']['allocations']))
    for kind, total in zip(('raw', 'source', 'feed', 'sink', 'session', 'json'), baseline['stats']['calls']):
        for code, execution in ((3, 'IO'), (5, 'CANCELLED')):
            controls.extend((dict({kind: i}, code=code), execution) for i in range(total))
    for at in range(0, len(controls), 128):
        chunk = controls[at:at+128]
        answers = run(binary, [fixture]*len(chunk), injections=[c for c, _ in chunk])
        for (control, wanted), answer in zip(chunk, answers):
            require(answer['exec'] == wanted, 'failure injection ' + canonical(control) + ' result=' + canonical(answer))
    print('RESOURCE_INJECTIONS ' + canonical(dict(allocations=baseline['stats']['allocations'],
                                                callbacks=baseline['stats']['calls'], tested=len(controls))), flush=True)
    return len(controls), baseline['stats']['calls']


# Frozen measurements of this implementation's actual decision paths. The
# spec's 128x bound is retained; this independent 1.5x ceiling detects doubled
# sorting/scanning work that the deliberately loose asymptotic bound permits.
SCALE_BASELINES = {
    'calls': {100000: 42147148, 200000: 88469805, 400000: 185387792, 1000000: 489688481},
    'same_store': {100000: 20255259, 200000: 42716141, 400000: 89853678, 1000000: 238590230},
    'words': {100000: 52410041, 200000: 110399350, 400000: 232047299, 1000000: 614970660},
    'masks_snapshots': {100000: 26294629, 200000: 55444542, 400000: 116617461, 1000000: 309791682},
}


def scale_case(binary, shape, size):
    started = time.monotonic()
    tight_bound = SCALE_BASELINES[shape][size]*3//2
    result = subprocess.run([str(binary), '--scale', shape, str(size), str(tight_bound)],
                            capture_output=True, text=True, timeout=HANG_TIMEOUT, cwd=binary.parent)
    if result.returncode == 1 and 'SCALE_COUNTER_LIMIT' in result.stderr:
        raise AssertionError(f'scale comparison/index bound shape={shape} N={size} ' + result.stderr.strip())
    if result.returncode or result.stderr:
        raise Infrastructure(f'SCALE exit={result.returncode} {result.stdout} {result.stderr}')
    stats = json.loads(result.stdout)
    n, o, p, r, z = (stats[k] for k in ('N', 'O', 'P', 'R', 'Z'))
    comparison_bound = 128*(n+o+p+1)*(n+o+p+1).bit_length()+16*r
    provenance_bound = 8*p+8*o
    query_bound = 3*z
    require(0 < stats['comparisons'] <= comparison_bound, 'scale comparison/index bound')
    require(stats['comparisons'] <= tight_bound, 'scale measured-work 1.5x bound')
    require(0 < stats['provenance'] <= provenance_bound, 'scale provenance bound')
    require(0 < stats['query_visits'] <= query_bound and stats['query_visits'] == 2*stats['query_Z'],
            'scale cursor pass bound')
    require(0 < stats['peak'] <= 1073741824 and stats['output_bytes'] > 0, 'scale allowance/output')
    print(f'SCALE shape={shape} N={n} O={o} P={p} R={r} Z={z} comparisons={stats["comparisons"]}/{comparison_bound} '
          f'tight={tight_bound} provenance={stats["provenance"]}/{provenance_bound} '
          f'query={stats["query_visits"]}/{query_bound} peak={stats["peak"]} '
          f'seconds={time.monotonic()-started:.3f} load_average={os.getloadavg()}', flush=True)
    return stats


def scale_test(binary, refs, long=False):
    for size in (32, 64):
        fixture = CASES.dense(size)
        result = compare(binary, [fixture], [reference(fixture, refs)[2]], 'DENSE', inspect=True)[0]
        check_prepared(fixture, result['prepared'], refs)
        require(result['stats']['visits'][0] > 0 and result['stats']['visits'][1] > size, 'dense instrumentation missing')
    print('DENSE sizes=32,64 complete_object_differences=0', flush=True)
    sizes = (100000, 200000, 400000, 1000000) if long else (100000, 1000000)
    for shape in ('calls', 'same_store', 'words', 'masks_snapshots'):
        for size in sizes:
            scale_case(binary, shape, size)
    print('SCALE_COUNTERS PASS', flush=True)
    if long:
        # Full large stateless-reference comparisons on the long-provenance
        # shape; the naive oracle remains unchanged. All four shapes above
        # still receive both extra sizes and their deterministic bounds.
        for size in (200000, 400000):
            started = time.monotonic()
            fixture = CASES.scale_fixture('same_store', size)
            upstream, _, expected = reference(fixture, refs)
            require(upstream['status'] == 'VALID', 'large reference admission')
            result = subprocess.run([str(binary), '--scale', 'same_store', str(size), '--objects'],
                                    capture_output=True, text=True, timeout=HANG_TIMEOUT, cwd=binary.parent)
            if result.returncode or result.stderr:
                raise Infrastructure('large candidate execution failure: ' + result.stderr)
            equal(expected[0], json.loads(result.stdout), 'large complete-object reference')
            print(f'LARGE_REFERENCE shape=same_store N={size} complete_objects=1 differences=0 '
                  f'seconds={time.monotonic()-started:.3f} load_average={os.getloadavg()}', flush=True)
        print('LARGE_REFERENCE complete_objects=2 differences=0', flush=True)


def coverage_control(binary, refs, remove=False):
    from itertools import islice
    sample = list(islice(CASES.generated(202612023, 4096), 128))
    # Invoke the actual differential collection path. In particular a frozen-
    # coverage contamination regression must make this negative control fail.
    differential(binary, 202612023, 4096, refs, sample=sample,
                 remove_class='uncovered' if remove else None, features=False)


def self_test(work, binary, fixtures, expected, refs):
    definitions = module(ROOT / 'tests/pipeline_p3/mutants.py', 'p3_self_controls')
    base = dict(name='CONTROL', witness=2, field='counts', filename='pure_accounting.c',
                before='    if (!bits) {', after='    pgwt_a_mutant_reached();\n    if (!bits) {')
    fixture = witness(base, fixtures)
    wanted = reference(fixture, refs)[2]
    clean = run(binary, [fixture])[0]
    def candidate(name, change=None, function=None):
        definition = copy.deepcopy(base)
        definition['name'] = 'CONTROL-' + name
        if change:
            definition.update(change)
        compiled = mutate(work / definition['name'], definition, binary.parent)
        if function:
            return function(compiled)
        actual = run(compiled, [fixture])[0]
        mutation_decision(definition, wanted, clean, actual)
    def wrong_expected():
        changed = copy.deepcopy(expected)
        key = next(k for k in changed if k.startswith('02-'))
        changed[key][0]['lifetimes'][0]['classes'][0]['ns'] += 1
        frozen(binary, fixtures, changed, refs)
    def empty():
        empty_dir = work / 'empty-corpus';empty_dir.mkdir()
        load(refs, scenario_dir=empty_dir, qualify=False)
    def typed():
        changed = copy.deepcopy(wanted)
        changed[0]['lifetimes'][0]['counts']['observed']['point_events'] = False
        compare(binary, [fixture], [changed], 'typed comparator')
    controls = [
        ('clean', 0, lambda: compare(binary, [fixture], [wanted], 'clean')),
        ('noop', 1, lambda: candidate('noop')),
        ('wrong-expected', 1, wrong_expected),
        ('typed-bool-int', 1, typed),
        ('empty', 1, empty),
        ('bad-anchor', 2, lambda: candidate('bad-anchor', dict(before='ABSENT ANCHOR'))),
        ('duplicate-anchor', 2, lambda: candidate('duplicate-anchor', dict(before='return'))),
        ('build', 2, lambda: candidate('build', dict(after='THIS IS NOT C;'))),
        ('crash', 2, lambda: candidate('crash', dict(after='    { extern void abort(void);abort(); }\n    if (!bits) {'))),
        ('unreachable', 2, lambda: candidate('unreachable', dict(after='    if (false) pgwt_a_mutant_reached();\n    if (!bits) {'))),
        ('unrelated', 2, lambda: candidate('unrelated', dict(
            before='    TRY(text(q,"{\\"scenario\\":"));TRY(string(q,scenario));',
            after='    pgwt_a_mutant_reached();TRY(text(q,"{\\"scenario\\":"));TRY(string(q,scenario ? "changed":""));'))),
        ('duplicate-output', 2, lambda: candidate('duplicate-output', dict(
            before='    TRY(text(q,"{\\"scenario\\":"));TRY(string(q,scenario));',
            after='    TRY(text(q,"{\\"scenario\\":\\"shadow\\",\\"scenario\\":"));TRY(string(q,scenario));'))),
        ('disabled-charging', 1, lambda: candidate('disabled-charging', dict(filename='adapter.c', before=[
            'p->h.bytes=n;a->used+=charge;if (a->used>a->peak) a->peak=a->used;',
            'if (p->h.bytes!=n || n+sizeof(*p)>a->used)',
            '    a->used-=n+sizeof(*p);free(p);'], after=[
            'p->h.bytes=n;', 'if (p->h.bytes!=n)', '    free(p);']),
            lambda compiled: run(compiled, [fixture]))),
        ('partial-output', 1, lambda: candidate('partial-output', dict(filename='driver.c',
            before='        bool published=!rc && a && a->output.p;',
            after='        bool published=a && a->output.p;'),
            lambda compiled: run(compiled, [fixture], session=clean['stats']['calls'][4]-1, code=3))),
        ('source-token', 1, lambda: candidate('source-token', dict(
            before='    if (!rc) *out=(pgwt_waits_result){in->upstream,in->source_token};',
            after='    if (!rc) *out=(pgwt_waits_result){in->upstream,cursor};'),
            lambda compiled: run(compiled, [fixture]))),
        ('feature-removal', 1, lambda: feature_checks(binary, refs, disabled=0)),
        ('generated-coverage-clean', 0, lambda: coverage_control(binary, refs)),
        ('generated-class-removal', 1, lambda: coverage_control(binary, refs, remove=True)),
        ('join-reset', 1, lambda: candidate('join-reset', dict(
            before='        if (c[i].category!=0) continue;',
            after='        if (c[i].category!=0) continue;\n        j=0;'),
            lambda compiled: scale_case(compiled, 'calls', 100000))),
    ]
    markers = dict(noop='SURVIVED', **{
        'wrong-expected': 'ACCOUNTING', 'typed-bool-int': 'typed comparator',
        'empty': 'empty/incomplete accounting corpus', 'bad-anchor': 'BAD_ANCHOR',
        'duplicate-anchor': 'BAD_ANCHOR', 'build': 'BUILD_ERROR', 'crash': 'CRASH/PROTOCOL',
        'unreachable': 'UNREACHED', 'unrelated': 'UNRELATED', 'duplicate-output': 'MALFORMED_OUTPUT',
        'disabled-charging': 'disabled allocation charging', 'partial-output': 'refusal',
        'source-token': 'IDENTITY/nonmutation/refusal', 'feature-removal': 'feature coverage raw-anchor membership',
        'generated-class-removal': 'class:uncovered', 'join-reset': 'SCALE_COUNTER_LIMIT'})
    for name, wanted_exit, function in controls:
        try:
            function()
        except AssertionError as error:
            code, detail = 1, str(error)
        except (Infrastructure, OSError, ValueError, ImportError, SyntaxError, subprocess.SubprocessError) as error:
            code, detail = 2, str(error)
        else:
            code, detail = 0, ''
        require(code == wanted_exit and (name not in markers or markers[name] in detail),
                f'SELF_TEST {name} wanted={wanted_exit} actual={code} {detail}')
        if name in ('join-reset', 'generated-class-removal'):
            print(f'CONTROL_DIAGNOSTIC {name} status={code} {detail}', flush=True)
        print(f'CONTROL {name} exit={code} PASS', flush=True)
    print('SELF_TEST PASS', flush=True)


def migration_evidence(work, refs, fixtures, seed, total):
    """Evidence only: old behavior checks preservation, never decides truth."""
    started = time.monotonic()
    old_dir, new_dir = work / 'old-clang', work / 'new-clang'
    sources(old_dir)
    sources(new_dir)
    previous = subprocess.run(['git', 'show', 'b102cb19:src/core/pure_accounting.c'], cwd=ROOT,
                              capture_output=True, check=True).stdout
    (old_dir / 'pure_accounting.c').write_bytes(previous)
    old, new = build(old_dir, cc='clang'), build(new_dir, cc='clang')
    streams = evaluations = prepared_items = 0
    def compare_group(group):
        nonlocal streams, evaluations, prepared_items
        before, after = run(old, group, inspect=True), run(new, group, inspect=True)
        for f, a, b in zip(group, before, after):
            equal(a['result'], b['result'], 'old/new complete A objects input='+f['id'])
            equal(a['prepared'], b['prepared'], 'old/new complete representation input='+f['id'])
            streams += 1
            evaluations += len(f['windows'])
            prepared_items += len(b['prepared'])
    compare_group(list(fixtures.values()))
    print(f'OLD_NEW frozen_streams={streams} evaluations={evaluations} differences=0', flush=True)
    generated = iter(CASES.generated(seed, total))
    from itertools import islice
    while True:
        group = [f for _,f in islice(generated,32)]
        if not group:
            break
        compare_group(group)
    # The additional round-two hostile relation class is part of preservation
    # evidence too; the independent reference comparisons remain in the gate.
    compare_group(list(CASES.hostile_relations(seed)))
    print(f'OLD_NEW streams={streams} evaluations={evaluations} prepared_items={prepared_items} '
          f'generated={total} hostile=64 complete_object_differences=0 representation_differences=0 compiler=clang '
          f'seconds={time.monotonic()-started:.3f} load_average={os.getloadavg()}', flush=True)


def product_checks(work, binary, fixtures, expected, refs, args):
    return [
        ('differential', lambda: differential(binary, args.seed, args.generated, refs)),
        ('witnesses', lambda: witness_checks(binary, fixtures, refs)),
        ('protocol', lambda: protocol_check(binary, fixtures, refs)),
        ('coverage-sample', lambda: coverage_control(binary, refs)),
        ('hostile', lambda: hostile_relations(binary, refs, args.seed)),
        ('resources', lambda: resources(binary, fixtures)),
        ('scales', lambda: scale_test(binary, refs, long=args.long)),
    ]


def full_qualification(work, binary, fixtures, expected, refs, args):
    execute_products(product_checks(work, binary, fixtures, expected, refs, args), args.all, dispatch_product)
    if args.all:
        killed = mutants(work, binary, fixtures, refs)
        require(killed == 180, 'incomplete accounting mutant count')
        self_test(work, binary, fixtures, expected, refs)
        return killed
    return 0


def dispatch_product(stages, all_mode, invoke):
    # Both modes walk this one product manifest; qualification is added outside it.
    for name, check in stages:
        invoke(name, check)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all', action='store_true')
    parser.add_argument('--round', type=int, choices=(1, 2), default=2)
    parser.add_argument('--seed', type=int, default=202612023)
    parser.add_argument('--generated', type=int, default=4096)
    parser.add_argument('--long', action='store_true')
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--fixtures', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--generated-only', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--mutants-only', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--scale-only', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--resources-only', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--old-against-new', action='store_true', help='evidence only, complete b102cb19/current outputs under clang')
    parser.add_argument('--candidate', action='store_true', help='P0 JSONL A/evaluate candidate on stdin/stdout')
    parser.add_argument('--test-mode-completeness', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    started = time.monotonic()
    mode_complete = False
    try:
        if args.test_mode_completeness:
            verify_modes(product_checks(None, None, None, None, None, args), dispatch_product)
            return 0
        if args.candidate:
            with tempfile.TemporaryDirectory(prefix='pgwt-p3-candidate-') as tmp:
                directory = Path(tmp) / 'candidate';sources(directory);binary = build(directory)
                for line in sys.stdin:
                    request = loads(line)
                    for response in run_candidate([str(binary)], [request]):
                        print(canonical(response), flush=True)
            return 0
        load_average = os.getloadavg()
        print('LOAD_AVERAGE ' + ' '.join(f'{v:.2f}' for v in load_average), flush=True)
        if args.long and load_average[0] > 12:
            raise Infrastructure('LONG_REFUSED load_average_above_12')
        with tempfile.TemporaryDirectory(prefix='pgwt-pipeline-p3-') as tmp:
            work = Path(tmp)
            refs = references()
            fixtures, expected = load(refs)
            if args.old_against_new:
                migration_evidence(work, refs, fixtures, args.seed, args.generated)
                return 0
            directory = work / 'clean'
            sources(directory)
            compiler = shlex.split(os.environ.get('CC') or 'cc')
            version = subprocess.run(compiler+['--version'], capture_output=True, text=True, check=True).stdout.splitlines()[0]
            print('COMPILER ' + version + ' CFLAGS=' + os.environ.get('CFLAGS',''), flush=True)
            binary = build(directory)
            frozen(binary, fixtures, expected, refs)
            if not any((args.self_test, args.fixtures, args.generated_only, args.mutants_only, args.scale_only, args.resources_only)):
                killed = full_qualification(work, binary, fixtures, expected, refs, args)
                mode_complete = True
            elif args.self_test:
                self_test(work, binary, fixtures, expected, refs)
            elif args.mutants_only:
                mutants(work, binary, fixtures, refs)
            elif args.scale_only:
                scale_test(binary, refs)
            elif args.resources_only:
                resources(binary, fixtures)
            elif args.generated_only and not args.fixtures:
                differential(binary, args.seed, args.generated, refs)
        print(f'WALL_CLOCK seconds={time.monotonic()-started:.3f} load_average=' + ' '.join(f'{v:.2f}' for v in os.getloadavg()), flush=True)
        if mode_complete:
            finish_mode(args.all, killed, 180)
        return 0
    except AssertionError as error:
        print('FAIL ' + str(error), flush=True)
        return 1
    except (RuntimeError, OSError, ValueError, ImportError, SyntaxError, TypeError, KeyError,
            OverflowError, UnicodeError, struct.error, subprocess.SubprocessError) as error:
        print('INFRASTRUCTURE ' + str(error), flush=True)
        return 2


if __name__ == '__main__':
    sys.exit(main())
