"""Deterministic process shards and feature-bound negative controls."""
from collections import Counter, defaultdict
import copy
import hashlib
import os
from pathlib import Path
import time

from . import cases, derived, round2_cases as corpus
from .oracle import Evaluator, Frozen, References
from .protocol import equal, first_difference, request, Difference

REFERENCE = None
FROZEN = None
CANDIDATE = None
LONG = False


def split_histories(histories, jobs, stage=None, long=False):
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
            if stage is not None or long:
                work += history.sources ** 2 * (4 if stage == 'F' else 2)
            else:
                # Default omits the quadratic F provenance reconstruction.
                work += history.sources * 64
            if stage is None:
                # Real small-chunk delivery adds many stateless prefix requests.
                # Account for it before partitioning, using input shape only.
                for mode in getattr(history, 'stream_modes', ()):
                    if mode in ('1', '7', '64'):
                        work += (len(records) * 192 + 1600) * 256 // int(mode)
        weighted.append((work, history.name, history))
    for work, _, history in sorted(weighted, key=lambda row: (-row[0], row[1])):
        target = min(range(count), key=lambda i: (loads[i], i))
        shards[target].append(history)
        loads[target] += work
    return shards


def class_cohorts(histories, width=24):
    """Fixed class cohorts; jobs changes execution, never task membership."""
    cohorts = []
    for family in corpus.CLASSES:
        members = sorted((h for h in histories if h.family == family), key=lambda h: h.name)
        for start in range(0, len(members), width):
            cohorts.append(members[start:start + width])
    names = [h.name for cohort in cohorts for h in cohort]
    equal(sorted(h.name for h in histories), sorted(names), 'cohort exact partition')
    equal(len(names), len(set(names)), 'cohort distinct history assignment')
    return cohorts


def canonical_fold(reports):
    rows = sorted(row for report in reports for row in report['canonical'])
    return hashlib.sha256(''.join(n + ':' + digest + '\n' for n, digest in rows).encode()).hexdigest()


def initialize(root, arguments, expected_tree, candidate_tree):
    global REFERENCE, FROZEN, CANDIDATE, LONG
    FROZEN = Frozen(Path(root), arguments)
    REFERENCE = References(expected_tree, memoize_snapshots=not getattr(arguments, 'cold_snapshots', False))
    import test_pipeline_p0 as rig
    rig.COLD_SNAPSHOTS = getattr(arguments, 'cold_snapshots', False)
    from . import protocol
    protocol.EXPECTED_ROOT = Path(expected_tree).parent
    CANDIDATE = Path(candidate_tree)
    LONG = arguments.long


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
    context = refs.snapshot(refs.K.fixture_bytes(fixture['container']))
    return [rig.f_result(context, fixture, s) for s in context.selectors() if type(s) is int]


def feature_difference(history, stage, before, after):
    c = corpus.class_number(history.family)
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
    return difference


def negative_control(refs, history):
    """Count a feature only at a cut where it actually changes an evaluation.

    Check K on BOTH byte prefixes first. Late records/address gaps cannot earn
    depth. A prefix validity refusal can qualify only for the classes defining
    that refusal, when removing the feature changes the stream refusal itself.
    Other classes must reach an admitted W/A/F evaluation at this exact cut.
    """
    import test_pipeline_p0 as rig
    negative, stage = corpus.negative(history)
    if negative is None:
        return stage, None
    c = corpus.class_number(history.family)
    fixtures = [history.fixture, negative]
    raws = [refs.K.fixture_bytes(f['container']) for f in fixtures]
    ends = [[end for block, end in zip(f['container']['blocks'], rig.boundaries(raw)[1:])
             if block['type'] == 'CLEAN'] for f, raw in zip(fixtures, raws)]
    equal(len(ends[0]), len(ends[1]), history.name + ': negative cut inventory')
    for checkpoint, (left_end, right_end) in enumerate(zip(*ends), 1):
        results, reasons = [], []
        for f, raw, end in zip(fixtures, raws, (left_end, right_end)):
            prefix = raw[:end]
            refs.clear()
            k = refs.K.read_bytes(prefix)
            reason = k['certificate']['reason']
            reasons.append(reason)
            if reason in ('LATE_RECORD', 'ADDRESS_GAP'):
                break
            if reason == 'STREAM_PREFIX_INVALID' and c not in (4, 5, 6):
                break
            if stage == 'F':
                context = refs.snapshot(prefix)
                result = rig.f_result(context, f, 'current')
            else:
                records, checkpoints, writer = derived.walk(prefix, k, refs.K)
                selected = derived.build(records, checkpoints[-1], writer)
                req = request('feature-control', stage, selected['raw'], source_id=f['id'],
                              writer=dict(writer_close_status='OK', writer_write_errors=0),
                              windows=f['windows'] if stage == 'A' else None)
                result = Evaluator(refs).evaluate(req)['result']
            results.append(result)
        if len(results) != 2:
            continue
        if 'STREAM_PREFIX_INVALID' in reasons:
            # Validity is the defining feature of these deliberate-refusal
            # classes. An unchanged upstream refusal is unrelated masking.
            if results[0].get('reason') == results[1].get('reason'):
                continue
        difference = feature_difference(history, stage, *results)
        if difference:
            return stage, f'cut[{checkpoint}]' + difference
    if c in (24, 27):
        # Final counts can disappear with an admitted actual terminal before
        # their stamp. The two fixtures have identical checkpoint bytes; only
        # finished warning retention may qualify this class's depth.
        results = []
        for f, raw in zip(fixtures, raws):
            refs.clear()
            context = refs.snapshot(raw)
            result = rig.f_result(context, f, 'finished')
            equal('FINISHED_OK', result['observation']['status'], history.name + ': count-tail finish admitted')
            results.append(result['observation'].get('live_checkpoint_warning'))
        difference = first_difference(*results, '$.observation.live_checkpoint_warning')
        if difference:
            return stage, 'cut[finished]' + difference
    # Actual FINAL is also a publication cut. Some classes deliberately cannot
    # enter a live checkpoint (kind 68, or unavailable prefix sequence tails).
    # They earn depth here only when BOTH finished projectors admit the input;
    # a historical checkpoint diagnostic is not a finished refusal.
    if stage != 'F':
        results = []
        for f, raw in zip(fixtures, raws):
            refs.clear()
            context = refs.snapshot(raw)
            observation = refs.F.oracle_answer(context, f, 0, 'finished')
            if observation['status'] not in ('OK', 'FINISHED_OK'):
                break
            results.append(Evaluator(refs).evaluate(actual_request(refs, f, stage, 'feature-control'))['result'])
        if len(results) == 2:
            difference = feature_difference(history, stage, *results)
            if difference:
                return stage, 'cut[finished]' + difference
    return stage, None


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
    if not found:
        return None  # The evaluated class-depth gate diagnoses missing features.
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
    prior = next(i for i, b in enumerate(blocks) if b['type'] == 'CLEAN') if c == 17 and history.variant & 4 else max(i for i, b in enumerate(blocks[:block]) if b['type'] == 'CLEAN')
    wcut = next((i for i, b in enumerate(blocks) if b['type'] == 'CLEAN' and b['W'] == 300), None)
    if wcut is None:
        raise Difference(history.name + ': defining stamp has no W=300 cut')
    return dict(c=c, record=record, ordinal=ordinal, prior=prior + 1, wcut=wcut + 1,
                zero_extent=c == 17 and bool(history.variant & 4))


def generated_shard(histories):
    import test_pipeline_p0 as rig
    refs, frozen = REFERENCE, FROZEN
    cohort_start = time.monotonic()
    hit_start, miss_start = refs.snapshot_hits, refs.snapshot_misses
    answer_hit_start, answer_miss_start = refs.answer_hits, refs.answer_misses
    cov = coverage()
    deep = Counter()
    negative_paths = {}
    cut_counts = Counter()
    timings = []
    hashes = []
    expected_hashes, actual_hashes = {}, {}
    streams = Counter()
    appends = defaultdict(list)
    stream_histories = defaultdict(set)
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
            for req, expected, metadata in rig.generated_jobs(frozen, refs, 0, 0, cov, [history], long=LONG):
                if metadata is not None and metadata[1] == 'K' and req['op'] == 'append':
                    index = int(req['id'].rsplit(':', 1)[1])
                    stateless = rig.request(history.name + ':K-static:' + str(index), 'K', raw[:ends[index]], source_id=history.name)
                    cache.store(stateless, rig.expected_response(stateless, expected['result']))
                    if cross is not None and cross['zero_extent'] and index == cross['prior']:
                        equal(None, expected['result']['certificate']['reason'], history.name + ': zero-extent first cut admitted')
                    if cross is not None and index == cross['wcut'] and not cross['zero_extent']:
                        selected = cross['ordinal'] in expected['result']['cut']['process_records']
                        equal(history.stamp_relation < 0, selected, history.name + ': own record strict W selection')
                        own_crosses[(history.family, 'stamp', history.stamp_relation)] += 1
                if metadata is not None and metadata[1].startswith('actual-'):
                    cache.store(req, expected)
                if metadata is not None and metadata[1] == 'F':
                    if ':F:' + str(end_index) + ':' in req['id']:
                        from . import separation, mutants
                        fault = next(f for f in mutants.FAULTS if f.stage == 'F')
                        canonical = next(separation.generated_requests(fault, [history], refs))[0]
                        equal(req, canonical, history.name + ': byte-identical F cache request')
                        cache.store(req, expected)
                    if cross is not None and cross['zero_extent'] and req['id'] == f'{history.name}:F:{cross["prior"]}:batch':
                        observation = expected['result']['selections'][0]['observation']
                        equal('OK', observation['status'], history.name + ': zero-extent defining checkpoint admitted')
                        own_crosses[(history.family, 'zero_admitted', 0)] += 1
                    if cross is not None and not cross['zero_extent'] and req['id'] == f'{history.name}:F:{cross["prior"]}:batch':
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
                yield req, expected, metadata
            stage, difference = negative_control(refs, history)
            joint_failures['cases'] += joint_failure_control(refs, history)
            if difference:
                deep[history.family] += 1
                path = stage + ':' + difference.split(':')[0]
                negative_paths[history.family] = min(path, negative_paths.get(history.family, path))
            for mode in getattr(history, 'stream_modes', ()):
                for req, expected, _ in stream_jobs(refs, history, mode, appends):
                    yield req, expected, (history, 'stream-' + mode)
                streams[mode] += 3
                stream_histories[mode].add((history.family, history.name))
            timings.append((time.monotonic() - start, history.name, os.getloadavg()[0]))

    def audited_jobs():
        for req, expected, metadata in jobs():
            yield req, expected, (metadata, req)

    def observe(response, transport_metadata):
        metadata, req = transport_metadata
        rig.observe_generated(cov, response, metadata)

    def audit(transport_metadata, expected_wire, actual_wire):
        metadata, req = transport_metadata
        name = metadata[0].name
        from .protocol import dumps
        request_wire = dumps(req) + '\n'
        expected_hashes.setdefault(name, hashlib.sha256()).update((request_wire + expected_wire + '\n').encode())
        actual_hashes.setdefault(name, hashlib.sha256()).update((request_wire + actual_wire + '\n').encode())

    rig.pairs(rig.command(CANDIDATE), audited_jobs(), observe, audit)
    expected_rows = sorted((n, d.hexdigest()) for n, d in expected_hashes.items())
    actual_rows = sorted((n, d.hexdigest()) for n, d in actual_hashes.items())
    equal(expected_rows, actual_rows, 'complete canonical response transcripts')
    print(f'COHORT_COMPLETE class={corpus.class_number(histories[0].family)} histories={len(histories)} seconds={time.monotonic()-cohort_start:.3f} load_average={os.getloadavg()[0]:.3f}', flush=True)
    return dict(answer_hits=refs.answer_hits-answer_hit_start, answer_misses=refs.answer_misses-answer_miss_start, snapshot_hits=refs.snapshot_hits-hit_start, snapshot_misses=refs.snapshot_misses-miss_start, cache_entries=cache.written, coverage=cov, deep=deep, negative_paths=negative_paths,
                cuts=cut_counts, timings=timings, hashes=hashes, canonical=actual_rows,
                streams=streams, appends=dict(appends), stream_histories=dict(stream_histories), scheduler_hooks=scheduler_hooks, own_crosses=own_crosses, joint_failures=joint_failures['cases'])



def merge_reports(reports, count, full=True):
    deep, cuts, histories = Counter(), Counter(), Counter()
    negative_paths, timings, hashes = {}, [], []
    streams = Counter()
    appends = defaultdict(list)
    stream_histories = defaultdict(set)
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
        streams.update(report['streams'])
        for mode, counts in report['appends'].items():
            appends[mode].extend(counts)
        for mode, members in report['stream_histories'].items():
            stream_histories[mode].update(members)
        scheduler_hooks.update(report['scheduler_hooks'])
        own_crosses.update(report['own_crosses'])
        joint_failures += report['joint_failures']
    equal(count, sum(histories.values()), 'complete sharded history inventory')
    canonical = canonical_fold(reports)
    # The canonical fold uses serial identity order, independent of cohort
    # completion order. This additionally checks a different aggregation order.
    equal(canonical, canonical_fold(list(reversed(reports))), 'canonical shard aggregation order')
    print(f'CANONICAL histories={count} sha256={canonical}', flush=True)
    equal(count, len({n for n, _ in hashes}), 'distinct sharded history names')
    equal(count, len({h for _, h in hashes}), 'distinct sharded byte histories')
    combined = hashlib.sha256(''.join(n + ':' + h + '\n' for n,h in sorted(hashes)).encode()).hexdigest()
    if not full:
        for c in corpus.CLASSES:
            print(f'SUBSET_COVERAGE {c} histories={histories[c]} deep={deep[c]} negative={negative_paths.get(c, "none")}', flush=True)
        print(f'SUBSET_STREAM sequences={sum(streams.values())} differences=0', flush=True)
        print(f'SUBSET histories={count} differences=0 sha256={combined}', flush=True)
        return 0, combined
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
    for c in corpus.CLASSES:
        require_depth(c, histories[c], deep[c])
        print(f'COVERAGE {c} histories={histories[c]} deep={deep[c]} negative={negative_paths[c]}', flush=True)
    for family in corpus.CLASSES[16:22]:
        for domain in ('raw', 'stamp'):
            for relation in (-1, 0, 1):
                if own_crosses[(family, domain, relation)] < 12:
                    raise Difference(f'own feature cross missing: {family} {domain} {relation}')
    if joint_failures < 8:
        raise Difference('multi-pid direct/preservation leave-one-out controls missing')
    equal(72, own_crosses[(corpus.CLASSES[16], 'zero_admitted', 0)], 'all zero-extent variants admitted at defining cut')
    print('COVERAGE zero_extent_admitted=72 PASS', flush=True)
    print(f'COVERAGE multipid_joint_failures={joint_failures} PASS', flush=True)
    print('COVERAGE own_features classes=6 raw_relations=3 stamp_relations=3 PASS', flush=True)
    equal({1, 2, 3, 5, 6}, set(scheduler_hooks), 'all non-hook4 horizons admitted')
    print('COVERAGE scheduler_hooks=' + ','.join(str(k) + ':' + str(v) for k,v in sorted(scheduler_hooks.items())), flush=True)
    print('COVERAGE text_lengths=31,32,33,4096 sources=1,2,4096 tie_records=4096 staging_buffer_records=32', flush=True)
    if cuts[('after', 3, 'OK')] < 576:
        raise Difference('early-closing probe must reach third-cut OK in at least half the 1152 variants: ' + str(cuts[('after', 3, 'OK')]))
    for group in ('before', 'after', 'frontier'):
        for cut in sorted({k[1] for k in cuts if k[0] == group}):
            counts = {s: cuts[(group, cut, s)] for s in ('OK', 'CERTIFICATE_INVALID', 'ASOF_INELIGIBLE', 'NO_CHECKPOINT')}
            print('CUT_STATUS ' + group + ' cut=' + str(cut) + ' ' + ' '.join(k + '=' + str(v) for k,v in counts.items()), flush=True)
    if sum(streams.values()) < 2000 or set(streams) != {'1', '7', '64', '4096', 'blocks'}:
        raise Difference('stream sequence count/modes incomplete: ' + repr(streams))
    for mode in ('1', '7', '64'):
        members = stream_histories[mode]
        if len(members) < 48 or {c for c, _ in members} != set(corpus.CLASSES):
            raise Difference('stream history/class coverage missing: ' + mode)
        if not any(n.endswith('-early-close') for _, n in members):
            raise Difference('early-close stream coverage missing: ' + mode)
    print(f'STREAM sequences={sum(streams.values())} differences=0 modes={dict(sorted(streams.items()))}', flush=True)
    for mode in sorted(appends):
        counts = appends[mode]
        equal(streams[mode], len(counts), 'per-sequence append instrumentation ' + mode)
        if min(counts) <= 1:
            raise Difference('single-append chunked sequence: ' + mode)
        early_close = sum(n.endswith('-early-close') for _, n in stream_histories[mode])
        print(f'STREAM_APPENDS mode={mode} sequences={len(counts)} histories={len(stream_histories[mode])} classes={len({c for c, _ in stream_histories[mode]})} early_close={early_close} min={min(counts)} max={max(counts)} total={sum(counts)}', flush=True)
    combined = hashlib.sha256(''.join(n + ':' + h + '\n' for n,h in sorted(hashes)).encode()).hexdigest()
    equal(3086, count, 'full generated inventory')
    equal('ec71744e285a89aa19b48d58d1e73123acecd5d50e1a2758d81efd86d22de1ec', combined, 'full byte corpus hash')
    equal(2094, sum(streams.values()), 'full stream inventory')
    print(f'GENERATED histories={count} differences=0 sha256={combined}', flush=True)
    print('ANSWER_CACHE hits=' + str(sum(r['answer_hits'] for r in reports)) + ' misses=' + str(sum(r['answer_misses'] for r in reports)), flush=True)
    print('SNAPSHOT_CACHE hits=' + str(sum(r['snapshot_hits'] for r in reports)) + ' misses=' + str(sum(r['snapshot_misses'] for r in reports)) + ' exact_K_read_each_request=true', flush=True)
    print('SHARD_IDENTITY PASS canonical_fold=' + canonical, flush=True)
    for seconds, name, load in sorted(timings, reverse=True)[:5]:
        print(f'SLOWEST history={name} seconds={seconds:.3f} load_average={load:.3f}', flush=True)
    return 0, combined


def witness_suite(candidate, frozen, refs):
    import test_pipeline_p0 as rig
    fixed = corpus.witnesses()
    equal(19, len(fixed), 'fixed witness inventory')
    def jobs():
        for fixture in fixed:
            from .protocol import loads
            pin = Path(__file__).parent / 'witnesses' / (fixture['id'] + '.answers.json')
            from .witness_overlay import compose
            kept = compose(fixture, loads(pin.read_text()))
            if 'container' in fixture:
                refs.clear(force=True)
                today, _ = refs.F.evaluate_fixture(fixture)
            else:
                req = rig.stream_request(refs, fixture, 'A', 'pinned:' + fixture['id'])
                today = Evaluator(refs).evaluate(req)['result']
            equal(kept, today, 'pinned witness ' + fixture['id'])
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
                refs.clear(force=True)
                context = refs.snapshot(prefix)
                for selector in context.selectors():
                    req = rig.f_request(fixture, prefix, selector, f'fixed:{fixture["id"]}:{i}:{selector}')
                    expected = rig.expected_response(req, rig.f_result(context, fixture, selector))
                    yield req, expected, None
    rig.pairs(rig.command(candidate), jobs())
    print('WITNESSES fixed=19 pinned_answers=19 differences=0', flush=True)
    print('WITNESS_EXCLUSIONS count=0', flush=True)
    return 0


def stream_jobs(refs, history, mode, appends):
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
        if mode == '4096' and len(raw) <= 12288:
            raise Difference(history.name + ': 4096 mode requires >12288 bytes in ' + stage)
        if len(ends) <= 1:
            raise Difference(history.name + ': chunked sequence must send multiple appends')
        def job(op, incoming, prefix, index):
            req = dict(base, id=source + ':' + str(index), op=op, input_hex=incoming.hex())
            stateless = dict(req, op='evaluate', input_hex=prefix.hex())
            expected = Evaluator(refs).evaluate(stateless)
            return req, expected, None
        yield job('reset', b'', b'', 'reset')
        start, sent = 0, 0
        for i, end in enumerate(ends):
            yield job('append', raw[start:end], raw[:end], i)
            sent += 1
            start = end
        equal(len(ends), sent, source + ': number of appends sent')
        if mode == '4096' and sent < 3:
            raise Difference(source + ': 4096 mode needs at least three appends')
        appends[mode].append(sent)
        yield job('project', b'', raw, 'project')
        yield job('close', b'', b'', 'close')


def assign_stream_modes(histories, sizes):
    """Deterministic, balanced small-chunk sample; bulk delivery stays broad."""
    eligible = [h for h in histories if h.sources <= 2 and not h.tie_records
                and h.text_length <= 33 and not h.name.startswith('x')]
    selected = []
    for family in corpus.CLASSES[:22]:
        members = sorted((h for h in eligible if h.family == family),
                         key=lambda h: (sizes[h.name], h.name))
        # Include both probe versions in every original class.
        for suffix in (False, True) if family in cases.CLASSES else (None, None):
            pool = [h for h in members if suffix is None or h.name.endswith('-early-close') == suffix]
            chosen = next(h for h in pool if h not in selected)
            selected.append(chosen)
    extras = sorted((h for h in eligible if h not in selected), key=lambda h: (sizes[h.name], h.name))
    extras = [h for h in extras if h.family in corpus.CLASSES[:22]]
    selected += extras[:48 - len(selected)]
    for family in corpus.CLASSES[22:]:
        selected += sorted((h for h in eligible if h.family == family),
                           key=lambda h: (sizes[h.name], h.name))[:2]
    for h in selected:
        h.stream_modes = ['1', '7', '64']
    # Preserve the old 528-history block cohort. New classes add only balanced
    # small-chunk coverage; the eight long histories still use 4096 mode.
    remaining = sorted((h for h in eligible if h not in selected and h.family in corpus.CLASSES[:22]),
                       key=lambda h: (sizes[h.name], h.name))
    for h in remaining[:528]:
        h.stream_modes = ['blocks']
    for h in histories:
        if h.name.startswith('chunk-long-'):
            h.stream_modes = ['4096']


def require_depth(family, histories, deep):
    if histories < 72 or deep < 12:
        raise Difference(f'feature coverage {family}: histories={histories} deep={deep} required=72/12')
