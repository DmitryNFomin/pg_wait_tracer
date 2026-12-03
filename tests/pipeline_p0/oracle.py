"""Frozen stateless references, anchor qualification, and import-tree isolation."""

import hashlib
import importlib
import json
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
    'F': '8c1662534d50774f7b3c3eb1581c870d53783027017ae24f4e98f0374ddd7f48',
    'S-expected': '4ccb59f1bb88f0c0457f35e179d4f16579ade064391a8cf883ed27873dee5c53',
    'W-expected': '1f8291efff8c1dadee6f1d1d281371bc9c4b420ac1e493617b7f2ed7c5beca26',
    'A-expected': 'a40db10ee6d0277510f20789d79a262b32ca60f156a5b86e8e5f7f338333d820',
    'stream-shim': '5e1b2b04c09b744c44fb5977f99a2c42a732b7fc1f5b66505fe67f23365f957f',
    'waits-shim': '639cd44c0794d46d37a9a4d4d5816925fa97753a061944bfaedb8c9de119fc71',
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
            self.pin(f / filename, stage, '--asof-reference')
        self.paths['F'] = f / 'asof.py'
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
        self.answers = []
        base = Path(args.asof_answers)
        for author in ('sol', 'sonnet'):
            names = [base / ('answers-' + author), base / author]
            choices = [p for p in names if p.is_dir()]
            if len(choices) != 1:
                raise InfrastructureError('--asof-answers: missing or ambiguous ' + author + ' answer set')
            directory = choices[0]
            manifest = directory / 'MANIFEST.tsv'
            self.pin(manifest, author + '-manifest', '--asof-answers')
            rows = manifest.read_text().splitlines()
            columns = rows[0].split('\t')
            if columns not in (['path', 'sha256', 'writer', 'revision', 'role'],
                               ['kind', 'path', 'sha256', 'bytes', 'note']):
                raise InfrastructureError('--asof-answers: malformed manifest')
            answer_paths = set()
            records = {}
            seen = set()
            for line in rows[1:]:
                fields = line.split('\t')
                if len(fields) != 5 or fields[0] in seen:
                    raise InfrastructureError('--asof-answers: duplicate/malformed manifest row')
                row = dict(zip(columns, fields))
                name, digest = row['path'], row['sha256']
                seen.add(name)
                if name.startswith(('answers/', 'observations/')):
                    path = directory / name
                    self.pin_digest(path, digest, '--asof-answers')
                    answer_paths.add(path)
                    for item in path.read_text().splitlines():
                        value = loads(item)
                        token = (value['scenario'], value['key'])
                        if token in records:
                            raise InfrastructureError('--asof-answers: duplicate answer key')
                        records[token] = value
                elif name.startswith('scenarios/'):
                    self.pin_digest(Path(args.asof_scenarios) / Path(name).name,
                                    digest, '--asof-scenarios')
            actual_paths = set(directory.glob('answers/*')) | set(directory.glob('observations/*'))
            if actual_paths != answer_paths or len(answer_paths) != 166 or len(records) != 655:
                raise InfrastructureError('--asof-answers: incomplete answer inventory')
            self.answers.append(records)
        equal(self.answers[0], self.answers[1], 'frozen F answer-set agreement')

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
    def __init__(self, directory):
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

    def clear(self):
        # All reference caches memoize pure functions. Clear before each logical
        # evaluation; no prior cut, model, assignment, answer or candidate enters.
        for module in (self.S, self.W, self.A, self.K, self.F):
            for value in vars(module).values():
                if callable(getattr(value, 'cache_clear', None)):
                    value.cache_clear()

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
            context = r.F.Snapshot(raw)
            result = asof_batch(r.F, context, fixture, req['selector'])
        assert incoming == original and source == req['source_id']
        return dict(id=req['id'], exec='OK', result=result,
                    checks=dict(input_unchanged=True, source_identity_preserved=True,
                                refusal_has_no_payload=True))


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
    """The supplied F oracle projector consumes its already prepared model.

    Both F projectors are qualified against both 655-object frozen answer sets.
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
