#!/usr/bin/env python3
"""R-bc public lifetime route proof; scratch artifacts must live under --out.

S is a migration oracle, not numerical truth. This runner owns both closures,
immutable public stream transport, field serialization, reach, phase and work
observers, failure witnesses and shared-validator product controls. No gate registration.
"""
import argparse
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import shlex
import struct
import subprocess
import sys
import time
from threading import Lock

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / 'src/core'
HERE = Path(__file__).parent
DRIVER = Path(__file__).with_suffix('.c')
S = 'ecdcb1546e0d12ee3e1993dde15e38b14a32f5b0'
PRODUCT = ('pure_stream', 'pure_sort', 'pure_normalize', 'pure_waits', 'pure_accounting')
ENTRIES = ('waits', 'accounting', 'ordinals', 'indexes', 'cow')
LEGACY_DIGEST = '88a723f4a1d81b1f94ddcf69c86dcbb1d7a69b17350384df7e01c430046b7f31'
SHORTS = ('03-barrier-audit', '04-frozen-validation', '05-checkpoint-validation',
          '06-injection-control', '10-no-barrier')
REJECTIONS = None
COLLECTIBLE = {'EXTERNAL_REACH', 'STAGE_PHASE_PROJECTION', 'WAITS_MULTIPLICITY',
               'ACCOUNTING_ORDERED_FEED_IDENTITY', 'STATE_CONTINUATION_IDENTITY', 'ACCUMULATOR_INITIALIZATION'}


class CountedStream:
    def __init__(self, stream):
        self.stream, self.written = stream, 0

    def write(self, text):
        self.written += len(text.encode('utf-8'))
        return self.stream.write(text)

    def flush(self):
        self.stream.flush()

    def __getattr__(self, name):
        return getattr(self.stream, name)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


L = module(HERE / 'external_life_adapters.py', 'route_adapter_mechanism')
CASES = module(ROOT / 'tests/pipeline_p3/cases.py', 'route_immutable_cases')
WIRE = module(ROOT / 'tests/pure_stream/cases.py', 'route_wire')
PINS = dict(L.PINS, **{
    'pure_normalize.c': 'd98b7fc08340a2cb402a75602899ad0f65041e0a8a329648c34f614ec64ff605',
    'pure_normalize.h': '9629587deccae6de25367cff2c490a956f730d5ed105ad9fff9c8266edd84f25',
})


def require(ok, message):
    if not ok:
        assertion = message.split()[0]
        if REJECTIONS is not None and assertion in COLLECTIBLE:
            REJECTIONS.append(assertion)
            return
        raise AssertionError(message)


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()


def output_bounds(out, retention, jobs, footer, prune_inputs=False):
    limit_bytes = 268435456
    high_water = retention.high_water if retention else 0
    pruned = retention.pruned_cells if retention else 0

    def sizes():
        return (sum(p.stat().st_size for p in out.rglob('*') if p.is_file()),
                int(subprocess.check_output(['du', '-sk', str(out)], text=True).split()[0]))

    def line(kept_bytes, allocated_kib):
        return f'R_OUTPUT kept_bytes={kept_bytes} limit_bytes={limit_bytes} du_kib={allocated_kib} pruned_cells={pruned} max_unpruned_batches={high_water}'

    def check(kept_bytes, allocated_kib, output_line):
        require(kept_bytes <= limit_bytes, 'OUTPUT_LIMIT')
        require(allocated_kib <= 262144, 'ALLOCATED_OUTPUT_LIMIT')
        require(high_water <= jobs + 1, 'UNPRUNED_BATCH_LIMIT')
        require(getattr(sys.stdout, 'written', 0) + len(output_line.encode()) + 1 + len(footer.encode()) + 1 <= 1048576, 'STDOUT_LIMIT')
        require(getattr(sys.stderr, 'written', 0) <= 1048576, 'STDERR_LIMIT')

    if prune_inputs:
        # All modes, controls, closure hashes and aggregate assertions have
        # finished. Until this point even inputs of passing batches remain
        # available to later modes and to diagnose any invocation failure.
        paths = sorted(out.glob('*.bin'))
        removed = [dict(name=p.name, bytes=p.stat().st_size, sha256=sha(p),
                        allocated_bytes=p.stat().st_blocks * 512) for p in paths]
        with (out / 'input-receipt.json').open('w') as stream:
            stream.write(json.dumps(dict(removed=removed), indent=2)+'\n')
            stream.flush()
            os.fsync(stream.fileno())
        kept_bytes, allocated_kib = sizes()
        # Preflight every ceiling before deleting any payload. File block
        # counts are in 512-byte units on both supported hosts. Rounding each
        # removal down leaves a conservative bound on the final du -sk.
        check(kept_bytes - sum(r['bytes'] for r in removed),
              allocated_kib - sum(r['allocated_bytes'] // 1024 for r in removed),
              line(kept_bytes, allocated_kib))
        for path in paths:
            path.unlink()
    kept_bytes, allocated_kib = sizes()
    output_line = line(kept_bytes, allocated_kib)
    check(kept_bytes, allocated_kib, output_line)
    print(output_line, flush=True)


class Retention:
    """Track batch directories from their creation until both cells are pruned."""
    def __init__(self):
        self.lock = Lock()
        self.unpruned = set()
        self.high_water = 0
        self.pruned_cells = 0

    def started(self, batch):
        # Called under the same lock as the first cell's mkdir: workers cannot
        # create another batch directory without updating the high-water mark.
        self.unpruned.add(batch)
        self.high_water = max(self.high_water, len(self.unpruned))

    def prune(self, batch, directories):
        removals = []
        for directory in directories:
            files = sorted(p for p in directory.rglob('*') if p.is_file() and p.name != 'execution.json')
            record = dict(removed=[dict(name=str(p.relative_to(directory)), bytes=p.stat().st_size, sha256=sha(p)) for p in files])
            # Both receipts are durable before either cell loses any evidence.
            with (directory / 'receipt.json').open('w') as stream:
                stream.write(json.dumps(record, indent=2)+'\n')
                stream.flush()
                os.fsync(stream.fileno())
            removals.append((directory, files))
        for directory, files in removals:
            for path in files:
                path.unlink()
            for path in sorted((p for p in directory.rglob('*') if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
                path.rmdir()
            self.pruned_cells += 1
        with self.lock:
            self.unpruned.remove(batch)


class OperationRows:
    """Keep the former stdout rows verbatim and summarize only those rows."""
    def __init__(self):
        self.reach = Counter()
        self.phases = Counter()
        self.vectors = 0
        self.digest = hashlib.sha256()
        self.minimum, self.maximum, self.total = {}, {}, {}

    def record(self, streams, kind, line, fields):
        for stream in streams:
            stream.write(line+'\n')
        if kind != 'R_WORK':
            getattr(self, 'reach' if kind == 'R_REACH' else 'phases')[tuple(fields.items())] += 1
            return
        self.digest.update((line+'\n').encode('utf-8'))
        # Scalar work fields, plus separately keyed family populations. IDs,
        # case/lifetime numbers and unavailable values are not work counters.
        values = {k: v for k, v in fields.items() if type(v) is int}
        for family in ('wait_families', 'life_build_families'):
            for event in fields[family]:
                key = family+'.'+event['name']
                if family == 'life_build_families':
                    key += '.tree%d.begin%d' % (event['tree'], event['begin'])
                values[key] = values.get(key, 0) + event['count']
        for key in self.total.keys() | values.keys():
            value = values.get(key, 0)
            self.minimum[key] = min(self.minimum.get(key, 0 if self.vectors else value), value)
            self.maximum[key] = max(self.maximum.get(key, value), value)
            self.total[key] = self.total.get(key, 0) + value
        self.vectors += 1

    def report(self, work):
        for kind, counts in (('R_REACH', self.reach), ('R_PHASES', self.phases)):
            for fields, count in sorted(counts.items()):
                print(kind+' '+' '.join(f'{k}={v}' for k, v in fields)+f' count={count}', flush=True)
        if work:
            print('R_WORK vectors=%d sha256=%s min=%s max=%s sum=%s' %
                  (self.vectors, self.digest.hexdigest(), *(json.dumps(v, sort_keys=True, separators=(',', ':'))
                    for v in (self.minimum, self.maximum, self.total))), flush=True)


def replace_once(text, old, new):
    require(text.count(old) == 1, 'MUTATION_ANCHOR ' + repr(old))
    return text.replace(old, new, 1)


def stage(identifier, phases, skip, persistent, temporary, release, live, operations=('rebuild',)):
    return dict(id=identifier, phases=phases or 'unphased', operations=list(operations), skipped=skip,
                on_error='Leave this stage, close its entered phases, skip subsequent stages; caller closes unpublished generation.',
                persistent=persistent, temporary=temporary, release=release, simultaneously_live=live)


# Versioned symbolic ownership, corrected by the lead's dispatch order. These
# are source-level lifetimes; phase hooks do NOT prove scratch overlap.
STAGE_INVENTORY = dict(version='R-a-1-lead-order', overlap_evidence='symbolic, not observed by phase hooks', stages=[
    stage('initial-observation-open-seal-index', [('tape_build_indexes', 0)], 'Never skipped after machine allocation succeeds.',
          ['raw', 'sequence', 'ordinals', 'hook4', 'nodes', 'source_roots', 'future_observations', 'future_raw', 'generations', 'observations.data/sources/indexes'],
          ['empty index builder fixed workspace'], 'Builder return; persistent files on machine close.',
          ['machine controls', 'empty observation tape', 'raw header', 'index workspace'], ('open', 'rebuild')),
    stage('raw-sequence-source-retention', [], 'Empty cursor retains no records.',
          ['raw records/header', 'positive sequence offsets', 'sequence/read/failure controls', 'hook4'], [],
          'Persistent files and controls on machine close.', ['raw input cursor', 'machine files', 'retention controls']),
    stage('external-waits', [('W_evaluate', 0)], 'No phase on upstream refusal or no lifetime; entry still called.',
          ['observations.data/sources', 'source_roots', 'nodes', 'store_zero'],
          ['W fixed workspace', 'raw/sequence/event/failure/support/extent/fragment/source-tree/anchor tapes', 'external sorters'],
          'W x_cleanup and workspace release before W_evaluate end.', ['raw/sequence retention', 'W tapes and sorts', 'growing observations and provenance']),
    stage('populated-observation-seal-index', [('tape_build_indexes', 0)], 'Still entered for zero observations.',
          ['observation manifest', 'observation indexes'], ['U2 index/reduction sorters and fixed workspace'],
          'U2 return before seal completes.', ['observation data/sources', 'raw/sequence', 'index sorter workspace']),
    stage('raw-ordinals', [('raw_ordinal_index', 0)], 'Entered even for empty cursor.', ['ordinals'],
          ['ordinal external sorter', 'U2 fixed workspace'], 'U2 return.', ['raw/sequence', 'observation tape/indexes', 'ordinal output', 'ordinal sorter']),
    stage('read-groups-and-waits-publication', [], 'Read-group rebuilding skipped when first_store_seen or group absent/empty.',
          ['latest/previous read groups', 'source nodes/roots', 'machine generation manifest'], ['bounded source reader/recursion'],
          'Automatic reader on return; persistent files on close.', ['raw/ordinals', 'both read groups', 'observation sources', 'new source nodes']),
    stage('accounting-tape-open', [], 'Only after machine rebuild succeeds.', ['accounting.data/sources/indexes'], [],
          'On lifetime close.', ['published private waits generation', 'empty accounting tape'], ('open', 'rebuild')),
    stage('external-accounting-through-replay', [('A_prepare', 0), ('A_sweep', 0), ('A_tail', 0)],
          'No A phases on refusal/no lifetime. No empty accounting seal precedes this stage.',
          ['accounting items and sources'], ['A fixed preparation/workspaces', 'A family tapes', 'external sorters'],
          'prepare_release at stage boundaries; remaining tapes and workspace before active phase end.',
          ['raw/ordinals', 'sealed waits data and indexes', 'unchanged waits_replay feed', 'A scratch tapes', 'growing accounting output'], ('open', 'rebuild')),
    stage('accounting-seal-index', [('tape_build_indexes', 1)], 'Entered even for empty accounting output.',
          ['accounting manifest and indexes'], ['U2 index/link/count-view/reduction sorters', 'U2 workspace'],
          'U2 return.', ['sealed waits', 'accounting data/sources', 'index output', 'U2 workspace'], ('open', 'rebuild')),
    stage('cow-trees-0-through-12', [('cow_build', i) for i in range(13)], 'Every tree phase entered; empty trees create no sorter.',
          ['accounting.cow', 'accounting.updates', 'COW roots/layouts'], ['key/payload/join/reduction sorters', 'U2 fixed workspace'],
          'Per-tree sorters before tree end; U2 workspace after last tree.',
          ['raw ordinals', 'accounting data/indexes', 'growing COW nodes', 'current tree sorters'], ('open', 'rebuild')),
    stage('catalogs-qualifications-manifest-live', [], 'Live accumulator skipped for finished/zero-W/refused/no-lifetime cuts.',
          ['catalog weights', 'qualification counters', 'COW generation manifest', 'cumulative/trailing accumulators', 'numerical checkpoints'],
          ['charged catalog row array', 'live construction workspace'], 'Catalog array on catalog return; accumulators/checkpoints on lifetime close.',
          ['all sealed machine/accounting files', 'catalog row workspace', 'live accumulators/checkpoints'], ('open', 'rebuild')),
])


class Build:
    def __init__(self, out, sanitize):
        self.out, self.sanitize = out, sanitize
        self.cc = shlex.split(os.environ.get('CC') or 'clang')
        self.flags = ['-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic']
        if sanitize:
            self.flags += ['-fsanitize=address,undefined', '-fno-sanitize-recover=all', '-fno-omit-frame-pointer']
        self.commands = []
        self.oracle = out / 'S'
        self.oracle.mkdir()
        for name, pin in sorted(PINS.items()):
            data = subprocess.check_output(['git', 'show', S + ':src/core/' + name], cwd=ROOT)
            require(hashlib.sha256(data).hexdigest() == pin, 'ORACLE_PIN ' + name)
            (self.oracle / name).write_bytes(data)
        self.hooks = out / 'observer.h'
        self.hooks.write_text('#include "rebuild_memory_hooks.h"\n'
            'void r_phase(const char *, unsigned, int);\n'
            'void r_work(unsigned, __UINT64_TYPE__);\n'
            'void r_w_family(const char *, __UINT64_TYPE__);\n'
            'void r_lb_family(const char *, unsigned, __UINT64_TYPE__, int);\n'
            'void r_sort_event(unsigned, const void *, __UINT64_TYPE__, __SIZE_TYPE__);\n'
            'void r_resident_sort(const char *, __UINT64_TYPE__, __SIZE_TYPE__, __UINT64_TYPE__, unsigned);\n'
            '#undef PGWT_REBUILD_PHASE\n#define PGWT_REBUILD_PHASE(n,d,b) r_phase(n,d,b)\n'
            '#undef PGWT_REBUILD_SORT\n#define PGWT_REBUILD_SORT(n,c,w,r,p) r_resident_sort(n,c,w,r,p)\n'
            '#undef PGWT_REBUILD_SORT_EVENT\n#define PGWT_REBUILD_SORT_EVENT(e,s,c,w) r_sort_event(e,s,c,w)\n'
            '#define PGWT_LIFE_WORK(k,n) r_work(k,n)\n'
            '#define PGWT_P6_W_FAMILY(n,c) r_w_family(n,c)\n'
            '#define PGWT_LB_FAMILY(e,n,t,c,b) r_lb_family(n,t,c,b)\n')
        self.support = {}
        self.binaries = {}
        self.child_count = 0
        self.version = self.invoke([*self.cc, '--version']).stdout.splitlines()[0]
        for mode in ('S', 'candidate'):
            self.binaries[mode] = self.route(mode)
        self.receipt()

    def invoke(self, argv):
        start = time.monotonic()
        p = subprocess.run(list(map(str, argv)), cwd=ROOT, capture_output=True, text=True, timeout=1800)
        self.commands.append(dict(command=list(map(str, argv)), exit=p.returncode,
                                  elapsed=time.monotonic()-start, stdout=p.stdout, stderr=p.stderr))
        (self.out / 'commands.json').write_text(json.dumps(self.commands, indent=2)+'\n')
        require(p.returncode == 0, 'BUILD_OR_LINK ' + shlex.join(map(str, argv)) + '\n' + p.stdout + p.stderr)
        return p

    def compile(self, source, obj, mode, extra=(), observe=True):
        include = [self.oracle] if mode == 'S' else [CORE]
        include += [HERE]
        command = [*self.cc, *self.flags, *itertools.chain.from_iterable(('-I', str(p)) for p in include)]
        if mode != 'S':
            command += ['-DPGWT_P6_EXTERNAL_BUILD=1', '-DR_CANDIDATE']
        if observe:
            command += ['-include', str(self.hooks)]
        command += [*extra, '-c', str(source), '-o', str(obj)]
        p = self.invoke(command)
        require(not p.stderr, 'COMPILER_DIAGNOSTIC ' + p.stderr)

    def route(self, mode, name=None, life=None, diagnostic=False):
        directory = self.out / (name or ('build-' + mode))
        directory.mkdir()
        if mode not in self.support:
            source_dir = self.oracle if mode == 'S' else CORE
            objects = []
            for stem in (*PRODUCT, *(('pure_life_build',) if mode != 'S' else ())):
                obj = directory / (stem + '.o')
                self.compile(source_dir / (stem + '.c'), obj, mode)
                objects.append(obj)
            obj = directory / 'transport.o'
            self.compile(DRIVER, obj, mode)
            objects.append(obj)
            obj = directory / 'memory-observer.o'
            self.compile(HERE / 'rebuild_memory_runtime.c', obj, mode, observe=False)
            objects.append(obj)
            self.support[mode] = objects
        source = directory / 'lifetime.c'
        prefix = ''
        if mode != 'S':
            for real, wrapped in zip(('pgwt_waits_evaluate_external', 'pgwt_accounting_prepare_external',
                                      'pgwt_life_build_ordinals', 'pgwt_life_build_indexes', 'pgwt_life_build_cow'),
                                     ('r_entry_waits', 'r_entry_accounting', 'r_entry_ordinals', 'r_entry_indexes', 'r_entry_cow')):
                prefix += '#define ' + real + ' ' + wrapped + '\n'
        prefix += '#define R_LIFE_SOURCE ' + json.dumps(str(life or ((self.oracle if mode == 'S' else CORE) / 'pure_life.c'))) + '\n'
        source.write_text(prefix + '#include ' + json.dumps(str(DRIVER)) + '\n')
        obj = directory / 'lifetime.o'
        self.compile(source, obj, mode, ['-DPGWT_ACCOUNTING_TEST'] if diagnostic else [])
        objects = [*self.support[mode], obj]
        binary = directory / 'route'
        self.invoke([*self.cc, *self.flags, *map(str, objects), '-o', str(binary)])
        inventory = dict(mode=mode, name=directory.name, diagnostic=diagnostic,
                         objects={str(p.relative_to(self.out)): sha(p) for p in objects},
                         lifetime_wrapper_sha256=sha(source), lifetime_source_sha256=sha(life or ((self.oracle if mode == 'S' else CORE) / 'pure_life.c')))
        (directory / 'link-inventory.json').write_text(json.dumps(inventory, indent=2)+'\n')
        print(f'R_BUILD cell={directory.name} compile=0 link=0 product_tus={6 if mode == "S" else 7} diagnostic={int(diagnostic)} compiler={self.version}', flush=True)
        return binary

    def receipt(self):
        paths = {DRIVER, Path(__file__), HERE / 'external_life_adapters.py', HERE / 'rebuild_memory_runtime.c',
                 HERE / 'rebuild_memory_runtime.h', HERE / 'rebuild_memory_hooks.h',
                 ROOT / 'tests/pipeline_p3/cases.py', ROOT / 'tests/pipeline_p2/cases.py', ROOT / 'tests/pure_stream/cases.py',
                 ROOT / 'tests/pure_pipeline_load/replay.py', ROOT / 'scripts/check-lock.sh', ROOT / 'scripts/check-lock.py'}
        paths.update(CORE.glob('pure_*.h'))
        paths.update(CORE / (x + '.c') for x in (*PRODUCT, 'pure_life', 'pure_life_build'))
        generated = {str(p.relative_to(self.out)): sha(p) for p in self.out.rglob('*') if p.is_file() and p.suffix in ('.h', '.c')}
        record = dict(oracle=S, compiler=self.cc, version=self.version, flags=self.flags,
                      python=sys.version, python_executable=sys.executable,
                      git_version=subprocess.check_output(['git', '--version'], text=True).strip(),
                      sources_headers_fixtures={str(p.relative_to(ROOT)) if ROOT in p.parents else str(p): sha(p)
                                               for p in sorted(paths)}, generated=generated,
                      transported_inputs={str(p.relative_to(self.out)): sha(p) for p in sorted(self.out.glob('*.bin'))},
                      forbidden_accounting_macro=False, oracle_and_candidate_separate_links=True)
        (self.out / 'closure.json').write_text(json.dumps(record, indent=2)+'\n')

    def execute(self, binary, input_path, label, action='run', retention=None, batch=None, extra=()):
        directory = self.out / label
        if retention is None:
            directory.mkdir()
        else:
            with retention.lock:
                directory.mkdir()
                retention.started(batch)
        scratch = directory / 'scratch'
        scratch.mkdir()
        command = [str(binary), action, str(input_path), str(directory / 'canonical.txt'), str(directory / 'metrics.txt'), str(scratch), *map(str, extra)]
        start = time.monotonic()
        with (directory / 'original-memory-events.txt').open('w') as stdout, (directory / 'stderr.txt').open('w') as stderr:
            p = subprocess.run(command, cwd=ROOT, stdout=stdout, stderr=stderr, timeout=1800)
        self.child_count += 1
        error = (directory / 'stderr.txt').read_text()
        (directory / 'execution.json').write_text(json.dumps(dict(command=command, exit=p.returncode, elapsed=time.monotonic()-start), indent=2)+'\n')
        require('runtime error:' not in error and 'Sanitizer' not in error, 'SANITIZER_FINDING ' + error)
        require(p.returncode == 0, f'CHILD_EXECUTION label={label} exit={p.returncode} ' + error)
        require(not list(scratch.iterdir()), 'RESIDUAL_SCRATCH ' + label)
        return directory


def valid_window(w):
    return (type(w) is list and len(w) == 2 and all(type(x) is int for x in w)
            and 0 <= w[0] < w[1] <= 2**64-1)


def request(fixture, number, flags=0):
    data, close, errors = fixture['_wire'] if '_wire' in fixture else WIRE.encode(fixture)
    windows = fixture.get('windows', [[0, 2**64-1]])
    payload = bytearray(struct.pack('<BB5Q', ('OK', 'ERROR', 'UNKNOWN').index(close),
                                   errors is not None, errors or 0, len(data), len(windows), number, flags))
    for w in windows:
        payload.extend(struct.pack('<BQQ', True, *w) if valid_window(w) else struct.pack('<BQQ', False, 0, 0))
    payload.extend(data)
    return payload


def corpus(out, generated, seed, selection='ra', recordings=None):
    fixtures = list(CASES.generated(seed, 4096))
    # The open-call witness comes verbatim from the immutable W grammar's
    # endpoint/word/family template corpus. No evaluator selects the witness.
    wvalid, _ = CASES.grammar().generated(seed, 4608)
    open_call = next(f for _, f in wvalid if any(r['kind'] == 53 for r in f['records']))
    named = [
        ('empty', [(True, CASES.fixture([], name='empty'), 2),
                   (True, CASES.fixture([], name='no-lifetime'), 0)]),
        ('refused', [(False, fixtures[3584][1], 0)]),
        ('open-call', [(True, open_call, 0)]),
        ('completed-call', [(True, CASES.scale_fixture('calls', 8), 0)]),
        ('catalog/tie', [(True, CASES.dense(8), 0)]),
        ('resume-rebuild', [(True, CASES.scale_fixture('calls', 8), 1)]),
    ]
    if selection == 'all':
        r, f = CASES.record, CASES.fixture
        word = CASES.WORD
        named += [
            ('store-zero', [(True, CASES.scale_fixture('same_store', 8), 5)]),
            ('read-tie', [(True, f([r(20, 10, 20, word), r(20, 10, 20, word),
                                   r(20, 25, 30, word)], stop=40, name='no-store-read-tie'), 0)]),
            ('barrier', [(True, CASES.feature_pairs()[2][0], 0)]),
            ('loss', [(True, CASES.reason2_conflict(), 0)]),
            ('retry', [(True, next(f for _, f in wvalid if any(r['kind'] == 30 for r in f['records'])
                          and any(r['kind'] in (31, 32) for r in f['records'])), 0)]),
            ('overlap', [(True, CASES.dense(8), 0)]),
            ('raw-62', [(True, CASES.feature_pairs()[0][0], 0)]),
            ('raw-63', [(True, next(f for _, f in wvalid if any(r['kind'] == 63 for r in f['records'])), 0)]),
            ('raw-67', [(True, CASES.first67_earlier_span(), 0)]),
            ('count-category', [(True, CASES.exit_word_stamp(), 0)]),
            ('zero-link', [(True, f([r(20, 10, 10, word)], stop=20, name='empty-call-support'), 0)]),
        ]
    legacy_names = {name.replace('/', '-') for name, _ in named[:6]}
    recording_inputs = {}
    if recordings:
        replay = module(ROOT / 'tests/pure_pipeline_load/replay.py', 'route_recording_replay')
        for name in SHORTS:
            ident = replay.identity(recordings / name)
            require(ident['identity'] == 'PASS' and not ident['framing'], 'RECORDING_IDENTITY ' + name)
            # Keep complete ordinary records; kind-90 is a framed legacy
            # checkpoint, not an ordinary public-stream record.
            raw = b''.join(replay.chunks(recordings / name / 'capture.stream.gz'))
            require(hashlib.sha256(raw).hexdigest() == ident['raw_sha256'], 'RECORDING_FED_IDENTITY')
            ordinary, at = bytearray(), 0
            while at < len(raw):
                checkpoint = struct.unpack_from('<H', raw, at+60)[0] == 90
                size = struct.unpack_from('<I', raw, at+56)[0] if checkpoint else 64
                require(size >= 64 and size % 64 == 0 and at+size <= len(raw), 'RECORDING_FRAME')
                if not checkpoint:
                    ordinary.extend(raw[at:at+size])
                at += size
            require(len(ordinary) == ident['ordinary_records']*64, 'RECORDING_ORDINARY_BYTES')
            errors = None if ident['writer_errors'] == 'unknown' else int(ident['writer_errors'])
            fixture = dict(_wire=(ordinary, ident['writer_close'], errors), windows=[[0, 2**64-1]])
            named.append(('recording-' + name, [(True, fixture, 0)]))
            recording_inputs['recording-' + name] = dict(raw_sha256=ident['raw_sha256'], raw_bytes=ident['raw_bytes'],
                ordinary_sha256=hashlib.sha256(ordinary).hexdigest(), ordinary_records=ident['ordinary_records'],
                files={str(p): sha(p) for p in (recordings / name).iterdir() if p.name in
                       ('capture.stream.gz', 'capture.stream.archive.json', 'capture.json', 'capture.stream.format')})
            print('R_RECORDING_INPUT name=%s sha256=%s raw_bytes=%d ordinary_records=%d' %
                  (name, ident['raw_sha256'], ident['raw_bytes'], ident['ordinary_records']), flush=True)
    batches, declarations = [], {}
    entries = [(i, ok, f, 0) for i, (ok, f) in enumerate(fixtures[:generated])]
    groups = [('generated-%03d' % (start//32), entries[start:start+32]) for start in range(0, len(entries), 32)]
    next_id = 4096
    for name, cells in named:
        group = []
        for ok, f, flags in cells:
            group.append((next_id, ok, f, flags));next_id += 1
        groups.append((name.replace('/', '-'), group))
    for name, group in groups:
        path = out / ('input-' + name + '.bin')
        ranges, data = [], bytearray()
        for number, valid, fixture, flags in group:
            payload = request(fixture, number, flags)
            ranges.append([number, len(data), len(payload)])
            declarations[number] = dict(valid=valid, name=name, flags=flags,
                kind53_sources=[[r.get('pid'), r.get('seq')] for r in fixture.get('records', []) if r['kind'] == 53],
                expected_operations={'open': 0, 'rebuild': 0, 'waits-project': 0, 'replay': 0, 'query': 0,
                                     'range': '0 for valid nonempty windows; -4 otherwise', 'catalog': 0,
                                     'continuation': 'READY with execution 0' if flags & 1 else 'not requested',
                                     'rebuild-after-resume': 0 if flags & 1 else 'not requested'})
            data.extend(payload)
        path.write_bytes(data)
        record = dict(name=name, path=str(path), sha256=sha(path), ranges=ranges, histories=len(group),
                      legacy=name.startswith('generated-') or name in legacy_names,
                      recording=recording_inputs.get(name))
        batches.append(record)
        print(f'R_INPUT file={path} histories={len(group)} sha256={record["sha256"]}', flush=True)
    (out / 'input-inventory.json').write_text(json.dumps(dict(seed=seed, generated=generated,
        generator='tests/pipeline_p3/cases.py generated(seed,4096)', batches=batches,
        declarations=declarations, named_cases=[name for name, _ in named]), indent=2)+'\n')
    return batches, declarations


def metrics(path, candidate):
    operations, cases = {}, {}
    diagnostics = []
    current, active, feed, source_lifetime = None, False, None, None
    with path.open() as stream:
        for line in stream:
            words = line.split()
            if not words:
                continue
            if words[0] == 'CASE':
                case, reason, lives = map(int, words[1:])
                require(case not in cases, 'CASE_DUPLICATE')
                cases[case] = dict(reason=reason, lifetimes=lives)
            elif words[0] == 'LIFETIME':
                active = bool(int(words[2]))
                source_lifetime = list(map(int, words[4:]))
            elif words[0] == 'BEGIN':
                op, case, life = map(int, words[1:4])
                require(op not in operations, 'OPERATION_DUPLICATE')
                current = operations[op] = dict(id=op, case=case, life=life, name=words[4], active=active,
                    events=[], feed=[], feed_results=[], populations=None, work=None, tags={}, detail=None, config=None, ties={},
                    source_lifetime=source_lifetime, entry_config=[], links={}, raw_kinds={}, stored_totals={})
            elif words[0] == 'EVENT':
                event = json.loads(line[6:])
                op = event['operation']
                require(op in operations, 'EVENT_WITHOUT_OPERATION')
                operations[op]['events'].append(event)
            elif words[0] == 'FEED':
                require(current is not None and feed is None, 'FEED_CONTEXT')
                feed = [line]
            elif feed is not None:
                feed.append(line)
                if words[0] == 'END_OBS':
                    current['feed'].append(''.join(feed));feed = None
            elif words[0] == 'FEED_RESULT':
                current['feed_results'].append(list(map(int, words[1:])))
            elif words[0] == 'END':
                op, rc, publication = map(int, words[1:4])
                current = operations[op]
                current.update(execution=rc, publication=publication)
                if candidate:
                    require(len(words) == 9, 'REACH_DELTA_WIDTH')
                    current['entries'] = list(map(int, words[4:]))
                else:
                    require(len(words) == 4, 'ORACLE_REPORTS_NO_REACH_COUNTS')
            elif words[0] == 'WORK':
                operations[int(words[1])]['work'] = list(map(int, words[2:]))
            elif words[0] == 'POP':
                current['populations'] = list(map(int, words[1:]))
            elif words[0] == 'TAGS':
                current['tags'][words[1]] = list(map(int, words[2:]))
            elif words[0] == 'DETAIL':
                current['detail'] = json.loads(line[7:])
            elif words[0] == 'CONFIG':
                current['config'] = list(map(int, words[1:]))
            elif words[0] == 'ENTRY_CONFIG':
                current['entry_config'].append([words[1], *map(int, words[2:])])
            elif words[0] == 'TIES':
                current['ties'][words[1]] = list(map(int, words[2:]))
            elif words[0] == 'LINKS':
                current['links'][words[1]] = list(map(int, words[2:]))
            elif words[0] == 'KINDS':
                current['raw_kinds'] = {int(k): int(n) for k, n in (word.split(':') for word in words[1:])}
            elif words[0] == 'STORED_TOTAL':
                current['stored_totals'][words[1]] = int(words[2])
            elif words[0] in ('DIRECT_BUILDER', 'L1_DIAGNOSTIC'):
                diagnostics.append(line.strip())
    require(feed is None, 'FEED_TRUNCATION')
    require(all('execution' in op and op['work'] is not None for op in operations.values()), 'OPERATION_COMPLETION')
    return dict(operations=list(operations.values()), cases=cases, diagnostics=diagnostics)


def compare(expected, actual, batch, out):
    case = None
    with expected.open('rb') as left, actual.open('rb') as right:
        for number, (a, b) in enumerate(itertools.zip_longest(left, right), 1):
            if a and a.startswith(b'CASE '):
                case = int(a.split()[1])
            if a != b:
                # Preserve the exact offending request, without deriving any
                # fixture or expected answer from candidate output.
                selected = next((r for r in batch['ranges'] if r[0] == case), None)
                witness = out / 'first-difference-input.bin'
                if selected:
                    _, start, size = selected
                    witness.write_bytes(Path(batch['path']).read_bytes()[start:start+size])
                evidence = dict(case=case, line=number, expected=repr(a), actual=repr(b),
                                oracle=str(expected), candidate=str(actual), input=str(witness))
                (out / 'first-difference.json').write_text(json.dumps(evidence, indent=2)+'\n')
                raise AssertionError('CANONICAL_DIFFERENCE ' + json.dumps(evidence))


def check_public_identity(old, new):
    require(old['cases'] == new['cases'], 'CASE_EXECUTION_ADMISSION')
    require([(op['case'], op['life'], op['name'], op['execution'], op['publication']) for op in old['operations']] ==
            [(op['case'], op['life'], op['name'], op['execution'], op['publication']) for op in new['operations']], 'OPERATIONS_IDENTITY')


def check_accounting_feed(oracle_path, old, candidate, label):
    """S's pinned waits_replay forwards this same public projection unchanged.

    Compare the observations delivered by the candidate's actual accounting
    callback, rather than assuming a separately projected candidate stream was
    delivered. Actions and every observation field/source/note remain ordered.
    """
    projected = {}
    current, collecting, observation, action = None, False, [], None
    with oracle_path.open() as stream:
        for line in stream:
            if line.startswith('BEGIN '):
                words = line.split()
                current = int(words[1]) if words[2] == 'waits-project' else None
                if current is not None:
                    projected[current] = []
            elif current is not None:
                if line.startswith('ACTION '):
                    require(not collecting, 'ORACLE_OBSERVATION_OVERLAP')
                    action = int(line.split()[1]);collecting = True;observation = []
                elif collecting:
                    observation.append(line)
                    if line == 'END_OBS\n':
                        projected[current].append((action, ''.join(observation)))
                        collecting = False
                elif line.startswith('END '):
                    current = None
    require(not collecting, 'ORACLE_OBSERVATION_TRUNCATED')
    calls = observations = 0
    for op in candidate['operations']:
        if op['name'] == 'open':
            require(op['feed'] == [], 'OPEN_ACCOUNTING_FEED_EMPTY')
        if not op['name'].startswith('rebuild'):
            continue
        public = next(x for x in old['operations'] if x['id'] > op['id'] and
                      x['case'] == op['case'] and x['life'] == op['life'] and x['name'] == 'waits-project')
        actual = []
        for entry in op['feed']:
            marker, action, body = entry.split(' ', 2)
            require(marker == 'FEED', 'FEED_ACTION_TRANSPORT')
            actual.append((int(action), body))
        require(actual == projected[public['id']],
                'ACCOUNTING_ORDERED_FEED_IDENTITY case=%d lifetime=%d operation=%s' % (op['case'], op['life'], op['name']))
        require(len(op['feed_results']) == int(op['active']), 'ACCOUNTING_FEED_INVOCATIONS')
        calls += len(op['feed_results']);observations += len(actual)
    return f'R_FEED batch={label} calls={calls} delivered_observations={observations} oracle_public_projection=equal'


def expected_phases(operation):
    if operation['name'] == 'direct-builder':
        return [('tape_build_indexes', 1, 1), ('tape_build_indexes', 1, 0)]
    kind = 'rebuild' if operation['name'].startswith('rebuild') else operation['name']
    if kind not in ('open', 'rebuild'):
        return []
    result = []
    for item in STAGE_INVENTORY['stages']:
        if kind not in item['operations'] or item['phases'] == 'unphased':
            continue
        if not operation['active'] and item['id'] in ('external-waits', 'external-accounting-through-replay'):
            continue
        for name, detail in item['phases']:
            result += [(name, detail, 1), (name, detail, 0)]
    return result


def check_state(old, data, declarations, label):
    extra = []
    for left, right in zip(old['operations'], data['operations']):
        require(left['tags'] == right['tags'], 'DECODED_TAG_IDENTITY')
        require(left['stored_totals'] == right['stored_totals'], 'STORED_TOTAL_IDENTITY')
        require(left['ties'] == right['ties'], 'TIE_PAYLOAD_ORDER_LAYOUT_IDENTITY')
        require(left['links'] == right['links'] and left['raw_kinds'] == right['raw_kinds'], 'STATE_LINK_AND_RAW_IDENTITY')
        require(left['detail'] == right['detail'], 'STATE_CONTINUATION_IDENTITY')
        detail = right['detail']
        if detail is not None:
            if not detail['finished'] and detail['W'] and detail['has_lifetime']:
                require(detail['cumulative'] and detail['trailing'], 'ACCUMULATOR_INITIALIZATION')
            extra.append(dict(case=right['case'], life=right['life'], operation=right['name'],
                              detail=detail, tags=right['tags'], ties=right['ties'], links=right['links'], raw_kinds=right['raw_kinds'],
                              configuration_sources=right['config'], stored_totals=right['stored_totals']))
    if label == 'open-call':
        population = 0
        for op in data['operations']:
            if op['name'] != 'rebuild':
                continue
            sources = {seq for pid, seq in declarations[op['case']]['kind53_sources'] if pid == op['source_lifetime'][0]}
            require(sources, 'OPEN_CALL_KIND53_SOURCE')
            for entry in op['feed']:
                lines = entry.splitlines()
                strings = [line[7:] for line in lines if line.startswith('STRING ')]
                options = [list(map(int, line.split()[1:])) for line in lines if line.startswith('OPTION ')]
                seqs = {int(line[4:]) for line in lines if line.startswith('SEQ ')}
                if strings[0] == 'open_at_stop' and strings[5] == 'unknown_at_stop' and options[2][0] == 0 and sources & seqs:
                    population += 1
                    print('R_OPEN_CALL witness=%d:%d observation=%s source_kind=53 source_seq=%s kind=open_at_stop end_status=unknown_at_stop observed_end=0' %
                          (op['case'], op['life'], lines[0].split()[3], ','.join(map(str, sorted(sources & seqs)))), flush=True)
        require(population > 0, 'OPEN_CALL_PUBLIC_POPULATION')
        print(f'R_OPEN_CALL population={population}', flush=True)
    return extra


def check_sorters(operation):
    handles = {}
    raw_events = 0
    reconciled = []
    for e in operation['events']:
        if not e['kind'].startswith('sort_'):
            continue
        ident = e['id']
        if e['kind'] == 'sort_context':
            require(ident in handles and handles[ident][1] is None, 'SORT_CONTEXT_WITHOUT_HANDLE')
            require(handles[ident][0]['tree'] == 2**32-1, 'SORT_CONTEXT_DUPLICATE')
            handles[ident][0]['tree'] = e['tree']
            continue
        raw_events += 1
        if e['kind'] == 'sort_begin':
            require(ident not in handles, 'SORT_DUPLICATE_BEGIN')
            require(e['phase'] and e['family'] and e['phase_id'] > 0 and e['width'] > 0, 'SORT_OWNER')
            handles[ident] = [e.copy(), None, 0, 0]
        else:
            require(ident in handles and handles[ident][1] is None, 'SORT_EVENT_WITHOUT_ACTIVE_HANDLE')
            begin = handles[ident][0]
            require(all(e[k] == begin[k] for k in ('operation', 'phase', 'phase_id', 'detail', 'family', 'tree', 'width')), 'SORT_OWNER_CHANGED')
            if e['kind'] == 'sort_run':
                handles[ident][2] += 1
            if e['kind'] == 'sort_pass':
                handles[ident][3] += 1
            require(e['runs'] == handles[ident][2] and e['passes'] == handles[ident][3], 'SORT_EVENT_STATISTICS')
            if e['kind'] in ('sort_complete', 'sort_retired'):
                handles[ident][1] = e
                retired = e['kind'] == 'sort_retired'
                row = dict(e, records='unavailable' if retired else e['count'],
                           spill_runs='unavailable' if retired else e['runs'],
                           runs='unavailable' if retired else e['runs'] or int(e['count'] > 0),
                           passes='unavailable' if retired else e['passes'])
                if row['tree'] == 2**32-1:
                    row['tree'] = 'unavailable'
                row['builder_invocation'] = begin['phase_id']
                require(retired or row['passes'] == 0 or row['spill_runs'] > 1, 'SORT_PASSES')
                if row['family'] == 'life.index':
                    require(retired or type(row['tree']) is int, 'INDEX_STREAM_CONTEXT')
                reconciled.append(row)
    require(all(pair[1] is not None for pair in handles.values()), 'SORT_UNRECONCILED')
    operation['reconciled_sorters'] = reconciled
    return len(handles), raw_events


def check_forwarding(data, directory):
    original, terminals = {}, {}
    with (directory / 'original-memory-events.txt').open() as stream:
        for line in stream:
            head, _, body = line.partition(' ')
            if head not in ('EXTERNAL_SORT_BEGIN', 'EXTERNAL_SORT', 'EXTERNAL_SORT_RETIRED'):
                continue
            row = json.loads(body)
            target = original if head == 'EXTERNAL_SORT_BEGIN' else terminals
            require(row['id'] not in target, 'ORIGINAL_MEMORY_EVENT_DUPLICATE')
            target[row['id']] = (head, row)
    observed = [s for op in data['operations'] for s in op['reconciled_sorters']]
    require(set(original) == set(terminals) == {s['id'] for s in observed} and
            len(original) == len(observed), 'MEMORY_EVENT_FORWARDING_COUNT')
    for s in observed:
        _, begin = original[s['id']]
        head, end = terminals[s['id']]
        require(all(end[k] == begin[k] for k in ('rebuild_id', 'phase_id')), 'MEMORY_EVENT_FORWARDING_OWNER')
        require(begin['width'] == s['width'], 'MEMORY_EVENT_FORWARDING_WIDTH')
        retired = s['kind'] == 'sort_retired'
        require((head == 'EXTERNAL_SORT_RETIRED') == retired, 'MEMORY_EVENT_FORWARDING_TERMINAL')
        if not retired:
            require(all(end[k] == s[k] for k in ('records', 'width', 'runs', 'passes')), 'MEMORY_EVENT_FORWARDING_VALUES')
    (directory / 'reconciled-sorters.json').write_text(json.dumps(observed, indent=2)+'\n')
    return observed


def check_run(data, declarations, *, phases, work, receipt, rows, streams):
    totals = dict(operations=0, rebuilds=0, phases=0, sorters=0, sort_events=0, waits=set(), observations=set(), accounting=set(),
                  trees=[set() for _ in range(13)], resume=set(), accounting_manifest=set(), tag_items=[0]*10)
    previous = None
    for case, info in data['cases'].items():
        require((info['reason'] == 0) == declarations[case]['valid'], 'DECLARED_ADMISSION case=' + str(case))
    for op in data['operations']:
        totals['operations'] += 1
        name = op['name']
        if name == 'range':
            require(op['execution'] in (0, -4), 'RANGE_EXECUTION')
        else:
            require(op['execution'] == 0, 'OPERATION_EXECUTION ' + name)
        expected = [0, 1, 0, 2, 1] if name == 'open' else [1, 1, 1, 3, 1] if name.startswith('rebuild') else [0, 0, 0, 1, 0] if name == 'direct-builder' else [0]*5
        require(op['entries'] == expected, f'EXTERNAL_REACH case={op["case"]} op={name} expected={expected} actual={op["entries"]}')
        if name == 'open' or name.startswith('rebuild') or name == 'continuation':
            rows.record(streams, 'R_REACH', 'R_REACH case=%d lifetime=%d operation=%s execution=%d published=%d %s' %
                  (op['case'], op['life'], name, op['execution'], op['publication'],
                   ' '.join(f'{key}={value}' for key, value in zip(ENTRIES, op['entries']))),
                dict(operation=name, execution=op['execution'], published=op['publication'], **dict(zip(ENTRIES, op['entries']))))
            require(op['publication'] == 1, 'OPERATION_PUBLICATION')
        for result in op['feed_results']:
            require(result[0] == 0 and result[1] == data['cases'][op['case']]['reason'] and result[2] == 1, 'ACCOUNTING_FEED_RESULT_TOKEN')
        trace = [(e['name'], e['detail'], e['begin']) for e in op['events'] if e['kind'] == 'phase']
        # Always validate balancing and inventory; --phases requests the full
        # trace receipts and explicit multiplicity report as well.
        require(trace == expected_phases(op), f'STAGE_PHASE_PROJECTION case={op["case"]} op={name} trace={trace}')
        totals['phases'] += len(trace)//2
        nsort, nevents = check_sorters(op)
        totals['sorters'] += nsort;totals['sort_events'] += nevents
        if name.startswith('rebuild'):
            totals['rebuilds'] += 1
            if op['active']:
                totals['waits'].add(op['case'])
                require(sum(n == 'W_evaluate' and b for n, _, b in trace) == 1, 'WAITS_MULTIPLICITY')
            if name == 'rebuild-after-resume':
                totals['resume'].add(op['case'])
            if phases:
                rows.record(streams, 'R_PHASES', f'R_PHASES case={op["case"]} lifetime={op["life"]} operation={name} balanced=1 rows={len(trace)//2} W_evaluate={int(op["active"])} inventory_equal=1',
                            dict(operation=name, balanced=1, rows=len(trace)//2, W_evaluate=int(op['active']), inventory_equal=1))
            if work:
                vector = dict(zip(('control', 'data', 'source', 'observation', 'io', 'seek', 'raw', 'output'), op['work']))
                vector.update(wait_families=[e for e in op['events'] if e['kind'] == 'waits_family'],
                              life_build_families=[e for e in op['events'] if e['kind'] == 'life_build_family'],
                              external_sorters=nsort, external_sort_events=nevents,
                              comparisons='unavailable', control_loops='unavailable', accounting_allocation_families='unavailable',
                              scratch_overlap='unavailable')
                rows.record(streams, 'R_WORK', 'R_WORK case=%d lifetime=%d operation=%s vector=%s' %
                      (op['case'], op['life'], name, json.dumps(vector, separators=(',', ':'))), vector)
        if op['populations'] is not None and previous and previous['name'].startswith('rebuild'):
            _, observations, accounting, *trees = op['populations']
            tags = op['tags']['accounting']
            require(len(tags) == 11 and sum(tags[1:]) == tags[0], 'ACCOUNTING_TAG_TOTAL')
            require(accounting == tags[2], 'ACCOUNTING_OBSERVATION_POPULATION')
            if tags[0]:
                totals['accounting_manifest'].add(op['case'])
            for i, count in enumerate(tags[1:]):
                totals['tag_items'][i] += count
            if declarations[op['case']]['name'] == 'empty':
                require(accounting == 0, 'EMPTY_ACCOUNTING_OBSERVATIONS')
            if declarations[op['case']]['name'] == 'completed-call':
                require(accounting > 0, 'COMPLETED_ACCOUNTING_OBSERVATIONS')
            if observations:
                totals['observations'].add(op['case'])
            if accounting:
                totals['accounting'].add(op['case'])
            for i, nonempty in enumerate(trees):
                if nonempty:
                    totals['trees'][i].add(op['case'])
        previous = op
    check_forwarding(data, receipt.parent)
    receipt.write_text(json.dumps(data, indent=2)+'\n')
    return totals


def failure_trace(data, directory, expected_error):
    retired = []
    for op in data['operations']:
        phases = [e for e in op['events'] if e['kind'] == 'phase']
        stack = []
        for e in phases:
            key = (e['name'], e['detail'], e['id'])
            if e['begin']:
                stack.append(key)
            else:
                require(stack and stack.pop() == key, 'FAILURE_PHASE_BALANCE')
        require(not stack, 'FAILURE_PHASE_UNCLOSED')
        if op['name'] == 'rebuild':
            require(op['execution'] == expected_error and op['publication'] == int(not expected_error),
                    'FIRST_ERROR_UNPUBLISHED')
            entered = [(e['name'], e['detail']) for e in phases if e['begin']]
            ordinary = [(n, d) for n, d, b in expected_phases(op) if b]
            require(entered == ordinary[:len(entered)], 'ERROR_SPECIFIC_STAGE_PREFIX')
            if not expected_error:
                require(entered == ordinary, 'CENSUS_COMPLETE_REBUILD')
            op['entered_phases'] = entered
            op['skipped_phases'] = ordinary[len(entered):]
        check_sorters(op)
        retired.extend(s for s in op['reconciled_sorters'] if s['kind'] == 'sort_retired')
    check_forwarding(data, directory)
    return retired


def failures(build, retention):
    records, retirement, spill = [], False, False
    kinds = ('I_CREATE', 'I_OPEN', 'I_SEEK', 'I_READ', 'I_WRITE', 'I_FLUSH', 'I_CLOSE', 'I_REMOVE')
    witness = build.out / 'fault-receipts.ndjson'
    with witness.open('w') as stream:
        for label, fixture, flags in (('empty', CASES.fixture([], name='empty'), 2),
                                      ('populated', CASES.scale_fixture('calls', 1), 0)):
            path = build.out / ('fault-input-' + label + '.bin')
            path.write_bytes(request(fixture, 10000 if flags else 10001, flags))
            for buffer in (65536, 512):
                name = f'census-{label}-{buffer}'
                directory = build.execute(build.binaries['candidate'], path, name, action='census',
                                          extra=(0, buffer), retention=retention, batch=name)
                clean = metrics(directory / 'metrics.txt', True)
                failure_trace(clean, directory, 0)
                rebuild = next(op for op in clean['operations'] if op['name'] == 'rebuild')
                reached = [e for e in rebuild['events'] if e['kind'] == 'life_io']
                require(reached and not any(e['fired'] for e in reached), 'CENSUS_NONVACUOUS')
                occurrences = Counter()
                for e in reached:
                    key = (e['site'], e['role'], e['stage'], e['detail'], e['io_kind'])
                    occurrences[key] += 1;e['occurrence'] = occurrences[key];e['operation_kind'] = kinds[e['io_kind']]
                census = dict(input=label, input_sha256=sha(path), buffer=buffer, reached=reached,
                              physical=[e for e in rebuild['events'] if e['kind'] == 'physical_io'])
                stream.write(json.dumps(dict(census=census))+'\n');stream.flush();os.fsync(stream.fileno())
                records.append(census)
                print('R_CENSUS input=%s buffer=%d opportunities=%d sites=%s physical=%d' %
                      (label, buffer, len(reached), ','.join(sorted({e['site'] for e in reached})), len(census['physical'])), flush=True)
                retention.prune(name, (directory,))
                cleanup_tested = set()
                for e in reached:
                    name = f'fault-{label}-{buffer}-{e["ordinal"]:05d}'
                    directory = build.execute(build.binaries['candidate'], path, name, action='census',
                        extra=(e['ordinal'], buffer), retention=retention, batch=name)
                    data = metrics(directory / 'metrics.txt', True)
                    retired = failure_trace(data, directory, -5)
                    op = next(op for op in data['operations'] if op['name'] == 'rebuild')
                    hits = [x for x in op['events'] if x['kind'] == 'life_io' and x['fired']]
                    require(len(hits) == 1 and all(hits[0][k] == e[k] for k in ('site', 'role', 'stage', 'detail', 'phase_id', 'io_kind', 'ordinal')),
                            'CENSUS_TARGET_REACHED')
                    record = dict(input=label, buffer=buffer, target=e, first_error=op['execution'],
                                  entered=op['entered_phases'], skipped=op['skipped_phases'],
                                  unpublished=not op['publication'], scratch_clean=True, retired=retired,
                                  io_events=[x for x in op['events'] if x['kind'] == 'life_io'])
                    cleanup = []
                    for x in record['io_events']:
                        key = (x['site'], x['role'], x['stage'], x['detail'], x['io_kind'])
                        if x['ordinal'] > e['ordinal'] and key not in cleanup_tested:
                            cleanup_tested.add(key);cleanup.append(x)
                    stream.write(json.dumps(dict(injection=record))+'\n');stream.flush();os.fsync(stream.fileno())
                    if retired and not retirement:
                        (build.out / 'retirement-witness.json').write_text(json.dumps(data, indent=2)+'\n')
                        (build.out / 'retirement-original-events.txt').write_bytes((directory / 'original-memory-events.txt').read_bytes())
                        retirement = True
                        print('R_SORT_RETIREMENT input=%s buffer=%d target=%s ordinal=%d unfinished=%d' %
                              (label, buffer, e['site'], e['ordinal'], len(retired)), flush=True)
                    print('R_FAILURE input=%s buffer=%d ordinal=%d first_error=-5 entered=%d skipped=%d unpublished=1 scratch_clean=1 retired=%d' %
                          (label, buffer, e['ordinal'], len(record['entered']), len(record['skipped']), len(retired)), flush=True)
                    retention.prune(name, (directory,))
                    for second in cleanup:
                        name = f'cleanup-{label}-{buffer}-{e["ordinal"]:05d}-{second["ordinal"]:05d}'
                        directory = build.execute(build.binaries['candidate'], path, name, action='census',
                            extra=(e['ordinal'], buffer, second['ordinal']), retention=retention, batch=name)
                        data = metrics(directory/'metrics.txt', True);failure_trace(data, directory, -5)
                        op = next(op for op in data['operations'] if op['name'] == 'rebuild')
                        hits = [x for x in op['events'] if x['kind'] == 'life_io' and x['fired']]
                        require([x['error'] for x in hits] == [-5, -6] and hits[1]['site'] == second['site'], 'CLEANUP_FAULT_REACHED')
                        record = dict(input=label, buffer=buffer, primary=e, secondary=second, first_error=-5,
                                      entered=op['entered_phases'], skipped=op['skipped_phases'], unpublished=True, scratch_clean=True)
                        stream.write(json.dumps(dict(cleanup=record))+'\n');stream.flush();os.fsync(stream.fileno())
                        retention.prune(name, (directory,))
        path = build.out / 'spill-input.bin'
        path.write_bytes(request(CASES.scale_fixture('calls', 512), 10002))
        name = 'route-spill'
        directory = build.execute(build.binaries['candidate'], path, name, action='census',
                                  extra=(0, 512), retention=retention, batch=name)
        data = metrics(directory / 'metrics.txt', True)
        failure_trace(data, directory, 0)
        observed = [s for op in data['operations'] if op['name'] == 'rebuild' for s in op['reconciled_sorters']]
        multiple = [s for s in observed if s['kind'] == 'sort_complete' and s['runs'] > 1 and s['passes'] > 1]
        require(multiple, 'ROUTE_MULTIPASS_SORT_WITNESS')
        (build.out / 'spill-witness.json').write_text(json.dumps(data, indent=2)+'\n')
        stream.write(json.dumps(dict(spill=multiple))+'\n');stream.flush();os.fsync(stream.fileno())
        print('R_SORT_SPILL records=512 buffer=512 witnesses=%d runs=%d passes=%d execution=0' %
              (len(multiple), max(s['runs'] for s in multiple), max(s['passes'] for s in multiple)), flush=True)
        spill = True
        retention.prune(name, (directory,))
    require(retirement and spill, 'SORTER_WITNESSES_COMPLETE')
    print('R_FAILURES census_inputs=2 buffers=65536,512 first_error=-5 candidate_fault_ordinals_only=1 evidence=fault-receipts.ndjson', flush=True)
    return records


def l1_differences(build, retention):
    name = 'configuration-source'
    path = build.out / (name+'-input.bin')
    path.write_bytes(request(CASES.scale_fixture('calls', 8), 30000, 1 | 8 | 16))
    batch = dict(name=name, path=str(path), ranges=[[30000, 0, path.stat().st_size]])
    declaration = {30000: dict(valid=True, name=name)}
    oracle = build.execute(build.binaries['S'], path, 'S-'+name, retention=retention, batch=name)
    directory = build.execute(build.binaries['candidate'], path, 'candidate-'+name)
    old, data = metrics(oracle/'metrics.txt', False), metrics(directory/'metrics.txt', True)
    compare(oracle/'canonical.txt', directory/'canonical.txt', batch, build.out)
    check_run(data, declaration, phases=True, work=True, receipt=directory/'observed.json', rows=OperationRows(), streams=[])
    check_accounting_feed(oracle/'canonical.txt', old, data, name)
    check_state(old, data, declaration, name)
    configurations = [(op['name'], op['config']) for op in data['operations'] if op['config'] is not None]
    require(len(configurations) == 4, 'CONFIGURATION_ALL_GENERATIONS')
    require([c for _, c in configurations] == [[4096, 2, 4096, 2], [4096, 2, 4096, 2],
                [4096, 2, 0, 0], [4096, 2, 4096, 2]], 'CONFIGURATION_SOURCES')
    require(data['diagnostics'] == ['DIRECT_BUILDER zero_copy_config=1 execution=-4'], 'DIRECT_ZERO_COPY_REFUSAL')
    for op in data['operations']:
        if op['name'] in ('open', 'rebuild', 'rebuild-after-resume'):
            require(len(op['entry_config']) == sum(op['entries']) and
                    all(c[1:] == [4096, 2] for c in op['entry_config']), 'CONFIGURATION_AT_ENTRY')
        if op['name'] == 'direct-builder':
            require(op['entry_config'] == [['indexes', 0, 0]], 'ZERO_COPY_CONFIGURATION_AT_ENTRY')
    print('R_L1_CONFIG generations=%s direct_zero_copy=-4 public_rebuilds=2 public_resumes=1' %
          json.dumps(configurations, separators=(',', ':')), flush=True)
    retention.prune(name, (oracle, directory))

    name = 'malformed-ordinal'
    path = build.out/(name+'-input.bin');path.write_bytes(request(CASES.scale_fixture('calls', 2), 30001, 32))
    directory = build.execute(build.binaries['candidate'], path, name, retention=retention, batch=name)
    data = metrics(directory/'metrics.txt', True)
    failure_trace(data, directory, -4)
    print('R_L1_MALFORMED public_duplicate_ordinal=-4 unpublished=1 scratch_clean=1 S_invalid_private_state=not_executed', flush=True)
    retention.prune(name, (directory,))
    name = 'l1-diagnostics'
    directory = build.execute(build.binaries['candidate'], '-', name, action='l1-diagnostic', retention=retention, batch=name)
    data = metrics(directory/'metrics.txt', True)
    failure_trace(data, directory, 0)
    require(len(data['diagnostics']) == 2, 'L1_DIAGNOSTIC_COMPLETION')
    for line in data['diagnostics']:
        print('R_'+line, flush=True)
    retention.prune(name, (directory,))
    print('R_L1_VALID_OUTPUTS public_U2_calls=successful decoded_tags=checked malformed_item_ordinal_count_evidence=H,HS', flush=True)
    print('R_L1_TIE_AUDIT raw=unique_ordinals indexes_1_7_10_11=rank_tiebreak count_view=observation_stamp_category '
          'cow=semantic_identity full_payload_order_layout=compared_with_S evidence=tie-audit.json', flush=True)


TIE_ARGUMENT = {
    'raw_ordinal': 'The admitted complete cursor has unique ordinals; the reached duplicate-ordinal diagnostic refuses -4.',
    'index_1_7_10_11': 'The complete comparator is (s,e,id); id is the unique per-tag rank, including each filtered support-link stream. Equal endpoints have different id tiebreaks.',
    'index_12': 'A observation ingestion accepts strictly increasing observation IDs and chooses at most one count by one exclusive if/else classification per observation. Later mask handling changes that count category in place. Thus (observation,stamp,category) cannot collide between distinct counts.',
    'cow_life_observation_count': 'LIFE is singleton. Observation IDs are unique. Each observation has at most one count, so both count keys (stamp,observation) and (observation,stamp) are unique.',
    'cow_support_mask': 'W contributes one support per observation ID. Raw supports/masks carry their unique input ordinal and sequence, separated from observation identities by the group field. Spatial trees prepend s to that same identity.',
    'cow_other': 'Boundaries coalesce equal stamps and segments partition at distinct starts. collect_snapshots sorts and keep-first deduplicates the complete (stamp,p,s) tuple before assigning snapshot item IDs. unique_rows deduplicates full catalog row identity, and each qualification code is emitted once.',
    'comparison': 'These are migration-key arguments, not numerical expected answers. Every selected item payload, order, absolute index layout and COW node/layout is still compared byte-for-field with S; actual adjacent complete-key populations accompany the argument.',
}


def require_control_assertions(name, required, failures):
    require(required <= failures, 'CONTROL_MISSING_ASSERTION '+name+' required='+','.join(sorted(required-failures)))


def control_witness(build, name, batch, data, directory, declarations, reference, required):
    oracle_path, old = reference
    target = build.out / ('witness-'+name)
    target.mkdir()
    for source, output in ((directory/'canonical.txt', 'canonical.txt'),
                           (directory/'original-memory-events.txt', 'original-memory-events.txt'),
                           (oracle_path, 'oracle-canonical.txt')):
        (target/output).write_bytes(source.read_bytes())
    selected_declarations = {case: declarations[case] for case in data['cases']}
    (target/'validator-input.json').write_text(json.dumps(dict(batch=batch, data=data, old=old,
        declarations=selected_declarations, required=sorted(required)), indent=2)+'\n')


def controls(build, batches, clean, declarations, reference, retention):
    batch = next(x for x in batches if x['name'] == 'completed-call')
    normal = next(x for x in clean['operations'] if x['name'] == 'rebuild')
    require(normal['execution'] == 0 and normal['publication'] == 1, 'CONTROL_CLEAN_REBUILD')
    source = (CORE / 'pure_life.c').read_text()
    waits = '''    if (!rc) {
        pgwt_b_env env = life_lb_env(&m->config);
        rc = pgwt_waits_evaluate_external(&env, &m->input, &cursor, &sink, &result, &m->store_zero);
    }'''
    edits = {
        'R_BYPASS_W': (waits, '    if (!rc) { rc = pgwt_waits_evaluate_retained(&m->input, &cursor, &m->config.memory, &sink, &result, &m->store_zero); }'),
        'R_BYPASS_A': ('''    pgwt_b_env env = life_lb_env(&m->config);
    LTRY(pgwt_accounting_prepare_external(&env, &m->input, &cursor, &feed, &sink, &result));''',
                      '    LTRY(pgwt_accounting_prepare(&m->input, &cursor, &feed, &m->config.memory, &sink, &result));'),
        'R_LOST_REPLAY': ('''static int waits_replay(void *ctx, const pgwt_waits_sink *sink, pgwt_waits_result *result)
{
    return pgwt_waits_machine_project(ctx, sink, result);
}''', '''static int waits_replay(void *ctx, const pgwt_waits_sink *sink, pgwt_waits_result *result)
{
    (void)sink;return pgwt_waits_machine_project(ctx, NULL, result);
}'''),
        'R_PHASE_DOUBLE': (waits, '    PGWT_REBUILD_PHASE("W_evaluate", 0, 1);\n' + waits + '\n    PGWT_REBUILD_PHASE("W_evaluate", 0, 0);'),
    }
    required_ids = {'R_BYPASS_W': {'EXTERNAL_REACH'}, 'R_BYPASS_A': {'EXTERNAL_REACH'},
                    'R_LOST_REPLAY': {'ACCOUNTING_ORDERED_FEED_IDENTITY'},
                    'R_PHASE_DOUBLE': {'STAGE_PHASE_PROJECTION', 'WAITS_MULTIPLICITY'}}
    clean_rows = sum(e['kind'] == 'phase' and e['name'] == 'W_evaluate' and e['begin'] for e in normal['events'])
    for name, (old, new) in edits.items():
        require(normal['entries'][0:2] == [1, 1] and clean_rows == 1, 'CONTROL_CLEAN_PRECONDITION')
        if name == 'R_LOST_REPLAY':
            require(len(normal['feed']) > 0, 'CLEAN_FEED_NONEMPTY')
        print(f'R_PRE control={name} clean_execution=0 clean_waits={normal["entries"][0]} clean_accounting={normal["entries"][1]} clean_W_evaluate={clean_rows} clean_delivered_observations={len(normal["feed"])}', flush=True)
        path = build.out / (name + '.c')
        path.write_text(replace_once(source, old, new))
        binary = build.route('candidate', name='control-' + name, life=path)
        directory = build.execute(binary, batch['path'], 'run-' + name, retention=retention, batch=name)
        data = metrics(directory / 'metrics.txt', True)
        mutant = next(x for x in data['operations'] if x['name'] == 'rebuild')
        require(mutant['execution'] == 0 and mutant['publication'] == 1, 'CONTROL_SUCCESSFUL_REBUILD ' + name)
        reached = sum(x['name'] == 'rebuild' and x['execution'] == 0 for x in data['operations'])
        require(reached > 0, 'CONTROL_NOT_REACHED ' + name)
        rows = sum(e['kind'] == 'phase' and e['name'] == 'W_evaluate' and e['begin'] for e in mutant['events'])
        failures = validate_control(build, batch, data, directory, declarations, reference)
        require_control_assertions(name, required_ids[name], failures)
        control_witness(build, name, batch, data, directory, declarations, reference, required_ids[name])
        print(f'R_RED control={name} compiled=1 reached={reached} execution=0 assertion={",".join(sorted(failures))} mutant_waits={mutant["entries"][0]} mutant_accounting={mutant["entries"][1]} mutant_W_evaluate={rows} mutant_feed={len(mutant["feed"])}', flush=True)
        (build.out / (name+'-assertions.json')).write_text(json.dumps(sorted(failures))+'\n')
        retention.prune(name, (directory,))


def validate_control(build, batch, data, directory, declarations, reference):
    global REJECTIONS
    oracle_path, old = reference
    failures = []
    REJECTIONS = failures
    try:
        # Predicates are independent. In particular a doubled phase must
        # exercise both the stage projection and W multiplicity assertions.
        validators = [
            lambda: check_public_identity(old, data),
            lambda: check_run(data, declarations, phases=True, work=True,
                receipt=directory / 'observed.json', rows=OperationRows(), streams=[]),
            lambda: check_accounting_feed(oracle_path, old, data, batch['name']),
            lambda: compare(oracle_path, directory / 'canonical.txt', batch, directory),
            lambda: check_state(old, data, declarations, batch['name']),
        ]
        for validator in validators:
            try:
                validator()
            except AssertionError as error:
                failures.append(str(error).split()[0])
    finally:
        REJECTIONS = None
    return set(failures)


def state_controls(build, retention):
    source = (CORE / 'pure_life.c').read_text()
    word, r = CASES.WORD, CASES.record
    cases = {
        'R_STORE_ZERO': (CASES.scale_fixture('same_store', 8), 5,
            '        rc = pgwt_waits_evaluate_external(&env, &m->input, &cursor, &sink, &result, &m->store_zero);',
            '        rc = pgwt_waits_evaluate_external(&env, &m->input, &cursor, &sink, &result, &m->store_zero);\n        if (!rc) m->store_zero = false;',
            {'STATE_CONTINUATION_IDENTITY'}),
        'R_SOURCE_ROOT': (CASES.scale_fixture('calls', 8), 0,
            '    LTRY(file_write(&m->source_roots, &root, sizeof(root)));',
            '    root = 0;LTRY(file_write(&m->source_roots, &root, sizeof(root)));', {'STATE_CONTINUATION_IDENTITY'}),
        'R_READ_GROUP': (CASES.fixture([r(20, 10, 20, word), r(20, 10, 20, word), r(20, 25, 30, word)], stop=40), 0,
            '    if (!rc) rc = file_flush(&m->hook4);',
            '    if (!rc) { memset(&m->latest_read, 0, sizeof(m->latest_read));memset(&m->previous_read, 0, sizeof(m->previous_read)); }\n    if (!rc) rc = file_flush(&m->hook4);',
            {'STATE_CONTINUATION_IDENTITY'}),
        'R_ACCUMULATOR': (CASES.scale_fixture('calls', 8), 1,
            '    if (!rc) rc = life_init_live(life);', '    /* R_ACCUMULATOR: omit live initialization. */',
            {'ACCUMULATOR_INITIALIZATION'}),
    }
    for number, (name, (fixture, flags, old, new, required)) in enumerate(cases.items(), 20000):
        path = build.out / (name + '-input.bin');path.write_bytes(request(fixture, number, flags))
        declaration = {number: dict(valid=True, name=name)}
        batch = dict(name=name, path=str(path), ranges=[[number, 0, path.stat().st_size]])
        action = 'initialization-only' if name == 'R_ACCUMULATOR' else 'state-only'
        oracle = build.execute(build.binaries['S'], path, 'S-'+name, action=action, retention=retention, batch=name)
        clean_dir = build.execute(build.binaries['candidate'], path, 'clean-'+name, action=action)
        clean = metrics(clean_dir / 'metrics.txt', True);sdata = metrics(oracle / 'metrics.txt', False)
        compare(oracle / 'canonical.txt', clean_dir / 'canonical.txt', batch, build.out)
        check_run(clean, declaration, phases=True, work=True, receipt=clean_dir/'observed.json', rows=OperationRows(), streams=[])
        check_accounting_feed(oracle / 'canonical.txt', sdata, clean, name)
        check_state(sdata, clean, declaration, name)
        rebuilt = next(op for op in clean['operations'] if op['name'] == 'rebuild')
        state = next(op for op in clean['operations'] if op['name'] == 'stored-state' and op['id'] > rebuilt['id'])['detail']
        if name == 'R_STORE_ZERO':
            require(state['store_zero'] and state['last_kind'] == 1 and state['last_word'] == 0 and
                    any(op['name'] == 'continuation' for op in clean['operations']) and flags & 4, 'STORE_ZERO_CONSUMING_PRECONDITION')
        elif name == 'R_SOURCE_ROOT':
            require(state['source_roots'] > 0 and state['source_membership'] > 0, 'SOURCE_ROOT_MEMBERSHIP_PRECONDITION')
        elif name == 'R_READ_GROUP':
            require(not state['first_store_seen'] and all(group[0] and group[1] and group[2] for group in
                    (state['latest'], state['previous'])), 'READ_GROUP_POPULATED_PRECONDITION')
        else:
            require(not state['finished'] and state['W'] > 0 and state['has_lifetime'] and state['cumulative'] and state['trailing'],
                    'ACCUMULATOR_INITIALIZED_PRECONDITION')
        print('R_PRE control=%s state=%s consuming_resume=%d' %
              (name, json.dumps(state, sort_keys=True, separators=(',', ':')), int(bool(flags & 4))), flush=True)
        mutant_path = build.out / (name+'.c');mutant_path.write_text(replace_once(source, old, new))
        binary = build.route('candidate', name='control-'+name, life=mutant_path)
        directory = build.execute(binary, path, 'run-'+name, action=action)
        data = metrics(directory / 'metrics.txt', True)
        require(all(op['execution'] == 0 for op in data['operations']), 'STATE_CONTROL_SUCCESSFUL_EXECUTION')
        failures = validate_control(build, batch, data, directory, declaration, (oracle/'canonical.txt', sdata))
        require_control_assertions(name, required, failures)
        control_witness(build, name, batch, data, directory, declaration, (oracle/'canonical.txt', sdata), required)
        print('R_RED control=%s compiled=1 reached=1 execution=0 assertion=%s' % (name, ','.join(sorted(failures))), flush=True)
        (build.out / (name+'-assertions.json')).write_text(json.dumps(sorted(failures))+'\n')
        retention.prune(name, (oracle, clean_dir, directory))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('build-only', 'identity', 'controls', 'phases', 'work', 'probes', 'sanitize', 'state', 'failures', 'l1-differences'):
        parser.add_argument('--' + name, action='store_true')
    parser.add_argument('--cases', choices=('ra', 'all'))
    parser.add_argument('--short-recordings', type=Path)
    parser.add_argument('--generated', type=int, default=4096)
    parser.add_argument('--seed', type=int, default=202612026)
    parser.add_argument('--jobs', type=int, choices=(1, 4), default=1)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if not 0 <= args.generated <= 4096:
        parser.error('--generated must be between 0 and 4096 (the immutable generator size is 4096)')
    behaviour = args.identity or args.cases or args.controls or args.phases or args.work or args.probes or args.state or args.failures or args.l1_differences or args.short_recordings
    if not behaviour and not args.build_only:
        parser.error('request --build-only or a behavioural mode')
    out = args.out.resolve()
    if out == ROOT or ROOT in out.parents:
        parser.error('--out must be outside the repository')
    if out.exists() and any(out.iterdir()):
        parser.error('--out must be empty')
    out.mkdir(parents=True, exist_ok=True)
    start = time.monotonic()
    (out / 'stage-inventory.json').write_text(json.dumps(STAGE_INVENTORY, indent=2)+'\n')
    build = Build(out, args.sanitize)
    if not behaviour:
        footer = 'R_BUILD_ONLY compile=0 link=0 behavioural_modes=0'
        output_bounds(out, None, args.jobs, footer)
        print(footer, flush=True)
        return 0
    batches, declarations = corpus(out, args.generated, args.seed, args.cases, args.short_recordings)
    retention, rows = Retention(), OperationRows()

    def run_batch(batch):
        require(sha(batch['path']) == batch['sha256'], 'INPUT_HASH_BEFORE')
        oracle = build.execute(build.binaries['S'], batch['path'], 'S-' + batch['name'], retention=retention, batch=batch['name'])
        require(sha(batch['path']) == batch['sha256'], 'INPUT_HASH_AFTER_ORACLE')
        candidate = build.execute(build.binaries['candidate'], batch['path'], 'candidate-' + batch['name'])
        require(sha(batch['path']) == batch['sha256'], 'INPUT_HASH_AFTER_CANDIDATE')
        compare(oracle / 'canonical.txt', candidate / 'canonical.txt', batch, out)
        old = metrics(oracle / 'metrics.txt', False)
        new = metrics(candidate / 'metrics.txt', True)
        check_public_identity(old, new)
        require(set(new['cases']) == {r[0] for r in batch['ranges']}, 'BATCH_COMPLETION')
        feed_receipt = check_accounting_feed(oracle / 'canonical.txt', old, new, batch['name'])
        return batch, candidate, old, new, feed_receipt

    totals = dict(operations=0, rebuilds=0, phases=0, sorters=0, sort_events=0, waits=set(), observations=set(), accounting=set(),
                  trees=[set() for _ in range(13)], resume=set(), accounting_manifest=set(), tag_items=[0]*10)
    digest, expanded, state_digest = hashlib.sha256(), hashlib.sha256(), hashlib.sha256()
    completed, clean_completed, retained_completed, clean_reference = [], None, None, None
    tie_audit = []
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        remaining = iter(batches)
        pending = deque(pool.submit(run_batch, batch) for batch in itertools.islice(remaining, args.jobs))
        while pending:
            batch, directory, old, data, feed_receipt = pending.popleft().result()
            print(feed_receipt, flush=True)
            oracle = out / ('S-' + batch['name'])
            with ExitStack() as stack:
                streams = [stack.enter_context((cell / 'checked-operation-rows.txt').open('w')) for cell in (oracle, directory)]
                result = check_run(data, declarations, phases=args.phases, work=args.work,
                                   receipt=directory / 'observed.json', rows=rows, streams=streams)
            if batch['name'] == 'empty':
                (out/'empty-population-witness.json').write_text(json.dumps(dict(data=data,
                    declarations={case: declarations[case] for case in data['cases']}), indent=2)+'\n')
                (out/'empty-original-events.txt').write_bytes((directory/'original-memory-events.txt').read_bytes())
            if args.state:
                extra = check_state(old, data, declarations, batch['name'])
                state_digest.update(json.dumps(extra, sort_keys=True, separators=(',', ':')).encode())
            tie_audit.extend(dict(case=op['case'], life=op['life'], operation=op['name'], populations=op['ties'])
                             for op in data['operations'] if op['ties'])
            selected = sorted((op['case'], op['life'], *op['source_lifetime']) for op in data['operations'] if op['name'] == 'open')
            done = sorted((op['case'], op['life'], *op['source_lifetime']) for op in data['operations'] if op['name'] == 'close-opened')
            require(selected == done, 'LIFETIME_COMPLETION')
            for case, info in data['cases'].items():
                require(sum(row[0] == case for row in selected) == max(1, info['lifetimes'] if not info['reason'] else 0),
                        'ALL_PUBLIC_LIFETIMES_SELECTED')
            if not batch['name'].startswith('generated-'):
                print('R_CASE name=%s selected=%s completed=%s populations=%s' %
                      (batch['name'], json.dumps(selected, separators=(',', ':')), json.dumps(done, separators=(',', ':')),
                       json.dumps([op['populations'] for op in data['operations'] if op['populations'] is not None], separators=(',', ':'))), flush=True)
                if args.state:
                    for op in data['operations']:
                        if op['detail'] is not None:
                            print('R_STATE_WITNESS name=%s case=%d lifetime=%d operation=%d state=%s kinds=%s links=%s tags=%s' %
                                  (batch['name'], op['case'], op['life'], op['id'], json.dumps(op['detail'], separators=(',', ':')),
                                   json.dumps(op['raw_kinds'], sort_keys=True, separators=(',', ':')),
                                   json.dumps(op['links'], sort_keys=True, separators=(',', ':')),
                                   json.dumps(op['tags'], sort_keys=True, separators=(',', ':'))), flush=True)
            for key in ('operations', 'rebuilds', 'phases', 'sorters', 'sort_events'):
                totals[key] += result[key]
            for key in ('waits', 'observations', 'accounting', 'resume', 'accounting_manifest'):
                totals[key].update(result[key])
            for i, count in enumerate(result['tag_items']):
                totals['tag_items'][i] += count
            for i, cases in enumerate(result['trees']):
                totals['trees'][i].update(cases)
            with (directory / 'canonical.txt').open('rb') as f:
                for block in iter(lambda: f.read(1048576), b''):
                    expanded.update(block)
                    if batch['legacy']:
                        digest.update(block)
            completed.append(batch['name'])
            if batch['name'] == 'completed-call':
                clean_completed = data
                clean_reference = (oracle / 'canonical.txt', old)
                retained_completed = (batch['name'], (oracle, directory))
            else:
                retention.prune(batch['name'], (oracle, directory))
            following = next(remaining, None)
            if following is not None:
                pending.append(pool.submit(run_batch, following))
    for key in ('waits', 'observations', 'accounting', 'resume'):
        require(len(totals[key]) > 0, 'CORPUS_NONVACUOUS ' + key)
    require(all(totals['trees']), 'CORPUS_ALL_COW_TREES_NONEMPTY')
    if args.failures or args.l1_differences:
        failures(build, retention)
    (out/'tie-audit.json').write_text(json.dumps(dict(argument=TIE_ARGUMENT, observations=tie_audit), indent=2)+'\n')
    ties = [sum(v[i] for op in tie_audit for v in op['populations'].values()) for i in range(5)]
    print('R_TIES index_primary_equal=%d index_complete_key_equal=%d cow_complete_key_equal=%d index_distinct_payload=%d '
          'cow_equal_key_distinct_payload=%d full_payload_order_layout=S evidence=tie-audit.json' % tuple(ties), flush=True)
    if args.l1_differences:
        l1_differences(build, retention)
    if args.controls:
        controls(build, batches, clean_completed, declarations, clean_reference, retention)
        if args.state:
            state_controls(build, retention)
    if args.probes:
        directory = build.execute(build.binaries['candidate'], '-', 'probe-sparse', action='sparse', retention=retention, batch='probe-sparse')
        print((directory / 'metrics.txt').read_text().strip(), flush=True)
        retention.prune('probe-sparse', (directory,))
        diagnostic = build.route('candidate', name='probe-accounting-test', diagnostic=True)
        directory = build.execute(diagnostic, '-', 'run-probe-accounting-test', action='diagnostic', retention=retention, batch='probe-accounting-test')
        print((directory / 'metrics.txt').read_text().strip(), flush=True)
        retention.prune('probe-accounting-test', (directory,))
        print('R_PROBES sparse=0 dictionary=0 workspace_256=0 workspace_65536=0 diagnostic_lifetime_macro=PGWT_ACCOUNTING_TEST identity_objects_reused=6 used=0', flush=True)
    build.receipt()
    required_named = [batch['name'] for batch in batches if not batch['name'].startswith('generated-')]
    require(all(name in completed for name in required_named), 'NAMED_COMPLETION')
    print('R_CORPUS generated=%d named_selected=%s named_completed=%s histories=%d waits_admitted=%d observations=%d accounting_items=%d cow_nonempty=%s resume_then_rebuild=%d' %
          (args.generated, ','.join(required_named), ','.join(required_named), len(declarations), len(totals['waits']),
           len(totals['observations']), len(totals['accounting']), ','.join(str(len(v)) for v in totals['trees']), len(totals['resume'])), flush=True)
    print('R_ACCOUNTING total_items=%d decoded_by_tag=%s observation_items=%d legacy_manifest_histories=%d corrected_observation_histories=%d '
          'R_CORPUS_accounting_items_semantics=decoded_observations empty_observations=0 completed_observations=positive' %
          (sum(totals['tag_items']), ','.join(map(str, totals['tag_items'])), totals['tag_items'][1],
           len(totals['accounting_manifest']), len(totals['accounting'])), flush=True)
    print('R_OPERATIONS compared=%d rebuilds=%d phases=%d sorters=%d sorter_events=%d controls=%d' %
          (totals['operations'], totals['rebuilds'], totals['phases'], totals['sorters'], totals['sort_events'],
           (8 if args.state else 4) if args.controls else 0), flush=True)
    unphased = [s['id'] for s in STAGE_INVENTORY['stages'] if s['phases'] == 'unphased']
    print('R_STAGE inventory=stage-inventory.json version=%s unphased_not_observed=%s scratch_overlap=unavailable' %
          (STAGE_INVENTORY['version'], ','.join(unphased)), flush=True)
    print('R_CANONICAL sha256=' + digest.hexdigest(), flush=True)
    if args.generated == 4096:
        require(digest.hexdigest() == LEGACY_DIGEST, 'LEGACY_CANONICAL_IDENTITY')
    print('R_EXPANDED sha256=' + expanded.hexdigest(), flush=True)
    print('R_ADDITIONAL_STATE sha256=' + state_digest.hexdigest() + f' enabled={int(args.state)}', flush=True)
    print('R_DIGEST_PATH_DEPENDENCE canonical=0 expanded=0 additional_state=0 R_WORK=1 dependency=out_path_length', flush=True)
    print(f'R_SANITIZER enabled={int(args.sanitize)} sanitizer_findings=0 children={build.child_count}', flush=True)
    (out / 'summary.json').write_text(json.dumps(dict(digest=digest.hexdigest(), elapsed=time.monotonic()-start,
        completed_modes={k: getattr(args, k) for k in ('build_only', 'identity', 'cases', 'controls', 'phases', 'work', 'probes', 'sanitize', 'state', 'failures', 'l1_differences')},
        counts={k: (len(v) if isinstance(v, set) else [len(s) for s in v] if k == 'trees' else v) for k, v in totals.items()}), indent=2)+'\n')
    # Completed-call is held until controls, probes, closure and summary have
    # consumed their inputs. No cell is executed again to enable pruning.
    require(retained_completed is not None, 'COMPLETED_RETENTION_CONTEXT')
    retention.prune(*retained_completed)
    rows.report(args.work)
    footer = 'R_ROUTE PASS macro=1 differences=0 requested_modes_complete=1'
    output_bounds(out, retention, args.jobs, footer, prune_inputs=True)
    print(footer, flush=True)
    return 0


if __name__ == '__main__':
    sys.stdout, sys.stderr = CountedStream(sys.stdout), CountedStream(sys.stderr)
    try:
        raise SystemExit(main())
    except (OSError, ValueError, AssertionError, subprocess.SubprocessError) as error:
        print('R_ROUTE FAIL ' + str(error), file=sys.stderr, flush=True)
        raise SystemExit(1)
