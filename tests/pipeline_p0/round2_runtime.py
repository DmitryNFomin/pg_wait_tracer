"""Deterministic process shards and feature-bound negative controls."""
from collections import Counter, defaultdict
import copy
import hashlib
from pathlib import Path
import time

from . import cases, derived, round2_cases as corpus
from .oracle import Evaluator, Frozen, References
from .protocol import equal, first_difference, request, Difference

REFERENCE = None
FROZEN = None
CANDIDATE = None


def split_histories(histories, jobs, stage=None):
    """Longest-work-first partition using input sizes, never evaluated answers."""
    count = min(jobs, len(histories))
    shards, loads = [[] for _ in range(count)], [0] * count
    weighted = []
    for history in histories:
        records = [r for b in history.fixture['container']['blocks'] for r in b.get('records', [])]
        if stage in ('S', 'W', 'K'):
            work = max(1, len(records) * 64)
        else:
            pids = {r['pid'] for r in records if r.get('pid')}
            work = len(history.fixture['windows']) * max(1, len(pids)) * 256 + len(records) * 64
            work += history.sources ** 2 * (4 if stage == 'F' else 2)
        weighted.append((work, history.name, history))
    for work, _, history in sorted(weighted, key=lambda row: (-row[0], row[1])):
        target = min(range(count), key=lambda i: (loads[i], i))
        shards[target].append(history)
        loads[target] += work
    return shards


def initialize(root, arguments, expected_tree, candidate_tree):
    global REFERENCE, FROZEN, CANDIDATE
    FROZEN = Frozen(Path(root), arguments)
    REFERENCE = References(expected_tree)
    from . import protocol
    protocol.EXPECTED_ROOT = Path(expected_tree).parent
    CANDIDATE = Path(candidate_tree)


def coverage():
    return dict(histories=Counter(), statuses=defaultdict(Counter), deep=Counter(),
                grid=set(), text_lengths=set(), sources=set(), tie_records=0, completed=0,
                actual={}, refusals=Counter(), deep_sources=set(), deep_text=set(),
                warnings=0, class16_warnings=0, retractions=0,
                silent_advances=0, latch_stops=0)


def actual_request(refs, fixture, stage, identifier):
    raw = refs.K.fixture_bytes(fixture['container'])
    refs.clear()
    k = refs.K.read_bytes(raw)
    records, _, writer = derived.walk(raw, k, refs.K)
    actual = derived.build(records, writer=writer)
    return request(identifier, stage, actual['raw'], source_id=fixture['id'],
                   writer=dict(writer_close_status=writer[0], writer_write_errors=writer[1]),
                   windows=fixture['windows'] if stage == 'A' else None)


def feature_result(refs, fixture, stage):
    if stage != 'F':
        return Evaluator(refs).evaluate(actual_request(refs, fixture, stage, 'feature-control'))['result']
    import test_pipeline_p0 as rig
    refs.clear()
    context = refs.F.Snapshot(refs.K.fixture_bytes(fixture['container']))
    return [rig.f_result(context, fixture, s) for s in context.selectors() if type(s) is int]


def negative_control(refs, history):
    negative, stage = corpus.negative(history)
    if negative is None:
        return stage, None
    before = feature_result(refs, history.fixture, stage)
    after = feature_result(refs, negative, stage)
    if history.family == corpus.CLASSES[21]:
        before = [without_unresolved({'result': item})[0]['result'] for item in before]
        after = [without_unresolved({'result': item})[0]['result'] for item in after]
    c = corpus.CLASSES.index(history.family) + 1
    if stage == 'W' and c in (2, 7, 8, 15, 20, 21):
        def observations(result):
            return [o for lt in result.get('lifetimes', []) if lt['pid'] < 1000 for o in lt['observations']]
        left, right = observations(before), observations(after)
        if c in (2, 20):
            left = sorted(o['ownership'] for o in left if o['timing_source'] == 'kernel_call')
            right = sorted(o['ownership'] for o in right if o['timing_source'] == 'kernel_call')
            named = '$.kernel_call.ownership'
        elif c in (7, 21):
            left = sum('ambiguous_entry_failure' in o['notes'] for o in left)
            right = sum('ambiguous_entry_failure' in o['notes'] for o in right)
            named = '$.kernel_call.notes.ambiguous_entry_failure'
        elif c == 8:
            left = sorted(len(o['source_seqs']) for o in left)
            right = sorted(len(o['source_seqs']) for o in right)
            named = '$.observations.source_seqs.length'
        else:
            left = sorted((o['start_status'], o['start'] is None, o['end_status']) for o in left if o['timing_source'] == 'store_probe')
            right = sorted((o['start_status'], o['start'] is None, o['end_status']) for o in right if o['timing_source'] == 'store_probe')
            named = '$.store_probe.start_status'
        difference = first_difference(left, right, named)
    else:
        if type(before) is dict and type(after) is dict and before.get('status') != after.get('status'):
            difference = first_difference(before['status'], after['status'], '$.status')
        elif type(before) is dict and type(after) is dict and before.get('reason') != after.get('reason'):
            difference = first_difference(before.get('reason'), after.get('reason'), '$.reason')
        else:
            difference = first_difference(before, after)
    # The named result path comes from evaluated W/A/F objects. No labels,
    # raw-record predicates or the common probe's refusal can satisfy this.
    return stage, difference


def joint_failure_control(refs, history):
    if not (history.name.startswith('g22-') and history.variant & 4
            and history.raw_relation == 0 and history.stamp_relation >= 0):
        return 0
    def refused(fixture):
        observations = [item['observation'] for item in feature_result(refs, fixture, 'F')]
        result = next(o for o in observations if o['checkpoint'] == 3)
        equal('CERTIFICATE_INVALID', result['status'], history.name + ': joint failure remains refused')
        equal('RETROACTIVE_EVIDENCE', result['reason'], history.name + ': joint failure reason')
        equal(3, result['refusal_checkpoint'], history.name + ': both failures at the same cut')
    refused(history.fixture)
    for removed in ('direct', 'preservation'):
        fixture = copy.deepcopy(history.fixture)
        for block in fixture['container']['blocks']:
            if 'records' not in block:
                continue
            block['records'] = [r for r in block['records'] if not (
                r.get('pid') == 6 and r['kind'] == 20 and r.get('seq') == 3 if removed == 'direct'
                else r.get('pid') == 7 and r['kind'] == 61)]
            if removed == 'preservation':
                for r in block['records']:
                    if r.get('pid') == 7 and r.get('seq') == 5:
                        r['seq'] = 4
        # Each remaining cause must independently refuse at that same cut.
        refused(fixture)
    return 1


def feature_cross(history):
    """Locate the class's own record and the real pre-arrival h/W cuts."""
    if not history.name.startswith('g') or not 17 <= int(history.name[1:3]) <= 22:
        return None
    c = int(history.name[1:3])
    ordinal, found, physical = 0, [], []
    blocks = history.fixture['container']['blocks']
    for i, block in enumerate(blocks):
        for r in block.get('records', []):
            physical.append((i, ordinal, r))
            target = (r.get('pid') == 7 and
                      (r['kind'] == 61 if c in (17, 22) else
                       r['kind'] == 1 and r.get('seq') == 3 if c == 18 else
                       r['kind'] == 20 and r.get('seq') == (3 if c == 19 else 4)))
            if target:
                found.append((i, ordinal, r))
            ordinal += 1
    equal(1, len(found), history.name + ': own defining record')
    block, ordinal, record = found[0]
    if c == 22:
        pids = {r['pid'] for _, _, r in physical if r.get('pid')}
        if not 2 <= len(pids) <= 4:
            raise Difference(history.name + ': multi-pid population must be 2..4')
        first_cut = next(i for i, b in enumerate(blocks) if b['type'] == 'CLEAN')
        old = {r['pid'] for i, _, r in physical if i < first_cut and r.get('pid')}
        added = [(o, r) for i, o, r in physical if i > first_cut and r.get('pid')]
        first_new, first_record = min(added, key=lambda row: row[0])
        if first_record['pid'] in old or first_new >= ordinal:
            raise Difference(history.name + ': unrelated new pid must precede failing lifetime')
    prior = max(i for i, b in enumerate(blocks[:block]) if b['type'] == 'CLEAN')
    wcut = next((i for i, b in enumerate(blocks) if b['type'] == 'CLEAN' and b['W'] == 300), None)
    if wcut is None:
        raise Difference(history.name + ': defining stamp has no W=300 cut')
    return dict(c=c, record=record, ordinal=ordinal, prior=prior + 1, wcut=wcut + 1,
                zero_extent=c == 17 and bool(history.variant & 4))


def generated_shard(histories):
    import test_pipeline_p0 as rig
    refs, frozen = REFERENCE, FROZEN
    cov = coverage()
    deep = Counter()
    negative_paths = {}
    cut_counts = Counter()
    timings = []
    hashes = []
    unresolved = [0]
    streams = Counter()
    scheduler_hooks = Counter()
    own_crosses = Counter()
    joint_failures = Counter()
    from .separation import ExpectedCache
    cache = ExpectedCache(Path(refs.F.__file__).parent.parent / 'answer-cache', refs)

    def jobs():
        for history in histories:
            start = time.monotonic()
            raw = refs.K.fixture_bytes(history.fixture['container'])
            hashes.append((history.name, hashlib.sha256(raw).hexdigest()))
            ends = rig.boundaries(raw)
            end_index = len(ends) - 1
            cross = feature_cross(history)
            for req, expected, metadata in rig.generated_jobs(frozen, refs, 0, 0, cov, [history]):
                if metadata is not None and metadata[1] == 'K' and req['op'] == 'append':
                    index = int(req['id'].rsplit(':', 1)[1])
                    stateless = rig.request(history.name + ':K-static:' + str(index), 'K', raw[:ends[index]], source_id=history.name)
                    cache.store(stateless, rig.expected_response(stateless, expected['result']))
                    if cross is not None and index == cross['wcut'] and not cross['zero_extent']:
                        selected = cross['ordinal'] in expected['result']['cut']['process_records']
                        equal(history.stamp_relation < 0, selected, history.name + ': own record strict W selection')
                        own_crosses[(history.family, 'stamp', history.stamp_relation)] += 1
                if metadata is not None and metadata[1].startswith('actual-'):
                    cache.store(req, expected)
                if metadata is not None and metadata[1] == 'F':
                    if cross is not None and req['id'] == f'{history.name}:F:{cross["prior"]}:batch':
                        observation = expected['result']['selections'][0]['observation']
                        equal('OK', observation['status'], history.name + ': own prior cut admitted')
                        lifetime = next(lt for lt in observation['lifetimes'] if lt['pid'] == 7)
                        target_h = 100 + history.raw_relation if cross['c'] == 18 else cross['record']['ts'] - history.raw_relation
                        equal(target_h, lifetime['horizon_ns'], history.name + ': defining record raw start versus actual h')
                        own_crosses[(history.family, 'raw', history.raw_relation)] += 1
                    if history.family == corpus.CLASSES[17]:
                        blocks = history.fixture['container']['blocks']
                        first_cut = next(i for i, b in enumerate(blocks) if b['type'] == 'CLEAN') + 1
                        if f':F:{first_cut}:batch' in req['id']:
                            observation = expected['result']['selections'][0]['observation']
                            if observation['status'] == 'OK':
                                hook = next(r['val'] & 255 for b in blocks for r in b.get('records', []) if r['kind'] == 60)
                                scheduler_hooks[hook] += 1
                    if ':F:' + str(end_index) + ':' in req['id']:
                        group = 'after' if history.name.endswith('-early-close') else 'before' if history.name.startswith('g') and int(history.name[1:3]) <= 16 else 'frontier'
                        for selector, result in zip(req['selector'], expected['result']['selections']):
                            if type(selector) is int:
                                cut_counts[(group, selector, result['observation']['status'])] += 1
                    if history.family == corpus.CLASSES[21]:
                        expected, count = without_unresolved(expected)
                        unresolved[0] += count
                        # Pairs uses the same narrowly scoped mask on the actual.
                        metadata = (history, 'unresolved-F')
                yield req, expected, metadata
            stage, difference = negative_control(refs, history)
            joint_failures['cases'] += joint_failure_control(refs, history)
            if difference:
                deep[history.family] += 1
                path = stage + ':' + difference.split(':')[0]
                negative_paths[history.family] = min(path, negative_paths.get(history.family, path))
            mode = getattr(history, 'stream_mode', None)
            if mode is not None:
                yield from stream_jobs(refs, history, mode)
                streams[mode] += 3
            timings.append((time.monotonic() - start, history.name))

    def observe(response, metadata):
        if metadata is not None and metadata[1] == 'unresolved-F':
            metadata = (metadata[0], 'F')
        rig.observe_generated(cov, response, metadata)

    rig.pairs(rig.command(CANDIDATE), jobs(), observe, mask_unresolved=True)
    return dict(coverage=cov, deep=deep, negative_paths=negative_paths,
                cuts=cut_counts, timings=timings, hashes=hashes, unresolved=unresolved[0], streams=streams, scheduler_hooks=scheduler_hooks, own_crosses=own_crosses, joint_failures=joint_failures['cases'])


def without_unresolved(response):
    """Only refused objects' witness_record; every other field stays compared."""
    out = copy.deepcopy(response)
    count = 0
    result = out['result']
    selections = result.get('selections', [result])
    for selection in selections:
        for obj in [selection['observation'], *selection['figures']]:
            if obj['status'] == 'CERTIFICATE_INVALID' and 'witness_record' in obj:
                obj.pop('witness_record')
                count += 1
    return out, count


def merge_reports(reports, count, full=True):
    deep, cuts, histories = Counter(), Counter(), Counter()
    negative_paths, timings, hashes = {}, [], []
    unresolved = 0
    streams = Counter()
    guards = coverage()
    scheduler_hooks = Counter()
    own_crosses = Counter()
    joint_failures = 0
    for report in reports:
        cov = report['coverage']
        for field in ('text_lengths', 'sources', 'deep_sources', 'deep_text'):
            guards[field].update(cov[field])
        guards['tie_records'] = max(guards['tie_records'], cov['tie_records'])
        for field in ('warnings', 'class16_warnings', 'retractions', 'silent_advances', 'latch_stops'):
            guards[field] += cov[field]
        guards['refusals'].update(cov['refusals'])
        histories.update(cov['histories'])
        deep.update(report['deep'])
        cuts.update(report['cuts'])
        for family, path in report['negative_paths'].items():
            negative_paths[family] = min(path, negative_paths.get(family, path))
        timings += report['timings']
        hashes += report['hashes']
        unresolved += report['unresolved']
        streams.update(report['streams'])
        scheduler_hooks.update(report['scheduler_hooks'])
        own_crosses.update(report['own_crosses'])
        joint_failures += report['joint_failures']
    equal(count, sum(histories.values()), 'complete sharded history inventory')
    equal(count, len({n for n, _ in hashes}), 'distinct sharded history names')
    equal(count, len({h for _, h in hashes}), 'distinct sharded byte histories')
    combined = hashlib.sha256(''.join(n + ':' + h + '\n' for n,h in sorted(hashes)).encode()).hexdigest()
    if not full:
        for c in corpus.CLASSES:
            print(f'SUBSET_COVERAGE {c} histories={histories[c]} deep={deep[c]} negative={negative_paths.get(c, "none")}', flush=True)
        print(f'SUBSET_STREAM sequences={sum(streams.values())} differences=0', flush=True)
        print(f'WITNESS_UNRESOLVED cases={unresolved} source=subset', flush=True)
        print(f'SUBSET histories={count} differences=0 sha256={combined}', flush=True)
        return unresolved, combined
    equal({31, 32, 33, 4096}, guards['text_lengths'], 'coverage text lengths')
    equal({1, 2, 4096}, guards['sources'], 'coverage provenance lengths')
    equal(4096, guards['tie_records'], 'coverage tie stress')
    equal({31, 32, 33, 4096}, guards['deep_text'], 'successful long-text paths')
    equal({1, 2, 4096}, guards['deep_sources'], 'successful long-provenance paths')
    if not all(guards[k] for k in ('warnings', 'class16_warnings', 'retractions', 'silent_advances', 'latch_stops')):
        raise Difference('zero warning, silent-boundary or split-latch coverage')
    for family, reason in [(cases.CLASSES[3], 'LIFETIME_AMBIGUOUS'), (cases.CLASSES[4], 'SEQUENCE_DUPLICATE')]:
        if not guards['refusals'][(family, reason)]:
            raise Difference('missing deliberate refusal: ' + family + '/' + reason)
    for family in corpus.CLASSES[16:]:
        for domain in ('raw', 'stamp'):
            for relation in (-1, 0, 1):
                if own_crosses[(family, domain, relation)] < 12:
                    raise Difference(f'own feature cross missing: {family} {domain} {relation}')
    if joint_failures < 8:
        raise Difference('multi-pid direct/preservation leave-one-out controls missing')
    print(f'COVERAGE multipid_joint_failures={joint_failures} PASS', flush=True)
    print('COVERAGE own_features classes=6 raw_relations=3 stamp_relations=3 PASS', flush=True)
    equal({1, 2, 3, 5, 6}, set(scheduler_hooks), 'all non-hook4 horizons admitted')
    print('COVERAGE scheduler_hooks=' + ','.join(str(k) + ':' + str(v) for k,v in sorted(scheduler_hooks.items())), flush=True)
    print('COVERAGE text_lengths=31,32,33,4096 sources=1,2,4096 tie_records=4096 staging_buffer_records=32', flush=True)
    for c in corpus.CLASSES:
        if histories[c] < 72 or deep[c] < 12:
            raise Difference(f'feature coverage {c}: histories={histories[c]} deep={deep[c]} required=72/12')
        print(f'COVERAGE {c} histories={histories[c]} deep={deep[c]} negative={negative_paths[c]}', flush=True)
    if cuts[('after', 3, 'OK')] < 576:
        raise Difference('early-closing probe must reach third-cut OK in at least half the 1152 variants: ' + str(cuts[('after', 3, 'OK')]))
    for group in ('before', 'after', 'frontier'):
        for cut in sorted({k[1] for k in cuts if k[0] == group}):
            counts = {s: cuts[(group, cut, s)] for s in ('OK', 'CERTIFICATE_INVALID', 'ASOF_INELIGIBLE', 'NO_CHECKPOINT')}
            print('CUT_STATUS ' + group + ' cut=' + str(cut) + ' ' + ' '.join(k + '=' + str(v) for k,v in counts.items()), flush=True)
    if sum(streams.values()) < 2000 or set(streams) != {'1', '7', '64', '4096', 'blocks'}:
        raise Difference('stream sequence count/modes incomplete: ' + repr(streams))
    print(f'STREAM sequences={sum(streams.values())} differences=0 modes={dict(sorted(streams.items()))}', flush=True)
    print(f'WITNESS_UNRESOLVED cases={unresolved} source=generated', flush=True)
    combined = hashlib.sha256(''.join(n + ':' + h + '\n' for n,h in sorted(hashes)).encode()).hexdigest()
    print(f'GENERATED histories={count} differences=0 sha256={combined}', flush=True)
    for seconds, name in sorted(timings, reverse=True)[:5]:
        print(f'SLOWEST history={name} seconds={seconds:.3f}', flush=True)
    return unresolved, combined


def witness_suite(candidate, frozen, refs):
    import test_pipeline_p0 as rig
    unresolved = [0]
    fixed = corpus.witnesses()
    equal(19, len(fixed), 'fixed witness inventory')
    def jobs():
        for fixture in fixed:
            if 'container' not in fixture:
                for stage in 'SWA':
                    req = rig.stream_request(refs, fixture, stage, 'fixed:' + fixture['id'] + ':' + stage)
                    yield req, Evaluator(refs).evaluate(req), None
                continue
            # Full saved snapshots and all their selectors; also compare every
            # original block boundary, including terminal-without-FINAL.
            raw = refs.K.fixture_bytes(fixture['container'])
            for i, end in enumerate(rig.boundaries(raw)):
                prefix = raw[:end]
                kreq = rig.request(f'fixed:{fixture["id"]}:K:{i}', 'K', prefix)
                yield kreq, Evaluator(refs).evaluate(kreq), None
                refs.clear()
                context = refs.F.Snapshot(prefix)
                for selector in context.selectors():
                    req = rig.f_request(fixture, prefix, selector, f'fixed:{fixture["id"]}:{i}:{selector}')
                    expected = rig.expected_response(req, rig.f_result(context, fixture, selector))
                    metadata = None
                    if fixture['id'].split('-')[0] in ('w1', 'w1d'):
                        expected, count = without_unresolved(expected)
                        unresolved[0] += count
                        metadata = (None, 'unresolved-F')
                    yield req, expected, metadata
    rig.pairs(rig.command(candidate), jobs(), mask_unresolved=True)
    print('WITNESSES fixed=19 differences=0', flush=True)
    print(f'WITNESS_UNRESOLVED cases={unresolved[0]} source=fixed', flush=True)
    return unresolved[0]


def stream_jobs(refs, history, mode):
    """Append byte chunks, then project empty input against a stateless answer."""
    import test_pipeline_p0 as rig
    for stage in 'WAF':
        base = (rig.f_request(history.fixture, refs.K.fixture_bytes(history.fixture['container']),
                              'current', 'stream') if stage == 'F' else
                actual_request(refs, history.fixture, stage, 'stream'))
        if stage in 'AF':
            base['windows'] = [[0, cases.U64]]
        raw = bytes.fromhex(base['input_hex'])
        source = 'stream:' + history.name + ':' + stage + ':' + mode
        base['source_id'] = source
        if mode == 'blocks':
            if stage == 'F':
                ends = rig.boundaries(raw)
            else:
                ends, offset = [], 0
                for block in history.fixture['container']['blocks']:
                    if block['type'] == 'DATA' and block['records']:
                        offset += derived.WIRE.size * len(block['records'])
                        ends.append(offset)
                equal(len(raw), offset, history.name + ': whole DATA payload blocks')
        else:
            step = int(mode)
            ends = list(range(step, len(raw), step)) + [len(raw)]
        def job(op, incoming, prefix, index):
            req = dict(base, id=source + ':' + str(index), op=op, input_hex=incoming.hex())
            stateless = dict(req, op='evaluate', input_hex=prefix.hex())
            expected = Evaluator(refs).evaluate(stateless)
            return req, expected, None
        yield job('reset', b'', b'', 'reset')
        start = 0
        for i, end in enumerate(ends):
            yield job('append', raw[start:end], raw[:end], i)
            start = end
        yield job('project', b'', raw, 'project')
        yield job('close', b'', b'', 'close')
