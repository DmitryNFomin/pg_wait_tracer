"""Count reached, intended differences across frozen and generated cases."""
from collections import Counter
import copy
import hashlib
import fcntl
from pathlib import Path
import queue

from . import cases, mutants, round2_cases as corpus
from .oracle import Evaluator, HASHES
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
    if name in ('S_lifetime_by_end', 'S_wrong_sequence_priority'):
        return fields in (('reason',), ('status',))
    if name == 'S_tied_record_deduplication':
        return fields[:1] == ('lifetimes',) and 'observations' in fields
    if name == 'K_inclusive_W':
        return fields[:2] == ('cut', 'process_records')
    if name == 'K_split_latch_reopening':
        return fields == ('split_checked_through',)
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
    if name in ('F_omitted_preservation', 'N4_kind61_equal_store_skipped', 'N5_preservation_ignored_direct_passes'):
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
        self.salt = dumps(HASHES).encode()

    def key(self, req):
        digest = hashlib.sha256(self.salt + b'\0' + dumps(req).encode()).hexdigest()
        return self.directory / digest

    def store(self, req, result):
        import os
        path = self.key(req)
        if not path.exists():
            temporary = path.with_suffix('.' + str(os.getpid()))
            temporary.write_text(dumps(result))
            temporary.replace(path)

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
                # Endpoint finality is observed at the first cut; preservation
                # and the old-h boundary are observed at later cuts. Finished
                # restoration/warnings require the actual tail as well.
                if fault.name.startswith(('N1_', 'N1b_')):
                    first_cut = next(i for i, block in enumerate(h.fixture['container']['blocks']) if block['type'] == 'CLEAN')
                    end_index = first_cut + 1
                    end = rig.boundaries(raw)[end_index]
                    selectors = ['current']
                else:
                    end = len(raw)
                    end_index = len(rig.boundaries(raw)) - 1
                    cuts = sum(b['type'] == 'CLEAN' for b in h.fixture['container']['blocks'])
                    selectors = ['current', 'finished', *range(1, cuts + 1)]
                req = rig.f_request(h.fixture, raw[:end], selectors, h.name + ':F:' + str(end_index) + ':global')
                req['windows'] = [[0, cases.U64]]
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
            # Fixture expansion determines only bytes and selector domain. The
            # cached answer still runs stateless from this exact request.
            refs.clear()
            _, contexts = refs.F.evaluate_fixture(fixture)
            for i, context in enumerate(contexts):
                if context.data is not None:
                    for selector in context.selectors():
                        req = rig.f_request(fixture, context.data, selector,
                                            f'sep:frozen:F:{fixture["id"]}:{i}:{selector}')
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
                context = refs.F.Snapshot(raw)
                for selector in context.selectors():
                    yield rig.f_request(fixture, raw, selector, 'sep:fixed:' + fixture['id'] + ':' + str(selector)), fixture['id'], 'fixed'


def fault_shard(task):
    """One fault on one deterministic history shard, candidate process per task."""
    from . import round2_runtime as runtime
    import test_pipeline_p0 as rig
    fault, histories, scratch_name, cache_name, include_frozen = task
    refs, frozen = runtime.REFERENCE, runtime.FROZEN
    scratch = Path(scratch_name)
    scratch.mkdir()
    tree = mutants.apply(fault, runtime.CANDIDATE, scratch / 'candidate')
    reach = scratch / 'reach.jsonl'
    cache = ExpectedCache(cache_name, refs)
    pending = queue.Queue(maxsize=3)
    separated = []
    unrelated = 0
    def requests():
        inventory = frozen_requests(fault, frozen, refs) if include_frozen else ()
        import itertools
        for req, case, family in itertools.chain(inventory, generated_requests(fault, histories, refs)):
            expected = cache.evaluate(req)
            pending.put((req, expected, case, family))
            yield req
    for actual in run_candidate(rig.command(tree, reach), requests()):
        req, expected, case, family = pending.get(timeout=10)
        if first_difference(expected['result'], actual['result']) is None:
            continue
        # witness_record is diagnostic and intentionally unresolved in the named
        # cases. It cannot itself qualify any fault's separation.
        paths = [p for p in differing_paths(expected['result'], actual['result']) if intended(fault.name, p)]
        if paths:
            separated.append((req['id'], case, family))
        else:
            unrelated += 1
    reached = {(r['id'], r['fault']) for r in (loads(line) for line in reach.read_text().splitlines())} if reach.exists() else set()
    counts = {}
    for identifier, case, family in separated:
        if (identifier, fault.name) in reached:
            counts.setdefault(family, set()).add(case)
    return fault.name, counts, unrelated


def report(results):
    counts = {f.name: {} for f in mutants.FAULTS}
    for name, families, unrelated in results:
        for family, ids in families.items():
            counts[name].setdefault(family, set()).update(ids)
    print('SEPARATION fault frozen fixed ' + ' '.join(corpus.CLASSES), flush=True)
    for fault in mutants.FAULTS:
        row = counts[fault.name]
        numbers = [len(row.get(c, ())) for c in corpus.CLASSES]
        print('SEPARATION ' + fault.name + ' ' + str(len(row.get('frozen', ()))) + ' ' + str(len(row.get('fixed', ()))) + ' ' + ' '.join(map(str, numbers)), flush=True)
        if sum(n >= 3 for n in numbers) < 2:
            raise Difference('insufficient generated separation: ' + fault.name + ' requires >=3 histories in >=2 classes')
    return counts
