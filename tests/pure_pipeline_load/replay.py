#!/usr/bin/env python3
"""Kept-recording engine replay, finished mode (P6 round 2; Refs #1007).

    python3 -B tests/pure_pipeline_load/replay.py --evidence-dir <kept-L-evidence> \
        --engine-command <real-engine-driver> --allowances 268435456,1073741824,4294967296 \
        --modes finished,checkpoint --output-dir <external-dir>

Inputs are the recordings of one kept long-recording evidence directory: every
subdirectory holding capture.stream.gz with its capture.stream.archive.json
(declared raw_bytes/raw_sha256) and capture.json (the writer's actual close
evidence: close_status, write_errors). The evidence directory is only read.

Identity: each archive is decompressed once and its raw bytes are hashed,
counted and framed (64-byte records; legacy kind-90 checkpoints consumed whole
by their declared length). Every cell then streams the same archive again into
the engine and rehashes exactly the bytes it fed, so no cell can evaluate
bytes other than the identity-checked ones. Any identity failure refuses every
cell of the run; the engine is never started.

Finished mode runs the engine driver (tests/pure_pipeline_load/engine.c:
normaliser WHOLE mode, accounting wake, per-lifetime pgwt_life open/rebuild
with an actual-finish cut and one finished projection) once per recording and
allowance. Checkpoint mode waits for P7 and prints NOT_IMPLEMENTED. The
kind-90 records are legacy k22sync checkpoints, not production K containers;
no sync receipt is inferred from them. Elapsed times are printed, never
asserted. Recording facts copied from capture.json are labelled SUPPLIED.

--build-engine PATH compiles the engine driver (CC, default clang) and exits.
--make-prefix-evidence SRC --prefix-bytes N writes a prefix copy of every
recording of SRC (framing-complete, at most N raw bytes) into --output-dir,
with its own declared identity, for small proofs; SRC is only read.
"""
import argparse
import errno
import hashlib
import json
import os
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHUNK = 8 << 20
CHECKPOINT_KIND = 90
MAX_CHECKPOINT_BYTES = 64 + ((34 + 512 + 4 * 4096) * 8 + 324 + 63) // 64 * 64
KIND90 = b'\x5a\x00'
MODES = ('finished', 'checkpoint')
CONTAINER = 'legacy-k22sync-kind90'


BUILD_MACRO = 0


SANITIZER_MARKERS = ('AddressSanitizer', 'UndefinedBehaviorSanitizer', 'runtime error:')


def reject_sanitizers(run):
    for value in (run.stdout, run.stderr):
        if isinstance(value, bytes):
            value = value.decode(errors='replace')
        if value and any(marker in value for marker in SANITIZER_MARKERS):
            raise AssertionError('sanitizer diagnostic in subprocess output: ' + value)


def engine_plan(engine, raw_bytes, allowance, largest=None, available=None):
    command = engine + ['--plan', '--raw-bytes', str(raw_bytes), '--allowance', str(allowance)]
    if largest is not None:
        command += ['--largest-lifetime-records', str(largest)]
    if available is not None:
        command += ['--available-bytes', str(available)]
    run = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
    if run.returncode == 2:
        raise ValueError('invalid scalar declaration for engine plan')
    if run.returncode or run.stderr or 'ENGINE_PLAN' not in parse_lines(run.stdout):
        raise Refusal('planning failed: ' + run.stdout + run.stderr)
    return parse_lines(run.stdout)['ENGINE_PLAN']


def launch_engine(command):
    return subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def scratch_free(directory):
    space = os.statvfs(directory)
    return space.f_bavail * space.f_frsize


class Refusal(Exception):
    pass


def chunks(path):
    """Decompressed bytes of one .gz archive (all members), in order."""
    with open(path, 'rb') as f:
        d = zlib.decompressobj(16 + zlib.MAX_WBITS)
        started = members = 0
        while True:
            block = f.read(CHUNK)
            if not block:
                break
            while block:
                started = 1
                out = d.decompress(block)
                if out:
                    yield out
                if d.eof:
                    members += 1
                    block = d.unused_data
                    d = zlib.decompressobj(16 + zlib.MAX_WBITS)
                    started = 0
                else:
                    block = b''
        if started or not members:
            raise Refusal('truncated or empty gzip archive')


class Framer:
    """Counts 64-byte records and whole kind-90 checkpoints across chunks."""

    def __init__(self):
        self.buf = bytearray()
        self.records = self.checkpoints = self.checkpoint_bytes = self.ordinary = 0
        self.consumed = 0
        self.framing = None

    def feed(self, data):
        if self.framing:
            return
        buf = self.buf
        buf += data
        pos = 0
        while True:
            search = pos
            found = -1
            while True:
                f = buf.find(KIND90, search)
                if f < 0:
                    break
                if f - pos >= 60 and (f - pos) % 64 == 60:
                    found = f
                    break
                search = f + 1
            if found < 0:
                n = (len(buf) - pos) // 64
                self.ordinary += n
                self.records += n
                pos += n * 64
                break
            header = found - 60
            n = (header - pos) // 64
            self.ordinary += n
            self.records += n
            pos = header
            size = struct.unpack_from('<I', buf, header + 56)[0]
            if size < 64 or size % 64 or size > MAX_CHECKPOINT_BYTES:
                self.framing = 'invalid checkpoint size at %d' % (self.consumed + header)
                return
            if header + size > len(buf):
                break
            self.records += 1
            self.checkpoints += 1
            self.checkpoint_bytes += size
            pos = header + size
        del buf[:pos]
        self.consumed += pos

    def finish(self):
        if not self.framing and self.buf:
            if len(self.buf) >= 64 and struct.unpack_from('<H', self.buf, 60)[0] == CHECKPOINT_KIND:
                self.framing = 'incomplete checkpoint body at %d' % self.consumed
            else:
                self.framing = 'incomplete ordinary header at %d' % self.consumed
        return self.framing


def recordings(evidence, names=None):
    """The kept recordings: --recordings, else the captures result.json reports
    findings for (by capture.json name: the hour-long baseline and injected
    runs), else every capture. Control-step captures are not engine inputs."""
    found = []
    for child in sorted(evidence.iterdir()):
        if child.is_dir() and (child / 'capture.stream.gz').is_file() and \
                (child / 'capture.stream.archive.json').is_file():
            found.append(child)
    if names is not None:
        chosen = [child for child in found if child.name in names]
        missing = sorted(set(names) - {child.name for child in chosen})
        if missing:
            raise Refusal('requested recordings missing: ' + ','.join(missing))
        return chosen, 'option'
    result = evidence / 'result.json'
    if result.is_file():
        findings = json.loads(result.read_text()).get('state', {}).get('findings', {})
        chosen = []
        for child in found:
            capture = child / 'capture.json'
            if capture.is_file() and json.loads(capture.read_text()).get('name') in findings:
                chosen.append(child)
        if len(chosen) != len(findings):
            raise Refusal('result.json findings do not match capture names')
        return chosen, 'result.json'
    return found, 'all'


def writer_evidence(capture):
    close = capture.get('close_status')
    errors = capture.get('write_errors')
    close = close if close in ('OK', 'ERROR') else 'UNKNOWN'
    errors = str(errors) if isinstance(errors, int) and not isinstance(errors, bool) and errors >= 0 else 'unknown'
    return close, errors


def identity(directory):
    archive = json.loads((directory / 'capture.stream.archive.json').read_text())
    capture_path = directory / 'capture.json'
    capture = json.loads(capture_path.read_text()) if capture_path.is_file() else {}
    fmt = directory / 'capture.stream.format'
    declared_format = fmt.read_text().strip() if fmt.is_file() else None
    digest = hashlib.sha256()
    framer = Framer()
    size = 0
    started = time.monotonic()
    error = None
    try:
        for data in chunks(directory / 'capture.stream.gz'):
            digest.update(data)
            framer.feed(data)
            size += len(data)
    except (zlib.error, OSError, EOFError, Refusal) as caught:
        error = 'archive: ' + str(caught)
    framing = framer.finish()
    actual = digest.hexdigest()
    reasons = []
    if error:
        reasons.append(error)
    if actual != archive.get('raw_sha256'):
        reasons.append('raw_sha256 differs from capture.stream.archive.json')
    if size != archive.get('raw_bytes'):
        reasons.append('raw_bytes differs from capture.stream.archive.json')
    if declared_format not in (None, '64'):
        reasons.append('capture.stream.format is not 64')
    close, errors = writer_evidence(capture)
    return dict(recording=directory.name, directory=directory, raw_bytes=size, raw_sha256=actual,
                declared_bytes=archive.get('raw_bytes'), declared_sha256=archive.get('raw_sha256'),
                identity='PASS' if not reasons else 'FAIL', reasons=reasons,
                records=framer.records, checkpoints=framer.checkpoints,
                checkpoint_bytes=framer.checkpoint_bytes, ordinary_records=framer.ordinary,
                framing=framing, writer_close=close, writer_errors=errors,
                supplied=dict(final_counters=capture.get('final_counters'), seconds=capture.get('seconds'),
                              recorder_exit=capture.get('recorder_exit')),
                elapsed=time.monotonic() - started)


def parse_lines(text):
    lines = {}
    for line in text.splitlines():
        head, _, rest = line.partition(' ')
        if head in ('ENGINE_PLAN', 'ENGINE_ADMISSION', 'ENGINE_CONFIG', 'ENGINE_INPUT', 'ENGINE_COST', 'ENGINE_B', 'RESOURCE_LIMIT', 'ENGINE_OUTCOME', 'ENGINE_MEMBERSHIPS'):
            fields = {}
            for token in rest.split():
                key, sep, value = token.partition('=')
                if sep:
                    fields[key] = value
            lines[head] = fields
    return lines


def run_cell(engine, ident, allowance, output, largest=None):
    name = '%s-%d' % (ident['recording'], allowance)
    scratch = output / (name + '-scratch')
    log = output / (name + '-engine.log')
    if scratch.exists():
        raise Refusal('scratch directory already exists: ' + str(scratch))
    scratch.mkdir()
    def preflight(text, status, code=0):
        scratch.rmdir()
        log.write_text(text)
        return dict(recording=ident['recording'], allowance=allowance, mode='finished', exit=code,
                    wall_s=0.0, fed_bytes=0, fed_complete=False, scratch_residual=0, log=str(log),
                    engine=parse_lines(text), outcome=status,
                    problems=[] if not code else ['scratch free-space probe failed'], plan=plan)
    try:
        plan = engine_plan(engine, ident['raw_bytes'], allowance, largest)
    except BaseException:
        scratch.rmdir()
        raise
    if plan['verdict'] != 'ADMISSIBLE':
        return preflight('ENGINE_OUTCOME outcome=REFUSED verdict=%s scratch_scope=%s scratch_need=%s\n' %
                         (plan['verdict'], plan['scratch_scope'], plan['scratch_need']), plan['verdict'])
    need = int(plan['scratch_need'])
    try:
        free = scratch_free(scratch)
    except OSError as error:
        return preflight('ENGINE_OUTCOME outcome=ERROR execution=IO rc=-3 operation=scratch.statvfs '
                         'errno=%d error=%s\n' % (error.errno, errno.errorcode.get(error.errno, 'OTHER')), 'ERROR', 2)
    if free < need:
        return preflight('ENGINE_OUTCOME outcome=REFUSED verdict=DISK_INSUFFICIENT '
                         'scratch_scope=%s scratch_need=%d scratch_free=%d\n' % (plan['scratch_scope'], need, free), 'DISK_INSUFFICIENT')
    command = engine + ['--allowance', str(allowance), '--scratch', str(scratch),
                        '--ordinary-bytes', str(ident['ordinary_records'] * 64),
                        '--raw-bytes', str(ident['raw_bytes']),
                        '--writer-close', ident['writer_close'], '--writer-errors', ident['writer_errors']]
    if largest is not None:
        command += ['--largest-lifetime-records', str(largest)]
    digest = hashlib.sha256()
    fed = 0
    early = False
    feed_error = None
    started = time.monotonic()
    admission_problem = None
    with open(log, 'wb') as sink:
        proc = launch_engine(command)
        # A pipe and flushed acknowledgement make even an execution-side
        # free-space race refuse before the archive is reread or fed.
        first = proc.stdout.readline()
        sink.write(first)
        admitted = parse_lines(first.decode(errors='replace')).get('ENGINE_ADMISSION')
        expected = {k: v for k, v in plan.items() if k not in ('available_bytes', 'capacity_source')}
        if admitted is not None and admitted != expected:
            admission_problem = 'D.PLAN_MATCH'
            proc.terminate()
        import threading
        drain = threading.Thread(target=lambda: shutil.copyfileobj(proc.stdout, sink), daemon=True)
        drain.start()
        try:
            if admitted is not None and admission_problem is None:
                for data in chunks(ident['directory'] / 'capture.stream.gz'):
                    digest.update(data)
                    try:
                        proc.stdin.write(data)
                        fed += len(data)
                    except BrokenPipeError:
                        early = True
                        break
        except (zlib.error, OSError, EOFError, Refusal) as error:
            feed_error = 'archive reread failed: ' + str(error)
        finally:
            try:
                proc.stdin.close()
            except BrokenPipeError:
                early = True
            drain.join()
            proc.stdout.close()
            code = proc.wait()
    wall = time.monotonic() - started
    residual = sum(1 for _ in scratch.rglob('*'))
    shutil.rmtree(scratch)
    log_text = log.read_text(errors='replace')
    lines = parse_lines(log_text)
    outcome = lines.get('ENGINE_OUTCOME', {})
    cell = dict(recording=ident['recording'], allowance=allowance, mode='finished', exit=code, wall_s=round(wall, 3),
                fed_bytes=fed, fed_complete=not early, scratch_residual=residual, log=str(log), engine=lines)
    status = outcome.get('outcome')
    problems = [feed_error] if feed_error else []
    if any(marker in log_text for marker in SANITIZER_MARKERS):
        problems.append('sanitizer diagnostic in engine log')
    if admission_problem:
        problems.append(admission_problem)
    disk_refused = status == 'REFUSED' and outcome.get('verdict') == 'DISK_INSUFFICIENT'
    if disk_refused:
        try:
            valid = int(outcome['scratch_need']) == need and 0 <= int(outcome['scratch_free']) < need
        except (KeyError, ValueError):
            valid = False
        if not valid or 'ENGINE_INPUT' in lines or 'ENGINE_B' in lines:
            problems.append('invalid up-front disk refusal')
    elif status == 'REFUSED' and outcome.get('verdict') in ('ESTIMATE_OVERFLOW', 'SPACE_OVERFLOW', 'ALLOWANCE_TOO_SMALL'):
        if 'ENGINE_INPUT' in lines or 'ENGINE_ADMISSION' in lines:
            problems.append('invalid early resource refusal')
    elif status in ('COMPLETED', 'REFUSED', 'ESTIMATE_EXCEEDED'):
        consumed = lines.get('ENGINE_INPUT', {})
        if early or digest.hexdigest() != ident['raw_sha256'] or fed != ident['raw_bytes']:
            problems.append('fed bytes differ from the identity-checked input')
        if consumed.get('raw_bytes') != str(ident['raw_bytes']) or consumed.get('records') != str(ident['records']) or \
                consumed.get('checkpoints') != str(ident['checkpoints']):
            problems.append('engine consumed a different stream than identity framed')
    if status not in ('COMPLETED', 'REFUSED', 'RESOURCE_LIMIT', 'ESTIMATE_EXCEEDED') or code != 0:
        problems.append('engine exit %d outcome %s' % (code, status))
    if residual:
        problems.append('scratch residue %d entries' % residual)
    cost = lines.get('ENGINE_COST', {})
    if cost and cost.get('scratch_need') != str(need):
        problems.append('engine scratch estimate differs from runner')
    resource_refusals = ('LIFETIME_DECLARATION_EXCEEDED', 'ESTIMATE_OVERFLOW', 'SPACE_OVERFLOW', 'ALLOWANCE_TOO_SMALL')
    bucket = outcome.get('verdict') if outcome.get('verdict') in resource_refusals else status
    cell['outcome'] = ('DISK_INSUFFICIENT' if disk_refused else bucket) if not problems else 'ERROR'
    cell['plan'] = plan
    cell['problems'] = problems
    return cell


def cell_line(cell):
    e = cell.get('engine', {})
    cost, b, out, lim = e.get('ENGINE_COST', {}), e.get('ENGINE_B', {}), e.get('ENGINE_OUTCOME', {}), \
        e.get('RESOURCE_LIMIT')
    parts = ['CELL recording=%s allowance=%d mode=%s outcome=%s' % (cell['recording'], cell['allowance'],
                                                                     cell['mode'], cell['outcome'])]
    if cell['mode'] == 'checkpoint':
        parts.append('reason=' + cell['reason'])
        return ' '.join(parts)
    if cell.get('reason'):
        parts.append('reason=' + cell['reason'])
        return ' '.join(parts)
    for key in ('verdict', 'lifetimes', 'evaluated', 'output_bytes', 'output_fnv', 'execution', 'rc',
                'operation', 'errno', 'error', 'normalize_phase', 'disk_free_at_error', 'scratch_scope', 'scratch_need', 'scratch_free'):
        if key in out:
            parts.append('%s=%s' % (key, out[key]))
    for key in ('policy', 'macro', 'declared_largest_lifetime', 'declaration_source', 'whole_run_estimate',
                'whole_run_status', 'information_only', 'used_for_admission', 'lifetime_buffer', 'fan_in'):
        if key in cell.get('plan', {}):
            parts.append('%s=%s' % (key, cell['plan'][key]))
    if lim:
        parts.append('limit=%s used=%s requested=%s' % (lim.get('limit'), lim.get('used'), lim.get('requested')))
    for key in ('peak_charged', 'peak_rss', 'disk_peak', 'disk_amplification', 'disk_peak_build', 'scratch_scope', 'scratch_need',
                'disk_free_start', 'disk_free_min_sampled', 'disk_free_end', 'build_s', 'query_s', 'finish_s'):
        if key in cost:
            parts.append('%s=%s' % (key, cost[key]))
    if b:
        parts.append('b_count=%s b_reasons=%s records_reread=%s' % (b.get('count'), b.get('reasons'),
                                                                     b.get('records_reread')))
    parts.append('wall_s=%.3f' % cell['wall_s'])
    if cell['problems']:
        parts.append('problems=' + json.dumps(cell['problems'], separators=(',', ':')))
    return ' '.join(parts)


def inside(path, root):
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def make_prefix(source, limit, output, names):
    chosen, _ = recordings(source, names)
    for directory in chosen:
        destination = output / directory.name
        destination.mkdir(parents=True)
        archive = json.loads((directory / 'capture.stream.archive.json').read_text())
        framer = Framer()
        taken = bytearray()
        for data in chunks(directory / 'capture.stream.gz'):
            taken += data
            if len(taken) >= limit + MAX_CHECKPOINT_BYTES:
                break
        # Keep the longest framing-complete prefix of at most `limit` bytes.
        framer.feed(bytes(taken[:limit]))
        cut = framer.consumed
        prefix = bytes(taken[:cut])
        with open(destination / 'capture.stream.gz', 'wb') as f:
            compressor = zlib.compressobj(6, zlib.DEFLATED, 16 + zlib.MAX_WBITS)
            f.write(compressor.compress(prefix) + compressor.flush())
        (destination / 'capture.stream.archive.json').write_text(json.dumps(dict(
            raw_bytes=len(prefix), raw_sha256=hashlib.sha256(prefix).hexdigest(),
            prefix_of=dict(raw_bytes=archive.get('raw_bytes'), raw_sha256=archive.get('raw_sha256')),
            note='framing-complete prefix copy for a replay proof; not a recording'), indent=2) + '\n')
        for name in ('capture.json', 'capture.stream.format'):
            if (directory / name).is_file():
                shutil.copyfile(directory / name, destination / name)
    if (source / 'result.json').is_file():
        shutil.copyfile(source / 'result.json', output / 'result.json')
        print('PREFIX recording=%s raw_bytes=%d records=%d checkpoints=%d raw_sha256=%s prefix_of=%s' % (
            directory.name, len(prefix), framer.records, framer.checkpoints,
            hashlib.sha256(prefix).hexdigest(), archive.get('raw_sha256')), flush=True)


# Ordinary records before the one legacy kind-90 block of a synthetic capture.
CHECKPOINT_AT = 3


def kind90_evidence(directory, records, name, close='OK', errors=0, flip=None):
    """64-byte records as a capture with one legacy kind-90 block after the
    first CHECKPOINT_AT records; optionally one raw byte flipped after the
    identity was declared (the identity RED control)."""
    checkpoint = struct.pack('<6Q3I2H', 25, 0, 0, 0, 0, 0, 0, 0, 128, CHECKPOINT_KIND, 0) + b'\x01' * 64
    raw = bytearray(b''.join(records[:CHECKPOINT_AT]) + checkpoint + b''.join(records[CHECKPOINT_AT:]))
    declared = dict(raw_bytes=len(raw), raw_sha256=hashlib.sha256(raw).hexdigest())
    if flip is not None:
        raw[flip] ^= 1
    recording = directory / name
    recording.mkdir(parents=True)
    compressor = zlib.compressobj(6, zlib.DEFLATED, 16 + zlib.MAX_WBITS)
    (recording / 'capture.stream.gz').write_bytes(compressor.compress(bytes(raw)) + compressor.flush())
    (recording / 'capture.stream.archive.json').write_text(json.dumps(declared))
    (recording / 'capture.json').write_text(json.dumps(dict(name=name, close_status=close, write_errors=errors)))
    (recording / 'capture.stream.format').write_text('64\n')
    return len(records) + 1


def synthetic_evidence(directory, scenario, flip=None):
    """A VALID pure-stream-v1 scenario as a capture (see kind90_evidence)."""
    def pack(r):
        return struct.pack('<6Q3I2H', r.get('ts', 0), r.get('end', 0), r.get('pre0', 0), r.get('pre1', 0),
                           r.get('slp0', 0), r.get('slp1', 0), r.get('pid', 0), r.get('val', 0), r.get('seq', 0),
                           r['kind'], r.get('flags', 0))
    records = [pack(r) for r in json.loads(scenario.read_text())['records']]
    return kind90_evidence(directory, records, 'syn-valid', flip=flip)


# ---- finished answers checked against the pure-accounting-v1 reference ----
ACCOUNTING = ROOT / 'contracts/pure-accounting-v1'
ACCOUNTING_SCENARIO = ACCOUNTING / 'scenarios/62-pid-reuse-state.json'
# Isolated Python omits the script directory; expose only the adjacent shims
# (the same bootstrap as contracts/pure-accounting-v1/reference/run_all.py).
BOOTSTRAP = ("import runpy, sys; from pathlib import Path; "
             "script = sys.argv.pop(1); "
             "sys.path.insert(0, str(Path(script).parent)); "
             "runpy.run_path(script, run_name='__main__')")
# Record-ordinal keys an answer object could carry. Contract record i is
# engine record i, or i + 1 at and after the inserted kind-90 block.
ORDINAL_KEYS = ('ordinal', 'raw_ordinal', 'first_direct_ordinal')
# The engine's mapping edit for the RED control: one wrong query-window field.
WRONG_MAPPING = ('pgwt_life_query q = {{true, 0, stop}, wake, "replay-finished", 0};',
                 'pgwt_life_query q = {{true, 0, stop + 1}, wake, "replay-finished", 0};')


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def reference_answers(fixture, work):
    """pure-accounting-v1 reference evaluate() for every window of fixture."""
    path = work / ('reference-' + fixture['id'] + '.json')
    path.write_text(json.dumps(fixture))
    run = subprocess.run([sys.executable, '-I', '-B', '-c', BOOTSTRAP, str(ACCOUNTING / 'reference/accounting.py'),
                          '--scenario', str(path)], capture_output=True, text=True, timeout=300)
    if run.returncode:
        raise AssertionError('accounting reference exit %d: %s %s' % (run.returncode, run.stdout, run.stderr))
    return json.loads(run.stdout)


def engine_ordinal(contract_ordinal):
    return contract_ordinal + (1 if contract_ordinal >= CHECKPOINT_AT else 0)


def in_engine_ordinals(value, mapped):
    """value with every ORDINAL_KEYS integer moved into engine ordinals."""
    if isinstance(value, dict):
        out = {}
        for key, item in value.items():
            if key in ORDINAL_KEYS and isinstance(item, int) and not isinstance(item, bool):
                mapped.append(key)
                out[key] = engine_ordinal(item)
            else:
                out[key] = in_engine_ordinals(item, mapped)
        return out
    if isinstance(value, list):
        return [in_engine_ordinals(item, mapped) for item in value]
    return value


def dumped_answer(text):
    """One answer object from the engine's per-lifetime projections."""
    objects = [json.loads(line) for line in text.splitlines()]
    if not objects:
        raise AssertionError('engine dump is empty')
    envelopes = {canonical({k: v for k, v in o.items() if k != 'lifetimes'}) for o in objects}
    if len(envelopes) != 1 or any(len(o['lifetimes']) != 1 for o in objects):
        raise AssertionError('engine dump envelopes differ or a projection is not one lifetime')
    answer = dict(objects[0])
    answer['lifetimes'] = [o['lifetimes'][0] for o in objects]
    return answer


def answer_differences(actual, expected, path='$'):
    if type(actual) is not type(expected):
        return [path]
    if isinstance(actual, dict):
        found = [path + '.' + k for k in sorted(actual.keys() ^ expected.keys())]
        for key in sorted(actual.keys() & expected.keys()):
            found += answer_differences(actual[key], expected[key], path + '.' + key)
        return found
    if isinstance(actual, list):
        if len(actual) != len(expected):
            return [path + '.length']
        return [d for i, (a, e) in enumerate(zip(actual, expected)) for d in answer_differences(a, e, '%s[%d]' % (path, i))]
    return [] if actual == expected else [path]


def accounting_case(work, engine, label):
    """Replay ACCOUNTING_SCENARIO (kind-90 wrapped) through run_cell with a
    dump, and compare the finished answer with the reference evaluation of
    the engine's query window [0, stop]."""
    sys.path.insert(0, str(ROOT / 'contracts/pure-stream-v1/reference'))
    try:
        import runpy
        stream = runpy.run_path(str(ROOT / 'contracts/pure-stream-v1/reference/validate.py'),
                                run_name='pgwt_replay_stream_reference')
    finally:
        sys.path.pop(0)
    fixture = json.loads(ACCOUNTING_SCENARIO.read_text())
    raw, close, errors = stream['fixture_bytes'](fixture)
    records = [raw[at:at + 64] for at in range(0, len(raw), 64)]
    evidence = work / (label + '-evidence')
    total = kind90_evidence(evidence, records, 'contract-' + fixture['id'], close=close, errors=errors)
    ident = identity(evidence / ('contract-' + fixture['id']))
    assert ident['identity'] == 'PASS' and ident['records'] == total and ident['checkpoints'] == 1, ident
    output = work / (label + '-out')
    output.mkdir()
    dump = output / 'projection.jsonl'
    cell = run_cell(shlex.split(str(engine)) + ['--dump', str(dump)], ident, 1073741824, output)
    print(cell_line(cell), flush=True)
    assert cell['outcome'] == 'COMPLETED' and cell['engine']['ENGINE_INPUT']['records'] == str(total), cell_line(cell)
    stop = int(cell['engine']['ENGINE_OUTCOME']['stop'])
    actual = dumped_answer(dump.read_text())
    # The reference reproduces the frozen answers of this scenario first.
    frozen = json.loads((ACCOUNTING / 'expected.json').read_text())
    original = reference_answers(fixture, work)
    name = ACCOUNTING_SCENARIO.stem
    assert len(original) == len(fixture['windows']) and all(
        canonical(original[str(i)]) == canonical(frozen['%s/%d' % (name, i)]) for i in range(len(fixture['windows']))), \
        'accounting reference differs from expected.json for ' + name
    stops = [r['ts'] for r in fixture['records'] if r['kind'] == 78]
    assert stops == [stop], 'engine stop %d differs from the scenario stop %s' % (stop, stops)
    query = dict(fixture, id='replay-finished', windows=[[0, stop]])
    mapped = []
    expected = in_engine_ordinals(reference_answers(query, work)['0'], mapped)
    differences = answer_differences(actual, expected)
    return dict(stop=stop, lifetimes=len(actual['lifetimes']), records=total, ordinal_fields=len(mapped),
                differences=differences, line=cell_line(cell))


def io_failure_case(work, engine, operation='sort.write'):
    """The tiny fixture spills with the regression build's two-entry buffer.
    A linked syscall shim injects ENOSPC at a scratch write; neither the
    production core nor the driver contains an injected error path."""
    evidence = work / 'io-evidence'
    synthetic_evidence(evidence, ROOT / 'contracts/pure-stream-v1/scenarios/01-two-lifetimes.json')
    ident = identity(evidence / 'syn-valid')
    output = work / 'io-out'
    output.mkdir()
    cell = run_cell([str(engine)], ident, 268435456, output)
    print(cell_line(cell), flush=True)
    outcome = cell['engine'].get('ENGINE_OUTCOME', {})
    assert cell['outcome'] == 'ERROR' and cell['exit'] == 2, cell
    assert outcome.get('execution') == 'DISK' and outcome.get('rc') == '-3', outcome
    assert outcome.get('operation') == operation and outcome.get('error') == 'ENOSPC', outcome
    if operation != 'life.fwrite':
        assert outcome.get('normalize_phase') == ('2' if operation == 'sort.write' else '1'), outcome
    assert outcome.get('errno') == str(errno.ENOSPC), outcome
    assert outcome.get('disk_free_at_error') == 'unknown', outcome
    if operation != 'life.fwrite':
        assert all(cell['engine']['ENGINE_COST'][key] == 'unknown' for key in
                   ('disk_free_start', 'disk_free_min_sampled', 'disk_free_end')), cell
    else:
        assert cell['engine']['ENGINE_INPUT']['raw_bytes'] == str(ident['raw_bytes']), cell
    assert cell['scratch_residual'] == 0 and \
        cell['engine']['ENGINE_COST']['residual_charged'] == '0', cell
    cleanup_call = 'remove' if operation == 'life.fwrite' else 'unlink'
    cleanup = [line for line in Path(cell['log']).read_text().splitlines()
               if line.startswith('INJECTED_CLEANUP ')]
    assert cleanup == ['INJECTED_CLEANUP call=%s error=EACCES' % cleanup_call], \
        ('cleanup fault was not reached via ' + cleanup_call, cleanup)
    return cell


def build_enospc_engine(work, operation='sort.write', report_cleanup=True):
    fault = work / 'enospc.c'
    # Interpose the public call made by each core, not a libc implementation
    # detail: P6 calls remove; glibc's remove uses a private __unlink that an
    # unlink shim cannot intercept. These scratch paths are regular files.
    cleanup_call = 'remove' if operation == 'life.fwrite' else 'unlink'
    signature = 'write(int fd, const void *p, size_t n)' if operation == 'sort.write' else \
        'pwrite(int fd, const void *p, size_t n, off_t offset)'
    unused_offset = '' if operation == 'sort.write' else '(void)offset;'
    failure = 'ssize_t ' + signature + '\n{ (void)fd; (void)p; (void)n; ' + \
        unused_offset + ' fault_reached = 1; errno = ENOSPC; return -1; }'
    if operation == 'life.fwrite':
        failure = '''size_t fwrite(const void *p, size_t size, size_t n, FILE *file)
{ (void)p; (void)size; (void)n; (void)file; fault_reached = 1; errno = ENOSPC; return 0; }'''
    fault.write_text('''#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <sys/types.h>
#include <sys/statvfs.h>
#include <sys/uio.h>
#include <unistd.h>
static int fault_reached;
static void cleanup_report(void)
{
    static const char message[] = "INJECTED_CLEANUP call=''' + cleanup_call + ''' error=EACCES\\n";
    struct iovec part = {(void *)message, sizeof(message) - 1};
    /* No stdio or interposed write/pwrite: glibc and macOS writev use their
       vector syscall. A volatile target keeps this an indirect call, outside
       compiler libc-call rewriting even with a constant message. */
    ssize_t (*volatile report)(int, const struct iovec *, int) = writev;
    while (part.iov_len) {
        ssize_t n = report(STDERR_FILENO, &part, 1);
        if (n < 0 && errno == EINTR) continue;
        if (n <= 0) _exit(97);
        part.iov_base = (char *)part.iov_base + n;
        part.iov_len -= (size_t)n;
    }
}
''' + failure + '''
int ''' + cleanup_call + '''(const char *path)
{
    static int failed;
    if (fault_reached && !failed) {
        failed = 1;
        if (''' + ('1' if report_cleanup else '0') + ''') cleanup_report();
        errno = EACCES; return -1;
    }
    return unlinkat(AT_FDCWD, path, 0);
}
int statvfs(const char *path, struct statvfs *out)
{
    static int probes;
    (void)path;
    if (probes++ < ''' + ('3' if operation == 'life.fwrite' else '1') + ''') {
        out->f_bavail = 1U << 28; out->f_frsize = 4096; return 0;
    }
    errno = EIO; return -1;
}
''')
    engine = work / 'engine-enospc'
    build_engine(engine, extra_flags=['-DENGINE_NORMALIZE_BUFFER_BYTES=224', str(fault)])
    return engine


def disk_peak_case(work, engine):
    # One unfinished lifetime, large enough to merge several tiny sort runs.
    # Spool released: peak at most the two sort tapes (2*112 bytes per input
    # record), plus their manifest headers and P6 session files (zero here:
    # UNFINISHED never opens a lifetime). Initial runs hold two entries and
    # the next pass has fan-in 16; each run adds one eight-byte count header.
    records = [struct.pack('<6Q3I2H', 10 + i, 4096, 0, 0, 0, 0,
                           7, 0, i + 1, 1, 24 if not i else 16) for i in range(1024)]
    evidence = work / 'peak-evidence'
    kind90_evidence(evidence, records, 'syn-peak')
    ident = identity(evidence / 'syn-peak')
    output = work / 'peak-out'
    output.mkdir()
    cell = run_cell([str(engine)], ident, 268435456, output)
    print(cell_line(cell), flush=True)
    assert cell['outcome'] == 'REFUSED' and cell['engine']['ENGINE_OUTCOME']['verdict'] == 'UNFINISHED', cell
    peak = int(cell['engine']['ENGINE_COST']['disk_peak'])
    tapes = 2 * 112 * len(records)
    initial_runs = (len(records) + 1) // 2
    headers = 8 * (initial_runs + (initial_runs + 15) // 16)
    assert peak >= tapes, 'disk peak missed the merge tapes: %d' % peak
    assert peak <= tapes + headers, 'spool retained past last read: %d > %d' % (peak, tapes + headers)
    assert cell['scratch_residual'] == 0 and cell['engine']['ENGINE_COST']['residual_charged'] == '0', cell
    print('REPLAY_DISK_PEAK PASS bytes=%d merge_tapes=observed cleanup=0' % peak, flush=True)


def build_low_disk_engine(work, source=None):
    # Link-time hook: fake capacity without filling a filesystem.
    fault = work / 'low-disk.c'
    fault.write_text('''#define _POSIX_C_SOURCE 200809L
#include <sys/statvfs.h>
#include <stdlib.h>
int statvfs(const char *path, struct statvfs *out)
{
    (void)path;
    const char *free_bytes = getenv("PGWT_REPLAY_TEST_FREE_BYTES");
    out->f_bavail = free_bytes ? strtoull(free_bytes, 0, 10) : 67108864;
    out->f_frsize = 1;
    return 0;
}
''')
    engine = work / 'engine-low-disk'
    build_engine(engine, source=source, extra_flags=[str(fault)])
    return engine


def low_disk_case(work, engine):
    from unittest.mock import patch
    evidence = work / 'low-evidence'
    synthetic_evidence(evidence, ROOT / 'contracts/pure-stream-v1/scenarios/01-two-lifetimes.json')
    ident = identity(evidence / 'syn-valid')
    ordinary = ident['ordinary_records'] * 64
    # Hand calculation: 7 ordinary records, plus two 64-byte checkpoint
    # units. 7*224+67108864=67110432; 9*224+67108864=67110880.
    assert ordinary == 448 and ident['raw_bytes'] == 576, ident
    assert engine_plan([str(engine)], ordinary, 268435456)['scratch_need'] == '67110432'
    assert engine_plan([str(engine)], 576, 268435456)['scratch_need'] == '67110880'
    assert engine_plan([str(engine)], (1 << 64) - 1, 268435456)['verdict'] == 'ESTIMATE_OVERFLOW'
    scratch = work / 'low-scratch'
    scratch.mkdir()
    # Direct engine proof: stdin is valid, yet refusal happens before reading
    # it, allocating the normalizer, or even opening the requested dump file.
    raw = b''.join(chunks(evidence / 'syn-valid/capture.stream.gz'))
    dump = work / 'must-not-open.jsonl'
    run = subprocess.run([str(engine), '--allowance', '268435456', '--scratch', str(scratch),
                          '--ordinary-bytes', str(ordinary), '--writer-close', 'OK', '--writer-errors', '0',
                          '--dump', str(dump)], input=raw, capture_output=True)
    reject_sanitizers(run)
    lines = parse_lines(run.stdout.decode())
    outcome = lines.get('ENGINE_OUTCOME', {})
    assert run.returncode == 0 and outcome == dict(outcome='REFUSED', verdict='DISK_INSUFFICIENT',
        scratch_scope='BUILD_STAGE_MINIMUM', scratch_need='67110432', scratch_free='67108864'), run.stdout.decode()
    assert set(lines) == {'ENGINE_OUTCOME'} and not list(scratch.iterdir()) and not dump.exists(), lines
    print(run.stdout.decode().strip(), flush=True)
    # After planning, the runner's admission must not launch execution.
    output = work / 'low-python-out'
    output.mkdir()
    with patch(__name__ + '.scratch_free', return_value=0), patch(__name__ + '.launch_engine', side_effect=AssertionError('engine started')):
        cell = run_cell([str(engine)], ident, 268435456, output)
    assert cell['outcome'] == 'DISK_INSUFFICIENT' and cell['fed_bytes'] == 0 and not cell['problems'], cell
    assert cell['engine']['ENGINE_OUTCOME']['scratch_need'] == engine_plan([str(engine)], ident['raw_bytes'], 268435456)['scratch_need'], cell
    print(cell_line(cell), flush=True)
    error_output = work / 'probe-error-out'
    error_output.mkdir()
    with patch(__name__ + '.scratch_free', side_effect=OSError(errno.EIO, 'probe')), \
            patch(__name__ + '.launch_engine', side_effect=AssertionError('engine started')):
        cell = run_cell([str(engine)], ident, 268435456, error_output)
    assert cell['outcome'] == 'ERROR' and cell['engine']['ENGINE_OUTCOME']['error'] == 'EIO', cell
    assert cell['scratch_residual'] == 0 and not list(error_output.glob('*-scratch')), cell
    # Race after Python admission: engine's lower probe is still a REFUSED
    # cell, even though its stdin is deliberately left unread.
    cell = run_cell([str(engine)], ident, 268435456, work)
    assert cell['outcome'] == 'DISK_INSUFFICIENT' and not cell['problems'] and cell['scratch_residual'] == 0, cell
    print('REPLAY_DISK_REFUSAL PASS engine=before_build runner=before_launch race=REFUSED cleanup=0', flush=True)
    disk_admission_case(work, engine, ident)
    # Exercise the actual CLI summary and its nonzero exit, not a local count.
    summary_out = work / 'disk-summary-out'
    run = subprocess.run([sys.executable, '-B', str(Path(__file__).resolve()),
                          '--evidence-dir', str(evidence), '--engine-command', str(engine),
                          '--allowances', '268435456', '--modes', 'finished', '--output-dir', str(summary_out)],
                         capture_output=True, text=True, timeout=60)
    assert run.returncode == 2 and ' outcomes=DISK_INSUFFICIENT:1 ' in run.stdout, run.stdout
    assert 'REFUSED:1' not in run.stdout.splitlines()[-1], run.stdout
    print(run.stdout.splitlines()[-1], flush=True)
    print('REPLAY_DISK_SUMMARY PASS DISK_INSUFFICIENT=1 product_REFUSED=0 exit=2', flush=True)


def disk_admission_case(work, engine, ident):
    from unittest.mock import patch
    # Exactly the BUILD-STAGE MINIMUM must admit a complete real fixture.
    # The former whole-run coefficient would refuse this same capacity.
    need = int(engine_plan([str(engine)], ident['raw_bytes'], 268435456)['scratch_need'])
    command = [str(engine), '--allowance', '268435456', '--scratch', str(work),
               '--ordinary-bytes', str(ident['ordinary_records'] * 64), '--raw-bytes', str(ident['raw_bytes']),
               '--writer-close', 'OK', '--writer-errors', '0']
    env = dict(os.environ, PGWT_REPLAY_TEST_FREE_BYTES=str(need))
    raw = b''.join(chunks(ident['directory'] / 'capture.stream.gz'))
    run = subprocess.run(command, input=raw, capture_output=True, env=env)
    reject_sanitizers(run)
    lines = parse_lines(run.stdout.decode())
    assert run.returncode == 0 and lines['ENGINE_OUTCOME']['outcome'] == 'COMPLETED', run.stdout.decode()
    assert lines['ENGINE_COST']['scratch_need'] == str(need), lines
    output = work / 'admitted-python-out'
    output.mkdir()
    with patch(__name__ + '.scratch_free', return_value=need), patch.dict(os.environ, env):
        cell = run_cell([str(engine)], ident, 268435456, output)
    assert cell['outcome'] == 'COMPLETED' and not cell['problems'], cell
    assert cell['engine']['ENGINE_OUTCOME']['output_fnv'] == lines['ENGINE_OUTCOME']['output_fnv'], cell
    print('REPLAY_BUILD_ADMISSION PASS scratch_need=%d scratch_free=%d engine=COMPLETED runner=COMPLETED' %
          (need, need), flush=True)


def session_disk_peak_case(work, engine):
    evidence = work / 'session-evidence'
    synthetic_evidence(evidence, ROOT / 'contracts/pure-stream-v1/scenarios/01-two-lifetimes.json')
    ident = identity(evidence / 'syn-valid')
    output = work / 'session-out'
    output.mkdir()
    cell = run_cell([str(engine)], ident, 268435456, output)
    assert cell['outcome'] == 'COMPLETED', cell
    cost = cell['engine']['ENGINE_COST']
    peak, build = int(cost['disk_peak']), int(cost['disk_peak_build'])
    # This two-lifetime fixture creates more than one 4 KiB page of P6 state;
    # the old 1024-lifetime cadence observes only its ~1 KiB normalizer files.
    assert peak >= 4096 and peak > build, 'session files missed: peak=%d build=%d' % (peak, build)
    print('REPLAY_SESSION_DISK PASS peak=%d build=%d lifetimes=2 cleanup=0' % (peak, build), flush=True)


def self_test_mode():
    import tempfile
    scenario = ROOT / 'contracts/pure-stream-v1/scenarios/01-two-lifetimes.json'
    with tempfile.TemporaryDirectory(prefix='pgwt-replay-') as name:
        work = Path(name)
        engine = work / 'engine'
        build_engine(engine)
        session_disk_peak_case(work, engine)
        policy_self_test(work, engine, BUILD_MACRO)
        low_work = work / 'low-disk'
        low_work.mkdir()
        low_disk_case(low_work, build_low_disk_engine(low_work))
        for operation in ('sort.write', 'normalize.pwrite', 'life.fwrite'):
            io_work = work / operation
            io_work.mkdir()
            io_failure_case(io_work, build_enospc_engine(io_work, operation), operation)
            print('REPLAY_IO PASS operation=%s error=ENOSPC rc=-3 first_error=preserved free_probe=unknown cleanup=0 cleanup_call=%s' %
                  (operation, 'remove' if operation == 'life.fwrite' else 'unlink'),
                  flush=True)
        # A report-only mutant must reach the same cleanup/errno assertions,
        # then fail specifically because the evidence was lost. This detects
        # report loss on macOS too; it does not reproduce Linux's fputs rewrite.
        control_work = work / 'cleanup-report-control'
        control_work.mkdir()
        control_engine = build_enospc_engine(control_work, 'life.fwrite', report_cleanup=False)
        try:
            io_failure_case(control_work, control_engine, 'life.fwrite')
        except AssertionError as error:
            assert error.args == (('cleanup fault was not reached via remove', []),), error
        else:
            raise AssertionError('suppressed cleanup report was not detected')
        print('REPLAY_CLEANUP_REPORT_CONTROL RED operation=life.fwrite cleanup_call=remove report=suppressed '
              'assertion=missing_report cleanup=0', flush=True)
        peak_engine = work / 'engine-peak'
        build_engine(peak_engine, extra_flags=['-DENGINE_NORMALIZE_BUFFER_BYTES=224'])
        disk_peak_case(work, peak_engine)
        records = synthetic_evidence(work / 'green', scenario)
        synthetic_evidence(work / 'red', scenario, flip=100)
        def replay(evidence, output):
            run = subprocess.run([sys.executable, '-B', str(Path(__file__).resolve()), '--evidence-dir', str(evidence),
                                  '--engine-command', str(engine), '--allowances', '4096,268435456,1073741824',
                                  '--modes', 'finished,checkpoint', '--output-dir', str(output)],
                                 capture_output=True, text=True, timeout=600)
            sys.stdout.write(run.stdout)
            sys.stdout.write(run.stderr)
            return run.returncode, run.stdout.splitlines()
        code, lines = replay(work / 'green', work / 'green-out')
        cells = [line for line in lines if line.startswith('CELL ')]
        outcomes = [line.split(' outcome=')[1].split()[0] for line in cells]
        assert code == (2 if BUILD_MACRO == 1 else 0), 'green replay exit %d' % code
        assert any(line.startswith('INPUT recording=syn-valid identity=PASS') and
                   ' records=%d checkpoints=1 ' % records in line for line in lines), 'green identity/framing'
        assert outcomes == [('ALLOWANCE_TOO_SMALL' if BUILD_MACRO == 1 else 'RESOURCE_LIMIT'), 'NOT_IMPLEMENTED', 'COMPLETED', 'NOT_IMPLEMENTED',
                            'COMPLETED', 'NOT_IMPLEMENTED'], outcomes
        assert ' lifetimes=2 evaluated=2 ' in cells[2] and ' b_count=2 ' in cells[2], cells[2]
        assert 'CROSS_ALLOWANCE recording=syn-valid completed=2 equal=true' in lines, 'cross-allowance'
        assert lines[-1].startswith('REPLAY inputs=1 identity=PASS cells=6/6 '), lines[-1]
        if BUILD_MACRO == 1:
            # The minimum mapped allowance completes this tiny fixture. Force
            # a larger normalizer buffer in a separate execution to exercise
            # the real accountant, without changing admission or its policy.
            limit_engine = work / 'engine-accountant-limit'
            build_engine(limit_engine, extra_flags=['-DENGINE_NORMALIZE_BUFFER_BYTES=33554432'])
            limit_out = work / 'accountant-limit'
            limit_out.mkdir()
            limit = run_cell([str(limit_engine)], identity(work / 'green/syn-valid'), 17170432, limit_out)
        else:
            limit = json.loads((work / 'green-out/replay.json').read_text())['cells'][0]
        refusal = limit['engine'].get('RESOURCE_LIMIT', {})
        assert limit['outcome'] == 'RESOURCE_LIMIT' and int(refusal.get('requested', 0)) > 0, limit
        assert limit['scratch_residual'] == 0 and limit['engine']['ENGINE_COST']['residual_charged'] == '0', limit
        print('REPLAY_ACCOUNTANT_LIMIT PASS macro=%d outcome=RESOURCE_LIMIT requested=%s cleanup=0' %
              (BUILD_MACRO, refusal['requested']), flush=True)
        code, lines = replay(work / 'red', work / 'red-out')
        assert code == 1 and lines[-1].startswith('REPLAY inputs=1 identity=FAIL cells=6/6 '), (code, lines[-1:])
        assert sum(' outcome=IDENTITY_REFUSED ' in line + ' ' for line in lines) == 3, 'red cells refused'
        assert not any(' outcome=COMPLETED' in line for line in lines), 'red engine ran'
        source = (ROOT / 'tests/pure_pipeline_load/engine.c').read_text()
        assert source.count(WRONG_MAPPING[0]) == 1, 'RED mapping anchor missing or ambiguous'
        wrong = work / 'wrong-mapping'
        wrong.mkdir()
        (wrong / 'engine.c').write_text(source.replace(*WRONG_MAPPING))
        build_engine(wrong / 'engine', source=wrong / 'engine.c')
        result = accounting_case(work, engine, 'answer')
        assert result['lifetimes'] == 2 and not result['differences'], result
        print('REPLAY_ANSWER PASS scenario=%s records=%d kind90_at=%d stop=%d window=0,%d lifetimes=%d '
              'ordinal_fields_mapped=%d differences=0 reference=pure-accounting-v1/evaluate expected_json=equal' % (
                  ACCOUNTING_SCENARIO.stem, result['records'], CHECKPOINT_AT, result['stop'], result['stop'],
                  result['lifetimes'], result['ordinal_fields']), flush=True)
        control = accounting_case(work, wrong / 'engine', 'wrong-mapping')
        assert control['differences'], 'wrong query-window mapping was not detected'
        print('REPLAY_ANSWER_CONTROL RED edit=query_window_right_stop+1 engine=COMPLETED differences=%d first=%s' % (
            len(control['differences']), control['differences'][0]), flush=True)
        for log in work.rglob('*-engine.log'):
            text = log.read_text(errors='replace')
            assert not any(marker in text for marker in SANITIZER_MARKERS), 'sanitizer diagnostic in ' + str(log)
    print('REPLAY_SELF_TEST PASS green=identity_PASS,%s,COMPLETED,NOT_IMPLEMENTED red=identity_FAIL_refused '
          'answer=reference_equal answer_control=RED io=ENOSPC_first_error_preserved cleanup_report_control=RED '
          'disk_peak=merge_tapes accountant=RESOURCE_LIMIT' %
          ('ALLOWANCE_TOO_SMALL' if BUILD_MACRO else 'RESOURCE_LIMIT'), flush=True)


def policy_self_test(work, engine, macro):
    p = engine_plan([str(engine)], 64000000, 268435456, 17442)
    assert p['scratch_need'] == '291109824' and p['stage'] == '120000960', p
    u = engine_plan([str(engine)], 169042328280801281, 268435456)
    assert u['scratch_need'] == '591648149049913568' and u['whole_run_status'] == 'ESTIMATE_OVERFLOW', u
    assert engine_plan([str(engine)], 169042328280801281, 268435456, 2641286379387521)['verdict'] == 'ESTIMATE_OVERFLOW'
    assert engine_plan([str(engine)], 0, 268435456)['lifetime_buffer'] == ('2097152' if macro else '65536')
    assert engine_plan([str(engine)], 0, 1073741824)['lifetime_buffer'] == ('8388608' if macro else '65536')
    evidence = work / 'declaration-evidence'
    synthetic_evidence(evidence, ROOT / 'contracts/pure-stream-v1/scenarios/01-two-lifetimes.json')
    ident = identity(evidence / 'syn-valid')
    output = work / 'declaration-out'
    output.mkdir()
    cell = run_cell([str(engine)], ident, 268435456, output, largest=0)
    assert cell['outcome'] == 'LIFETIME_DECLARATION_EXCEEDED', cell
    assert cell['scratch_residual'] == 0, cell


def self_test():
    global BUILD_MACRO
    previous = BUILD_MACRO
    try:
        for macro in (0, 1):
            BUILD_MACRO = macro
            self_test_mode()
            print('REPLAY_SELF_TEST PASS macro=%d admission=PASS estimate=PASS %scontrols=PASS' %
                  (macro, 'mapping=PASS ' if macro else ''), flush=True)
    finally:
        BUILD_MACRO = previous
    print('REPLAY_SELF_TEST PASS modes=0,1', flush=True)


def build_engine(path, source=None, extra_flags=(), macro=None):
    compiler = shlex.split(os.environ.get('CC') or 'clang')
    here = ROOT / 'tests/pure_pipeline_load'
    core = ROOT / 'src/core'
    selection = BUILD_MACRO if macro is None else macro
    if selection not in (0, 1, 'unset'):
        raise ValueError('D.EXPLICIT_MODE: expected macro 0 or 1')
    flags = shlex.split(os.environ.get('CFLAGS', '')) + list(extra_flags)
    definitions = compiler + flags + shlex.split(os.environ.get('CPPFLAGS', ''))
    if any('PGWT_P6_EXTERNAL_BUILD' in f for f in definitions):
        raise ValueError('D.EXPLICIT_MODE: builder owns PGWT_P6_EXTERNAL_BUILD')
    if selection != 'unset':
        flags += ['-DPGWT_P6_EXTERNAL_BUILD=%d' % selection]
    with tempfile.TemporaryDirectory(prefix='pgwt-replay-build-') as name:
        directory = Path(name)
        # Observe libc calls in unchanged W, A and lifetime implementations.
        life = directory / 'pure_life.c'
        life.write_text('#include "engine_life_io.h"\n#include ' + json.dumps(str(core / 'pure_life.c')) + '\n' +
            'void engine_memberships(const pgwt_life *life, uint64_t *observations, uint64_t *memberships)\n'
            '{ const life_manifest *m = &life->waits->observations.manifest;\n'
            '  *observations = m->counts[PGWT_A_OBSERVATION]; *memberships = m->sources; }\n'
            'void engine_life_layouts(void) { printf("ENGINE_LAYOUT life_raw=%zu life_node=%zu life_disk_item=%zu life_index=%zu cow_node=%zu\\n",'
            ' sizeof(life_raw), sizeof(life_node), sizeof(life_disk_item), sizeof(life_index), sizeof(cow_node)); }\n')
        sources = [str(source or here / 'engine.c')]
        for unit in ('pure_stream', 'pure_sort', 'pure_normalize', 'pure_waits', 'pure_accounting'):
            if unit in ('pure_waits', 'pure_accounting', 'pure_normalize'):
                wrapper = directory / (unit + '.c')
                prefix = '#include "engine_life_io.h"\n' if unit != 'pure_normalize' else '#include <stdio.h>\n'
                suffix = ('void engine_normalize_layouts(void) { printf("ENGINE_LAYOUT entry=%zu catalog=%zu\\n", sizeof(entry), sizeof(catalog)); }\n'
                          if unit == 'pure_normalize' else '')
                wrapper.write_text(prefix + '#include ' + json.dumps(str(core / (unit + '.c'))) + '\n' + suffix)
                sources.append(str(wrapper))
            else:
                sources.append(str(core / (unit + '.c')))
        sources += [str(life)]
        if selection == 1:
            sources += [str(core / 'pure_life_build.c')]
        command = compiler + ['-std=c11', '-O2', '-Wall', '-Wextra', '-Werror', '-pedantic'] + flags + \
            ['-I' + str(here), '-I' + str(core), '-include', str(here / 'engine_hooks.h')] + sources + ['-o', str(path)]
        subprocess.run(command, check=True)
        # Record the full compiler invocation, generated sources and consumed
        # headers, including the forced include and recursively used imports.
        closure = {str(f.relative_to(ROOT)): hashlib.sha256(f.read_bytes()).hexdigest()
                   for parent in (core, here) for f in parent.glob('*') if f.suffix in ('.c', '.h', '.py')}
        generated = {f.name: f.read_text() for f in directory.glob('*.c')}
        receipt = dict(command=command, macro=selection, closure=closure, generated=generated,
                       environment={k: os.environ.get(k, '') for k in ('CC', 'CFLAGS', 'CPPFLAGS')})
        path.with_name(path.name + '.build.json').write_text(json.dumps(receipt, sort_keys=True, indent=1))
    print('ENGINE_BUILT path=%s compiler=%s macro=%s' % (path, ' '.join(compiler), selection), flush=True)


def main():
    global BUILD_MACRO
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--evidence-dir', type=Path)
    parser.add_argument('--engine-command')
    parser.add_argument('--allowances', default='268435456,1073741824,4294967296')
    parser.add_argument('--modes', default='finished,checkpoint')
    parser.add_argument('--output-dir', type=Path)
    parser.add_argument('--build-engine', type=Path)
    parser.add_argument('--make-prefix-evidence', type=Path)
    parser.add_argument('--prefix-bytes', type=int)
    parser.add_argument('--recordings', help='comma-separated recording directory names')
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--macro', type=int, choices=(0, 1), default=0)
    parser.add_argument('--largest-lifetime-records', help='SUPPLIED NAME=L[,NAME=L...]')
    args = parser.parse_args()
    started = time.monotonic()
    BUILD_MACRO = args.macro
    if args.build_engine:
        build_engine(args.build_engine)
        return 0
    if args.self_test:
        try:
            self_test()
        except AssertionError as error:
            print('REPLAY_SELF_TEST FAIL ' + str(error), flush=True)
            return 1
        return 0
    if args.output_dir is None:
        parser.error('--output-dir is required')
    if inside(args.output_dir, ROOT):
        parser.error('--output-dir must be outside the checkout')
    if args.output_dir.exists() and any(args.output_dir.iterdir()):
        parser.error('--output-dir must be absent or empty')
    names = args.recordings.split(',') if args.recordings else None
    if args.make_prefix_evidence:
        if not args.prefix_bytes or args.prefix_bytes < 64:
            parser.error('--prefix-bytes must be at least 64')
        args.output_dir.mkdir(parents=True, exist_ok=True)
        make_prefix(args.make_prefix_evidence, args.prefix_bytes, args.output_dir, names)
        return 0
    if args.evidence_dir is None or args.engine_command is None:
        parser.error('--evidence-dir and --engine-command are required')
    if inside(args.output_dir, args.evidence_dir):
        parser.error('--output-dir must be outside the evidence directory')
    try:
        allowances = [int(a) for a in args.allowances.split(',')]
    except ValueError:
        parser.error('--allowances must be comma-separated byte counts')
    modes = args.modes.split(',')
    if not allowances or any(a <= 0 for a in allowances) or len(set(allowances)) != len(allowances):
        parser.error('--allowances must be distinct positive byte counts')
    if not modes or any(m not in MODES for m in modes) or len(set(modes)) != len(modes):
        parser.error('--modes must be distinct values of ' + ','.join(MODES))
    declarations = {}
    if args.largest_lifetime_records:
        try:
            for entry in args.largest_lifetime_records.split(','):
                name, value = entry.split('=')
                if not name or name in declarations or not value.isascii() or not value.isdigit() or int(value) > (1 << 64) - 1:
                    raise ValueError(entry)
                declarations[name] = int(value)
        except ValueError:
            parser.error('invalid or ambiguous --largest-lifetime-records mapping')
    engine = shlex.split(args.engine_command)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    print('REPLAY_START evidence=%s engine=%s allowances=%s modes=%s python=%s' % (
        args.evidence_dir, args.engine_command, ','.join(map(str, allowances)), ','.join(modes),
        sys.version.split()[0]), flush=True)
    try:
        found, selection = recordings(args.evidence_dir, names)
    except (Refusal, ValueError, OSError) as error:
        print('REPLAY inputs=0 identity=FAIL reason=' + str(error).replace(' ', '_'), flush=True)
        return 1
    if not found:
        print('REPLAY inputs=0 identity=FAIL reason=no_recordings', flush=True)
        return 1
    if set(declarations) - {d.name for d in found}:
        parser.error('declaration names must match selected recordings')
    print('SELECTED recordings=%s source=%s' % (','.join(d.name for d in found), selection), flush=True)
    idents = []
    for directory in found:
        ident = identity(directory)
        idents.append(ident)
        print('INPUT recording=%s identity=%s raw_bytes=%d raw_sha256=%s declared_bytes=%s declared_sha256=%s '
              'records=%d checkpoints=%d checkpoint_bytes=%d ordinary_records=%d framing=%s writer_close=%s '
              'writer_errors=%s container=%s elapsed_s=%.3f%s' % (
                  ident['recording'], ident['identity'], ident['raw_bytes'], ident['raw_sha256'],
                  ident['declared_bytes'], ident['declared_sha256'], ident['records'], ident['checkpoints'],
                  ident['checkpoint_bytes'], ident['ordinary_records'],
                  (ident['framing'] or 'none').replace(' ', '_'), ident['writer_close'], ident['writer_errors'],
                  CONTAINER, ident['elapsed'],
                  '' if not ident['reasons'] else ' reasons=' + json.dumps(ident['reasons'], separators=(',', ':'))),
              flush=True)
        print('SUPPLIED recording=%s source=capture.json %s' % (
            ident['recording'], json.dumps(ident['supplied'], sort_keys=True, separators=(',', ':'))), flush=True)
    passed = all(i['identity'] == 'PASS' for i in idents)
    cells = []
    for ident in idents:
        for allowance in allowances:
            for mode in modes:
                if mode == 'checkpoint':
                    cell = dict(recording=ident['recording'], allowance=allowance, mode=mode,
                                outcome='NOT_IMPLEMENTED', reason='checkpoint_mode_waits_for_P7')
                elif not passed:
                    cell = dict(recording=ident['recording'], allowance=allowance, mode=mode,
                                outcome='IDENTITY_REFUSED', reason='input_identity_failed')
                elif ident['framing']:
                    cell = dict(recording=ident['recording'], allowance=allowance, mode=mode,
                                outcome='FRAMING_REFUSED', reason=ident['framing'].replace(' ', '_'))
                else:
                    try:
                        cell = run_cell(engine, ident, allowance, args.output_dir, declarations.get(ident['recording']))
                    except ValueError as error:
                        parser.error(str(error))
                cells.append(cell)
                print(cell_line(cell), flush=True)
    consistent = True
    compared = 0
    for ident in idents:
        hashes = {c['engine']['ENGINE_OUTCOME'].get('output_fnv') for c in cells
                  if c['recording'] == ident['recording'] and c['outcome'] == 'COMPLETED'}
        completed = sum(1 for c in cells if c['recording'] == ident['recording'] and c['outcome'] == 'COMPLETED')
        if completed > 1:
            print('CROSS_ALLOWANCE recording=%s completed=%d equal=%s' % (
                ident['recording'], completed, str(len(hashes) == 1).lower()), flush=True)
            consistent = consistent and len(hashes) == 1
            compared += 1
    summary = {}
    for cell in cells:
        summary[cell['outcome']] = summary.get(cell['outcome'], 0) + 1
    expected = len(idents) * len(allowances) * len(modes)
    with open(args.output_dir / 'replay.json', 'w') as f:
        json.dump(dict(inputs=[{k: (str(v) if isinstance(v, Path) else v) for k, v in i.items()} for i in idents],
                       cells=cells, consistent=consistent), f, indent=1, sort_keys=True, default=str)
    print('REPLAY inputs=%d identity=%s cells=%d/%d outcomes=%s cross_allowance=%s elapsed_s=%.3f' % (
        len(idents), 'PASS' if passed else 'FAIL', len(cells), expected,
        ','.join('%s:%d' % kv for kv in sorted(summary.items())),
        'DIFFERENT' if not consistent else 'equal' if compared else 'not_compared',
        time.monotonic() - started), flush=True)
    if not passed or not consistent:
        return 1
    if any(c['problems'] and 'D.PLAN_MATCH' in c['problems'] for c in cells if 'problems' in c):
        return 1
    if any(k in summary for k in ('ERROR', 'DISK_INSUFFICIENT', 'ESTIMATE_OVERFLOW', 'SPACE_OVERFLOW',
                                'ALLOWANCE_TOO_SMALL', 'LIFETIME_DECLARATION_EXCEEDED', 'ESTIMATE_EXCEEDED')) or len(cells) != expected:
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
