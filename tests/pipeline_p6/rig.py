"""P0-backed local diagnostics. No checkpoint-wide witness is inferred here.

Comparison packets carry original physical global ordinals into the real C
lifetime engine. The oracle uses the pinned P0 imports and preservation function;
only the preservation boolean is consumed, never retrospective witness_record.
"""
from collections import defaultdict, deque
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / 'tests') not in sys.path:
    sys.path.insert(0, str(ROOT / 'tests'))
from pipeline_p0 import derived, round2_cases
from pipeline_p0.oracle import Frozen, References, MODULES
from pipeline_p0.protocol import equal, first_difference, InfrastructureError

MAX = 2**64 - 1
RULINGS = ('f2-anchor62-finished-pairs.json', 'v1-w1d.json', 'v2-w1d-direct140.json',
           'v3-w1d-unsequenced-first.json', 'v4-w1d-samepid-kind2-first.json')


def state_packet(model, key, ordinal_base=0):
    entry = model['prepared'].get(key)
    h = entry['h'] if entry else None
    cursor = model['cursor']
    finished = model['checkpoint'] is None
    boundary = model.get('boundary', model['stop'])
    raw = model['raw']
    result = bytearray(struct.pack('<7Q', boundary, h is not None, h or 0,
                                  cursor is not None, cursor or 0, finished, len(raw)))
    result.extend(raw)
    positions = defaultdict(deque)
    for ordinal in sorted(model['process']):
        positions[model['records'][ordinal]['raw']].append(ordinal + ordinal_base)
    for at in range(0, len(raw), 64):
        item = raw[at:at + 64]
        if item[48:52] != b'\x00' * 4:
            if not positions[item]:
                raise InfrastructureError('comparison packet lost physical origin')
            ordinal = positions[item].popleft()
        else:
            ordinal = MAX
        result.extend(struct.pack('<Q', ordinal))
    if any(positions.values()):
        raise InfrastructureError('comparison packet unused physical origin')
    return bytes(result)


def local_model(model, key, previous=False):
    result = dict(model)
    result['prepared'] = {key: model['prepared'][key]} if key in model['prepared'] else {}
    if previous:
        result['assignments'] = {ordinal: identity for ordinal, identity in model['assignments'].items() if identity == key}
    return result


def direct_ordinal(refs, before, after, key):
    if key not in after['prepared']:
        return None
    entry = before['prepared'][key]
    h = entry['h']
    if h is None:
        return None
    prior = entry['raw']['observations']
    existing = refs.A.snapshots(prior, h, h).get(h, set())
    violations = []
    for ordinal in sorted(after['process'] - before['process']):
        if after['assignments'][ordinal] != key:
            continue
        record = after['records'][ordinal]['fields']
        exception = record['kind'] == 61 and any(
            old['kind'] == 60 and old['val'] & 255 == 4 and old['ts'] == record['ts'] for old in prior)
        changed_pair = existing and not refs.A.snapshots([record], h, h).get(h, set()) <= existing
        if record['ts'] < h and not exception or changed_pair:
            violations.append(ordinal)
    return min(violations) if violations else None


def comparison_jobs(refs, fixtures):
    for fixture in fixtures:
        if 'container' not in fixture:
            continue
        refs.clear()
        context = refs.F.Snapshot(refs.K.fixture_bytes(fixture['container']))
        models = [model for _, model in sorted(context.models.items()) if model['admission_reason'] is None]
        # Every adjacent admitted pair is a local numerical exercise. P7 alone
        # decides whether that pair is a trusted/publication transition.
        for before, after in zip(models, models[1:] + [context.finished]):
            if after['admission_reason'] is not None:
                continue
            for key in sorted(before['prepared']):
                old = local_model(before, key, True)
                now = local_model(after, key)
                identity = key in after['prepared'] and all(
                    after['assignments'].get(i) == key for i, value in before['assignments'].items() if value == key)
                preserved = refs.F.preservation(old, now)
                direct = direct_ordinal(refs, before, after, key)
                for base in (0, 1 << 40):
                    label = f'{fixture["id"]}:{before["checkpoint"]}:{after["checkpoint"]}:{key}:{base}'
                    packet = struct.pack('<2Q', *key) + state_packet(before, key, base) + state_packet(after, key, base)
                    expected = dict(identity_equal=identity, preserved=preserved,
                                    first_direct_ordinal=None if direct is None else direct + base)
                    yield label, packet, expected


def comparison_suite(work, binary, args):
    required = ('checkpoint_reference', 'checkpoint_scenarios', 'asof_reference', 'asof_answers', 'asof_scenarios')
    if any(getattr(args, name) is None for name in required):
        raise InfrastructureError('local comparison needs all five P0 reference/answer locations')
    frozen = Frozen(ROOT, args)
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-oracle-') as name:
        tree = frozen.copy_tree(Path(name) / 'expected', readonly=True)
        refs = References(tree)
        fixtures = round2_cases.witnesses()
        # Additional diagnostic rulings remain input fixtures, with expected
        # booleans independently computed here. No witness heuristic is read.
        # They are tracked beside this file. They were once found relative to
        # --checkpoint-scenarios, which silently loaded none for in-tree paths.
        extras = sorted((Path(__file__).resolve().parent / 'rulings').glob('*.json'))
        if [p.name for p in extras] != list(RULINGS):
            raise InfrastructureError('local comparison rulings inventory: ' + str([p.name for p in extras]))
        fixtures += [json.loads(p.read_text()) for p in extras]
        jobs = list(comparison_jobs(refs, fixtures))
        if not jobs:
            raise InfrastructureError('empty local comparison corpus')
        payload = b''.join(packet for _, packet, _ in jobs)
        result = subprocess.run([str(binary), '--p6-compare'], input=payload, capture_output=True,
                                cwd=binary.parent, timeout=600)
        if result.returncode:
            raise InfrastructureError('comparison execution (not a kill): ' + result.stderr.decode(errors='replace'))
        answers = [json.loads(line) for line in result.stdout.splitlines()]
        equal(len(jobs), len(answers), 'comparison response count')
        digest = hashlib.sha256()
        for (label, _, expected), answer in zip(jobs, answers):
            actual = {field: answer[field] for field in expected}
            found = first_difference(expected, actual)
            if found:
                raise AssertionError('LOCAL_COMPARE ' + label + ' ' + found)
            equal(0, answer['used'], 'comparison cleanup ' + label)
            digest.update(json.dumps(actual, sort_keys=True, separators=(',', ':')).encode())
        frozen.verify_unchanged()
        reached = {label.split(':', 1)[0] for label, _, _ in jobs}
        print(f'LOCAL_COMPARE fixtures_loaded={len(fixtures)} fixtures_reached={len(reached)} pairs={len(jobs)}'
              f' differences=0 hash={digest.hexdigest()}', flush=True)


def candidate_packet(req, raw):
    windows = req['windows'] if req['stage'] == 'A' else [[0, MAX]]
    writer = req['writer']
    close = {'OK': 0, 'ERROR': 1, 'UNKNOWN': 2}.get(writer.get('writer_close_status'), 3)
    errors = writer.get('writer_write_errors')
    if errors is not None and (type(errors) is not int or not 0 <= errors <= MAX):
        raw, close, errors = b'\x00', 0, 0
    name = req['source_id'].encode()
    fields = (errors or 0, len(raw), req['allowance'] or 1073741824,
              MAX, MAX, MAX, MAX, MAX, MAX, MAX, 5, 1, len(windows), len(name))
    result = bytearray(struct.pack('<BB14Q', close, errors is not None, *fields))
    result.extend(name)
    for window in windows:
        valid = (type(window) is list and len(window) == 2 and
                 all(type(v) is int for v in window) and 0 <= window[0] < window[1] <= MAX)
        result.extend(struct.pack('<BQQ', valid, window[0] if valid else 0, window[1] if valid else 0))
    result.extend(raw)
    return result


def candidate_result(req, native):
    if native['exec'] != 'OK':
        result = None
    elif req['stage'] == 'A':
        result = {str(i): answer for i, answer in enumerate(native['result'])}
    else:
        first = native['result'][0]
        if first['status'] == 'INVALID_STREAM':
            result = dict(status='INVALID', reason=first['reason'])
        else:
            lives = [dict(identity, observations=[]) for identity in native['stats']['identities']]
            current = -1
            for item in native['prepared']:
                if item['tag'] == 0:
                    current += 1
                    if (lives[current]['pid'], lives[current]['lifetime_index']) != (item['value']['pid'], item['value']['index']):
                        raise InfrastructureError('C lifetime metadata disagrees with C replay')
                elif item['tag'] == 1:
                    lives[current]['observations'].append(item['value'])
            result = dict(status='VALID', lifetimes=lives)
    return dict(id=req['id'], exec=native['exec'], result=result, checks=native['checks'])


def candidate_main(binary,capture=None):
    # This branch imports no reference module and never reads expected answers.
    # It retains only immutable source bytes; every numerical result is C output.
    from pipeline_p0.protocol import loads, dumps, validate_request
    inputs = {}
    with subprocess.Popen([str(binary), '--p6-fast'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=None, cwd=binary.parent) as engine:
        for line in sys.stdin:
            req = loads(line)
            validate_request(req)
            if req['stage'] not in ('W', 'A'):
                raise InfrastructureError('P6 candidate owns W/A only')
            incoming = bytes.fromhex(req['input_hex'])
            key = req['stage'], req['source_id']
            if req['op'] == 'reset':
                inputs[key] = b''
            elif req['op'] == 'close':
                inputs.pop(key, None)
            if req['op'] == 'append':
                if key not in inputs:
                    raise InfrastructureError('append before reset')
                inputs[key] += incoming
                raw = inputs[key]
            elif req['op'] == 'project' and not incoming and key in inputs:
                raw = inputs[key]
            else:
                raw = incoming
            packet=candidate_packet(req, raw)
            from pipeline_p6.migration import capture_candidate
            capture_candidate(packet,capture)
            engine.stdin.write(packet)
            engine.stdin.flush()
            reply = engine.stdout.readline()
            if not reply:
                raise InfrastructureError('real C driver closed response stream')
            response = candidate_result(req, loads(reply))
            print(dumps(response), flush=True)
        engine.stdin.close()
        if engine.wait(timeout=10):
            raise InfrastructureError('real C driver failed')
    return 0


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--migration-capture',type=Path)
    arguments = parser.parse_args()
    raise SystemExit(candidate_main(arguments.candidate.resolve(),arguments.migration_capture))


def rebuild_suite(work, binary, args):
    from collections import Counter
    from pipeline_p0 import cases
    from pipeline_p0.oracle import Evaluator
    from pipeline_p0.protocol import request, dumps
    import test_pipeline_p0 as p0
    frozen = Frozen(ROOT, args)
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-rig-oracle-') as name:
        tree = frozen.copy_tree(Path(name) / 'expected', readonly=True)
        refs = References(tree)
        evaluator = Evaluator(refs)
        histories = cases.generate(frozen.fixtures, args.seed, 1152)
        histories += round2_cases.probe_variants(histories)
        histories += round2_cases.frontier() + round2_cases.separation_extensions(frozen.fixtures)
        histories += round2_cases.chunk_histories() + round2_cases.round4_histories()
        equal(set(round2_cases.CLASSES), {h.family for h in histories}, 'P0 current class inventory')
        if args.sample_per_class is not None:
            histories = [h for family in round2_cases.CLASSES
                         for h in [x for x in histories if x.family == family][:args.sample_per_class]]
        counters = Counter()
        numerical = set()
        classes = set()
        digest = hashlib.sha256()
        fixed = round2_cases.witnesses()

        def selected_jobs(fixture, raw, writer, label, family, cut):
            for stage in 'WA':
                req = request(label + ':' + stage, stage, raw, source_id=label,
                              writer=dict(writer_close_status=writer[0], writer_write_errors=writer[1]),
                              windows=fixture['windows'] if stage == 'A' else None)
                yield req, evaluator.evaluate(req), (family, cut)

        def fixture_jobs(fixture, label, family):
            if 'container' not in fixture:
                raw, _, _ = refs.S.fixture_bytes(fixture)
                writer = fixture['inputs']
                yield from selected_jobs(fixture, raw, (writer['writer_close_status'], writer['writer_write_errors']),
                                         label + ':actual', family, False)
                return
            data = refs.K.fixture_bytes(fixture['container'])
            refs.clear()
            accepted = refs.K.read_bytes(data)
            records, checkpoints, writer = derived.walk(data, accepted, refs.K)
            # Surviving usable checkpoints only. This is base W/A input
            # qualification, not K verdict or F publication qualification.
            last = accepted['last_clean']['checkpoint'] if accepted['last_clean'] else 0
            for checkpoint in checkpoints:
                if checkpoint['kind'] != 2 or checkpoint['ordinal'] > last or checkpoint['cp'] is None:
                    continue
                selection = derived.build(records, checkpoint, writer)
                admission = derived.evaluate(selection, refs.S, refs.W, refs.A)
                if admission['admission_reason'] is not None:
                    continue
                yield from selected_jobs(fixture, selection['raw'], selection['writer'],
                                         label + ':cut:' + str(checkpoint['ordinal']), family, True)
            actual = derived.build(records, writer=writer)
            yield from selected_jobs(fixture, actual['raw'], actual['writer'], label + ':actual', family, False)

        def jobs():
            for stage in 'WA':
                for fixture in frozen.fixtures[stage]:
                    refs.clear()
                    raw, stream = refs.stream_fixture(fixture)
                    if raw is None:
                        continue
                    if stage == 'W':
                        equal(frozen.expected['W'][fixture['id']], refs.W.reconstruct(stream), 'P0 W frozen/reference')
                    else:
                        waits = refs.W.reconstruct(stream)
                        for i, window in enumerate(fixture['windows']):
                            key = frozen.names['A'][fixture['id']] + '/' + str(i)
                            equal(frozen.expected['A'][key], refs.A.evaluate(stream, waits, window, fixture['id'], i),
                                  'P0 A frozen/reference')
                    req = request('anchor:' + stage + ':' + fixture['id'], stage, raw, source_id=fixture['id'],
                                  writer=fixture['inputs'], windows=fixture.get('windows') if stage == 'A' else None)
                    yield req, evaluator.evaluate(req), ('anchor', False)
            for fixture in fixed:
                yield from fixture_jobs(fixture, 'fixed:' + fixture['id'], 'fixed')
            for history in histories:
                yield from fixture_jobs(history.fixture, history.name, history.family)

        def observe(actual, metadata):
            family, cut = metadata
            counters['responses'] += 1
            counters['derived_responses'] += cut
            if family in round2_cases.CLASSES:
                classes.add(family)
            result = actual['result']
            if isinstance(result, dict) and 'status' not in result:
                if any(answer['status'] == 'OK' and answer['lifetimes'] for answer in result.values()):
                    numerical.add(family)
            digest.update(dumps(actual).encode())

        command = [sys.executable, '-B', str(Path(__file__).resolve()), '--candidate', str(binary)]
        from pipeline_p6.migration import candidate_command
        command=candidate_command(command,binary)
        p0.pairs(command, jobs(), observe=observe)
        frozen.verify_unchanged()
        print(f'RIG_REBUILD classes={len(classes)} fixed_loaded={len(fixed)} histories={len(histories)}'
              f' responses={counters["responses"]} derived_responses={counters["derived_responses"]}'
              f' classes_with_numerics={len(numerical & set(round2_cases.CLASSES))}'
              f' candidate=REAL_WA differences=0 hash={digest.hexdigest()} scope=rebuild', flush=True)


def append_w_models(refs, initial, key):
    """Independent input-only continuation schedule, including one forced B."""
    entry = initial['prepared'][key]
    if initial['checkpoint'] is None or entry['raw']['exit_stamp'] is not None:
        return []
    sequence = max((r['seq'] for r in entry['raw']['observations']), default=0)
    t = initial.get('boundary', initial['stop'])
    if t > MAX - 16 or sequence > 2**32 - 16:
        return []
    schedules = [
        [(20, t, t, 0x05000001, 16)],
        [(30, t + 1, t + 1, 0, 16)],
        [(32, t + 2, t + 2, 0x05000001, 16)],
        [(66, t + 3, t + 3, 0x05000001, 48), (30, t + 3, t + 3, 0, 16)],
        [(32, t + 4, t + 4, 0x05000001, 16)],
        [(61, t + 5, t + 5, 1, 16)],
        [(20, t + 6, t + 7, 0x05000001, 16)],
    ]
    return append_w_schedule(refs, initial, key, schedules)


def append_w_schedule(refs, initial, key, schedules):
    sequence = max((r['seq'] for r in initial['prepared'][key]['raw']['observations']), default=0)
    model = initial
    result = []
    for serial, records in enumerate(schedules):
        physical = list(model['records'])
        selected = set(model['process'])
        for specification in records:
            kind, start, end, word, flags = specification[:5]
            extra = specification[5] if len(specification) > 5 else {}
            sequence += 1
            fields = dict.fromkeys(derived.FIELDS, 0)
            fields.update(pid=key[0], kind=kind, seq=sequence,
                          flags=flags | (8 if sequence == 1 else 0), ts=start, end=end, val=word, **extra)
            raw = derived.WIRE.pack(*(fields[f] for f in derived.FIELDS))
            ordinal = len(physical)
            physical.append(dict(raw=raw, fields=fields, ordinal=ordinal, position=0))
            selected.add(ordinal)
        boundary = max(derived.stamp(physical[i]['fields']) for i in selected) + 1
        raw = b''.join(physical[i]['raw'] for i in sorted(selected))
        raw += derived.terminal(73) + derived.terminal(78, boundary)
        model = refs.F.make_model(raw, ('OK', 0), physical, sorted(selected),
                                  checkpoint=100000 + serial, cursor=boundary)
        if model['admission_reason'] is not None:
            raise InfrastructureError('independent W continuation input refused: ' + model['admission_reason'])
        model['boundary'] = boundary
        result.append(model)
    return result


def w_resume_jobs(refs, fixtures):
    for fixture in fixtures:
        if 'container' not in fixture:
            continue
        refs.clear()
        context = refs.F.Snapshot(refs.K.fixture_bytes(fixture['container']))
        models = [model for _, model in sorted(context.models.items()) if model['admission_reason'] is None]
        for old, new in zip(models, models[1:] + [context.finished]):
            if new['admission_reason'] is not None:
                continue
            for key in sorted(old['prepared'].keys() & new['prepared'].keys()):
                states = [old, new] + append_w_models(refs, new, key)
                for base in (0, 1 << 40):
                    label = f'{fixture["id"]}:{old["checkpoint"]}:{new["checkpoint"]}:{key}:{base}'
                    packet = struct.pack('<3Q', *key, len(states)) + b''.join(state_packet(m, key, base) for m in states)
                    expected = [[lt for lt in m['waits']['lifetimes']
                                 if (lt['pid'], lt['lifetime_index']) == key][0]['observations'] for m in states]
                    yield label, packet, expected


def w_resume_suite(work, binary, args):
    frozen = Frozen(ROOT, args)
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-w-oracle-') as name:
        tree = frozen.copy_tree(Path(name) / 'expected', readonly=True)
        refs = References(tree)
        fixtures = round2_cases.witnesses()
        fixtures += [h.fixture for h in round2_cases.frontier()[:16]]
        jobs = list(w_resume_jobs(refs, fixtures))
        jobs += list(store_resume_jobs(refs))
        if not jobs:
            raise InfrastructureError('empty W resume corpus')
        result = subprocess.run([str(binary), '--p6-w-resume'], input=b''.join(p for _, p, _ in jobs),
                                capture_output=True, cwd=binary.parent, timeout=600)
        if result.returncode:
            raise InfrastructureError('W resume execution (not a kill): ' + result.stderr.decode(errors='replace'))
        answers = [json.loads(line) for line in result.stdout.splitlines()]
        equal(len(jobs), len(answers), 'W resume response count')
        ready = batch = transitions = 0
        digest = hashlib.sha256()
        for (label, _, expected), answer in zip(jobs, answers):
            equal(len(expected) - 1, len(answer['steps']), 'W state transition count')
            for i, step in enumerate(answer['steps']):
                def observations(field):
                    return [item['value'] for item in step[field]]
                equal(expected[i], observations('before'), 'W_RESUME before ' + label + ':' + str(i))
                equal(expected[i], observations('trusted_again'), 'W_RESUME trusted survival ' + label + ':' + str(i))
                equal(expected[i + 1], observations('batch'), 'STOP unchanged W batch/reference ' + label + ':' + str(i))
                equal(expected[i + 1], observations('actual'), 'W_RESUME complete object ' + label + ':' + str(i))
                digest.update(json.dumps(observations('actual'), sort_keys=True, separators=(',', ':')).encode())
                transitions += 1
            ready += answer['ready']
            batch += answer['batch']
            equal(0, answer['used'], 'W resume cleanup ' + label)
        if not ready or not batch:
            raise AssertionError('W resume did not exercise both routing outcomes')
        frozen.verify_unchanged()
        print(f'W_RESUME histories={len(jobs)} transitions={transitions} ready={ready} batch={batch}'
              f' differences=0 hash={digest.hexdigest()} scope=partial_W', flush=True)


def store_resume_jobs(refs):
    from pipeline_p6 import cases as own_cases
    for fixture, target in own_cases.store_bases():
        raw, close, errors = refs.S.fixture_bytes(fixture)
        physical = [dict(raw=raw[at:at + 64], ordinal=at // 64, position=at,
                         fields=dict(zip(derived.FIELDS, derived.WIRE.unpack(raw[at:at + 64]))))
                    for at in range(0, len(raw), 64)]
        selected = [r['ordinal'] for r in physical if r['fields']['pid']]
        initial = refs.F.make_model(raw, (close, errors), physical, selected, checkpoint=1, cursor=20)
        if initial['admission_reason'] is not None:
            raise InfrastructureError('store base refused: ' + fixture['id'] + ':' + initial['admission_reason'])
        initial['boundary'] = 20
        key = (7, 0)
        schedules = [
            [(1, 20, 4096, target, 16)],
            [(1, 21, 4096, target, 80)],
            [(1, 22, 4096, target + 1, 16)],
            [(1, 23, 4096, 0, 16)],
            [(1, 24, 4096, target, 16)],
            [(60, 25, 4096, 4 | 4 << 8, 16, dict(pre0=MAX - 13, pre1=1, slp1=4096))],
            [(1, 26, 4096, target, 16)],
            [(1, 27, 4096, target, 16)],
            [(50, 28, 28, 1, 16)],
        ]
        states = [initial] + append_w_schedule(refs, initial, key, schedules)
        for base in (0, 1 << 40):
            packet = struct.pack('<3Q', *key, len(states)) + b''.join(state_packet(m, key, base) for m in states)
            expected = [[lt for lt in m['waits']['lifetimes']
                         if (lt['pid'], lt['lifetime_index']) == key][0]['observations'] for m in states]
            yield fixture['id'] + ':' + str(base), packet, expected


def live_suite(work, binary, args):
    from collections import Counter
    frozen = Frozen(ROOT, args)
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-live-oracle-') as name:
        tree = frozen.copy_tree(Path(name) / 'expected', readonly=True)
        refs = References(tree)
        fixtures = round2_cases.witnesses()
        fixtures += [json.loads(p.read_text()) for p in sorted(args.asof_scenarios.glob('*.json'))]
        fixtures += [h.fixture for h in round2_cases.frontier()]
        jobs = []
        unique = {}
        logical_queries = 0
        malformed = 0
        for fixture in fixtures:
            if 'container' not in fixture:
                continue
            refs.clear()
            try:
                context = refs.F.Snapshot(refs.K.fixture_bytes(fixture['container']))
            except refs.K.Malformed:
                malformed += 1
                continue
            for _, model in sorted(context.models.items()):
                if model['admission_reason'] is not None:
                    continue
                W = model.get('boundary', model['stop'])
                if not W:
                    continue
                windows = {tuple(w) for w in fixture['windows'] if isinstance(w, list)
                           and len(w) == 2 and all(type(x) is int for x in w) and 0 <= w[0] < w[1] <= MAX}
                if not args.live_all_windows:
                    ordered = sorted(windows)
                    windows = {ordered[i] for i in (0, len(ordered)//2, len(ordered)-1)} if ordered else set()
                windows |= {(0, W), (max(0, W - 60000000000), W), (W, min(MAX, W + 1))}
                for entry in model['prepared'].values():
                    h = entry['h']
                    if h is not None:
                        windows.add((max(0, h - 1), min(MAX, h + 1)))
                wake = model['wake']
                wake_code = ('absent', 'multiple', 'zero', 'positive').index(wake['state'])
                wake_code |= 4 if wake['rq_direction'] == 'downward_bias' else 0
                for window in sorted(windows):
                    if window[0] >= window[1]:
                        continue
                    expected, _ = refs.F.project(model, list(window), fixture['id'], 0)
                    for target in expected:
                        key = (target['pid'], target['lifetime_index'])
                        cached = window[1] == W and window[0] in (0, max(0, W - 60000000000))
                        label = f'{fixture["id"]}:{model["checkpoint"]}:{key}:{window}'
                        packet = struct.pack('<6Q', *key, *window, cached, wake_code) + state_packet(model, key)
                        logical_queries += 1
                        if packet in unique:
                            equal(unique[packet][2], target, 'identical local input has identical independent answer ' + label)
                        else:
                            job = (label, packet, target, cached)
                            unique[packet] = job
                            jobs.append(job)
        if not jobs:
            raise InfrastructureError('empty live numerical corpus')
        if args.live_limit is not None:
            jobs = jobs[:args.live_limit]
        print(f'LIVE_INPUT logical_queries={logical_queries} unique_inputs={len(jobs)}'
              f' bytes={sum(len(p) for _, p, _, _ in jobs)}', flush=True)
        grouped = {}
        for job in jobs:
            packet = job[1]
            grouped.setdefault((packet[:16], packet[48:]), []).append(job)
        groups = list(grouped.values())
        answers_by_packet = {}
        for at in range(0, len(groups), 64):
            group = groups[at:at+64]
            payload = b''.join(state[0][1][:16] + struct.pack('<Q', len(state)) + state[0][1][48:]
                               + b''.join(job[1][16:48] for job in state) for state in group)
            try:
                result = subprocess.run([str(binary), '--p6-live'], input=payload,
                                        capture_output=True, cwd=binary.parent, timeout=60)
            except subprocess.TimeoutExpired as error:
                raise InfrastructureError('LIVE timeout batch starts ' + group[0][0][0] + ' ends ' + group[-1][0][0]) from error
            if result.returncode:
                raise InfrastructureError('live execution (not a kill) batch starts ' + group[0][0][0] + ': '
                                         + result.stderr.decode(errors='replace'))
            records = [json.loads(line) for line in result.stdout.splitlines()]
            equal(len(group), len(records), 'live native lifetime group count')
            for state, record in zip(group, records):
                equal(0, record['used'], 'LIVE group cleanup ' + state[0][0])
                equal(len(state), len(record['queries']), 'live native query count')
                for job, answer in zip(state, record['queries']):
                    answer['used'] = record['used']
                    answers_by_packet[job[1]] = answer
        answers = [answers_by_packet[job[1]] for job in jobs]
        equal(len(jobs), len(answers), 'live response count')
        digest = hashlib.sha256()
        coverage = Counter()
        for (label, _, expected, cached), answer in zip(jobs, answers):
            wanted = dict(expected)
            segments = wanted.pop('segments')
            equal(wanted, answer['summary'], 'LIVE summary ' + label)
            equal(segments, answer['segments'], 'LIVE segments ' + label)
            equal(0, answer['used'], 'LIVE cleanup ' + label)
            if cached:
                equal([0] * 6, answer['warm'][1:], 'LIVE cached summary has no evidence traversal ' + label)
                coverage['cached'] += 1
            for segment in segments:
                coverage['segment'] += 1
                coverage['class:' + segment['class']] += 1
                coverage['final'] += bool(segment['final'])
                coverage['split'] += segment['split'] is not None
                if segment['cause']:
                    coverage['cause:' + segment['cause']] += 1
                for reason in segment['split_reasons']:
                    coverage['reason:' + reason] += 1
            digest.update(json.dumps(dict(summary=answer['summary'], segments=answer['segments']),
                                     sort_keys=True, separators=(',', ':')).encode())
        frozen.verify_unchanged()
        print(f'LIVE_NUMERICS fixtures_loaded={len(fixtures)} malformed_skipped={malformed} queries={len(jobs)} differences=0'
              f' hash={digest.hexdigest()} scope=rebuild_and_unchanged_resume'
              f' windows={"all" if args.live_all_windows else "selected_edges"}', flush=True)
        print('LIVE_REACHED ' + json.dumps(dict(sorted(coverage.items())), sort_keys=True), flush=True)


def advance_boundary(refs, model, boundary, advance_split=False):
    chunks = [model['raw'][at:at+64] for at in range(0, len(model['raw']), 64)]
    raw = b''.join(refs.F.synthetic(78, boundary) if derived.WIRE.unpack(chunk)[-2] == 78 else chunk
                   for chunk in chunks)
    result = refs.F.make_model(raw, model['writer'], model['records'], model['process'],
                               checkpoint=100000 + boundary, cursor=boundary if advance_split else model['cursor'])
    if result['admission_reason'] is not None:
        raise InfrastructureError('boundary-only input refused: ' + result['admission_reason'])
    result['boundary'] = boundary
    return result


def life_context_suite(work, binary, args):
    frozen = Frozen(ROOT, args)
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-context-oracle-') as name:
        tree = frozen.copy_tree(Path(name) / 'expected', readonly=True)
        refs = References(tree)
        fixtures = round2_cases.witnesses() + [h.fixture for h in round2_cases.frontier()]
        jobs = []
        seen = set()
        for fixture in fixtures:
            if 'container' not in fixture:
                continue
            refs.clear()
            context = refs.F.Snapshot(refs.K.fixture_bytes(fixture['container']))
            for _, initial in sorted(context.models.items()):
                if initial['admission_reason'] is not None:
                    continue
                W = initial.get('boundary', initial['stop'])
                if not W or W > MAX - 120000000000:
                    continue
                for key in sorted(initial['prepared']):
                    marker = state_packet(initial, key)
                    if marker in seen:
                        continue
                    seen.add(marker)
                    states = [initial]
                    for offset, advance_split in ((1, False), (1, True), (10, True),
                                                  (60000000000, False), (60000000001, True),
                                                  (120000000000, True)):
                        states.append(advance_boundary(refs, states[-1], W + offset, advance_split))
                    packet = struct.pack('<3Q', *key, len(states)) + b''.join(state_packet(m, key) for m in states)
                    expected = []
                    for model in states[1:]:
                        cut = model['boundary']
                        values = {}
                        for label, window in (('cumulative', [0, cut]),
                                              ('trailing', [max(0, cut - 60000000000), cut])):
                            targets, _ = refs.F.project(model, window, fixture['id'], 0)
                            target = next(x for x in targets if (x['pid'], x['lifetime_index']) == key)
                            target = dict(target)
                            values[label + '_segments'] = target.pop('segments')
                            values[label] = target
                        expected.append(values)
                    jobs.append((fixture['id'] + ':' + str(initial['checkpoint']) + ':' + str(key), packet, expected))
        if args.live_limit is not None:
            jobs = jobs[:args.live_limit]
        print(f'LIFE_CONTEXT_INPUT histories={len(jobs)}', flush=True)
        result = subprocess.run([str(binary), '--p6-life-history'], input=b''.join(p for _, p, _ in jobs),
                                capture_output=True, cwd=binary.parent, timeout=600)
        if result.returncode:
            raise InfrastructureError('context execution (not a kill): ' + result.stderr.decode(errors='replace'))
        answers = [json.loads(line) for line in result.stdout.splitlines()]
        equal(len(jobs), len(answers), 'context response count')
        digest = hashlib.sha256()
        routes = defaultdict(int)
        for (label, _, expected), answer in zip(jobs, answers):
            equal(len(expected), len(answer['steps']), 'context step count ' + label)
            for i, (wanted, step) in enumerate(zip(expected, answer['steps'])):
                where = label + ':' + str(i)
                equal(step['before'], step['trusted_again'], 'context trusted survival ' + where)
                equal(step['batch'], step['actual'], 'context complete A representation ' + where)
                for field in wanted:
                    equal(wanted[field], step[field], 'context live ' + field + ' ' + where)
                routes[step['route']] += 1
                digest.update(json.dumps({field: step[field] for field in wanted},
                                         sort_keys=True, separators=(',', ':')).encode())
            equal(0, answer['used'], 'context cleanup ' + label)
        frozen.verify_unchanged()
        print(f'LIFE_CONTEXT histories={len(jobs)} transitions={sum(routes.values())} routes={dict(routes)}'
              f' differences=0 hash={digest.hexdigest()} scope=empty_delta_W_and_Sc_movement', flush=True)


def append_models(refs, records, preferred, label):
    last = max(derived.stamp(r) for r in records) + 2
    fixture = dict(id=label, description='Independent sixteen-class append input', records=records +
                   [dict(kind=73, flags=16), dict(kind=78, flags=16, ts=last, end=last, pre1=last)],
                   inputs=dict(writer_close_status='OK', writer_write_errors=0), windows=[[0, MAX]])
    raw, close, errors = refs.S.fixture_bytes(fixture)
    upstream = refs.S.validate_bytes(raw, close, errors)
    if upstream['status'] != 'VALID':
        raise InfrastructureError('append grammar ' + label + ': ' + upstream['reason'])
    physical = [dict(raw=raw[at:at+64], ordinal=at//64, position=at,
                     fields=dict(zip(derived.FIELDS, derived.WIRE.unpack(raw[at:at+64]))))
                for at in range(0, len(raw), 64)]
    groups = defaultdict(list)
    for r in physical:
        if r['fields']['pid']:
            groups[derived.stamp(r['fields'])].append(r['ordinal'])
    selected, models = set(), []
    for index, (stamp, ordinals) in enumerate(sorted(groups.items())):
        selected.update(ordinals)
        prefix = b''.join(r['raw'] for r in physical if r['ordinal'] in selected)
        prefix += refs.F.synthetic(73) + refs.F.synthetic(78, stamp+1)
        model = refs.F.make_model(prefix, ('OK', 0), physical, selected, checkpoint=index+1, cursor=stamp+1)
        if model['admission_reason'] is not None:
            raise InfrastructureError('append prefix grammar ' + label + ':' + str(index) + ':' + model['admission_reason'])
        model['boundary'] = stamp+1
        models.append(model)
    key = preferred or min(models[-1]['prepared'])
    models = [m for m in models if key in m['prepared']]
    if not models:
        raise InfrastructureError('append grammar lacks selected lifetime ' + label)
    if len(models) == 1:
        models.append(advance_boundary(refs, models[-1], models[-1]['stop']+3, True))
    final = refs.F.make_model(raw, ('OK', 0), physical, selected, cursor=models[-1]['cursor'])
    if final['admission_reason'] is not None:
        raise InfrastructureError('append actual-finish grammar ' + label + ':' + final['admission_reason'])
    final['boundary'] = last
    models.append(final)
    return key, models


def append_windows(models, key):
    boundaries = {0}
    for model in models:
        entry = model['prepared'][key]['base']
        boundaries.add(model['stop'])
        for segment in entry['segments']:
            boundaries.update(segment['interval'])
        boundaries.update(entry['pairs'])
    windows = {(0, MAX)}
    for stamp in sorted(boundaries):
        if stamp:
            windows.add((stamp-1, stamp))
        if stamp < MAX:
            windows.add((stamp, stamp+1))
        if 0 < stamp < MAX:
            windows.add((stamp-1, stamp+1))
    end = max(boundaries)
    if end < MAX-2:
        windows.add((end+1, end+2))
    return sorted(windows)


def check_local_prepared(p3, refs, model, key, prepared):
    # S performs its complete immutable validation and identity assignment;
    # then select the same lifetime as the C adapter. W/A reference functions
    # are used unchanged by P3's complete representation checker.
    from types import SimpleNamespace
    def selected_validate(*args):
        result = refs.S.validate_bytes(*args)
        result = copy.deepcopy(result)
        if result['status'] == 'VALID':
            result['lifetimes'] = [lt for lt in result['lifetimes']
                                   if (lt['pid'], lt['lifetime_index']) == key]
        return result
    selection = SimpleNamespace(validate_bytes=selected_validate, fixture_bytes=refs.S.fixture_bytes,
                                Malformed=refs.S.Malformed, invalid=refs.S.invalid)
    records = [dict(zip(derived.FIELDS, derived.WIRE.unpack(model['raw'][at:at+64])))
               for at in range(0, len(model['raw']), 64)]
    fixture = dict(id='append', description='Selected lifetime representation', records=records,
                   inputs=dict(writer_close_status='OK', writer_write_errors=0), windows=[[0, MAX]])
    p3.check_prepared(fixture, prepared, (selection, refs.W, refs.A))


def independent_range_keys(prepared, model, key, windows, ordinal_base):
    """Select the contract's closure from independently checked W/A objects.

    This deliberately uses no candidate index, candidate range output or B
    range output. Exact original values are checked separately against B;
    this set calculation detects omissions shared by both range cursors.
    """
    items = {(v['tag'], v['id']): v for v in prepared}
    raw = [(o+ordinal_base, model['records'][o]['fields']) for o in sorted(model['process'])
           if model['assignments'][o] == key]
    raw_supports = [o for o, r in raw if r['kind'] in (62, 63)]
    raw_supports += [o for o, r in sorted(raw, key=lambda pair: pair[1]['seq']) if r['kind'] == 67]
    raw_supports = iter(raw_supports)
    expected_support_links = [(s['observation']['id'], None) if 'observation' in s else
                              (None, next(raw_supports))
                              for s in model['prepared'][key]['base']['supports']]
    equal(expected_support_links, [(v['observation_id'], v['raw_ordinal']) for v in prepared if v['tag'] == 2],
          'independent original support provenance')
    masks = [o for o, r in raw if r['kind'] in (61, 68)]
    masks += [o for o, r in raw if r['kind'] == 60 and r['val'] & 255 == 4]
    equal(masks, [v['raw_ordinal'] for v in prepared if v['tag'] == 3],
          'independent original mask provenance')
    observations = {v['value']['id']: k for k, v in items.items() if k[0] == 1}
    raw_sequences = {model['records'][o]['fields']['seq']: o+ordinal_base
                     for o in model['process'] if model['assignments'][o] == key}
    dependencies = {}
    for k, item in items.items():
        links = set()
        observation = item['observation_id']
        if observation in observations:
            links.add(observations[observation])
        if k[0] == 1:
            sources = set(item['value']['source_seqs'])
            ordinals = {raw_sequences[s] for s in sources}
            links.update(observations[s] for s in sources if s in observations)
            links.update(other for other, v in items.items() if other[0] == 2 and
                         (v['observation_id'] in sources or v['raw_ordinal'] in ordinals))
        if k[0] in (2, 3, 6):
            interval = item['value'] if k[0] == 3 else item['value']['interval']
            links.update(other for other, v in items.items() if other[0] in (4, 5)
                         and v['value'][0] in interval)
        dependencies[k] = links
    b = model['prepared'][key]['base']['boundary']
    answers = []
    for l, r in windows:
        chosen = set()
        for k, item in items.items():
            tag, value = k[0], item['value']
            if tag in (0, 8, 9):
                chosen.add(k)
            elif tag in (2, 3, 6):
                a, z = value if tag == 3 else value['interval']
                if a < z and a < r and z > l:
                    chosen.add(k)
            elif tag == 7 and l <= value['stamp'] < r and value['stamp'] <= b:
                chosen.add(k)
        pending = list(chosen)
        while pending:
            added = dependencies[pending.pop()] - chosen
            chosen.update(added)
            pending.extend(added)
        answers.append([list(k) for k in sorted(chosen)])
    return answers


def append_suite(work, binary, args, p3, qualify=True):
    import itertools
    from collections import Counter
    from pipeline_p6 import cases as own
    frozen = Frozen(ROOT, args)
    digest = hashlib.sha256()
    classes, routes = Counter(), Counter()
    measurements = []
    full_measurements = []
    transitions = 0
    b_continuations = 0
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-append-oracle-') as name:
        tree = frozen.copy_tree(Path(name) / 'expected', readonly=True)
        refs = References(tree)
        inputs = iter(own.append_inputs(frozen.fixtures['W'], frozen.fixtures['A'], args.seed, args.generated))
        from concurrent.futures import ThreadPoolExecutor
        def next_jobs():
            group = list(itertools.islice(inputs, 4))
            if not group:
                return None
            jobs = []
            for family, variant, records, preferred in group:
                refs.clear()
                label = family + ':' + str(variant)
                key, models = append_models(refs, records, preferred, label)
                windows = append_windows(models, key)
                base = (1 << 40) if variant & 1 else 0
                packet = struct.pack('<4Q', *key, len(models), len(windows))
                packet += b''.join(struct.pack('<2Q', *w) for w in windows)
                packet += b''.join(state_packet(m, key, base) for m in models)
                jobs.append((family, label, packet, key, models, windows, base))
            return jobs
        def execute(jobs):
            run = subprocess.run([str(binary), '--p6-append-history'], input=b''.join(j[2] for j in jobs),
                                 capture_output=True, cwd=binary.parent, timeout=120)
            if run.returncode:
                raise InfrastructureError('append execution (not a kill): ' + run.stderr.decode(errors='replace'))
            return run
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            pending = deque()
            exhausted = False
            while pending or not exhausted:
                while len(pending) < args.jobs and not exhausted:
                    jobs = next_jobs()
                    if jobs is None:
                        exhausted = True
                    else:
                        pending.append((jobs, pool.submit(execute, jobs)))
                if not pending:
                    break
                jobs, future = pending.popleft()
                run = future.result()
                answers = [json.loads(line) for line in run.stdout.splitlines()]
                equal(len(jobs), len(answers), 'append history count')
                for (family, label, _, key, models, windows, base), answer in zip(jobs, answers):
                    equal(len(models)-1, len(answer['steps']), 'append step count ' + label)
                    previous_route = None
                    base_records = len(models[0]['prepared'][key]['raw']['observations'])
                    cow_generation = False
                    for index, step in enumerate(answer['steps']):
                        if previous_route == 'NEEDS_BATCH' and step['route'] == 'READY':
                            b_continuations += 1
                        previous_route = step['route']
                        before, model = models[index:index+2]
                        where = label + ':' + str(index)
                        equal(0, step['range_diffs'], 'append complete range replay ' + where)
                        equal(0, step['range_invalid'], 'append range membership and original IDs ' + where)
                        equal(0, step['project_mismatch'], 'append project versus fresh B ' + where)
                        equal(False, step['comparison_audit_mismatch'], 'append comparison versus audit ' + where)
                        equal(step['before'], step['trusted_again'], 'append trusted survival ' + where)
                        equal(step['batch'], step['actual'], 'append complete batch representation ' + where)
                        representations = (step['before'], step['actual'])
                        raw_sizes = [len(m['prepared'][key]['raw']['observations']) for m in (before, model)]
                        old_base = base_records
                        lookup_sizes = own.audit_direct_sizes(refs,before,model,key,cow_generation)
                        cow_generation = step['route']!='NEEDS_BATCH'
                        if step['route'] == 'NEEDS_BATCH':
                            base_records = raw_sizes[1]
                        full_measurements.append(dict(N=where, direct=lookup_sizes,
                            R=raw_sizes, I=[raw_sizes[0]-old_base, raw_sizes[1]-base_records],
                            Z=[len(items) for items in representations],
                            P=[sum(len(i['value']['source_seqs']) for i in items if i['tag'] == 1)
                               for items in representations],
                            replay=step['full_replay_work'], output=step['full_replay_output'], audit=step['full_audit_work']))
                        check_local_prepared(p3, refs, model, key, step['actual'])
                        equal(independent_range_keys(step['actual'], model, key, windows, base),
                              step['range_keys'], 'append independent range dependency closure ' + where)
                        expected = [dict(scenario='append', window_index=w, status='OK', reason=None,
                                         missing_wake=model['wake'], lifetimes=[refs.A.query_lifetime(
                                             model['prepared'][key]['base'], model['wake'], list(window))])
                                    for w, window in enumerate(windows)]
                        equal(expected, step['accounting'], 'append independent complete window objects ' + where)
                        direct = direct_ordinal(refs, before, model, key)
                        comparison = dict(identity_equal=True, preserved=refs.F.preservation(
                            local_model(before, key), local_model(model, key)),
                            first_direct_ordinal=None if direct is None else direct+base)
                        equal(comparison, step['comparison'], 'append local preservation diagnostics ' + where)
                        if model['checkpoint'] is not None:
                            for field, window in (('cumulative', [0, model['stop']]),
                                                  ('trailing', [max(0, model['stop']-60000000000), model['stop']])):
                                targets, _ = refs.F.project(model, window, 'append', 0)
                                target = dict(next(t for t in targets if (t['pid'], t['lifetime_index']) == key))
                                segments = target.pop('segments')
                                equal(target, step[field], 'append independent live summary ' + where)
                                equal(segments, step[field+'_segments'], 'append independent live segments ' + where)
                        if model['checkpoint'] is not None:
                            own.append_refresh_assertion(step['refresh_work'], len(model['prepared'][key]['raw']['observations']))
                        selected = [ordinal for ordinal in model['process'] - before['process'] if model['assignments'][ordinal] == key]
                        d = len(selected)
                        n = len(model['prepared'][key]['raw']['observations'])
                        t = own.append_changed_pending(step['before'], step['actual'],
                            dict(h=before['prepared'][key]['h'], Sc=before['cursor'], W=before['stop']),
                            dict(h=model['prepared'][key]['h'], Sc=model['cursor'], W=model['stop']))
                        measurements.append(dict(label=where, family=family, route=step['route'], reason=step['route_reason'],
                            rows=step['frontier_rows'], departures=sorted(own.append_departures(before, model, key)),
                            work=step['work'], d=d, t=t, n=n,
                            bound=128*(d+t+1)*own.logarithm(n+2)+8*step['work'][2]))
                        routes[step['route']] += 1
                        transitions += 1
                        digest.update(json.dumps(dict(prepared=step['actual'], accounting=step['accounting']),
                                                 sort_keys=True, separators=(',', ':')).encode())
                    equal(0, answer['used'], 'append cleanup ' + label)
                    classes[family] += 1
                if sum(classes.values()) % 256 == 0:
                    print(f'APPEND_PROGRESS histories={sum(classes.values())} transitions={transitions}', flush=True)
        frozen.verify_unchanged()
    equal({family: args.generated//16 for family in own.APPEND_CLASSES}, dict(classes), 'sixteen-class append inventory')
    print(f'APPEND_BATCH histories={sum(classes.values())} transitions={transitions} differences=0'
          f' hash={digest.hexdigest()} routes={dict(routes)} scope=private_generations_with_B', flush=True)
    print('APPEND_CLASSES ' + json.dumps(dict(sorted(classes.items())), sort_keys=True), flush=True)
    if qualify:
        replay_worst = max((dict(sample, generation=i, work=sum(work),
            bound=3*sample['Z'][i]+8*sample['P'][i]+64)
            for sample in full_measurements for i, work in enumerate(sample['replay'])),
            key=lambda sample: sample['work']/sample['bound'])
        audit_worst = max((dict(sample, work=sum(sample['audit']),
            bound=own.full_audit_bound(sample)) for sample in full_measurements),
            key=lambda sample: sample['work']/sample['bound'])
        for label, sample in (('REPLAY', replay_worst), ('AUDIT', audit_worst)):
            print('APPEND_FULL_' + label + '_WORST ' + json.dumps(sample, sort_keys=True), flush=True)
        own.full_replay_assertion(full_measurements)
        own.full_audit_assertion(full_measurements)
        print('APPEND_FULL_REPLAY_AUDIT PASS transitions=' + str(transitions) +
              ' replay_bound=3Z+8P+64 audit_bound=3Z+8P+3R+15I+4Q+64+J', flush=True)
        if not b_continuations:
            raise AssertionError('B_REPLACE_RESUME no incrementally served continuation after B')
        print('B_REPLACE_RESUME PASS transitions=' + str(b_continuations) + ' complete_objects_and_live=equal', flush=True)
    for family in own.APPEND_CLASSES:
        selected = [m for m in measurements if m['family'] == family]
        reasons = Counter(m['reason'] for m in selected if m['route'] == 'NEEDS_BATCH')
        ordinary_B = sum(m['route'] == 'NEEDS_BATCH' and not m['departures'] for m in selected)
        print('APPEND_CLASS family=' + family + ' incremental=' + str(sum(m['route'] == 'READY' for m in selected)) +
              ' B=' + str(sum(reasons.values())) + ' ordinary_B=' + str(ordinary_B) +
              ' reasons=' + json.dumps(dict(sorted(reasons.items())), sort_keys=True), flush=True)
    for bit, row in enumerate(own.FRONTIER_ROWS):
        selected = [m for m in measurements if m['rows'] & (1 << bit)]
        reasons = Counter(m['reason'] for m in selected if m['route'] == 'NEEDS_BATCH')
        print('APPEND_ROW row="' + row + '" incremental=' + str(sum(m['route'] == 'READY' for m in selected)) +
              ' B=' + str(sum(reasons.values())) + ' reasons=' + json.dumps(dict(sorted(reasons.items())), sort_keys=True), flush=True)
    ready = [m for m in measurements if m['route'] == 'READY']
    if ready:
        worst = max(ready, key=lambda m: sum(m['work']) / m['bound'])
        print('APPEND_WORK_WORST ' + json.dumps(worst, sort_keys=True), flush=True)
    if qualify:
        own.append_route_assertion(measurements)
        print('APPEND_ROUTE PASS ordinary_B=0 mandatory_B=retained', flush=True)
        own.append_work_assertion(measurements)
        print('APPEND_WORK PASS bound=128(d+t+1)ceil(log2(n+2))+8p r=0', flush=True)
    return measurements



def stream_suite(work, binary, args, p3):
    from collections import Counter
    from pipeline_p0 import cases
    from pipeline_p0.oracle import Evaluator
    from pipeline_p0.protocol import request, dumps
    import test_pipeline_p0 as p0
    frozen = Frozen(ROOT, args)
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-stream-oracle-') as name:
        tree = frozen.copy_tree(Path(name) / 'expected', readonly=True)
        refs = References(tree)
        evaluator = Evaluator(refs)
        histories = cases.generate(frozen.fixtures, args.seed, 1152)
        histories += round2_cases.frontier() + round2_cases.round4_histories()
        chosen = [next(h for h in histories if h.family == family) for family in round2_cases.CLASSES]
        fixtures = [(h.fixture, h.family) for h in chosen]
        fixtures += [(f, 'fixed') for f in round2_cases.witnesses()]
        fixtures.append((p3.CASES.long_sources(), 'long_sources'))
        counters = Counter()
        chunks_reached = set()
        digest = hashlib.sha256()
        def selections(fixture):
            if 'container' not in fixture:
                raw, _, _ = refs.S.fixture_bytes(fixture)
                yield raw, (fixture['inputs']['writer_close_status'], fixture['inputs']['writer_write_errors'])
                return
            data = refs.K.fixture_bytes(fixture['container'])
            accepted = refs.K.read_bytes(data)
            records, checkpoints, writer = derived.walk(data, accepted, refs.K)
            last = accepted['last_clean']['checkpoint'] if accepted['last_clean'] else 0
            for checkpoint in checkpoints:
                if checkpoint['kind'] == 2 and checkpoint['ordinal'] <= last and checkpoint['cp'] is not None:
                    selected = derived.build(records, checkpoint, writer)
                    if derived.evaluate(selected, refs.S, refs.W, refs.A)['admission_reason'] is None:
                        yield selected['raw'], selected['writer']
            selected = derived.build(records, writer=writer)
            yield selected['raw'], selected['writer']
        def jobs():
            for fixture, family in fixtures:
                refs.clear()
                for selection, (raw, writer) in enumerate(selections(fixture)):
                    for stage in 'WA':
                        source = fixture['id'] + ':' + str(selection) + ':' + stage
                        parameters = dict(source_id=source, writer=dict(writer_close_status=writer[0],
                                          writer_write_errors=writer[1]),
                                          windows=fixture['windows'] if stage == 'A' else None)
                        requests = [request(source+':reset', stage, op='reset', **parameters)]
                        at = 0
                        for size in (1, 7, 64, 4096):
                            chunk = raw[at:at+size]
                            if not chunk:
                                break
                            if len(chunk) == size:
                                chunks_reached.add(size)
                            requests.append(request(source+':append:'+str(at), stage, chunk, op='append', **parameters))
                            at += len(chunk)
                        if at < len(raw):
                            requests.append(request(source+':append-rest', stage, raw[at:], op='append', **parameters))
                        requests += [request(source+':project', stage, op='project', **parameters),
                                     request(source+':repeat', stage, op='project', **parameters),
                                     request(source+':close', stage, op='close', **parameters)]
                        for req in requests:
                            yield req, evaluator.evaluate(req), (family, req['op'])
        def observe(answer, metadata):
            counters[metadata[0]] += 1
            counters['op:'+metadata[1]] += 1
            digest.update(dumps(answer).encode())
        command = [sys.executable, '-B', str(Path(__file__).resolve()), '--candidate', str(binary)]
        from pipeline_p6.migration import candidate_command
        command=candidate_command(command,binary)
        p0.pairs(command, jobs(), observe=observe)
        equal({1, 7, 64, 4096}, chunks_reached, 'stream chunk sizes actually split input')
        equal(set(round2_cases.CLASSES), {name for name in counters if name in round2_cases.CLASSES}, 'stream class inventory')
        frozen.verify_unchanged()
        print(f'RIG_STREAM classes=25 fixed_loaded=19 responses={sum(v for k,v in counters.items() if k.startswith("op:"))}'
              f' candidate=REAL_WA differences=0 hash={digest.hexdigest()} chunks={sorted(chunks_reached)}'
              ' scope=byte_protocol_and_rebuild', flush=True)


def range_evidence_suite(work, binary, args, p3, mutant=None):
    from pipeline_p6 import cases as own
    frozen = Frozen(ROOT, args)
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-range-oracle-') as name:
        refs = References(frozen.copy_tree(Path(name) / 'expected', readonly=True))
        jobs = []
        for family, variant, records, preferred in own.append_inputs(
                frozen.fixtures['W'], frozen.fixtures['A'], args.seed, 16):
            if family != 'raw_anchors':
                continue
            refs.clear()
            key, models = append_models(refs, records, preferred, family)
            for model in models:
                if model['checkpoint'] is None:
                    continue
                windows = {tuple(s['interval']) for s in model['prepared'][key]['base']['supports']
                           if s['interval'][0] < s['interval'][1]}
                for base in (0, 1 << 40):
                    for l, r in sorted(windows):
                        # Small windows inside positive supports, with wholly
                        # earlier raw anchors deliberately outside the window.
                        window = (l, min(r, l+1))
                        packet = struct.pack('<3Q', *key, 1) + state_packet(model, key, base)
                        packet += struct.pack('<4Q', *window, 0, 2)
                        jobs.append((model, key, base, window, packet))
        if not jobs:
            raise InfrastructureError('empty raw-anchor range corpus')
        def execute(candidate):
            result = subprocess.run([str(candidate), '--p6-range-evidence'],
                                    input=b''.join(j[-1] for j in jobs), capture_output=True,
                                    cwd=candidate.parent, timeout=120)
            if result.returncode:
                raise InfrastructureError('range evidence execution (not a kill): ' + result.stderr.decode())
            answers = [json.loads(line) for line in result.stdout.splitlines()]
            equal(len(jobs), len(answers), 'range evidence response count')
            return answers
        def normalized(item):
            return {k: v for k, v in item.items() if k != 'id'}
        answers = execute(binary)
        ancient = 0
        obligations = []
        digest = hashlib.sha256()
        for job, answer in zip(jobs, answers):
            model, key, base, (l, r), _ = job
            check_local_prepared(p3, refs, model, key, answer['full'])
            equal(0, answer['used'], 'range evidence cleanup')
            actual = answer['queries'][0]['range']
            full = [normalized(v) for v in answer['full']]
            for item in actual:
                if normalized(item) not in full:
                    raise AssertionError('range changed original complete item')
            for tag in (0, 8, 9):
                equal([v for v in full if v['tag'] == tag],
                      [normalized(v) for v in actual if v['tag'] == tag], 'range full catalogs')
            sequences = {seq for v in actual if v['tag'] == 1 for seq in v['value']['source_seqs']}
            ordinals = {ordinal+base for ordinal in model['process']
                        if model['assignments'][ordinal] == key
                        and model['records'][ordinal]['fields']['kind'] in (62, 63)
                        and model['records'][ordinal]['fields']['seq'] in sequences}
            wanted = [v for v in full if v['tag'] == 2 and v['raw_ordinal'] in ordinals
                      and (v['value']['interval'][1] <= l or v['value']['interval'][0] >= r)]
            present = [normalized(v) for v in actual if v['tag'] == 2 and v['raw_ordinal'] in ordinals
                       and (v['value']['interval'][1] <= l or v['value']['interval'][0] >= r)]
            equal(wanted, present, 'original ancient anchor supports')
            ancient += len(wanted)
            obligations.append((ordinals, wanted))
            digest.update(json.dumps(actual, sort_keys=True).encode())
        if not ancient:
            raise AssertionError('range corpus did not reach ancient anchor links')
        print(f'RANGE_EVIDENCE queries={len(jobs)} ancient_supports={ancient} differences=0 hash={digest.hexdigest()}', flush=True)
        if mutant is not None:
            changed = execute(mutant)
            kills = 0
            for job, baseline, answer, (ordinals, wanted) in zip(jobs, answers, changed, obligations):
                equal(baseline['full'], answer['full'], 'anchor edit complete full replay unchanged')
                equal(0, answer['used'], 'anchor edit cleanup')
                before, after = baseline['queries'][0], answer['queries'][0]
                for field in ('summary', 'segments'):
                    equal(before[field], after[field], 'anchor edit complete numerical object ' + field)
                if not wanted:
                    continue
                if not after['range_reached']:
                    raise AssertionError('anchor edit intended path not reached')
                l, r = job[3]
                present = [normalized(v) for v in after['range'] if v['tag'] == 2 and v['raw_ordinal'] in ordinals
                           and (v['value']['interval'][1] <= l or v['value']['interval'][0] >= r)]
                if present:
                    raise AssertionError('anchor edit retained intended missing support')
                if first_difference(wanted, present) is None:
                    raise AssertionError('anchor edit survived complete support comparison')
                kills += 1
            if not kills:
                raise AssertionError('anchor edit survived')
            print(f'PRODUCT-lost-anchor-link KILLED assertion=original_ancient_anchor_support complete_object_paths={kills}', flush=True)
        frozen.verify_unchanged()


def isolated_references(function):
    # Each P0 tree is immutable and exclusive while in use. Restore any
    # previous imports when combining qualification selections in one CLI.
    from functools import wraps
    @wraps(function)
    def invoke(*args, **kwargs):
        missing = object()
        names = [Path(name).stem for name in MODULES.values()]
        saved = {name: sys.modules.pop(name, missing) for name in names}
        try:
            return function(*args, **kwargs)
        finally:
            for name in names:
                sys.modules.pop(name, None)
                if saved[name] is not missing:
                    sys.modules[name] = saved[name]
    return invoke


def isolated_reference_iterator(function):
    # Keep imports isolated for the lifetime of a lazy migration iterator.
    # The ordinary wrapper above returns before its generator starts running.
    from functools import wraps
    @wraps(function)
    def invoke(*args, **kwargs):
        missing = object()
        names = [Path(name).stem for name in MODULES.values()]
        saved = {name: sys.modules.pop(name, missing) for name in names}
        try:
            yield from function(*args, **kwargs)
        finally:
            for name in names:
                sys.modules.pop(name, None)
                if saved[name] is not missing:
                    sys.modules[name] = saved[name]
    return invoke


for _suite in ('comparison_suite', 'rebuild_suite', 'w_resume_suite', 'live_suite',
               'life_context_suite', 'append_suite', 'stream_suite', 'range_evidence_suite'):
    globals()[_suite] = isolated_references(globals()[_suite])


@isolated_references
def matching_control_suite(work, binary, mutant, args, p3):
    """A second outcome must invalidate the old unique failure association."""
    from pipeline_p6 import cases as own, mutants as mutations
    frozen = Frozen(ROOT, args)
    witness = 'failure_multiplicities:1:0'
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-matching-oracle-') as name:
        refs = References(frozen.copy_tree(Path(name) / 'expected', readonly=True))
        _, _, records, preferred = next(v for v in own.append_inputs(
            frozen.fixtures['W'], frozen.fixtures['A'], args.seed, 32)
            if v[:2] == ('failure_multiplicities', 1))
        key, models = append_models(refs, records, preferred, witness)
        models = models[:2]
        windows = append_windows(models, key)
        packet = struct.pack('<4Q', *key, 2, len(windows))
        packet += b''.join(struct.pack('<2Q', *w) for w in windows)
        packet += b''.join(state_packet(m, key, 1 << 40) for m in models)
        answers = []
        for candidate in (binary, mutant):
            result = subprocess.run([str(candidate), '--p6-append-history'], input=packet,
                                    capture_output=True, cwd=candidate.parent, timeout=120)
            if result.returncode:
                raise InfrastructureError('matching control execution (not a kill): ' + result.stderr.decode())
            response = json.loads(result.stdout)
            equal(0, response['used'], 'matching control cleanup')
            equal(1, len(response['steps']), 'matching control request identity')
            answers.append(response['steps'][0])
        clean, changed = answers
        equal('READY', clean['route'], 'matching clean incremental reach')
        equal('READY', changed['route'], 'matching mutant incremental reach')
        equal(False, clean['mutant_reached'], 'matching clean marker')
        equal(True, changed['mutant_reached'], 'matching changed marker')
        check_local_prepared(p3, refs, models[1], key, clean['actual'])
        equal(clean['actual'], clean['batch'], 'matching clean complete B')
        for field in ('before', 'trusted_again', 'batch', 'accounting', 'cumulative', 'trailing',
                      'cumulative_segments', 'trailing_segments', 'comparison'):
            equal(clean[field], changed[field], 'matching unchanged complete numerical/batch object ' + field)
        expected = next(i['value'] for i in clean['actual'] if i['tag'] == 1 and i['value']['id'] == 2)
        actual = next(i['value'] for i in changed['actual'] if i['tag'] == 1 and i['value']['id'] == 2)
        equal([2], expected['source_seqs'], 'independent two-user rejection')
        equal([1, 2], actual['source_seqs'], 'nearest-failure fault reached old association')
        permitted = copy.deepcopy(clean['actual'])
        item = next(i['value'] for i in permitted if i['tag'] == 1 and i['value']['id'] == 2)
        for field in ('source_seqs', 'syscall', 'call_family', 'notes'):
            item[field] = copy.deepcopy(actual[field])
        equal(permitted, changed['actual'], 'matching intended complete-object difference only')
        def gate(values):
            for value in values:
                if value['wanted'] != value['actual']:
                    raise AssertionError('MATCH_MULTIPLICITY old association retained')
        decision = mutations.counter_decision('PRODUCT-nearest-failure-match',
            [dict(wanted=expected['source_seqs'], actual=actual['source_seqs'])], gate,
            'MATCH_MULTIPLICITY', executed=True, reached=changed['mutant_reached'], numerical_equal=True,
            expected_witness=witness, actual_witness=witness)
        print(decision + ' complete_batch_and_numeric=equal old_call_sources=[2]->[1,2]', flush=True)
        frozen.verify_unchanged()


@isolated_reference_iterator
def append_migration_inputs(args):
    """All canonical prefix bytes/windows of the append corpus, for old/new APIs."""
    from pipeline_p6 import cases as own
    frozen=Frozen(ROOT,args)
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-migration-oracle-') as name:
        refs=References(frozen.copy_tree(Path(name)/'expected',readonly=True))
        for family,variant,records,preferred in own.append_inputs(
                frozen.fixtures['W'],frozen.fixtures['A'],args.seed,args.generated):
            refs.clear()
            label=family+':'+str(variant)
            key,models=append_models(refs,records,preferred,label)
            windows=[list(w) for w in append_windows(models,key)]
            for i,model in enumerate(models):
                raw=model['raw']
                rows=[dict(zip(derived.FIELDS,derived.WIRE.unpack(raw[at:at+64]))) for at in range(0,len(raw),64)]
                fixture=dict(id='migration:'+label+':'+str(i),description='Complete canonical append-prefix migration',
                    records=rows,inputs=dict(writer_close_status=model['writer'][0],writer_write_errors=model['writer'][1]),
                    windows=windows)
                encoded,close,errors=refs.S.fixture_bytes(fixture)
                equal(raw,encoded,'migration byte-preserving logical adapter')
                equal(model['writer'],(close,errors),'migration writer outcome')
                yield fixture
        frozen.verify_unchanged()


@isolated_references
def count_finality_control_suite(work, binary, mutant, args, p3):
    """Strict t<h applies to F counts, including point events exactly at h."""
    from pipeline_p6 import cases as own, mutants as mutations
    frozen=Frozen(ROOT,args)
    witness='points:0:0'
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-count-oracle-') as name:
        refs=References(frozen.copy_tree(Path(name)/'expected',readonly=True))
        _,_,original,preferred=next(v for v in own.append_inputs(
            frozen.fixtures['W'],frozen.fixtures['A'],args.seed,16) if v[0]=='points')
        for remove in (False,True):
            records=copy.deepcopy(original)
            if remove:
                for record in records:
                    record['kind']=62
                    record['val']=0
                    record['end']=record['ts']+1
            refs.clear()
            key,models=append_models(refs,records,preferred,witness)
            models=models[:2]
            windows=append_windows(models,key)
            packet=struct.pack('<4Q',*key,2,len(windows))
            packet+=b''.join(struct.pack('<2Q',*w) for w in windows)
            packet+=b''.join(state_packet(m,key,1<<40) for m in models)
            answers=[]
            for candidate in (binary,mutant):
                result=subprocess.run([str(candidate),'--p6-append-history'],input=packet,
                    capture_output=True,cwd=candidate.parent,timeout=120)
                if result.returncode:
                    raise InfrastructureError('count finality execution (not a kill): '+result.stderr.decode())
                response=json.loads(result.stdout)
                equal(0,response['used'],'count finality cleanup')
                equal(1,len(response['steps']),'count finality request')
                answers.append(response['steps'][0])
            clean,changed=answers
            equal('READY',clean['route'],'count finality clean route')
            equal('READY',changed['route'],'count finality changed route')
            equal(False,clean['mutant_reached'],'count finality clean marker')
            equal(not remove,changed['mutant_reached'],'count finality feature reach')
            check_local_prepared(p3,refs,models[1],key,clean['actual'])
            for field in ('before','trusted_again','actual','batch','accounting','comparison',
                          'cumulative_segments','trailing_segments'):
                equal(clean[field],changed[field],'count finality unchanged complete object '+field)
            for field in ('cumulative','trailing'):
                window=[0,models[1]['boundary']]
                targets,_=refs.F.project(models[1],window,'count-control',0)
                expected=next(dict(v) for v in targets if (v['pid'],v['lifetime_index'])==key)
                expected.pop('segments')
                equal(expected,clean[field],'count finality independent complete live '+field)
                permitted=copy.deepcopy(clean[field])
                if not remove:
                    permitted['counts']['final']['point_events']+=1
                    row=next(r for r in permitted['rows'] if r['class']=='named_wait' and
                             r['word']==records[1]['val'])
                    row['counts']['final']['point_events']+=1
                equal(permitted,changed[field],'count finality intended F count only '+field)
            if remove:
                print('COUNT_FINALITY_FEATURE_REMOVAL PASS point_at_h=removed reach=false complete_figures=equal',flush=True)
            else:
                def gate(values):
                    for value in values:
                        if value['wanted']!=value['actual']:
                            raise AssertionError('COUNT_FINALITY t=h point counted as final')
                print(mutations.counter_decision('PRODUCT-wrong-F-count-finality',
                    [dict(wanted=clean['cumulative'],actual=changed['cumulative'])],gate,
                    'COUNT_FINALITY',executed=True,reached=changed['mutant_reached'],numerical_equal=True,
                    expected_witness=witness,actual_witness=witness)+
                    ' complete_batch_and_observed=equal only_F_point_events=changed',flush=True)
        frozen.verify_unchanged()
