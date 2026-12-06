"""Count reached, intended differences across frozen and generated cases."""
from collections import Counter
import copy
import hashlib
import fcntl
from pathlib import Path
import queue
import time

from . import cases, mutants, round2_cases as corpus
from .oracle import Evaluator, HASHES, selector_inventory
from .protocol import first_difference, dumps, loads, InfrastructureError, Difference, run_candidate
from .round2_runtime import actual_request


def differing_paths(left, right, path=()):
    if type(left) is not type(right):
        yield path
    elif isinstance(left, dict):
        for k in sorted(left.keys() | right.keys()):
            if k not in left or k not in right:
                yield path + (k,)
            else:
                yield from differing_paths(left[k], right[k], path + (k,))
    elif isinstance(left, list):
        if len(left) != len(right):
            yield path
        for i, (a, b) in enumerate(zip(left, right)):
            yield from differing_paths(a, b, path + (i,))
    elif left != right:
        yield path


def intended(name, path):
    """Field families for varying lifetime/window indexes, not broad root diffs."""
    fields = tuple(p for p in path if type(p) is str and p != 'selections')
    if name in ('S_lifetime_by_end', 'S_wrong_sequence_priority', 'S_exit_slack_one'):
        return fields in (('reason',), ('status',))
    if name == 'S_tied_record_deduplication':
        return fields[:1] == ('lifetimes',) and 'observations' in fields
    if name == 'K_inclusive_W':
        return fields[:2] == ('cut', 'process_records')
    if name == 'K_split_latch_reopening':
        return fields == ('split_checked_through',)
    if name == 'NF5_late_W_minus_one':
        return fields == ('certificate', 'reason')
    if name == 'NF2_old_counts_ignored':
        return fields[:2] == ('observation', 'live_checkpoint_warning')
    if name in ('W_nonunique_failure_matching', 'W_truncated_sources'):
        return fields[:2] == ('lifetimes', 'observations') and fields[-1:] == ('source_seqs',)
    if name == 'W_asymmetric_overlap':
        return fields[:2] == ('lifetimes', 'observations') and fields[-1:] == ('ownership',)
    if name == 'W_loss_crossing_anchor':
        return fields[:2] == ('lifetimes', 'observations') and fields[-1:] == ('duration_ns',)
    if name in ('A_null_to_zero', 'A_interpolated_window_split'):
        return 'scheduler' in fields and 'measured' in fields
    if name == 'F_blind_finished_restoration':
        return ('scheduler' in fields and 'measured' in fields
                or 'segments' in fields and 'split' in fields)
    if name == 'F_wrong_synthetic_terminal':
        return fields[-2:] == ('coverage', 'end_ns')
    if name in ('F_omitted_preservation', 'N4_kind61_equal_store_skipped'):
        return fields == ('observation', 'status')
    if name == 'F_frozen_silent_boundary':
        return 'rows' in fields and fields[-1:] == ('ns',)
    if name == 'F_suppressed_warning':
        return fields[:2] == ('observation', 'live_checkpoint_warning')
    if name == 'N1_final_end_inclusive':
        return 'observations' in fields and fields[-2:] in (('start', 'state'), ('end', 'state'), ('end_upper', 'state'))
    if name == 'N1b_duration_inclusive':
        return 'observations' in fields and fields[-2:] == ('duration', 'state')
    if name == 'N2_permanent_old_h':
        return 'scheduler' in fields or 'segments' in fields
    if name == 'N3_excluded_first_store_anchor':
        return 'classes' in fields and ('ns' in fields or 'measured' in fields)
    raise InfrastructureError('missing intended field family: ' + name)


class ExpectedCache:
    """Disk-only expected cache, keyed by frozen reference hashes + exact request."""
    def __init__(self, directory, refs):
        self.directory = Path(directory)
        self.directory.mkdir(exist_ok=True)
        self.refs = refs
        self.salt = dumps({k: v for k, v in HASHES.items() if k not in ('F-runner', 'F-witness')}).encode()
        self.written = {}

    def key(self, req):
        digest = hashlib.sha256(self.salt + b'\0' + dumps(req).encode()).hexdigest()
        return self.directory / digest

    def store(self, req, result):
        import os
        path = self.key(req)
        payload = dumps(result).encode()
        if not path.exists():
            temporary = path.with_suffix('.' + str(os.getpid()))
            temporary.write_bytes(payload)
            temporary.replace(path)
        self.written[path.name] = (hashlib.sha256(payload).hexdigest(), req['id'], req['stage'])

    def evaluate(self, req):
        path = self.key(req)
        if path.is_file():
            return loads(path.read_text())
        with path.with_suffix('.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if path.is_file():
                return loads(path.read_text())
            result = Evaluator(self.refs).evaluate(req)
            self.store(req, result)
            return result



def generated_requests(fault, histories, refs):
    import test_pipeline_p0 as rig
    for h in histories:
        stage = fault.stage
        from . import round2_runtime as runtime
        if stage == 'F' and not runtime.LONG and (h.sources == 4096 or h.tie_records == 4096):
            continue
        if stage in 'SWA':
            req = actual_request(refs, h.fixture, stage, h.name + ':actual:' + stage)
            req['chunk_sizes'] = rig.chunks(len(bytes.fromhex(req['input_hex'])))
            yield req, h.name, h.family
        else:
            raw = refs.K.fixture_bytes(h.fixture['container'])
            if stage == 'K':
                # Include every original block prefix: W equality may disappear
                # by the final cut even though the earlier selection was wrong.
                for i, end in enumerate(rig.boundaries(raw)):
                    yield rig.request(f'{h.name}:K-static:{i}', 'K', raw[:end], source_id=h.name), h.name, h.family
            else:
                # Exactly the generated final-prefix request, including id,
                # selectors, windows and disposition: only the expected side
                # reads the cache populated during generated qualification.
                end_index = len(rig.boundaries(raw)) - 1
                cuts = sum(b['type'] == 'CLEAN' for b in h.fixture['container']['blocks'])
                selectors = ['current', 'finished', *range(1, cuts + 1)]
                req = rig.f_request(h.fixture, raw, selectors, h.name + ':F:' + str(end_index) + ':batch')
                yield req, h.name, h.family



def frozen_requests(fault, frozen, refs):
    import test_pipeline_p0 as rig
    stage = fault.stage
    for fixture in frozen.fixtures[stage]:
        if stage in 'SWA':
            req = rig.stream_request(refs, fixture, stage, 'sep:frozen:' + stage + ':' + fixture['id'])
            if req is not None:
                yield req, fixture['id'], 'frozen'
        elif stage == 'K':
            try:
                raw = refs.K.fixture_bytes(fixture)
            except refs.K.Malformed:
                # Logical-type rejection has no byte-only candidate request.
                continue
            yield rig.request('sep:frozen:K:' + fixture['id'], 'K', raw), fixture['id'], 'frozen'
        else:
            # R02 enumeration is byte-only; anchor qualification independently
            # checks this loader against all cold Snapshot selector inventories.
            for i, (data, malformed) in enumerate(refs.F.fixture_snapshots(fixture)):
                if data is not None:
                    selectors = selector_inventory(refs, data)
                    req = rig.f_request(fixture, data, selectors,
                                        f'sep:frozen:F:{fixture["id"]}:{i}:batch')
                    yield req, fixture['id'], 'frozen'
    for fixture in corpus.witnesses():
        if 'container' not in fixture:
            if stage in 'SWA':
                req = rig.stream_request(refs, fixture, stage, 'sep:fixed:' + fixture['id'] + ':' + stage)
                yield req, fixture['id'], 'fixed'
        elif stage in 'KF':
            raw = refs.K.fixture_bytes(fixture['container'])
            if stage == 'K':
                yield rig.request('sep:fixed:' + fixture['id'], 'K', raw), fixture['id'], 'fixed'
            else:
                refs.clear()
                yield rig.f_request(fixture, raw, selector_inventory(refs, raw),
                                    'sep:fixed:' + fixture['id'] + ':batch'), fixture['id'], 'fixed'



def fault_shard(task, injected=None):
    """One fault on one deterministic history shard, candidate process per task."""
    from . import round2_runtime as runtime
    import test_pipeline_p0 as rig
    fault, histories, scratch_name, cache_name, include_frozen, stop_at_rule, warm = task
    started = time.monotonic()
    requests_run = 0
    refs, frozen = runtime.REFERENCE, runtime.FROZEN
    scratch = Path(scratch_name)
    scratch.mkdir()
    tree = mutants.apply(fault, runtime.CANDIDATE, scratch / 'candidate')
    reach = scratch / 'reach.jsonl'
    cache = ExpectedCache(cache_name, refs)
    counts = {}
    unrelated = 0
    # Keep one process per fault. A handshake prevents request prefetch from
    # making the stopping point depend on worker scheduling or pipe buffering.
    import threading
    ready = threading.Event()
    ready.set()
    pending = queue.Queue(maxsize=1)
    done = [False]
    def rule_met():
        return sum(len(ids) >= 3 for family, ids in counts.items()
                   if family in corpus.CLASSES) >= 2
    def requests():
        import itertools
        inventory = frozen_requests(fault, frozen, refs) if include_frozen else ()
        items = ((req, case, family) for req, expected, case, family in injected) if injected is not None else itertools.chain(inventory, generated_requests(fault, histories, refs))
        expected_items = iter(injected) if injected is not None else None
        for req, case, family in items:
            if not ready.wait(1800):
                raise InfrastructureError('separation handshake timeout')
            ready.clear()
            if done[0]:
                return
            if warm and family in corpus.CLASSES and fault.stage == 'F' and not cache.key(req).is_file():
                raise InfrastructureError(case + ': generated final-prefix expected cache miss')
            expected = next(expected_items)[1] if expected_items is not None else cache.evaluate(req)
            pending.put((req, expected, case, family))
            yield req
    reached = set()
    for actual in run_candidate(rig.command(tree, reach), requests()):
        requests_run += 1
        req, expected, case, family = pending.get(timeout=1800)
        if actual['exec'] != 'OK':
            raise InfrastructureError(fault.name + ': computation completed: ' + actual['exec'])
        if first_difference(expected['result'], actual['result']) is not None:
            paths = [p for p in differing_paths(expected['result'], actual['result']) if intended(fault.name, p)]
            if paths:
                if reach.exists():
                    reached = {(r['id'], r['fault']) for r in
                               (loads(line) for line in reach.read_text().splitlines())}
                if (req['id'], fault.name) not in reached:
                    raise InfrastructureError(fault.name + ': separating request not reached: ' + req['id'])
                counts.setdefault(family, set()).add(case)
            else:
                unrelated += 1
        done[0] = stop_at_rule and rule_met()
        ready.set()
    import os
    print(f'SEPARATION_TIMING fault={fault.name} requests={requests_run} seconds={time.monotonic()-started:.3f} load_average={os.getloadavg()[0]:.3f}', flush=True)
    return fault.name, counts, unrelated


def ordered_histories(histories, fault=None):
    """Visit cross-feature extensions first, then round-robin by class.

    Each fault owns this same order regardless of process count. Stop counts
    are lower bounds; --long visits every history and reports exact counts.
    """
    extensions = sorted((h for h in histories if h.name.startswith('x')), key=lambda h: h.name)
    families = {c: sorted((h for h in histories if h.family == c and not h.name.startswith('x')),
                          key=lambda h: (abs(h.raw_relation), abs(h.stamp_relation), h.variant, h.name)) for c in corpus.CLASSES}
    result = list(extensions)
    for i in range(max(map(len, families.values()))):
        result += [members[i] for members in families.values() if i < len(members)]
    if fault is not None and fault.name == 'NF2_old_counts_ignored':
        # The contract's final-count backstop has dedicated point/call cohorts.
        # Prioritize their below-stop input relation, without looking at an
        # expected/candidate answer. The same complete inventory remains here;
        # default rule_met/report still decide the stop and distinct depth.
        preferred = [h for h in result if corpus.class_number(h.family) in (24, 27)
                     and h.raw_relation == -1]
        names = {h.name for h in preferred}
        by_class = {c: [h for h in preferred if corpus.class_number(h.family) == c] for c in (24, 27)}
        front = [h for pair in zip(by_class[24], by_class[27]) for h in pair]
        result = front + [h for h in result if h.name not in names]
        if len(result) != len(histories) or {h.name for h in result} != {h.name for h in histories}:
            raise InfrastructureError('count-tail priority changed the separation inventory')
    return result


def report(results, faults=None):
    faults = mutants.FAULTS if faults is None else faults
    counts = {f.name: {} for f in faults}
    for name, families, unrelated in results:
        for family, ids in families.items():
            counts[name].setdefault(family, set()).update(ids)
    failures = []
    print('SEPARATION fault frozen fixed ' + ' '.join(corpus.CLASSES), flush=True)
    for fault in faults:
        row = counts[fault.name]
        numbers = [len(row.get(c, ())) for c in corpus.CLASSES]
        print('SEPARATION ' + fault.name + ' ' + str(len(row.get('frozen', ()))) + ' ' + str(len(row.get('fixed', ()))) + ' ' + ' '.join(map(str, numbers)), flush=True)
        if fault.name in ('NF2_old_counts_ignored', 'NF5_late_W_minus_one'):
            for family in corpus.CLASSES:
                if row.get(family):
                    print('SEPARATING_HISTORIES fault=' + fault.name + ' class=' +
                          str(corpus.class_number(family)) + ' ids=' + ','.join(sorted(row[family])), flush=True)
        if sum(n >= 3 for n in numbers) < 2:
            failures.append(fault.name)
    if failures:
        raise Difference('insufficient generated separation: ' + ','.join(failures) + ' requires >=3 histories in >=2 classes')
    return counts
