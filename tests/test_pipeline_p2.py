#!/usr/bin/env python3
"""P2 round 2b: complete W objects, deterministic work and reached mutants.

Exit 0 satisfied, 1 assertion/survivor, 2 build/import/crash/protocol error.
Builds and mutation copies are temporary and outside the checkout.
"""
import argparse
import copy
from concurrent.futures import ThreadPoolExecutor
import hashlib
import multiprocessing
import importlib.util
import itertools
import json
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
CONTRACT = ROOT / 'contracts/pure-waits-v1'
MAX = 2**64-1


class Infrastructure(RuntimeError):
    pass


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


CASES = module(ROOT / 'tests/pipeline_p2/cases.py', 'pipeline_p2_cases')
WIRE = module(ROOT / 'tests/pure_stream/cases.py', 'pipeline_p2_wire')


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def oracle_modules():
    stream = module(ROOT / 'contracts/pure-stream-v1/reference/validate.py', 'p2_stream_reference')
    old = sys.modules.get('stream_validate')
    sys.modules['stream_validate'] = stream
    try:
        waits = module(CONTRACT / 'reference/waits.py', 'p2_waits_reference')
    finally:
        if old is None:
            del sys.modules['stream_validate']
        else:
            sys.modules['stream_validate'] = old
    return stream, waits


def reference(fixture, stream, waits):
    try:
        upstream = stream.validate_bytes(*stream.fixture_bytes(fixture))
    except stream.Malformed:
        upstream = stream.invalid('MALFORMED_INPUT')
    saved = canonical(upstream)
    answer, retained = waits.reconstruct_with_stream(upstream)
    require(retained is upstream and canonical(upstream) == saved, 'reference identity/nonmutation')
    return upstream, answer


def sources(directory):
    directory.mkdir()
    for file in ('src/core/pure_stream.c', 'src/core/pure_stream.h', 'src/core/pure_waits.c',
                 'src/core/pure_waits.h', 'tests/pipeline_p2/adapter.c', 'tests/pipeline_p2/driver.c'):
        shutil.copyfile(ROOT / file, directory / Path(file).name)


def build(directory, *, scale=False, plain=False):
    (directory / "work_counter.h").write_text(
        "#include <stdint.h>\nvoid pgwt_p2_work(uint64_t);\n"
        "#define PGWT_WAITS_WORK(n) pgwt_p2_work(n)\n")
    command = (shlex.split(os.environ.get('CC') or 'cc') +
               ['-std=c11', '-O2' if scale else '-O1', '-g', '-Wall', '-Wextra', '-Werror'] +
               ([] if scale or plain else shlex.split(os.environ.get('CFLAGS', ''))) +
               ['-include', str(directory / 'work_counter.h'), '-I' + str(directory), str(directory / 'driver.c'), str(directory / 'pure_stream.c'),
                str(directory / 'pure_waits.c'), '-o', str(directory / 'driver')])
    result = subprocess.run(command, capture_output=True, text=True, timeout=HANG_TIMEOUT)
    if result.returncode:
        raise Infrastructure('BUILD_ERROR (not a kill): ' + result.stdout + result.stderr)
    return directory / 'driver'


def run_iter(binary, fixtures, *, limit=1073741824, fail_at=MAX, sink_at=MAX, cursor_at=MAX,
        batch=7, alloc_code=2, callback_code=5, validate_checks=True, direct_resource=False):
    # File-backed requests and replies allow a whole corpus in one driver call
    # without keeping all expanded fixtures/observations in Python memory.
    with tempfile.TemporaryFile() as request:
        slots = []
        for fixture in fixtures:
            saved = canonical(fixture)
            try:
                data, close, errors = WIRE.encode(fixture)
            except WIRE.Malformed as error:
                require(canonical(fixture) == saved, 'logical adapter nonmutation')
                slots.append(dict(exec='OK', result=dict(error.answer),
                                  checks=dict(input_unchanged=True, source_identity_preserved=True,
                                              refusal_has_no_payload=True), used=0, peak=0,
                                  allocations=0, emits=0, mutant_reached=False, work=0))
                continue
            slots.append(None)
            request.write(struct.pack('<BB9Q', ('OK', 'ERROR', 'UNKNOWN').index(close),
                                      errors is not None, errors or 0, len(data), limit, fail_at,
                                      sink_at, cursor_at, batch, alloc_code, callback_code))
            request.write(data)
        yield from execute_request(binary, request, slots, validate_checks=validate_checks,
                                   direct_resource=direct_resource)


def execute_request(binary, request, slots, *, validate_checks=True, direct_resource=False):
    with tempfile.TemporaryFile() as output:
        request.seek(0)
        result = subprocess.run([str(binary)] + (['--direct-resource'] if direct_resource else []), stdin=request, stdout=output, stderr=subprocess.PIPE,
                                timeout=HANG_TIMEOUT, cwd=binary.parent)
        if result.returncode:
            raise Infrastructure(f'CRASH/PROTOCOL exit={result.returncode} (not a kill): ' +
                                 result.stderr.decode(errors='replace'))
        stderr = result.stderr.decode(errors='replace')
        if any(not line.startswith('RESOURCE_LIMIT limit=') for line in stderr.splitlines()):
            raise Infrastructure('unexpected driver stderr: ' + stderr)
        output.seek(0)
        for logical in slots:
            try:
                answer = logical if logical is not None else json.loads(output.readline())
            except (ValueError, UnicodeError) as error:
                raise Infrastructure('MALFORMED_OUTPUT') from error
            if set(answer) != {'exec', 'result', 'checks', 'used', 'peak', 'allocations', 'emits', 'mutant_reached', 'work'}:
                raise Infrastructure('MALFORMED_OUTPUT envelope keys')
            if validate_checks and canonical(answer['checks']) != canonical(dict(
                    input_unchanged=True, source_identity_preserved=True, refusal_has_no_payload=True)):
                raise AssertionError('IDENTITY/nonmutation/refusal checks: ' + canonical(answer))
            require(answer['used'] == 0, 'leaked caller-accounted allocation')
            require(answer['exec'] == 'OK' or answer['result'] is None, 'partial output on failure')
            if answer['exec'] == 'LIMIT':
                require('RESOURCE_LIMIT limit=' in stderr, 'missing loud resource refusal')
            yield answer
        if output.read(1):
            raise Infrastructure('MALFORMED_OUTPUT extra response')


def run(binary, fixtures, **controls):
    return list(run_iter(binary, fixtures, **controls))


def load(stream, waits, scenario_dir=None):
    expected = json.loads((CONTRACT / 'expected.json').read_text())
    fixtures = {p.stem: json.loads(p.read_text()) for p in sorted((scenario_dir if scenario_dir is not None else CONTRACT / 'scenarios').glob('*.json'))}
    require(len(fixtures) == 95 and fixtures.keys() == expected.keys(), 'empty corpus rejected: mismatched frozen corpus')
    for name, fixture in fixtures.items():
        _, answer = reference(fixture, stream, waits)
        require(canonical(answer) == canonical(expected[name]),
                'STOP frozen/reference disagreement input=' + canonical(fixture) + ' expected=' +
                canonical(expected[name]) + ' reference=' + canonical(answer))
    return fixtures, expected


def frozen(binary, fixtures, expected):
    actual = run(binary, list(fixtures.values()))
    for name, answer in zip(fixtures, actual):
        require(answer['exec'] == 'OK' and canonical(answer['result']) == canonical(expected[name]),
                f'WAITS {name} input={canonical(fixtures[name])} expected={canonical(expected[name])} actual={canonical(answer)}')
    print('WAITS expected=95/95 reference=95/95', flush=True)
    return dict(zip(fixtures, actual))


def differential(binary, seed, total, stream, waits, work=None):
    valid, invalid = CASES.generated(seed, total)
    require(len(valid) == 4096 and len(invalid) == 512, 'empty/incomplete generation')
    corpus = Corpus(work / 'differential')
    inputs = (corpus.directory / 'inputs.jsonl').open('w')
    answers_file = (corpus.directory / 'answers.jsonl').open('w')
    seen = set()
    coverage = [0]*8
    for start in range(0, 4608, 128):
        group = [f for _, f in valid[start:min(start+128, 4096)]] if start < 4096 else invalid[start-4096:start-4096+128]
        references = [reference(fixture, stream, waits) for fixture in group]
        for fixture, (_, wanted) in zip(group, references):
            encoded = canonical(wanted) + '\n'
            inputs.write(canonical(fixture) + '\n')
            answers_file.write(encoded)
            corpus.digest.update(encoded.encode())
            corpus.count += 1
        for batch in (1, 7, 64):
            answers = run(binary, group, batch=batch)
            for i, (fixture, answer) in enumerate(zip(group, answers)):
                upstream, expected = references[i]
                wanted = 'VALID' if start < 4096 else 'INVALID'
                if upstream['status'] != wanted:
                    raise Infrastructure(f'generator category admission {start+i}: {canonical(fixture)} {canonical(upstream)}')
                require(answer['exec'] == 'OK' and canonical(answer['result']) == canonical(expected),
                        f'DIFFERENTIAL[{start+i}] input={canonical(fixture)} expected={canonical(expected)} actual={canonical(answer)}')
                if batch == 1:
                    key = WIRE.encode(fixture)
                    require(key not in seen, 'duplicate generated byte history')
                    seen.add(key)
                    if start < 4096:
                        coverage[valid[start+i][0]] += 1
    require(coverage == [512]*8, 'missing semantic category coverage')
    print('COVERAGE ' + ' '.join(f'class{i+1}={n}' for i, n in enumerate(coverage)), flush=True)
    inputs.close()
    answers_file.close()
    print('DIFFERENTIAL valid=4096 invalid=512 differences=0', flush=True)
    return corpus


def randomized_coverage(upstream, answer, waits, counters):
    for lifetime, result in zip(upstream['lifetimes'], answer['lifetimes']):
        rows = lifetime['observations']
        by_sequence = {r['seq']: r for r in rows if r['seq']}
        observations = result['observations']
        observation_ids = {o['id'] for o in observations}
        counters['episode_joins'] += sum(o['episode'] != o['id'] for o in observations)
        counters['continuation_triples'] += sum(
            by_sequence.get(o['id'], {}).get('kind') == 66 and
            {'retry', 'latch_completion'} <= set(o['notes']) and
            {o['id']+1, o['id']+2} <= set(o['source_seqs']) and
            not ({o['id']+1, o['id']+2} & observation_ids)
            for o in observations)
        counters['ambiguous_failure_groups'] += sum('ambiguous_entry_failure' in o['notes'] for o in observations)
        counters['ownership_conflicts'] += sum(bool({'call_overlap', 'store_call_overlap'} & set(o['notes']))
                                               for o in observations)
        stores = sorted((r for r in rows if r['kind'] == 1), key=lambda r: (r['ts'], r['seq']))
        if not stores:
            continue
        first = stores[0]
        reads = [(t, r) for t, r in waits.word_reads(rows)
                 if t < first['ts'] and (not r['seq'] or r['seq'] < first['seq'])]
        if not reads or not first['val']:
            continue
        latest = max(t for t, _ in reads)
        anchors = [r for t, r in reads if t == latest]
        words = {r['val'] for r in anchors}
        if len(words) != 1 or first['val'] in words:
            continue
        fragment = next((o for o in observations if o['id'] == first['seq'] and
                         o['timing_source'] == 'store_probe'), None)
        if fragment is None:
            continue
        if fragment['start'] == first['ts']:
            # Count only a first store that actually becomes an anchored fragment.
            if not any(o['id'] == first['seq'] and o['timing_source'] == 'store_probe'
                       and o['start'] == first['ts'] for o in observations):
                continue
            for r in anchors:
                label = str(r['kind'])
                if r['kind'] in (20, 22):
                    label += '_exit' if r['flags'] & 128 else '_entry'
                key = 'anchor_' + label
                if key in counters:
                    counters[key] += 1
        elif fragment['start'] is None and 'first_store_start_unknown' in fragment['notes']:
            # Result-conditioned, uniquely attributable refusal: competing
            # causes do not inflate any single-cause coverage counter.
            causes = set()
            for r in rows:
                if latest <= r['ts'] <= first['ts']:
                    if r['kind'] == 60 and 1 <= waits.hook(r) <= 5:
                        causes.add('reject_hook' + str(waits.hook(r)))
                    if r['kind'] in waits.CALL_KINDS:
                        causes.update('reject_flag' + str(flag) for flag in (128, 256, 512)
                                      if r['flags'] & flag)
                    if r['kind'] == 67:
                        causes.add('reject_kind67')
                if r['kind'] in (61, 68) and r['ts'] <= first['ts'] and r['end'] >= latest:
                    causes.add('reject_kind' + str(r['kind']))
            if len(causes) == 1:
                counters[next(iter(causes))] += 1


def hostile_coverage(upstream, answer, counters):
    for lifetime, result in zip(upstream['lifetimes'], answer['lifetimes']):
        rows, observations = lifetime['observations'], result['observations']
        by_sequence = {r['seq']: r for r in rows if r['seq']}
        calls = [o for o in observations if o['timing_source'] == 'kernel_call']
        # Relations count only when reconstruction actually retains/qualifies
        # the evidence: generator mode labels never contribute to coverage.
        counters['deep_overlap'] += sum('call_overlap' in o['notes'] and
                                        len(o['source_seqs']) >= 8 for o in calls)
        counters['ambiguous_groups'] += sum('ambiguous_entry_failure' in o['notes']
                                            for o in observations)
        closures = [o for o in observations if o['timing_source'] == 'store_probe' and
                    o['end_status'] == 'unobserved' and
                    {'store_coverage_lost', 'address_coverage_lost'} & set(o['notes'])]
        counters['old_loss_closures'] += sum(
            any(set(o['source_seqs']) <= set(c['source_seqs']) and c['id']-o['id'] >= 16
                for c in calls) for o in closures)
        store_sources = [set(o['source_seqs']) for o in observations if o['timing_source'] == 'store_probe']
        counters['shared_provenance'] += sum(
            len(s) >= 32 and sum(s <= set(c['source_seqs']) for c in calls) >= 2 for s in store_sources)
        counters['long_sources'] += sum(len(o['source_seqs']) >= 1024 for o in observations)
        n = len(rows)
        # S result multiplicity, retained source IDs, and compared complete W
        # objects certify these boundaries; input length predicates do not.
        if observations and all(o['id'] in by_sequence for o in observations):
            for delta, label in ((-1, 'capacity_minus'), (0, 'capacity_exact'), (1, 'capacity_plus')):
                base = n-delta
                counters[label] += base >= 8 and base & (base-1) == 0
        stamps = {}
        for r in rows:
            stamp = r['end'] if r['kind'] in (20, 22, 53, 54, 61, 62, 63, 66, 68) else r['ts']
            stamps[stamp] = stamps.get(stamp, 0)+1
        counters['thousands_tied'] += bool(observations and max(stamps.values(), default=0) >= 2048)


def reference_worker_init():
    global WORKER_STREAM, WORKER_WAITS
    WORKER_STREAM, WORKER_WAITS = oracle_modules()


def reference_worker(task):
    fixture, coverage = task
    started = time.monotonic()
    upstream, answer = reference(fixture, WORKER_STREAM, WORKER_WAITS)
    seconds = time.monotonic()-started
    if upstream['status'] != 'VALID':
        raise Infrastructure('generator admission: ' + canonical(upstream) + ' input=' + canonical(fixture))
    counters = coverage.copy()
    if 'deep_overlap' in counters:
        hostile_coverage(upstream, answer, counters)
    elif counters:
        randomized_coverage(upstream, answer, WORKER_WAITS, counters)
    return canonical(answer), counters, seconds


class Corpus:
    """Immutable input/reference bytes, in serial order regardless of workers."""
    def __init__(self, directory):
        self.directory = directory
        directory.mkdir(parents=True)
        self.count = 0
        self.max_reference_seconds = 0.0
        self.digest = hashlib.sha256()

    def fixtures(self):
        with (self.directory / 'inputs.jsonl').open() as source:
            for line in source:
                yield json.loads(line)

    def answers(self):
        with (self.directory / 'answers.jsonl').open() as source:
            yield from (line.rstrip('\n') for line in source)

    def prepare(self, fixtures, counters):
        started = time.monotonic()
        with (self.directory / 'inputs.jsonl').open('w') as inputs, \
             (self.directory / 'answers.jsonl').open('w') as answers, \
             (self.directory / 'requests.bin').open('wb') as requests:
            def tasks():
                for fixture in fixtures:
                    inputs.write(canonical(fixture) + '\n')
                    data, close, errors = WIRE.encode(fixture)
                    requests.write(struct.pack('<BB9Q', ('OK', 'ERROR', 'UNKNOWN').index(close),
                                               errors is not None, errors or 0, len(data), 1073741824,
                                               MAX, MAX, MAX, 7, 2, 5))
                    requests.write(data)
                    yield fixture, dict.fromkeys(counters, 0)
            # imap preserves input order; no worker-dependent hashes or output.
            with multiprocessing.get_context('spawn').Pool(4, initializer=reference_worker_init) as pool:
                for answer, measured, seconds in pool.imap(reference_worker, tasks(), chunksize=8):
                    answers.write(answer + '\n')
                    self.digest.update((answer + '\n').encode())
                    self.count += 1
                    self.max_reference_seconds = max(self.max_reference_seconds, seconds)
                    for key, value in measured.items():
                        counters[key] += value
        print(f'CORPUS_REFERENCE class={self.directory.name} cases={self.count} seconds={time.monotonic()-started:.3f} load_average={os.getloadavg()}', flush=True)
        return self

    def compare(self, binary, batch):
        started = time.monotonic()
        with (self.directory / 'requests.bin').open('r+b') as request:
            # Only cursor controls change; source bytes and their order remain
            # identical across all three calls. Avoid re-encoding millions of
            # records for each batch size.
            offset = 0
            for _ in range(self.count):
                request.seek(offset)
                header = request.read(74)
                require(len(header) == 74, 'cached request truncated')
                length = struct.unpack_from('<Q', header, 10)[0]
                request.seek(offset+50)
                request.write(struct.pack('<Q', batch))
                offset += 74+length
            actual = execute_request(binary, request, [None]*self.count)
            for i, (wanted, answer) in enumerate(zip(self.answers(), actual)):
                if answer['exec'] != 'OK' or canonical(answer['result']) != wanted:
                    raise AssertionError(f'{self.directory.name}[{i}] batch={batch} expected={wanted} actual={canonical(answer)}')
            # Exhaust the protocol generator to check surplus replies as well.
            require(next(actual, None) is None, 'extra corpus result')
        print(f'CORPUS_CANDIDATE class={self.directory.name} batch={batch} seconds={time.monotonic()-started:.3f} load_average={os.getloadavg()}', flush=True)


def randomized(binary, stream, waits, work=None, plain=None, count=8192):
    generator = CASES.RandomizedLifetimes()
    counters = dict.fromkeys(('episode_joins', 'continuation_triples',
                              'ambiguous_failure_groups', 'ownership_conflicts') +
                             tuple('anchor_' + k for k in generator.anchors) +
                             tuple('reject_' + k for k in generator.rejections), 0)
    print(f'RANDOMIZED seed={CASES.RANDOM_SEED}', flush=True)
    corpus = Corpus(work / 'randomized').prepare((generator.stream(i) for i in range(count)), counters)
    for batch in (1, 7, 64):
        corpus.compare(binary if batch == 7 else plain, batch)
    require(count >= 8192 and all(counters.values()), 'random coverage missing: ' + canonical(counters))
    print(f'RANDOMIZED valid={count} differences=0 sha256={corpus.digest.hexdigest()}', flush=True)
    print('RANDOMIZED_COVERAGE ' + ' '.join(f'{key}={value}' for key, value in counters.items()), flush=True)
    return corpus


def hostile(binary, plain, work, count=8192):
    generator = CASES.HostileRelations()
    counters = dict.fromkeys(('deep_overlap', 'ambiguous_groups', 'old_loss_closures',
                              'shared_provenance', 'long_sources', 'capacity_minus',
                              'capacity_exact', 'capacity_plus', 'thousands_tied'), 0)
    corpus = Corpus(work / 'hostile').prepare((generator.stream(i) for i in range(count)), counters)
    for batch in (1, 7, 64):
        corpus.compare(binary if batch == 7 else plain, batch)
    require(count == 8192 and all(counters.values()), 'HOSTILE coverage missing: ' + canonical(counters))
    print(f'HOSTILE cases={count} differences=0 seed={CASES.HOSTILE_SEED} '
          f'sha256={corpus.digest.hexdigest()} reference_max_seconds={corpus.max_reference_seconds:.6f} load_average={os.getloadavg()} ' +
          ' '.join(f'{key}={value}' for key, value in counters.items()), flush=True)
    # Three distinct non-linear shapes: overlap, old closures, shared sources.
    for serial in (0, 2, 3):
        fixture = generator.stream(serial)
        baseline = run(binary, [fixture], direct_resource=True)[0]
        peak = baseline['peak']
        require(baseline['exec'] == 'OK' and baseline['emits'] > 0, 'HOSTILE resource baseline')
        fit = run(binary, [fixture], limit=peak, direct_resource=True)[0]
        under = run(binary, [fixture], limit=peak-1, direct_resource=True)[0]
        require(fit['exec'] == 'OK' and under['exec'] == 'LIMIT' and
                under['result'] is None and under['emits'] == under['used'] == 0,
                'HOSTILE allowance must refuse before any emit: ' + canonical(under))
        print(f'HOSTILE_RESOURCE shape={serial} exact_fit={peak} one_under=LIMIT emits=0 held=0', flush=True)
    return corpus


def extra_mutants(work, binary, stream, waits, corpora):
    definitions = module(ROOT / 'tests/pipeline_p2/mutants.py', 'pipeline_p2_extras').EXTRA_MUTANTS
    require({d['name'] for d in definitions} == {f'X{i:02}' for i in range(1, 6)} and len(definitions) == 5,
            'extra mutant inventory incomplete')
    print('EXTRA_MUTANT_CORPUS_UNION ' + ' '.join(f'{c.directory.name}={c.count}' for c in corpora), flush=True)
    def evaluate(definition):
        candidate = mutate(work / definition['name'], definition)
        # Search the same union of oracle-qualified corpora. Stop at the first
        # reached intended difference; no repeated oracle evaluation or clean
        # run is needed. Corpus order and witnesses are independent of workers.
        for corpus in corpora:
            pairs = zip(corpus.fixtures(), corpus.answers())
            while True:
                group = list(itertools.islice(pairs, 32))
                if not group:
                    break
                actual = run(candidate, [f for f, _ in group])
                for (fixture, expected), changed in zip(group, actual):
                    if changed['exec'] != 'OK':
                        raise Infrastructure(definition['name'] + ' unrelated rejection (not a kill)')
                    if canonical(changed['result']) == expected:
                        continue
                    if not changed['mutant_reached']:
                        raise Infrastructure(definition['name'] + ' UNREACHED (not a kill)')
                    wanted = json.loads(expected)
                    if canonical(field_projection(changed['result'], definition['field'])) == \
                       canonical(field_projection(wanted, definition['field'])):
                        raise Infrastructure(definition['name'] + ' unrelated difference (not a kill)')
                    return f"{definition['name']} KILLED witness={fixture['id']} assertion={definition['field']}"
        raise AssertionError(definition['name'] + ' SURVIVED corpus union')
    with ThreadPoolExecutor(max_workers=4) as pool:
        for message in pool.map(evaluate, definitions):
            print(message, flush=True)
    print('EXTRA_MUTANTS killed=5 survived=0 invalid=0', flush=True)
    return len(definitions)


WORK_CONSTANTS = {"calls": 20, "store_reads": 18, "indexed_conflicts": 64}


def work_bounds(shape, samples):
    require(all(n > 0 and w > 0 for n, w in samples), "WORK missing instrumentation")
    for (n, a), (m, b) in zip(samples, samples[1:3]):
        require(m == 2*n and 10*b <= 22*a, f"WORK growth {shape} {n}->{m}: {a}->{b}")
    n, w = samples[-1]
    require(w <= WORK_CONSTANTS[shape]*n, f"WORK constant {shape}: {w}/{n}")


def scale_test(work, stream, waits, *, timing=False, quadratic=False, regression=None):
    directory = work / 'scale'
    sources(directory)
    if quadratic:
        path = directory / 'pure_waits.c'
        text = path.read_text()
        anchor = '        w->note_count=0;source_insert(access,i);'
        require(text.count(anchor) == 1, 'quadratic control anchor')
        path.write_text(text.replace(anchor,
            '        for (size_t q=0;q<entry_count(access);++q) { PGWT_WAITS_WORK(1);entry current=entry_read(access,q);entry_write(access,q,&current); }\n' + anchor))
    if regression:
        edits = {
            'interval-pruning': ('    if (interval_maximum(v,mid)<=a) return false;',
                                 '    (void)interval_maximum(v,mid); /* deliberately visit expired subtrees */'),
            'failure-lower-bound': ('size_t begin=lower_stamp(a,WAIT_FAILURES,stamp);',
                                    'size_t begin=0;'),
        }
        before, after = edits[regression]
        path = directory / 'pure_waits.c'
        text = path.read_text()
        if text.count(before) != 1:
            raise Infrastructure('BAD_ANCHOR ' + regression)
        path.write_text(text.replace(before, after, 1))
    binary = build(directory, scale=True)
    shapes = ('indexed_conflicts',) if regression else ('calls', 'store_reads', 'indexed_conflicts')
    for shape in shapes:
        samples = []
        counts = (1000, 2000, 4000) if quadratic else (100000, 200000, 400000, 1000000)
        for count in counts:
            started = time.monotonic()
            result = subprocess.run([str(binary), '--scale', shape, str(count)] +
                                    ([] if quadratic else [str(WORK_CONSTANTS[shape]*count)]), capture_output=True,
                                    text=True, timeout=HANG_TIMEOUT, cwd=directory)
            seconds = time.monotonic()-started
            if result.returncode == 1 and 'WORK_LIMIT' in result.stderr:
                raise AssertionError(f'WORK constant {shape}: ' + result.stderr.strip())
            if result.returncode or result.stderr:
                raise Infrastructure(f'SCALE exit={result.returncode} {result.stderr} {result.stdout}')
            stats = json.loads(result.stdout)
            require(0 < stats['charged_bytes'] < 1073741824, 'SCALE allowance exceeded')
            samples.append((count, stats["work"]))
            print(f"SCALE shape={shape} records={count} seconds={seconds:.6f} charged_bytes={stats['charged_bytes']} work={stats['work']} load_average={os.getloadavg()}", flush=True)
        work_bounds(shape, samples)
        print(f'WORK shape={shape} ratios={samples[1][1]/samples[0][1]:.6f},{samples[2][1]/samples[1][1]:.6f} '
              f'per_record={samples[-1][1]/samples[-1][0]:.6f} constant={WORK_CONSTANTS[shape]} PASS', flush=True)
        reference_count = 100000 if timing else 3000
        print(f'SCALE reference shape={shape} records={reference_count} started', flush=True)
        fixture = CASES.scale_fixture(shape, reference_count)
        upstream, expected = reference(fixture, stream, waits)
        require(upstream['status'] == 'VALID', 'SCALE reference admission')
        result = subprocess.run([str(binary), '--scale', shape, str(reference_count), '--objects'], capture_output=True,
                                text=True, timeout=HANG_TIMEOUT, cwd=directory)
        if result.returncode or result.stderr:
            raise Infrastructure('SCALE object driver failure: ' + result.stderr)
        require(canonical(json.loads(result.stdout)) == canonical(expected), 'SCALE complete reference difference ' + shape)
        print(f'SCALE reference shape={shape} records={reference_count} differences=0', flush=True)
    print('SCALE PASS', flush=True)


def resources(binary, fixtures):
    api = subprocess.run([str(binary), '--api-test'], capture_output=True, text=True, timeout=HANG_TIMEOUT, cwd=binary.parent)
    require(api.returncode == 0 and api.stdout == 'API PASS\n' and not api.stderr,
            'API sentinel/refusal argument check: ' + api.stdout + api.stderr)
    fixture = max(fixtures.values(), key=lambda f: len(f['records']))
    baseline = run(binary, [fixture])[0]
    require(baseline['exec'] == 'OK' and baseline['emits'] > 1, 'resource witness not reached')
    peak = baseline['peak']
    require(run(binary, [fixture], limit=peak)[0]['exec'] == 'OK', 'exact-fit allowance')
    require(run(binary, [fixture], limit=peak-1)[0]['exec'] == 'LIMIT', 'one-byte-under allowance')
    for code, name in ((1, 'LIMIT'), (2, 'OOM')):
        for index in range(baseline['allocations']):
            answer = run(binary, [fixture], fail_at=index, alloc_code=code)[0]
            require(answer['exec'] == name, f'allocation injection {index}: {canonical(answer)}')
    for index in range(baseline['emits']):
        for code, name in ((3, 'IO'), (5, 'CANCELLED')):
            answer = run(binary, [fixture], sink_at=index, callback_code=code)[0]
            require(answer['exec'] == name, 'sink failure code/cleanup')
    # Includes rewind, every next and exact EOF, over the longest lifetime.
    stream, waits = oracle_modules()
    upstream, _ = reference(fixture, stream, waits)
    cursor_calls = sum(len(l['observations']) + 2 for l in upstream['lifetimes'])
    for index in range(cursor_calls):
        answer = run(binary, [fixture], cursor_at=index, callback_code=3)[0]
        require(answer['exec'] == 'IO', 'cursor failure code/cleanup')
    print(f'RESOURCE allocations={baseline["allocations"]} sinks={baseline["emits"]} cursors={cursor_calls} exact_fit={peak}', flush=True)
    print('RESOURCE PASS', flush=True)


def field_projection(answer, field):
    if field == 'schema':
        return sorted(answer)
    if field in ('status', 'reason'):
        return answer.get(field)
    if field == 'lifetimes':
        return answer.get('lifetimes')
    if field == 'exit_stamp':
        return [(l['pid'], l['lifetime_index'], l['exit_stamp']) for l in answer['lifetimes']]
    return [[(o['id'], o[field]) for o in l['observations']] for l in answer['lifetimes']]


def mutate(directory, definition):
    sources(directory)
    # Instrumented candidate translation units only. No baseline/reference
    # instrumentation can manufacture the reached flag.
    for filename in ('pure_waits.c', 'adapter.c'):
        path = directory / filename
        path.write_text('void pgwt_p2_mutant_reached(void);\n' + path.read_text())
    path = directory / definition['filename']
    text = path.read_text()
    before, after = definition['before'], definition['after']
    pairs = zip(before, after) if isinstance(before, list) else [(before, after)]
    for anchor, replacement in pairs:
        if text.count(anchor) != 1:
            raise Infrastructure(f'{definition["name"]} BAD_ANCHOR count={text.count(anchor)}')
        text = text.replace(anchor, replacement, 1)
    path.write_text(text)
    for filename, anchor, replacement in definition.get('patches', []):
        path = directory / filename
        text = path.read_text()
        if text.count(anchor) != 1:
            raise Infrastructure(f'{definition["name"]} BAD_ANCHOR count={text.count(anchor)}')
        path.write_text(text.replace(anchor, replacement, 1))
    return build(directory, plain=True)


def mutant_run(work, definitions, fixtures, expected, baseline, stream, waits):
    def evaluate(definition):
        name = definition['name']
        witnesses = [n for n in fixtures if (n == definition['witness'] if isinstance(definition['witness'], str)
                                           else n.split('-')[0].isdigit() and int(n.split('-')[0]) == definition['witness'])]
        if len(witnesses) != 1:
            raise Infrastructure(name + ' missing/duplicate witness')
        witness = witnesses[0]
        fixture = fixtures[witness]
        upstream, _ = reference(fixture, stream, waits)
        if upstream['status'] != ('INVALID' if definition.get('invalid_witness') else 'VALID') or baseline[witness]['exec'] != 'OK':
            raise Infrastructure(name + ' witness not S-VALID/reached by baseline')
        require(canonical(baseline[witness]['result']) == canonical(expected[witness]),
                name + ' baseline witness failure')
        binary = mutate(work / name, definition)
        assertion = definition['field']
        interface = assertion in ('identity', 'nonmutation')
        actual = run(binary, [fixture], validate_checks=not interface)[0]
        if actual['exec'] != 'OK':
            raise Infrastructure(f'{name} unrelated execution rejection (not a kill): {canonical(actual)}')
        if actual['mutant_reached'] is not True:
            raise Infrastructure(f'{name} UNREACHED (not a kill) witness={witness}')
        assertion = definition['field']
        if interface:
            key = 'source_identity_preserved' if assertion == 'identity' else 'input_unchanged'
            require(actual['checks'][key] is False and
                    canonical(actual['result']) == canonical(expected[witness]), name + ' interface mutant not detected')
            return f'{name} KILLED witness={witness} assertion={assertion} complete_object=unchanged'
        difference = canonical(actual['result']) != canonical(expected[witness])
        intended = canonical(field_projection(actual['result'], assertion)) != canonical(field_projection(expected[witness], assertion))
        require(difference and intended,
                f'{name} SURVIVED intended={assertion} witness={witness} input={canonical(fixture)} '
                f'expected={canonical(expected[witness])} actual={canonical(actual["result"])}')
        return f'{name} KILLED witness={witness} assertion={assertion}'
    with ThreadPoolExecutor(max_workers=4) as pool:
        for message in pool.map(evaluate, definitions):
            print(message, flush=True)
    return len(definitions)


def frozen_corpus(work, fixtures, expected):
    corpus = Corpus(work / 'frozen-corpus')
    with (corpus.directory / 'inputs.jsonl').open('w') as inputs, \
         (corpus.directory / 'answers.jsonl').open('w') as answers:
        for name, fixture in fixtures.items():
            encoded = canonical(expected[name]) + '\n'
            inputs.write(canonical(fixture) + '\n')
            answers.write(encoded)
            corpus.digest.update(encoded.encode())
            corpus.count += 1
    return corpus


def baseline_binary(work):
    return work / 'clean' / 'driver'


def separating_witnesses(work, fixtures, expected, baseline, stream, waits):
    fixtures, expected, baseline = dict(fixtures), dict(expected), dict(baseline)
    for fixture in (CASES.exit_stamp_witness(), CASES.barrier_tie_witness()):
        name = fixture['id']
        fixtures[name] = fixture
        upstream, expected[name] = reference(fixture, stream, waits)
        require(upstream['status'] == 'VALID', 'separating witness admission ' + name)
        baseline[name] = run(baseline_binary(work), [fixture])[0]
        require(baseline[name]['exec'] == 'OK' and
                canonical(baseline[name]['result']) == canonical(expected[name]),
                'separating witness difference ' + name)
    print('WITNESSES separating=2 PASS', flush=True)
    return fixtures, expected, baseline


def mutants(work, fixtures, expected, baseline, stream, waits, corpora=()):
    definitions = module(ROOT / 'tests/pipeline_p2/mutants.py', 'pipeline_p2_mutants').MUTANTS
    unavailable = module(ROOT / 'tests/pipeline_p2/mutants.py', 'pipeline_p2_exceptions').UNEXPRESSIBLE
    names = {m['name'] for m in definitions} | set(unavailable)
    require(len(names) == len(definitions) + len(unavailable) == 141 and
            {name.split('.')[0] for name in names} == {f'M{i:02}' for i in range(1, 97)},
            'mutant IDs/variants incomplete')
    # Independently derive variant counts from immutable WM; no silent variants.
    rows = [line.split('|') for line in (CONTRACT / 'MUTANTS.md').read_text().splitlines()
            if line.startswith('| M') and line.split('|')[1].strip()[1:].isdigit()]
    for row in rows:
        mutant_id = row[1].strip()
        require(sum(n.split('.')[0] == mutant_id for n in names) == row[2].count(';')+1,
                'WM semicolon variants differ for ' + mutant_id)
    fixtures, expected, baseline = separating_witnesses(work, fixtures, expected, baseline, stream, waits)
    print('CONTRACT_MUTANTS scope=named-witness-only frozen=95 separating=2', flush=True)
    count = mutant_run(work, definitions, fixtures, expected, baseline, stream, waits)
    for name, reason in unavailable.items():
        label = 'EQUIVALENT' if name == 'M59.1' else 'NOT_EXPRESSIBLE'
        print(f'{name} {label} reason={reason}', flush=True)
    print(f'MUTANTS ids=96 variants=141 killed={count} survived=0 invalid=0 not_expressible={len(unavailable)-1} equivalent=1', flush=True)
    return count


def control(work, name, fixtures, expected, baseline, stream, waits, binary):
    definitions = module(ROOT / 'tests/pipeline_p2/mutants.py', 'pipeline_p2_controls').MUTANTS
    base = copy.deepcopy(next(m for m in definitions if m['name'] == 'M02'))
    base.update(name='CONTROL', before='        int rc=sink->emit(sink->ctx,PGWT_WAITS_UPSERT,&o);',
                after='        pgwt_p2_mutant_reached();\n'
                      '        int rc=sink->emit(sink->ctx,PGWT_WAITS_UPSERT,&o);')
    if name in ('interval-pruning', 'failure-lower-bound'):
        scale_test(work, stream, waits, regression=name)
        raise Infrastructure(name + ' control escaped')
    if name == 'unrelated':
        base = copy.deepcopy(next(m for m in definitions if m['name'] == 'M02'))
        base.update(name='CONTROL', field='kind')
        mutant_run(work, [base], fixtures, expected, baseline, stream, waits)
        return
    if name == 'quadratic':
        scale_test(work, stream, waits, quadratic=True)
        raise Infrastructure('quadratic control escaped')
    if name == 'clean':
        return
    if name == 'wrong-expected':
        changed = copy.deepcopy(expected)
        key = next(n for n in fixtures if n.startswith('02-'))
        changed[key]['lifetimes'][0]['observations'][0]['duration_ns'] += 1
        frozen(binary, fixtures, changed)
        raise Infrastructure('wrong expected field escaped')
    if name == 'empty':
        empty = work / 'empty-scenarios'
        empty.mkdir()
        load(stream, waits, scenario_dir=empty)
        raise Infrastructure('empty scenario loader escaped')
    if name == 'source-token':
        base.update(before='    memory->release(memory->ctx,w,sizeof(*w)+FIXED_WORKSPACE);\n    publish(in,out,store_zero,zero,rc);',
                    after='    memory->release(memory->ctx,w,sizeof(*w)+FIXED_WORKSPACE);\n    publish(in,out,store_zero,zero,rc);\n    if (!rc) { pgwt_p2_mutant_reached();out->source_token=cursor; }')
        candidate = mutate(work / 'source-token', base)
        run(candidate, [fixtures[next(n for n in fixtures if n.startswith('02-'))]])
        raise Infrastructure('source token substitution escaped')
    if name == 'partial-output':
        base.update(filename='driver.c', before='else fputs("null",stdout);',
                    after='else if (rc) fputs("{\\"private_staged\\":true}",stdout);else fputs("null",stdout);')
        candidate = mutate(work / 'partial-output', base)
        run(candidate, [fixtures[next(n for n in fixtures if n.startswith('07-'))]], sink_at=1)
        raise Infrastructure('partial output escaped')
    if name == 'bad-anchor':
        base['before'] = 'ABSENT MUTATION ANCHOR'
    elif name == 'duplicate-anchor':
        base['before'] = 'return'
    elif name == 'build':
        base['after'] = 'THIS IS NOT VALID C;'
    elif name == 'crash':
        base['after'] = '        { void abort(void);abort(); }\n' + base['before']
    elif name == 'unreachable':
        base['after'] = '        if (false) pgwt_p2_mutant_reached();\n' + base['before']
    elif name != 'noop':
        raise Infrastructure('unknown self-test control')
    mutant_run(work, [base], fixtures, expected, baseline, stream, waits)


def self_test():
    controls = [('interval-pruning', 1, 'WORK constant indexed_conflicts'),
                ('failure-lower-bound', 1, 'WORK constant indexed_conflicts'),
                ('unrelated', 1, 'SURVIVED intended=kind'),
                ('quadratic', 1, 'WORK growth'), ('clean', 0, 'WAITS expected=95/95'),
                ('noop', 1, 'SURVIVED'), ('wrong-expected', 1, 'WAITS 02-'),
                ('empty', 1, 'empty corpus rejected'),
                ('bad-anchor', 2, 'BAD_ANCHOR'), ('duplicate-anchor', 2, 'BAD_ANCHOR'),
                ('build', 2, 'BUILD_ERROR'), ('crash', 2, 'CRASH/PROTOCOL'),
                ('unreachable', 2, 'UNREACHED'), ('source-token', 1, 'IDENTITY/nonmutation'),
                ('partial-output', 1, 'partial output on failure')]
    def evaluate_control(item):
        name, wanted, marker = item
        result = subprocess.run([sys.executable, '-B', str(Path(__file__).resolve()), '--control', name],
                                capture_output=True, text=True, timeout=HANG_TIMEOUT, cwd=ROOT)
        require(result.returncode == wanted and marker in result.stdout and ' KILLED ' not in result.stdout,
                f'SELF_TEST {name} wanted={wanted} actual={result.returncode} {result.stdout} {result.stderr}')
        lines = []
        if name in ('interval-pruning', 'failure-lower-bound', 'unrelated'):
            for line in result.stdout.splitlines():
                if line.startswith('FAIL '):
                    # The unrelated-field control's full input is in its child
                    # result; keep the public diagnostic focused on its assertion.
                    detail = line.split(' input=', 1)[0]
                    lines.append(f'CONTROL_DIAGNOSTIC {name} status={result.returncode} ' + detail)
        lines.append(f'CONTROL {name} exit={result.returncode} PASS')
        return lines
    # Each child owns its build and oracle state. Bound compiler concurrency
    # like the mutant stage and retain control-order output and exact statuses.
    with ThreadPoolExecutor(max_workers=4) as pool:
        for lines in pool.map(evaluate_control, controls):
            for line in lines:
                print(line, flush=True)
    print('SELF_TEST PASS', flush=True)


def product_checks(work, binary, plain, fixtures, expected, baseline, stream, waits, args, corpora):
    return [
        ('differential', lambda: corpora.append(differential(binary, args.seed, args.generated, stream, waits, work))),
        ('randomized', lambda: corpora.append(randomized(binary, stream, waits, work, plain))),
        ('hostile', lambda: corpora.append(hostile(binary, plain, work))),
        ('resources', lambda: resources(binary, fixtures)),
        ('witnesses', lambda: separating_witnesses(work, fixtures, expected, baseline, stream, waits)),
        ('scales', lambda: scale_test(work, stream, waits)),
    ]


def dispatch_product(stages, all_mode, invoke):
    # Both modes walk this one product manifest; qualification is added outside it.
    for name, check in stages:
        invoke(name, check)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all', action='store_true')
    parser.add_argument('--round', type=int, choices=(1,), default=1)
    parser.add_argument('--seed', type=int, default=202612022)
    parser.add_argument('--generated', type=int, default=4608)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--scale-test', action='store_true')
    parser.add_argument('--hostile-only', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--randomized-only', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--extra-mutants-only', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--fixtures', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--mutants-only', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--control', help=argparse.SUPPRESS)
    parser.add_argument('--test-mode-completeness', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    started = time.monotonic()
    mode_complete = False
    killed = extra_killed = 0
    try:
        if args.test_mode_completeness:
            verify_modes(product_checks(None, None, None, None, None, None, None, None, args, []), dispatch_product)
            return 0
        with tempfile.TemporaryDirectory(prefix='pgwt-pipeline-p2-') as tmp:
            work = Path(tmp)
            stream, waits = oracle_modules()
            if args.scale_test:
                scale_test(work, stream, waits, timing=True)
                return 0
            fixtures, expected = load(stream, waits)
            directory = work / 'clean'
            sources(directory)
            binary = build(directory)
            baseline = frozen(binary, fixtures, expected)
            plain_dir = work / 'plain'
            sources(plain_dir)
            plain = build(plain_dir, plain=True)
            if args.control:
                control(work, args.control, fixtures, expected, baseline, stream, waits, binary)
            elif args.self_test:
                self_test()
            elif args.hostile_only:
                hostile(binary, plain, work)
            elif args.randomized_only:
                randomized(binary, stream, waits, work, plain)
            elif args.extra_mutants_only:
                corpus = randomized(binary, stream, waits, work, plain)
                extra_mutants(work, binary, stream, waits, (corpus,))
            elif args.mutants_only:
                mutants(work, fixtures, expected, baseline, stream, waits)
            elif not args.fixtures:
                corpora = []
                execute_products(product_checks(work, binary, plain, fixtures, expected, baseline,
                                                stream, waits, args, corpora), args.all, dispatch_product)
                if args.all:
                    diff, rand, adversarial = corpora
                    killed = mutants(work, fixtures, expected, baseline, stream, waits, corpora)
                    extra_killed = extra_mutants(work, binary, stream, waits,
                                  (rand, adversarial, diff, frozen_corpus(work / 'extra-union', fixtures, expected)))
                    require(killed == 138, 'incomplete contract mutant count')
                    self_test()
                mode_complete = True
            print('IDENTITY nonmutation=PASS refusal_nonleakage=PASS', flush=True)
        return 0
    except AssertionError as error:
        mode_complete = False
        print('FAIL ' + str(error), flush=True)
        return 1
    except (OSError, ValueError, ImportError, Infrastructure, subprocess.SubprocessError) as error:
        mode_complete = False
        print('INFRASTRUCTURE ' + str(error), flush=True)
        return 2
    finally:
        print(f'ELAPSED seconds={time.monotonic()-started:.3f} load_average={os.getloadavg()[0]:.2f}', flush=True)
        if mode_complete:
            finish_mode(args.all, killed + extra_killed, 143)


if __name__ == '__main__':
    sys.exit(main())
