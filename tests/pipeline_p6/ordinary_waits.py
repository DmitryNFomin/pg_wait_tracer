#!/usr/bin/env python3
"""O_W: complete ordinary W migration comparison against pinned S.

Run with scripts/check-lock.sh. All extracted sources, mutation copies and
compiler/session artifacts are outside the repository. S is migration evidence;
the frozen independent answers remain authoritative. --all includes five shorts.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import struct

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
CORE = ROOT / 'src/core'
sys.path.insert(0, str(ROOT / 'tests'))
PIN = 'ecdcb1546e0d12ee3e1993dde15e38b14a32f5b0'
ROUTES = ('batch', 'retained_evaluate', 'retained_candidate', 'retained_call')
SHORTS_DEFAULT = Path.home() / 'pgwt-cache/long-recording-20261202/a1'
WIRE = struct.Struct('<6Q3I2H')
MAX = 2**64 - 1


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


U3 = module(HERE / 'external_waits.py', 'w0_u3')


def require(ok, label):
    if not ok:
        raise AssertionError(label)


class ExecutionError(RuntimeError):
    def __init__(self, args, result):
        self.result = result
        super().__init__(shlex.join(list(map(str, args))) + f' exit={result.returncode}\n' +
                         result.stdout.decode(errors='replace')[-4000:] +
                         result.stderr.decode(errors='replace')[-8000:])


def command(args, **kw):
    if '-c' in args or any(str(arg).endswith('.o') for arg in args):
        print('W_COMPILE ' + shlex.join(list(map(str, args))), flush=True)
    result = subprocess.run(list(map(str, args)), capture_output=True, timeout=1800, **kw)
    if result.returncode:
        raise ExecutionError(args, result)
    return result


def flags(macro):
    value = ['-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic',
             '-I' + str(CORE), '-I' + str(HERE)] + shlex.split(os.environ.get('CFLAGS', ''))
    if macro != 'unset':
        value += ['-DPGWT_P6_EXTERNAL_BUILD=' + macro]
    return value


def pinned(work):
    directory = work / 'pinned'
    directory.mkdir()
    for name, digest in U3.HASHES.items():
        data = subprocess.check_output(['git', 'show', PIN + ':src/core/' + name], cwd=ROOT)
        require(hashlib.sha256(data).hexdigest() == digest, 'ORACLE_PIN ' + name)
        (directory / name).write_bytes(data)
    print(f'ORACLE_PIN commit={PIN} sources=7 hashes=verified', flush=True)
    return directory


def dependency_inventory(path):
    text = path.read_text().replace('\\\n', '')
    names = shlex.split(text.partition(':')[2])
    rows = []
    for name in sorted(set(names)):
        source = Path(name).resolve()
        label = str(source.relative_to(ROOT)) if source.is_relative_to(ROOT) else 'temporary/' + source.name
        rows.append(dict(path=label, sha256=hashlib.sha256(source.read_bytes()).hexdigest()))
    require(rows, 'nonempty compiled dependency inventory')
    return rows


def build_shared(work, macro, driver='ordinary_waits.c'):
    compiler = shlex.split(os.environ.get('CC') or 'clang')
    common = flags(macro)
    pin = pinned(work)
    objects = []
    inventory = []
    for name in ('pure_waits', 'pure_accounting'):
        source = pin / (name + '.c')
        symbols = re.findall(r'^(?:int|bool|void) (pgwt_\w+)\(', source.read_text(), re.M)
        obj = work / ('oracle-' + name + '.o')
        command(compiler + common + ['-D' + n + '=oracle_' + n for n in symbols] +
                ['-MMD', '-MF', str(obj) + '.d', '-c', str(source), '-o', str(obj)])
        inventory.append(dict(object=obj.name, files=dependency_inventory(Path(str(obj) + '.d'))))
        objects.append(obj)
    for name in ('pure_sort', 'pure_stream', 'pure_normalize'):
        obj = work / (name + '.o')
        command(compiler + common + ['-MMD', '-MF', str(obj) + '.d', '-c', str(CORE / (name + '.c')), '-o', str(obj)])
        inventory.append(dict(object=obj.name, files=dependency_inventory(Path(str(obj) + '.d'))))
        objects.append(obj)
    obj = work / 'driver.o'
    command(compiler + common + ['-MMD', '-MF', str(obj) + '.d', '-c', str(HERE / driver), '-o', str(obj)])
    inventory.append(dict(object=obj.name, files=dependency_inventory(Path(str(obj) + '.d'))))
    objects.append(obj)
    print('W_BUILD_INVENTORY ' + json.dumps(dict(macro=macro, driver=driver, objects=inventory), sort_keys=True), flush=True)
    return compiler, common, objects, pin


def link_head(work, shared, source=None, extra_flags=()):
    compiler, common, objects, _ = shared
    binary = work / 'driver'
    command(compiler + common + list(extra_flags) + ['-MMD', '-MF', str(work / 'head.d'), '-c', str(source or CORE / 'pure_waits.c'),
                                                   '-o', str(work / 'head.o')])
    command(compiler + common + list(extra_flags) + list(map(str, objects)) +
            [str(work / 'head.o'), '-o', str(binary)])
    print('W_HEAD_INVENTORY ' + json.dumps(dependency_inventory(work / 'head.d'), sort_keys=True), flush=True)
    return binary


def run(binary, data=b'', mode='--batch', route='all', accounting=False, env=None):
    with tempfile.TemporaryDirectory(prefix='pgwt-w0-run-') as name:
        scratch = Path(name)
        result = command([binary, mode, scratch, route] + (['accounting'] if accounting else []),
                         input=data, env=env)
        require(not list(scratch.iterdir()), 'residual session scratch')
    require(not result.stderr, 'unexpected driver stderr ' + result.stderr.decode(errors='replace'))
    rows = []
    accounting_rows = []
    for line in result.stdout.decode().splitlines():
        if line.startswith('W_COMPARE '):
            rows.append(json.loads(line.partition(' ')[2]))
        elif line.startswith('W_ACCOUNTING '):
            accounting_rows.append(json.loads(line.partition(' ')[2]))
        else:
            require(line.startswith('W_RECORDING_DONE '), 'unknown driver output ' + line)
    require(rows, 'nonempty comparison')
    return rows, accounting_rows


REASONS = ('VALID MALFORMED_INPUT UNKNOWN_KIND RESERVED_FLAG FIELD_COMBINATION UNFINISHED '
           'TERMINAL_DUPLICATE TERMINAL_NOT_LAST WRITER_STATUS_UNKNOWN WRITER_CLOSE_FAILED '
           'WRITE_ERROR RUN_INVALID_RECORD ADMISSION_REFUSED PROGRAM_SKIPPED SETTINGS_CHANGED '
           'SETTING_UNSAFE TERMINAL_FAILED LIFETIME_AMBIGUOUS LIFETIME_STRUCTURE SEQUENCE_DUPLICATE '
           'SEQUENCE_REGRESSION SEQUENCE_GAP FIRST_FLAG').split()


def fixture_payload(fixture, stream):
    try:
        upstream = stream.validate_bytes(*stream.fixture_bytes(fixture))
    except stream.Malformed:
        upstream = stream.invalid('MALFORMED_INPUT')
    lives = upstream.get('lifetimes', [])
    reason = REASONS.index(upstream.get('reason') or 'VALID')
    windows = fixture.get('windows', [])
    stop = next((r['ts'] for r in upstream.get('run', {}).get('records', []) if r['kind'] == 78), 0)
    wakes = [r['end'] for r in upstream.get('run', {}).get('records', []) if r['kind'] == 73]
    wake_state = 0 if not wakes else 1 if len(wakes) > 1 else 3 if wakes[0] else 2
    payload = bytearray(struct.pack('<5Q', len(lives) or 1, len(windows), wake_state,
                                    wakes[0] if len(wakes) == 1 else 0, any(wakes)))
    for life in lives or [None]:
        records = life['observations'] if life else []
        payload.extend(struct.pack('<7Q', len(records), stop,
            life['exit_stamp'] if life and life['exit_stamp'] is not None else MAX,
            reason, bool(life), life['pid'] if life else 0,
            life['lifetime_index'] if life else 0))
        for i, record in enumerate(records):
            payload.extend(WIRE.pack(*(record.get(k, 0) for k in
                ('ts', 'end', 'pre0', 'pre1', 'slp0', 'slp1', 'pid', 'val', 'seq', 'kind', 'flags'))))
            payload.extend(struct.pack('<Q', 2**32 + i))
    for w in windows:
        valid = type(w) is list and len(w) == 2 and all(type(n) is int for n in w) and 0 <= w[0] < w[1] <= MAX
        payload.extend(struct.pack('<3Q', valid, w[0] if valid else 0, w[1] if valid else 0))
    return bytes(payload), upstream


def check_rows(rows, label):
    digest = hashlib.sha256()
    for r in rows:
        require(r['differences'] == r['token_differences'] == 0 and
                r['old_sha256'] == r['new_sha256'] and r['old_items'] == r['new_items'] and
                r['old_execution'] == r['new_execution'] == 0, label + ' ' + json.dumps(r))
        digest.update(r['route'].encode() + b'\0' + bytes.fromhex(r['new_sha256']))
    return digest.digest()


def history_group(task):
    binary, fixtures = task
    p2 = module(ROOT / 'tests/test_pipeline_p2.py', 'w0_p2_worker')
    stream, waits = p2.oracle_modules()
    payload = bytearray()
    lifetimes = 0
    expected = []
    for fixture, frozen in fixtures:
        _, answer = p2.reference(fixture, stream, waits)
        if frozen is not None:
            require(answer == frozen, 'independent/frozen disagreement ' + fixture.get('id', '<unnamed witness>'))
        encoded, upstream = fixture_payload(fixture, stream)
        payload.extend(encoded)
        lifetimes += len(upstream.get('lifetimes', [])) or 1
        truths = answer.get('lifetimes', [])
        for truth in truths or [dict(observations=[])]:
            expected.append(hashlib.sha256(U3.canonical_observations(truth['observations'])).hexdigest())
    rows, _ = run(binary, bytes(payload))
    require(len(rows) == 4*lifetimes and
            len({(r['history'], r['route']) for r in rows}) == 4*lifetimes,
            'one comparison per ordinary entry point and lifetime')
    require(set(r['route'] for r in rows) == set(ROUTES), 'ordinary entry points')
    require(len(expected) == lifetimes, 'independent lifetime inventory')
    for row in rows:
        if row['route'] in ('batch', 'retained_evaluate'):
            truth = expected[row['history']]
            require(row['old_observation_sha256'] == row['new_observation_sha256'] == truth,
                    'INDEPENDENT_W history=' + str(row['history']) + ' route=' + row['route'])
    return len(rows), check_rows(rows, 'O_W')


def histories(binary, total, seed, jobs):
    cases = module(ROOT / 'tests/pipeline_p2/cases.py', 'w0_cases')
    generated, _ = cases.generated(seed, 4608)
    fixtures = [(fixture, None) for _, fixture in generated[:total]]
    frozen = json.loads((ROOT / 'contracts/pure-waits-v1/expected.json').read_text())
    anchors = []
    for path in sorted((ROOT / 'contracts/pure-waits-v1/scenarios').glob('*.json')):
        fixture = json.loads(path.read_text())
        anchors.append((fixture, frozen[path.stem]))
    require(len(anchors) == 95, 'frozen population')
    fixtures = anchors + fixtures
    # One process per complete witness. Lifetimes within a witness must stay
    # together: several original mutations intentionally retain state across
    # those lifetimes, but never across unrelated fixtures.
    tasks = [(binary, [fixture]) for fixture in fixtures]
    if jobs == 1:
        results = list(map(history_group, tasks))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            results = list(pool.map(history_group, tasks))
    return sum(r[0] for r in results), hashlib.sha256(b''.join(r[1] for r in results)).digest()


def recording_payload(evidence, name):
    replay = module(ROOT / 'tests/pure_pipeline_load/replay.py', 'w0_replay')
    ident = replay.identity(evidence / name)
    require(ident['identity'] == 'PASS' and not ident['framing'], 'recording identity ' + name)
    raw = b''.join(replay.chunks(ident['directory'] / 'capture.stream.gz'))
    require(hashlib.sha256(raw).hexdigest() == ident['raw_sha256'] and len(raw) == ident['raw_bytes'], 'fed archive identity')
    payload = bytearray()
    offset = ordinal = n = 0
    while offset < len(raw):
        row = raw[offset:offset+64]
        require(len(row) == 64, 'recording framing')
        kind = struct.unpack_from('<H', row, 60)[0]
        size = struct.unpack_from('<I', row, 56)[0] if kind == 90 else 64
        require(size >= 64, 'recording record size')
        if kind != 90:
            payload.extend(row)
            payload.extend(struct.pack('<2Q', ordinal, offset))
            n += 1
        offset += size
        ordinal += 1
    require(offset == len(raw) and n == ident['ordinary_records'], 'ordinary record inventory')
    print(f'W_INPUT recording={name} bytes={len(raw)} sha256={ident["raw_sha256"]}', flush=True)
    return struct.pack('<3Q', n, ('OK', 'ERROR', 'UNKNOWN').index(ident['writer_close']), int(ident['writer_errors'])) + payload


def controls(work):
    shared = build_shared(work, '0')
    p2 = module(ROOT / 'tests/test_pipeline_p2.py', 'w0_p2_control')
    stream, _ = p2.oracle_modules()
    path = next(p for p in (ROOT / 'contracts/pure-waits-v1/scenarios').glob('02-*.json'))
    payload, _ = fixture_payload(json.loads(path.read_text()), stream)
    source = (CORE / 'pure_waits.c').read_text()
    before = '        int rc=sink->emit(sink->ctx,PGWT_WAITS_UPSERT,&o);'
    require(source.count(before) == 1, 'HEAD-only duration control anchor')
    changed = work / 'head-only.c'
    changed.write_text('void pgwt_p2_mutant_reached(void);\n' + source.replace(before,
        '        if (o.duration_ns.present) { pgwt_p2_mutant_reached(); ++o.duration_ns.value; }\n' + before))
    binary = link_head(work, shared, changed)
    rows, _ = run(binary, payload, route='batch')
    require(any(r['hits'] and r['differences'] and r['old_sha256'] != r['new_sha256'] and
                r['changed_fields'] == ['duration_ns'] and r['old_items'] == r['new_items'] and
                r['old_execution'] == r['new_execution'] == r['token_differences'] == 0 for r in rows),
            'HEAD-only macro-0 duration_ns control survived')
    print('O_W_CONTROL RED macro=0 mutation=HEAD_only_duration_ns built=1 reached=1 assertion=duration_ns+complete_ordered_W differences=1', flush=True)
    binary = link_head(work, shared, shared[3] / 'pure_waits.c')
    rows, _ = run(binary, payload)
    check_rows(rows, 'S-for-HEAD')
    print('O_W_CONTROL PASS macro=0 substitution=S_for_HEAD equal=1 differences=0', flush=True)


def retained_controls(work, macros):
    p2 = module(ROOT / 'tests/test_pipeline_p2.py', 'w0_retained_control')
    stream, _ = p2.oracle_modules()
    fixture = json.loads(next((ROOT / 'contracts/pure-waits-v1/scenarios').glob('02-*.json')).read_text())
    payload, _ = fixture_payload(fixture, stream)
    source = (CORE / 'pure_waits.c').read_text()
    anchor = 'o->duration_ns=some(r->end-r->ts);'
    require(source.count(anchor) == 1, 'retained_call duration anchor')
    changed = 'void pgwt_p2_mutant_reached(void);\n' + source.replace(
        anchor, 'pgwt_p2_mutant_reached();o->duration_ns=some(r->end-r->ts+1);', 1)

    def sensitive(rows):
        require(any(r['hits'] and r['old_execution'] == r['new_execution'] == 0 and
                    r['token_differences'] == 0 and r['changed_fields'] == ['duration_ns'] and
                    r['old_sha256'] != r['new_sha256'] for r in rows),
                'RETAINED_CALL_DURATION_SENSITIVITY')

    for macro in macros:
        directory = work / ('retained-' + macro)
        directory.mkdir()
        shared = build_shared(directory, macro)
        path = directory / 'retained-duration.c'
        path.write_text(changed)
        rows, _ = run(link_head(directory, shared, path), payload, route='retained_call')
        sensitive(rows)
        print(f'O_W_CONTROL RED macro={macro} name=retained_call_duration witness=02-epoll '
              'built=1 reached=1 assertion=duration_ns', flush=True)
        rows, _ = run(link_head(directory, shared, shared[3] / 'pure_waits.c'),
                      payload, route='retained_call')
        try:
            sensitive(rows)
        except AssertionError as error:
            require(str(error) == 'RETAINED_CALL_DURATION_SENSITIVITY', 'unrelated sensitivity failure')
            print(f'O_W_CONTROL RED macro={macro} name=S-for-candidate '
                  'assertion=RETAINED_CALL_DURATION_SENSITIVITY', flush=True)
        else:
            raise AssertionError('S-for-candidate sensitivity control survived')
        # A stateful fault is dormant in each independent witness and fires
        # only if two complete witnesses accidentally share a process.
        contaminated = source.replace(anchor,
            'static unsigned g1_seen;'+anchor+
            'if (++g1_seen>4) { pgwt_p2_mutant_reached();++o->duration_ns.value; }', 1)
        path.write_text('void pgwt_p2_mutant_reached(void);\n' + contaminated)
        binary = link_head(directory, shared, path)
        for _ in range(2):
            isolated, _ = run(binary, payload, route='retained_call')
            check_rows(isolated, 'COMPLETE_WITNESS_ISOLATION')
        joined, _ = run(binary, payload+payload, route='retained_call')
        try:
            check_rows(joined, 'COMPLETE_WITNESS_ISOLATION')
        except AssertionError as error:
            require(str(error).startswith('COMPLETE_WITNESS_ISOLATION '), 'unrelated contamination failure')
            print(f'O_W_CONTROL RED macro={macro} name=cross-witness-state-contamination '
                  'built=1 reached=1 assertion=COMPLETE_WITNESS_ISOLATION', flush=True)
        else:
            raise AssertionError('cross-witness state contamination control survived')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all', action='store_true')
    parser.add_argument('--macros', default='unset,0,1')
    parser.add_argument('--generated', type=int, default=4096)
    parser.add_argument('--seed', type=int, default=202612026)
    parser.add_argument('--jobs', type=int, choices=(1, 4), default=1)
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--build-only', action='store_true')
    parser.add_argument('--short-recordings', type=Path, default=SHORTS_DEFAULT)
    args = parser.parse_args()
    require(args.all or args.controls or args.build_only, 'select --all, --controls or --build-only')
    require(0 <= args.generated <= 4096, 'generated range')
    macros = args.macros.split(',')
    require(macros and all(m in ('unset', '0', '1') for m in macros), 'macro selection')
    if args.all or args.build_only:
        combined = []
        before = U3.MEMORY.listing(args.short_recordings) if args.all else None
        for macro in macros:
            with tempfile.TemporaryDirectory(prefix='pgwt-ordinary-w-') as name:
                work = Path(name)
                binary = link_head(work, build_shared(work, macro))
                print(f'O_W_BUILD PASS macro={macro} strict_C11=1', flush=True)
                if args.build_only:
                    continue
                n, digest = histories(binary, args.generated, args.seed, args.jobs)
                parts = [digest]
                rows, _ = run(binary, mode='--shapes')
                require(len(rows) == 28, 'seven U3 shapes by four ordinary entry points')
                parts.append(check_rows(rows, 'U3 family shapes'))
                for short in U3.MEMORY.SHORTS:
                    rows, _ = run(binary, recording_payload(args.short_recordings, short), mode='--recording')
                    parts.append(check_rows(rows, short))
                    print(f'O_W_RECORDING PASS macro={macro} name={short} comparisons={len(rows)} differences=0', flush=True)
                digest = hashlib.sha256(b''.join(parts)).hexdigest()
                combined.append(digest)
                print(f'O_W PASS macro={macro} jobs={args.jobs} frozen=95 generated={args.generated} seed={args.seed} '
                      f'comparisons={n} shapes=7 recordings=5 sha256={digest} differences=0 source_token_differences=0', flush=True)
        if args.all:
            require(len(set(combined)) == 1, 'macro canonical digests differ')
            require(before == U3.MEMORY.listing(args.short_recordings), 'recording tree changed')
    if args.controls:
        with tempfile.TemporaryDirectory(prefix='pgwt-w0-control-') as name:
            controls(Path(name))
            retained_controls(Path(name), macros)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (AssertionError, OSError, RuntimeError, subprocess.SubprocessError) as error:
        print('O_W_ERROR ' + str(error), file=sys.stderr, flush=True)
        sys.exit(1)
