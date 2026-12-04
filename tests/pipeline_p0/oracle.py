"""Frozen stateless references, anchor qualification, and import-tree isolation."""

import hashlib
from collections import OrderedDict
import importlib
import json
import runpy
from pathlib import Path
import shutil
import sys
import tempfile

from . import derived
from .protocol import InfrastructureError, dumps, equal, loads


# Content identities, independent of installation paths. This is the frozen hash
# manifest; changing an evaluator/answer is a new qualification, never a repair.
HASHES = {
    'S': '02229107c22a310ac04591457aa507c8038ec9882bc93ed1595a527b1c04470e',
    'W': 'dfb6cc89da3b625f26a2bf96a3245e5dd786e08885d558c032a16de9d635772d',
    'A': 'c372f336920617f04c572d9babe99c631c43fd69673b9cef56538ef9364eb0fb',
    'K': 'a711f3a4272c6143622574783bd1800dce3369bf0381634fd7c108b2b0e2f06e',
    'F': '9bb4eba1e06e186ddb0243116abac859b90b4b272cf0f1e711bb0effd11cb672',
    'S-expected': '4ccb59f1bb88f0c0457f35e179d4f16579ade064391a8cf883ed27873dee5c53',
    'W-expected': '1f8291efff8c1dadee6f1d1d281371bc9c4b420ac1e493617b7f2ed7c5beca26',
    'A-expected': 'a40db10ee6d0277510f20789d79a262b32ca60f156a5b86e8e5f7f338333d820',
    'stream-shim': '5e1b2b04c09b744c44fb5977f99a2c42a732b7fc1f5b66505fe67f23365f957f',
    'waits-shim': '639cd44c0794d46d37a9a4d4d5816925fa97753a061944bfaedb8c9de119fc71',
    'accounting-shim': 'e09c1e8af202e8fe709865dcd7632acae56249f1733da0a032bb33ca9192780c',
    'checkpoint-shim': '511647f2e9b41e8a60b38e74c82f15e7d178d02426ac336c561584c90f21e109',
    'F-expected': 'c9ddcad2f4b6d46a9273d75687817053d888f80652ca06e66e6288acef762478',
    'F-runner': '8ccaf21fe433712c67ad42a3b0540010109610f80191ea131659d6c3a44aac38',
    'F-witness': '6a8475adf200348374e905678b81df90b2ad83eb902bd877153430c7809f4375',
    'F-extractor': 'ef5997792dd6c22773686e40e902bb4b9dd335fcc167e9162fae135e4f008a3f',  # r5 answer-neutral acceptance (PR 1023)
    'sol-manifest': '628353ec395587dc26810770a9d8a8156e474cc0c0e38eca892ea84fc477cd85',
    'sonnet-manifest': 'cd17542fcae86142ed1542aaf219fe97417badcee3d5912bdaa6addab77d2999',
}
MODULES = {'S': 'stream_validate.py', 'W': 'waits.py', 'A': 'accounting.py',
           'K': 'checkpoint_reader.py', 'F': 'asof.py'}
CONTRACT_NAMES = {'S': 'stream', 'W': 'waits', 'A': 'accounting'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def json_file(path):
    try:
        return loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError, UnicodeError) as error:
        raise InfrastructureError(str(path) + ': ' + str(error)) from error


def scenarios(path, argument):
    paths = sorted(path.glob('*.json')) if path.is_dir() else []
    if not paths:
        raise InfrastructureError(argument + ': missing or empty scenario directory')
    result = [json_file(p) for p in paths]
    ids = [f['id'] for f in result]
    if len(set(ids)) != len(ids):
        raise InfrastructureError(argument + ': duplicate scenario id')
    return result


class Frozen:
    def __init__(self, root, args):
        self.root = root
        self.paths = {}
        self.identities = {}
        self.fixtures = {}
        self.expected = {}
        self.names = {}
        for stage, name in CONTRACT_NAMES.items():
            base = root / ('contracts/pure-' + name + '-v1')
            reference = base / ('reference/' + ('validate.py' if stage == 'S' else name + '.py'))
            self.pin(reference, stage)
            self.paths[stage] = reference
            expected = base / 'expected.json'
            self.pin(expected, stage + '-expected')
            self.expected[stage] = json_file(expected)
            self.fixtures[stage] = scenarios(base / 'scenarios', stage + ' scenarios')
            self.names[stage] = {json_file(p)['id']: p.stem for p in (base / 'scenarios').glob('*.json')}
        for name, key in [('pure-waits-v1/reference/stream_validate.py', 'stream-shim'),
                          ('pure-accounting-v1/reference/stream_validate.py', 'stream-shim'),
                          ('pure-accounting-v1/reference/waits.py', 'waits-shim')]:
            self.pin(root / 'contracts' / name, key)
        k = Path(args.checkpoint_reference)
        f = Path(args.asof_reference)
        self.pin(k / 'reader.py', 'K', '--checkpoint-reference')
        self.paths['K'] = k / 'reader.py'
        for stage, filename in MODULES.items():
            key = stage if stage == 'F' else dict(S='stream-shim', W='waits-shim',
                                                   A='accounting-shim', K='checkpoint-shim')[stage]
            self.pin(f / filename, key, '--asof-reference')
        self.paths['F'] = f / 'asof.py'
        self.pin(f / 'run_all.py', 'F-runner', '--asof-reference')
        self.pin(f / 'witness_check.py', 'F-witness', '--asof-reference')
        scenario_root = Path(args.checkpoint_scenarios)
        self.fixtures['K'] = scenarios(scenario_root, '--checkpoint-scenarios')
        inventory = hashlib.sha256()
        for path in sorted(scenario_root.glob('*.json')):
            inventory.update(path.name.encode() + b'\0' + path.read_bytes())
            self.identities[path] = sha(path)
        self.checkpoint_inventory = (scenario_root, inventory.hexdigest())
        if inventory.hexdigest() != '3dde58588f1fc4e4cace7248a540c87e55bbaeaf77b380554238b43567cb6e8f':
            raise InfrastructureError('--checkpoint-scenarios: frozen hash mismatch: inventory')
        self.fixtures['F'] = scenarios(Path(args.asof_scenarios), '--asof-scenarios')
        # r4's extractor independently validates both immutable base/overlay
        # chains. It composes in memory; no implementation generates answers.
        base = Path(args.asof_answers).resolve()
        extractor = base / 'extract_expected.py'
        self.pin(extractor, 'F-extractor', '--asof-answers')
        expected = base.parent / 'expected.json'
        self.pin(expected, 'F-expected', '--asof-answers')
        extraction = runpy.run_path(str(extractor))
        extraction['inventory']()
        self.answers = []
        for author in ('sol', 'sonnet'):
            composed, applied, changed = extraction['compose'](author)
            equal([747, 19, 2], [len(composed), applied, changed], 'r4 composed inventory')
            equal(json_file(expected), composed, 'r4 frozen composed ' + author)
            self.answers.append({(v['scenario'], v['key']): v for v in composed.values()})
        equal(self.answers[0], self.answers[1], 'frozen F answer-set agreement')
        equal(88, len(self.fixtures['F']), 'r4 scenario inventory')
        # Preserve evidence bytes, including both complete layer inventories.
        for path in base.parent.rglob('*'):
            if path.is_file():
                self.identities[path] = sha(path)

    def pin_digest(self, path, digest, argument):
        if not path.is_file():
            raise InfrastructureError(argument + ': missing ' + path.name)
        if sha(path) != digest:
            raise InfrastructureError(argument + ': frozen hash mismatch: ' + path.name)
        self.identities[path] = digest

    def pin(self, path, key, argument='frozen references'):
        self.pin_digest(path, HASHES[key], argument)

    def verify_unchanged(self):
        directory, expected = self.checkpoint_inventory
        inventory = hashlib.sha256()
        for path in sorted(directory.glob('*.json')):
            inventory.update(path.name.encode() + b'\0' + path.read_bytes())
        equal(expected, inventory.hexdigest(), 'checkpoint scenario inventory after execution')
        for path, digest in self.identities.items():
            self.pin_digest(path, digest, 'input identity after execution')

    def copy_tree(self, destination, readonly=False):
        destination.mkdir()
        for stage, name in MODULES.items():
            shutil.copyfile(self.paths[stage], destination / name)
            if readonly:
                (destination / name).chmod(0o444)
        return destination


class References:
    """One tree per interpreter; no candidate module is imported into the parent."""
    def __init__(self, directory, memoize_snapshots=False):
        self.memoize_snapshots = memoize_snapshots
        self.snapshot_cache = OrderedDict()
        self.snapshot_hits = self.snapshot_misses = 0
        self.answer_hits = self.answer_misses = 0
        directory = Path(directory).resolve()
        names = [Path(name).stem for name in MODULES.values()]
        if any(name in sys.modules for name in names):
            raise InfrastructureError('reference import tree already populated')
        sys.path.insert(0, str(directory))
        self.S, self.W, self.A, self.K, self.F = [
            importlib.import_module(Path(MODULES[stage]).stem) for stage in 'SWAKF']
        sys.path.pop(0)
        for module in (self.S, self.W, self.A, self.K, self.F):
            if Path(module.__file__).parent != directory:
                raise InfrastructureError('reference escaped its import tree')

    def clear(self, force=False):
        # K's three bounded lru_cache functions return immutable facts keyed by
        # complete raw bytes (plus W for prefix_valid). Retain those pure memo
        # entries only in warm mode. Cold qualification and every fault process
        # clear them, preserving fresh execution and exact per-request reach.
        for module in (self.S, self.W, self.A, self.K, self.F):
            if self.memoize_snapshots and module is self.K and not force:
                continue
            for value in vars(module).values():
                if callable(getattr(value, 'cache_clear', None)):
                    value.cache_clear()

    def snapshot(self, raw):
        """Memoize immutable F knowledge, after a fresh K read of EXACT bytes.

        F.accepted consumes only K's accepted prefix. F's constructor/answers
        otherwise use the complete K result. Both are in the key: a framing
        stop/diagnostic change cannot borrow an older context, nor can equal K
        summaries with different accepted record bytes. No request, selector,
        source name, window or candidate answer decides this expected cache.
        Cold mode and fault candidates construct every context afresh.
        """
        if not self.memoize_snapshots:
            return self.F.Snapshot(raw)
        k = self.K.read_bytes(raw)
        key = (raw[:k['prefix']['end']], dumps(k))
        context = self.snapshot_cache.get(key)
        if context is not None:
            self.snapshot_hits += 1
            self.snapshot_cache.move_to_end(key)
            return context
        self.snapshot_misses += 1
        context = self.F.Snapshot(raw, malformed=k)
        context._p0_answers = OrderedDict()
        context._p0_cache_owner = self
        self.snapshot_cache[key] = context
        if len(self.snapshot_cache) > 16:
            self.snapshot_cache.popitem(last=False)
        return context

    def stream_fixture(self, fixture):
        try:
            raw, close, errors = self.S.fixture_bytes(fixture)
        except self.S.Malformed:
            return None, self.S.invalid('MALFORMED_INPUT')
        return raw, self.S.validate_bytes(raw, close, errors)

    def derived_check(self, data, context, assertion):
        records, checkpoints, writer = derived.walk(data, context.k, self.K)
        equal(derived.portable(context.records), derived.portable(records), assertion + '.physical_records')
        for frame in checkpoints + [None]:
            if frame is None:
                model = context.finished
            elif frame['ordinal'] in context.models:
                model = context.models[frame['ordinal']]
            else:
                continue
            selection = derived.build(records, frame, writer)
            label = assertion + ('.finished' if frame is None else '.' + str(frame['ordinal']))
            equal(model['raw'].hex(), selection['raw'].hex(), label + '.derived_bytes')
            equal(sorted(model['process']), selection['process'], label + '.selected_ordinals')
            equal(list(model['writer']), list(selection['writer']), label + '.writer')
            independent = derived.evaluate(selection, self.S, self.W, self.A)
            for field in ('stream', 'waits', 'admission_reason'):
                equal(model[field], independent[field], label + '.' + field)
            expected = [entry['base'] for _, entry in sorted(model['prepared'].items())]
            equal(derived.portable(expected), derived.portable(independent['prepared']), label + '.A_preprocessing')


class Evaluator:
    """Input retention is byte-only; each answer is a fresh reference evaluation."""
    def __init__(self, references, buffer_bytes=None):
        self.r = references
        self.inputs = {}
        self.buffer_bytes = buffer_bytes

    def deliver(self, incoming, sizes):
        if self.buffer_bytes is None or sizes is None:
            return incoming
        # Candidate-only delivery staging. The 32-record buffer is smaller than
        # the 4096-record tie group. Spill byte-for-byte; never flush a partial
        # semantic group as if complete. The subsequent reference calculation
        # remains explicitly whole-buffer, outside any performance claim.
        pending = bytearray()
        offset = 0
        with tempfile.SpooledTemporaryFile(max_size=self.buffer_bytes, mode='w+b') as spool:
            for size in sizes:
                end = offset + size
                while offset < end:
                    take = min(end - offset, self.buffer_bytes - len(pending))
                    pending.extend(incoming[offset:offset + take])
                    offset += take
                    assert len(pending) <= self.buffer_bytes
                    if len(pending) == self.buffer_bytes:
                        spool.write(pending)
                        pending.clear()
            spool.write(pending)
            spool.seek(0)
            delivered = spool.read()
        assert delivered == incoming
        return delivered

    def evaluate(self, req):
        from .protocol import validate_request
        validate_request(req)
        self.r.clear()
        incoming = bytes.fromhex(req['input_hex'])
        original = incoming
        incoming = self.deliver(incoming, req['chunk_sizes'])
        source = req['source_id']
        key = (req['stage'], source)
        op = req['op']
        if op == 'reset':
            self.inputs[key] = b''
        elif op == 'close':
            self.inputs.pop(key, None)
        if op == 'append':
            if key not in self.inputs:
                raise InfrastructureError('append before reset')
            self.inputs[key] += incoming
            raw = self.inputs[key]
        elif op == 'project' and not incoming and key in self.inputs:
            raw = self.inputs[key]
        else:
            raw = incoming
        r, stage = self.r, req['stage']
        if stage in {'S', 'W', 'A'}:
            writer = req['writer']
            stream = r.S.validate_bytes(raw, writer['writer_close_status'], writer['writer_write_errors'])
            before = dumps(stream)
            waits, retained = r.W.reconstruct_with_stream(stream)
            assert retained is stream and dumps(stream) == before
            if stage == 'S':
                result = stream
            elif stage == 'W':
                result = waits
            else:
                wait_before = dumps(waits)
                result = accounting_batch(r, stream, waits, req['windows'], source)
                assert before == dumps(stream) and wait_before == dumps(waits)
        elif stage == 'K':
            result = r.K.read_bytes(raw)
        else:
            fixture = dict(id=source, windows=req['windows'], source_disposition=req['disposition'])
            context = r.snapshot(raw)
            result = asof_batch(r.F, context, fixture, req['selector'])
        assert incoming == original and source == req['source_id']
        return dict(id=req['id'], exec='OK', result=result,
                    checks=dict(input_unchanged=True, source_identity_preserved=True,
                                refusal_has_no_payload=True))


def selector_inventory(refs, data):
    """R02 selector enumeration needs physical byte facts, no W/A/F figures.

    This is asserted against Snapshot.selectors on every frozen snapshot.
    It uses the same pinned accepted-frame decoder as the cold reference.
    """
    k = refs.K.read_bytes(data)
    _, frames, records, final = refs.F.accepted(data, k)
    selectors = [f['ordinal'] for f in frames if f['kind'] == 2]
    if final is not None or any(r['fields']['kind'] == 78 and refs.K.locally_valid(r['raw']) for r in records):
        selectors.append('finished')
    return selectors or [None]


def accounting_batch(refs, stream, waits, windows, source):
    """Use unchanged A primitives once per exact input, not once per window.

    Preparation is window-independent under A R03. No reference function is
    patched or memoized, and these objects cannot escape this logical request.
    The complete answers are qualified against all 212 frozen A objects.
    """
    prepared = None
    wake = None
    result = {}
    for i, window in enumerate(windows):
        if stream['status'] != 'VALID' or not refs.A.valid_window(window):
            result[str(i)] = refs.A.evaluate(stream, waits, window, source, i)
            continue
        if prepared is None:
            stop = next(r['ts'] for r in stream['run']['records'] if r['kind'] == 78)
            by_key = {(lt['pid'], lt['lifetime_index']): lt for lt in waits['lifetimes']}
            prepared = [refs.A.prepare_lifetime(lt, by_key[(lt['pid'], lt['lifetime_index'])], stop)
                        for lt in stream['lifetimes']]
            wake = refs.A.wake_evidence(stream)
        result[str(i)] = dict(scenario=source, window_index=i, status='OK', reason=None,
                             missing_wake=dict(wake), lifetimes=[
                                 refs.A.query_lifetime(p, wake, window) for p in prepared])
    return result


def asof_batch(module, context, fixture, selector):
    """Project identical immutable F knowledge with its complete parameters.

    Envelopes/request ids are built afresh by Evaluator. This cache contains
    only F results, keyed by source, disposition, exact typed windows and the
    concrete ordered selector(s). Cold anchors/fault candidates have no cache.
    No result field is edited or dropped on either cache branch.
    """
    if type(selector) is list:
        selector = [context.current() if s == 'current' else s for s in selector]
    elif selector == 'current':
        selector = context.current()
    cache = getattr(context, '_p0_answers', None)
    if cache is None:
        return _asof_batch_uncached(module, context, fixture, selector)
    key = (fixture['id'], fixture.get('source_disposition', 'unknown'),
           dumps(fixture['windows']), dumps(selector))
    owner = context._p0_cache_owner
    if key in cache:
        owner.answer_hits += 1
        cache.move_to_end(key)
        return cache[key]
    owner.answer_misses += 1
    result = _asof_batch_uncached(module, context, fixture, selector)
    cache[key] = result
    if len(cache) > 8:
        cache.popitem(last=False)
    return result


def _asof_batch_uncached(module, context, fixture, selector):
    """The supplied F oracle projector consumes its already prepared model.

    Both F projectors are qualified against both 747-object frozen composed answer sets.
    This avoids repeatedly calling A.prepare inside the primary per-window
    projector. It neither changes a reference nor retains cross-request state.
    """
    if type(selector) is list:
        return dict(selections=[asof_batch(module, context, fixture, s) for s in selector])
    if selector == 'current':
        selector = context.current()
    return dict(observation=module.oracle_answer(context, fixture, 0, selector),
                figures=[module.oracle_answer(context, fixture, 0, selector, i)
                         for i in range(len(fixture['windows']))])
