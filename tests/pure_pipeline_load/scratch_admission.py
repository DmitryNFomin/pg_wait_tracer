#!/usr/bin/env python3
"""D3 scratch admission qualification. All builds/runs require check-lock.sh.

Expected numbers below are transcribed from DESIGN-P6-r2-D-r3-astra sections
2, 4 and 7. Policy output is never used to generate expected answers.
Run evidence and every mutation live under a fresh external --out directory.
"""
import argparse
import copy
import datetime
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import runpy
import random
import shlex
import shutil
import signal
import struct
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import zlib

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / 'tests/pure_pipeline_load'
UINT64 = 18446744073709551615
CAPS = (268435456, 1073741824)
# raw, N, L (None means the informational N), undeclared minimum, whole.
VECTORS = (
    (0, 0, 0, 67108864, 67108864),
    (1, 1, 1, 67109088, 67115848),
    (63, 1, 1, 67109088, 67115848),
    (64, 1, 1, 67109088, 67115848),
    (65, 2, 2, 67109312, 67122832),
    (6400000, 100000, 100000, 89508864, 765508864),
    (64000000, 1000000, 1000000, 291108864, 7051108864),
    (64000000, 1000000, 10, 291108864, 291108864),
    (64000000, 1000000, 17441, 291108864, 291108864),
    (64000000, 1000000, 17442, 291108864, 291109824),
    (91165148672, 1424455448, None, 319145129216, 9948463957696),
    (91165148672, 1424455448, 28047003, 319145129216, 341173856096),
    (87629460416, 1369210319, None, 306770220320, 9562631976760),
    (87629460416, 1369210319, 26731489, 306770220320, 326377626360),
    (169042328280801280, 2641286379387520, 2641286379387520, None, 18446744073709548544),
)
THRESHOLDS = (
    (4096, 17170432), (8192, 17563648), (16384, 18350080),
    (32768, 19922944), (65536, 23068672), (131072, 29360128),
    (262144, 41943040), (524288, 67108864), (1048576, 117440512),
    (2097152, 218103808), (4194304, 419430400), (8388608, 822083584),
    (16777216, 1627389952),
)
RECORDINGS = {
    '03-barrier-audit': (6737728, 105277, 12383, 163252712),
    '04-frozen-validation': (2195200, 34300, 4429, 101147584),
    '05-checkpoint-validation': (2230464, 34851, 4424, 101170488),
    '06-injection-control': (6118784, 95606, 11800, 158235888),
    '10-no-barrier': (20166848, 315107, 172826, 1288922872),
}
LAYOUTS = dict(entry=104, catalog=48, life_raw=72, life_node=72,
               life_disk_item=312, life_index=32, cow_node=120)


def require(condition, assertion, detail=''):
    if not condition:
        raise AssertionError(assertion + (' ' + str(detail) if detail else ''))


def load_replay(root=ROOT):
    spec = importlib.util.spec_from_file_location('d_replay', root / 'tests/pure_pipeline_load/replay.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


REPLAY = load_replay()


def fields(text, head):
    return [dict(token.split('=', 1) for token in line.split()[1:] if '=' in token)
            for line in text.splitlines() if line.startswith(head + ' ')]


def tree_bytes(directory):
    total = 0
    for parent, directories, files in os.walk(directory):
        for name in files:
            path = Path(parent) / name
            try:
                if not path.is_symlink():
                    total += path.stat().st_size
            except FileNotFoundError:
                # A supervised child may finish cleanup between walk and stat.
                continue
    return total


def kill_tree(proc):
    # The outer supervisor creates a dedicated process group. Nested D drivers
    # inherit it, so a ceiling abort can stop all children without process-list
    # privileges. Killing an inherited group also ends that nested supervisor;
    # its outer parent retains the nonzero exit and diagnostics.
    if os.environ.get('PGWT_D_SUPERVISED') == '1':
        os.killpg(os.getpgrp(), signal.SIGKILL)
    else:
        os.killpg(proc.pid, signal.SIGKILL)
    proc.wait()


class Evidence:
    """Supervise only D's children. Native repository gates are never wrapped."""
    def __init__(self, args):
        self.args = args
        self.out = args.out.resolve()
        require(not self.out.exists(), 'D.FRESH_OUT', self.out)
        require(not REPLAY.inside(self.out, ROOT), 'D.EXTERNAL_OUT')
        self.out.mkdir(parents=True)
        self.started = time.monotonic()
        self.largest_work = self.largest_log = 0
        self.sequence = 0
        self.engines = {}
        self.footer = None
        self.tmp = self.out / 'tmp'
        self.tmp.mkdir()
        self.env = dict(os.environ, TMPDIR=str(self.tmp), PYTHONDONTWRITEBYTECODE='1')
        tempfile.tempdir = str(self.tmp)
        self.source_identity()

    def source_identity(self):
        closure = {}
        for name in ('src/core', 'tests/pure_pipeline_load', 'contracts/pure-stream-v1', 'contracts/pure-accounting-v1', 'contracts/pure-waits-v1'):
            for f in sorted((ROOT / name).rglob('*')):
                if f.is_file() and '__pycache__' not in f.parts:
                    closure[str(f.relative_to(ROOT))] = hashlib.sha256(f.read_bytes()).hexdigest()
        self.save('invocation.json', dict(start=datetime.datetime.now(datetime.timezone.utc).isoformat()))
        compiler=shlex.split(self.env.get('CC') or 'clang')
        version=subprocess.run(compiler+['--version'],capture_output=True,text=True,check=True).stdout
        self.save('closure.json', dict(files=closure, compiler=compiler, compiler_version=version, python=sys.version, executable=sys.executable,
                    environment={k: self.env.get(k, '') for k in ('CC', 'CFLAGS', 'CPPFLAGS', 'TMPDIR')}))

    def save(self, name, value):
        (self.out / name).write_text(json.dumps(value, indent=1, sort_keys=True, default=str) + '\n')

    def check_ceiling(self):
        current = tree_bytes(self.out)
        self.largest_work = max(self.largest_work, current)
        require(current <= self.args.work_bytes, 'D.WORK_CEILING', current)
        for parent, directories, files in os.walk(self.out):
            directories[:] = [d for d in directories if d not in ('mutant','baseline-root')]
            for name in files:
                f = Path(parent) / name
                if f.suffix not in ('.log', '.err'):
                    continue
                try:
                    n = f.stat().st_size
                except FileNotFoundError:
                    continue
                self.largest_log = max(self.largest_log, n)
                require(n <= self.args.log_bytes, 'D.LOG_CEILING', (f, n))
        require(time.monotonic() - self.started <= self.args.seconds, 'D.TIME_CEILING')

    def run(self, command, label, *, input_path=None, env=None, expected=None, timeout=None, cwd=ROOT):
        self.check_ceiling()
        self.sequence += 1
        stem = '%04d-%s' % (self.sequence, label)
        log, err = self.out / (stem + '.log'), self.out / (stem + '.err')
        started = datetime.datetime.now(datetime.timezone.utc).isoformat()
        t = time.monotonic()
        source = open(input_path, 'rb') if input_path else subprocess.DEVNULL
        code = None
        try:
            with log.open('wb') as stdout, err.open('wb') as stderr:
                child_env = dict(env or self.env, PGWT_D_SUPERVISED='1')
                proc = subprocess.Popen(list(map(str, command)), cwd=cwd, stdin=source,
                        stdout=stdout, stderr=stderr, env=child_env,
                        start_new_session=os.environ.get('PGWT_D_SUPERVISED') != '1')
                try:
                    while proc.poll() is None:
                        self.check_ceiling()
                        require(timeout is None or time.monotonic() - t <= timeout, 'D.CHILD_TIME', label)
                        time.sleep(0.1)
                    code = proc.returncode
                finally:
                    if proc.poll() is None:
                        kill_tree(proc)
        finally:
            if input_path:
                source.close()
            text = log.read_text(errors='replace') if log.exists() else ''
            errors = err.read_text(errors='replace') if err.exists() else ''
            seconds = time.monotonic() - t
            self.save(stem + '.meta.json', dict(command=list(map(str, command)), cwd=cwd,
                start=started, end=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                seconds=seconds, exit=code, final_line=text.splitlines()[-1] if text.splitlines() else '',
                stdout=log.name, stderr=err.name, environment={k:(env or self.env).get(k,'') for k in ('CC','CFLAGS','CPPFLAGS','TMPDIR')}))
        require('AddressSanitizer' not in errors and 'runtime error:' not in errors and
                'AddressSanitizer' not in text and 'runtime error:' not in text, 'D.SANITIZER', stem)
        if expected is not None:
            require(code == expected, 'D.CHILD_EXIT', (stem, code, text[-1500:], errors[-1500:]))
        return code, text, errors, seconds

    def build(self, macro, *, root=ROOT, label=None, flags=None):
        name = label or 'engine-m%s' % macro
        binary = self.out / name
        env = self.env.copy()
        if flags is not None:
            env['CFLAGS'] = env.get('CFLAGS', '') + ' ' + shlex.join(flags)
        command = [sys.executable, '-B', root / 'tests/pure_pipeline_load/replay.py', '--build-engine', binary]
        if "parser.add_argument('--macro'" in (root / 'tests/pure_pipeline_load/replay.py').read_text():
            command += ['--macro', str(macro)]
        else:
            require(macro == 0, 'D.BASELINE_MODE')
            observer = self.out / 'baseline-config.c'
            baseline = (root / 'tests/pure_pipeline_load/engine.c').read_text()
            anchor = '    pgwt_normalize *session = NULL;'
            require(baseline.count(anchor)==1, 'D.BASELINE_CONFIG_OBSERVER')
            insertion = ('    printf("ENGINE_CONFIG normalizer_buffer=%zu normalizer_fan_in=%u lifetime_buffer=%zu fan_in=%u\\n", '
                         'nconfig.buffer_bytes, nconfig.fan_in, lconfig.buffer_bytes, lconfig.fan_in);\n')
            observer.write_text(baseline.replace(anchor, insertion+anchor))
            helper = self.out / 'baseline-build.py'
            helper.write_text('import sys; sys.path.insert(0, '+repr(str(root/'tests/pure_pipeline_load'))+
                '); import replay; from pathlib import Path; replay.build_engine(Path(sys.argv[1]), source=Path(sys.argv[2]))\n')
            self.save('baseline-observer.json', dict(anchor=anchor, insertion=insertion,
                source_sha256=hashlib.sha256(observer.read_bytes()).hexdigest()))
            command = [sys.executable, '-B', helper, binary, observer]
        self.run(command, name, env=env, expected=0)
        return binary

    def engine(self, macro):
        if macro not in self.engines:
            self.engines[macro] = self.build(macro)
        return self.engines[macro]

    def plan(self, engine, raw, cap=CAPS[0], largest=None, available=None):
        command = [engine, '--plan', '--raw-bytes', str(raw), '--allowance', str(cap)]
        if largest is not None:
            command += ['--largest-lifetime-records', str(largest)]
        if available is not None:
            command += ['--available-bytes', str(available)]
        code, text, err, sec = self.run(command, 'plan', expected=0)
        p = REPLAY.parse_lines(text)['ENGINE_PLAN']
        return p, text.strip()

    def baseline(self, revision):
        destination = self.out / 'baseline-root'
        if destination.exists():
            return destination
        # A scratch archive has no .git. Its operator supplies the read-only
        # source checkout used for git archive, without altering that checkout.
        repo = Path(os.environ.get('PGWT_D_GIT_SOURCE', ROOT))
        archive = self.out / 'baseline.tar'
        with archive.open('wb') as sink:
            subprocess.run(['git', '-C', str(repo), 'archive', revision, 'src/core', 'tests/pure_pipeline_load', 'contracts'], stdout=sink, check=True)
        destination.mkdir()
        with tarfile.open(archive) as source:
            source.extractall(destination)
        archive.unlink()
        closure = {str(f.relative_to(destination)): hashlib.sha256(f.read_bytes()).hexdigest()
                   for f in destination.rglob('*') if f.is_file()}
        self.save('baseline-identity.json', dict(revision=revision, archive_source=repo, files=closure))
        return destination

    def mutant(self, edits):
        destination = self.out / 'mutant'
        if not destination.exists():
            destination.mkdir()
            for relative in ('src/core', 'tests/pure_pipeline_load', 'contracts'):
                shutil.copytree(ROOT / relative, destination / relative,
                                ignore=shutil.ignore_patterns('__pycache__'))
        # Restore the complete owned closure before the next mutant. Same path
        # is deliberately reused for paired builds and execution controls.
        for f in HERE.iterdir():
            if f.is_file():
                shutil.copyfile(f, destination / 'tests/pure_pipeline_load' / f.name)
        receipts = []
        for filename, old, new in edits:
            target = destination / 'tests/pure_pipeline_load' / filename
            source = target.read_text()
            require(source.count(old) == 1, 'D.MUTANT_ANCHOR', (filename, old, source.count(old)))
            target.write_text(source.replace(old, new))
            receipts.append(dict(file=filename, old=old, new=new))
        self.save('mutant-%04d.json' % (self.sequence + 1), receipts)
        return destination

    def finish(self):
        transient = [p for p in self.out.rglob('*') if p.is_dir() and p.name in ('mutant', 'baseline-root', 'tmp', 'inputs')]
        for path in sorted(transient, key=lambda p: len(p.parts), reverse=True):
            shutil.rmtree(path, ignore_errors=True)
        for path in self.out.rglob('answer-*.jsonl'):
            path.unlink()
        for f in self.out.iterdir():
            if f.is_file() and (f.name.startswith('engine-') or f.name.startswith('policy-')) and f.suffix != '.json':
                f.unlink()
        kept = tree_bytes(self.out)
        self.save('ceilings.json', dict(largest_work=self.largest_work, kept=kept,
                 largest_log=self.largest_log, elapsed_s=time.monotonic() - self.started,
                 work_ceiling=self.args.work_bytes, keep_ceiling=self.args.keep_bytes,
                 log_ceiling=self.args.log_bytes, seconds_ceiling=self.args.seconds))
        require(tree_bytes(self.out) <= self.args.keep_bytes, 'D.KEEP_CEILING', kept)


def term_assertions(p, n, largest):
    # Independent worked-term checks from section 2's frozen coefficients.
    # This is test truth, never an admission calculation or a runner formula.
    expected = dict(M=67108864, build=224*n, retained=104*n, W=936*largest,
                    indexes=5376*largest, A=4680*largest, COW=6720*largest,
                    projection=6720*largest, provenance=160*largest, stage=6880*largest)
    require(all(p.get(k) == str(v) for k, v in expected.items()), 'D.STAGE_LEDGER', (expected, p))


def check_formula(p, raw, n, largest, minimum, whole):
    require(p['N'] == str(n) and p['L'] == str(n if largest is None else largest), 'D.ESTIMATE_UNIT', p)
    if largest is None:
        require(p['scratch_scope'] == 'BUILD_STAGE_MINIMUM' and p['scratch_need'] == str(minimum) and
                p['information_only'] == '1' and p['used_for_admission'] == '0', 'D.UNDECLARED_MINIMUM', p)
    else:
        require(p['scratch_scope'] == 'WHOLE_RUN_ESTIMATE' and p['scratch_need'] == str(whole) and
                p['declaration_source'] == 'SUPPLIED' and p['used_for_admission'] == '1', 'D.ESTIMATE_FORMULA', p)
    require(p['whole_run_estimate'] == str(whole), 'D.ESTIMATE_FORMULA', p)
    require(p['verdict'] == 'ADMISSIBLE' and p['input_reads'] == '0', 'D.ESTIMATE_FORMULA', p)


def check_mapping(p, macro, buffer, assertion='D.CAP_MAPPING'):
    require(p['macro'] == str(macro) and p['lifetime_buffer'] == str(buffer) and
            p['fan_in'] == str(16 if macro else 8), assertion, p)


def policy_rows(e, macros):
    for macro in macros:
        engine = e.engine(macro)
        for raw, n, largest, minimum, whole in VECTORS:
            p, line = e.plan(engine, raw, largest=largest)
            check_formula(p, raw, n, largest, minimum, whole)
            term_assertions(p, n, n if largest is None else largest)
            undeclared_need = p['scratch_need'] if largest is None else None
            if minimum is not None and largest is not None:
                u, _ = e.plan(engine, raw)
                require(u['scratch_need']==str(minimum) and u['scratch_scope']=='BUILD_STAGE_MINIMUM' and
                        u['information_only']=='1' and u['verdict']=='ADMISSIBLE', 'D.UNDECLARED_MINIMUM', u)
                undeclared_need = u['scratch_need']
            print('D_VECTOR macro=%s raw=%s N=%s L=%s expected_need=%s computed_need=%s expected_whole=%s computed_whole=%s expected_undeclared=%s computed_undeclared=%s' %
                  (macro, raw, n, largest, minimum if largest is None else whole,
                   p['scratch_need'], whole, p['whole_run_estimate'], minimum, undeclared_need), flush=True)
        # Undeclared endpoints, including informational overflow with equality
        # admission at UINT64_MAX; no saturation can satisfy these assertions.
        for raw, need, whole_status in ((169042328280801281, 591648149049913568, 'ESTIMATE_OVERFLOW'),
                  (5270498306754983616, 18446744073709551520, 'ESTIMATE_OVERFLOW')):
            p, _ = e.plan(engine, raw, available=UINT64)
            require(p['verdict'] == 'ADMISSIBLE' and p['scratch_need'] == str(need) and
                    p['whole_run_status'] == whole_status, 'D.UNDECLARED_MINIMUM', p)
        for raw, largest in ((169042328280801281, 2641286379387521),
                             (5270498306754983617, None), (UINT64, None)):
            p, _ = e.plan(engine, raw, largest=largest, available=UINT64)
            require(p['verdict'] == 'ESTIMATE_OVERFLOW', 'D.OVERFLOW_REFUSAL', p)
        for bad in ('2', '-1', '+1', '1x', '18446744073709551616'):
            code, text, err, _ = e.run([engine, '--plan', '--raw-bytes', '64', '--allowance', str(CAPS[0]),
                                    '--largest-lifetime-records', bad], 'bad-declaration')
            require(code == 2, 'D.DECLARATION_USAGE', (bad, code))
        for buffer, threshold in THRESHOLDS:
            for cap in (threshold-1, threshold, threshold+1):
                p, _ = e.plan(engine, 0, cap)
                if macro == 0:
                    check_mapping(p, 0, 65536, 'D.ORDINARY_CONFIG')
                elif cap < 17170432:
                    require(p['verdict'] == 'ALLOWANCE_TOO_SMALL', 'D.MIN_ALLOWANCE', p)
                else:
                    check_mapping(p, 1, buffer//2 if cap < threshold else buffer, 'D.MAPPING_RANGE')
        for cap, buffer in ((CAPS[0], 2097152), (CAPS[1], 8388608), (UINT64, 16777216)):
            p, _ = e.plan(engine, 0, cap)
            check_mapping(p, macro, buffer if macro else 65536, 'D.MAPPING_RANGE' if macro else 'D.ORDINARY_CONFIG')


def compile_rows(e):
    for macro in e.args.macros.split(','):
        if macro == 'unset':
            helper = e.out / 'compile-unset.py'
            helper.write_text('import sys; sys.path.insert(0, '+repr(str(HERE))+'); import replay; '
                              'from pathlib import Path; replay.build_engine(Path(sys.argv[1]), macro="unset")\n')
            engine = e.out / 'engine-unset'
            e.run([sys.executable, '-B', helper, engine], 'compile-unset', expected=0)
        else:
            engine = e.engine(int(macro))
        code, text, err, _ = e.run([engine, '--layouts'], 'layouts', expected=0)
        got = {}
        for row in fields(text, 'ENGINE_LAYOUT'):
            got.update({k: int(v) for k, v in row.items()})
        require(got == LAYOUTS, 'D.LAYOUT', got)
        print('D_LAYOUT macro=%s %s' % (macro, ' '.join('%s=%d' % v for v in got.items())), flush=True)
    e.footer = 'D_COMPILE PASS macros=unset,0,1 layouts=PASS'


def timed_command(e, root, label):
    audit = e.out / (label + '-audit.jsonl')
    helper = e.out / (label + '-audit.py')
    helper.write_text("""import sys, runpy, json, hashlib, os, subprocess
from pathlib import Path
root=Path(sys.argv[1]); target=root/'tests/pure_pipeline_load/replay.py'; audit=Path(sys.argv[2])
checking=False
markers=('AddressSanitizer','UndefinedBehaviorSanitizer','runtime error:')
original_run=subprocess.run
def checked_run(*args,**kwargs):
    result=original_run(*args,**kwargs)
    for value in (result.stdout,result.stderr):
        if isinstance(value,bytes): value=value.decode(errors='replace')
        if value and any(marker in value for marker in markers): raise RuntimeError('sanitizer diagnostic: '+value)
    return result
subprocess.run=checked_run
def observe(event, args):
    global checking
    if event=='open' and not checking:
        name, mode=args[0],args[1]
        if isinstance(name,str) and name.endswith('-engine.log') and mode and mode.startswith('r'):
            checking=True
            try:
                value=Path(name).read_text(errors='replace')
                if any(marker in value for marker in markers): raise RuntimeError('sanitizer diagnostic in '+name)
            finally: checking=False
        return
    if event!='subprocess.Popen': return
    command=args[1]; generated={}
    for argument in command:
        f=Path(str(argument))
        if f.suffix not in ('.c','.h','.py','.json') or not f.is_file(): continue
        data=f.read_bytes(); item={'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
        if root not in f.parents and len(data)<=1048576: item['text']=data.decode(errors='replace')
        generated[str(f)]=item
    env=args[3] if args[3] is not None else os.environ
    with audit.open('a') as out: out.write(json.dumps({'command':command,'sources':generated,
        'environment':{k:env.get(k,'') for k in ('CC','CFLAGS','CPPFLAGS')}})+'\\n')
sys.addaudithook(observe)
sys.argv=[str(target),'--self-test']; runpy.run_path(str(target),run_name='__main__')
""")
    return [sys.executable, '-B', helper, root, audit]


def timing_row(e, factor):
    base = e.baseline(e.args.baseline)
    env = dict(e.env, CFLAGS=e.env.get('CFLAGS', '') + ' -fsanitize=address,undefined -fno-omit-frame-pointer')
    code, text, err, baseline = e.run(timed_command(e,base,'baseline'),
                                    'baseline-self-test', env=env, expected=0)
    require('REPLAY_SELF_TEST PASS' in text, 'D.BASELINE_SELF_TEST')
    code, text, err, candidate = e.run(timed_command(e,ROOT,'candidate'),
                                    'candidate-self-test', env=env, expected=0)
    for line in ('REPLAY_SELF_TEST PASS macro=0 admission=PASS estimate=PASS controls=PASS',
                 'REPLAY_SELF_TEST PASS macro=1 admission=PASS estimate=PASS mapping=PASS controls=PASS',
                 'REPLAY_SELF_TEST PASS modes=0,1'):
        require(line in text.splitlines(), 'D.TWO_MODES', line)
        print(line, flush=True)
    # Bound the candidate by the timing factor times this run's measured baseline.
    ceiling = float(factor) * baseline
    require(candidate <= ceiling, 'D.CHECK_TIME', (baseline, candidate))
    e.footer = ('D_CHECK_TIME PASS baseline_s=%.3f candidate_s=%.3f added_s=%.3f ceiling_s=%.3f factor=%s' %
                (baseline, candidate, candidate-baseline, ceiling, factor))


def pack(record):
    return struct.pack('<6Q3I2H', *(record.get(k, 0) for k in
                       ('ts', 'end', 'pre0', 'pre1', 'slp0', 'slp1', 'pid', 'val', 'seq', 'kind', 'flags')))


def stream_reference():
    sys.path.insert(0, str(ROOT / 'contracts/pure-stream-v1/reference'))
    try:
        return runpy.run_path(str(ROOT / 'contracts/pure-stream-v1/reference/validate.py'), run_name='d_stream_reference')
    finally:
        sys.path.pop(0)


def synthetic(n, dense=False):
    # Completed calls; first-record and exact terminal framing are real input.
    # Sequence stamps are closure stamps, so overlapping calls remain valid.
    records = [dict(kind=20, pid=7, seq=i+1, ts=10 if dense else 10+2*i,
                    end=20 if dense else 11+2*i, val=0x05000001+(i%2) if dense else 0x05000001,
                    flags=24 if i == 0 else 16) for i in range(n)]
    stop = 30 if dense else 20+2*n
    records += [dict(kind=50, pid=7, seq=n+1, ts=stop, end=stop, flags=16 if n else 24),
                dict(kind=78, ts=stop+1, end=stop+1, pre1=stop+1, flags=16)]
    return records


def capture(e, name, records, *, checkpoints=1, close='OK', errors=0):
    parent = e.out / 'inputs'
    parent.mkdir(exist_ok=True)
    directory = parent / ('input-' + name)
    directory.mkdir()
    raw = b''.join(pack(r) for r in records)
    # Checkpoint-inclusive slot counting deliberately differs from ordinary
    # record count and checkpoint ordinal count (each block has two slots).
    checkpoint = pack(dict(kind=90, seq=128)) + b'\x01'*64
    for _ in range(checkpoints):
        raw = checkpoint + raw
    archive = zlib.compressobj(6, zlib.DEFLATED, 16+zlib.MAX_WBITS)
    (directory / 'capture.stream.gz').write_bytes(archive.compress(raw)+archive.flush())
    (directory / 'capture.stream.archive.json').write_text(json.dumps(dict(raw_bytes=len(raw), raw_sha256=hashlib.sha256(raw).hexdigest())))
    (directory / 'capture.stream.format').write_text('64\n')
    (directory / 'capture.json').write_text(json.dumps(dict(close_status=close, write_errors=errors)))
    return directory


def actual_maximum(records, close='OK', errors=0):
    reference = stream_reference()
    raw = b''.join(pack(r) for r in records)
    validated = reference['validate_bytes'](raw, close, errors)
    largest = max((len(l['observations']) for l in validated.get('lifetimes', [])), default=0)
    return largest, validated


STAGES = ('normalization', 'W', 'indexes', 'A_prepare', 'A_sweep', 'A_tail', 'COW', 'projection')


def exercised_assertions(text):
    rows = fields(text, 'ENGINE_STAGE')
    require(len(rows) == 8 and {r['stage'] for r in rows} == set(STAGES), 'D.STAGE_EXERCISED', rows)
    for row in rows:
        require(int(row['entries']) > 0 and int(row['operations']) > 0, 'D.STAGE_EXERCISED', row)


def measurement_assertions(cell, text, *, declared=True, complete=True, stages=True, estimate=True):
    outcome = cell['engine'].get('ENGINE_OUTCOME', {})
    cost = cell['engine'].get('ENGINE_COST', {})
    if complete:
        require(cell['outcome'] == 'COMPLETED' and cell['exit'] == 0 and not cell['problems'], 'D.CAP_COMPLETES', cell)
    require(cell['scratch_residual'] == 0 and cost.get('residual_charged') == '0', 'D.CLEANUP', cell)
    if complete and cell.get('plan'):
        config = fields(text, 'ENGINE_CONFIG')
        require(len(config)==1 and config[0]['lifetime_buffer']==cell['plan']['lifetime_buffer'] and
                config[0]['fan_in']==cell['plan']['fan_in'], 'D.PLAN_MATCH', (config,cell['plan']))
    if complete:
        require(int(cost['peak_charged']) <= cell['allowance'], 'D.CAP_COMPLETES', cost)
    if declared and complete and estimate:
        require(int(cost['disk_peak']) <= int(cost['scratch_need']), 'D.SCRATCH_ESTIMATE', cost)
    for row in fields(text, 'ENGINE_LIFETIME'):
        require(row['retained_before'] == row['retained_after'] and row['measurement_valid'] == '1', 'D.LIFETIME_RESIDUE', row)
    if complete and stages:
        lifetime_count = int(outcome.get('lifetimes', 0))
        rows = fields(text, 'ENGINE_STAGE')
        require(len(rows) == 8 and {r['stage'] for r in rows} == set(STAGES), 'D.STAGE_EXERCISED', rows)
        boundaries = fields(text, 'ENGINE_STAGE_BOUNDARY')
        for row in rows:
            require(row['measurement_valid'] == '1', 'D.STAGE_SAMPLE', row)
            if row['stage'] == 'normalization':
                require(int(row['live_samples']) > 0, 'D.STAGE_SAMPLE', row)
            elif lifetime_count:
                require(int(row['entries']) > 0, 'D.STAGE_EXERCISED', row)
                require((int(row['operations']) > 0) == (int(row['live_samples']) > 0), 'D.STAGE_SAMPLE', row)
            require((row['peak'] == 'none') == (int(row['live_samples']) == 0), 'D.STAGE_SAMPLE', row)
            own = [b for b in boundaries if b['stage'] == row['stage']]
            require(len(own) == int(row['zero_operation_entries']) and row['boundary_mismatches'] == '0',
                    'D.STAGE_SAMPLE', (row, own))
            for boundary in own:
                require(boundary['boundary_begin'] == boundary['boundary_end'] and boundary['boundary_equal'] == '1',
                        'D.STAGE_SAMPLE', boundary)


def run_capture(e, engine, directory, cap, largest, label, *, root=ROOT, complete=True, stages=True, expected_exit=0):
    output = e.out / ('cell-' + label)
    dump = e.out / ('answer-' + label + '.jsonl')
    command = [sys.executable, '-B', root / 'tests/pure_pipeline_load/replay.py',
               '--evidence-dir', directory.parent, '--recordings', directory.name,
               '--engine-command', shlex.join([str(engine), '--dump', str(dump)]),
               '--allowances', str(cap), '--modes', 'finished', '--output-dir', output]
    if largest is not None:
        command += ['--largest-lifetime-records', directory.name+'='+str(largest)]
    code, text, err, seconds = e.run(command, label, expected=expected_exit)
    data = json.loads((output / 'replay.json').read_text())
    require(len(data['cells']) == 1, 'D.ONE_CELL')
    cell = data['cells'][0]
    engine_text = Path(cell['log']).read_text()
    cell['archive_capacity_bytes'] = (directory / 'capture.stream.gz').stat().st_size
    cell['answer_capacity_bytes'] = dump.stat().st_size if dump.exists() else 0
    if complete:
        measurement_assertions(cell, engine_text, declared=largest is not None, stages=stages)
    return cell, engine_text, dump


def report_cell(e, cell, text, name, macro, largest):
    p = cell.get('plan', {})
    cost = cell['engine'].get('ENGINE_COST', {})
    counts = cell['engine'].get('ENGINE_MEMBERSHIPS', {})
    row = dict(name=name, macro=macro, cap=cell['allowance'], raw=p.get('raw_bytes'), N=p.get('N'), declared_L=largest,
               estimate=cost.get('scratch_need'), sampled_peak=cost.get('disk_peak'),
               ratio=(int(cost['disk_peak'])/int(cost['scratch_need'])) if cost.get('scratch_need') else None,
               stages=fields(text, 'ENGINE_STAGE'), lifetimes=fields(text, 'ENGINE_LIFETIME'),
               counts=counts, charged_peak=cost.get('peak_charged'), cleanup=cell['scratch_residual'],
               buffer=p.get('lifetime_buffer'), fan_in=p.get('fan_in'), outcome=cell['outcome'],
               input_archive_bytes=cell.get('archive_capacity_bytes'), answer_dump_bytes=cell.get('answer_capacity_bytes'))
    with (e.out / 'measurements.jsonl').open('a') as f:
        f.write(json.dumps(row, sort_keys=True)+'\n')
    print('D_MEASURE ' + json.dumps({k:v for k,v in row.items() if k not in ('stages','lifetimes')}, sort_keys=True, separators=(',', ':')), flush=True)


def corpus(e):
    reference = stream_reference()
    selected = []
    adapters = []
    for contract in ('pure-stream-v1', 'pure-accounting-v1'):
        for path in sorted((ROOT / 'contracts' / contract / 'scenarios').glob('*.json')):
            fixture = json.loads(path.read_text())
            try:
                raw, close, errors = reference['fixture_bytes'](fixture)
            except reference['Malformed']:
                adapters.append(dict(name=path.name, contract=contract, outcome='MALFORMED_INPUT', source='independent_adapter'))
                continue
            # Decode canonical wire bytes so shorthand text and explicit words
            # receive the same existing adapter behavior.
            records = [dict(zip(reference['FIELDS'], row)) for row in reference['WIRE'].iter_unpack(raw)]
            truth = reference['validate_bytes'](raw, close, errors)
            largest = max((len(l['observations']) for l in truth.get('lifetimes', [])), default=0)
            selected.append((contract+'-'+path.stem, records, close, errors, largest, truth))
    e.save('adapter-refusals.json', adapters)
    # Empty and singleton streams keep their intended refusal; completed shapes
    # come from the frozen independent scenarios above.
    for name, records in (('empty', []), ('one', [dict(kind=78, ts=1, end=1, pre1=1, flags=16)]),
                          ('sort-passes', synthetic(1024)), ('source-dense-small', synthetic(8, True))):
        largest, truth = actual_maximum(records)
        selected.append((name, records, 'OK', 0, largest, truth))
    shuffled = synthetic(65)
    middle = shuffled[1:-2]
    random.Random(e.args.seed).shuffle(middle)
    shuffled[1:-2] = middle
    largest, truth = actual_maximum(shuffled)
    require(truth['status']=='VALID', 'D.DISORDERED_FIXTURE', truth)
    selected.append(('disordered-ordinals', shuffled, 'OK', 0, largest, truth))
    return selected


def check_small_reference(e, cell, dump, records, label):
    stop = int(cell['engine']['ENGINE_OUTCOME']['stop'])
    require([r.get('ts',0) for r in records if r['kind']==78]==[stop], 'D.REFERENCE_STOP', stop)
    fixture = dict(id='replay-finished', description='D finished query', inputs=dict(writer_close_status='OK', writer_write_errors=0),
                   records=records, windows=[[0, stop]])
    # The independent reference gets contract record ordinals. Captures here
    # insert one checkpoint at the beginning, so every ordinal shifts by one.
    directory = e.out / 'reference-inputs'
    directory.mkdir(exist_ok=True)
    path = directory / (label + '.json')
    path.write_text(json.dumps(fixture))
    command = [sys.executable, '-I', '-B', '-c', REPLAY.BOOTSTRAP,
               ROOT / 'contracts/pure-accounting-v1/reference/accounting.py', '--scenario', path]
    _, output, _, _ = e.run(command, 'reference-'+label, expected=0, timeout=300)
    expected = json.loads(output)['0']
    def shift(value):
        if isinstance(value, dict):
            return {k: (v+1 if k in REPLAY.ORDINAL_KEYS and type(v) is int else shift(v)) for k, v in value.items()}
        if isinstance(value, list):
            return [shift(v) for v in value]
        return value
    if int(cell['engine']['ENGINE_OUTCOME']['lifetimes']) == 0:
        require(expected['lifetimes']==[] and dump.read_bytes()==b'', 'D.REFERENCE_ANSWER', expected)
        return
    actual = REPLAY.dumped_answer(dump.read_text())
    require(not REPLAY.answer_differences(actual, shift(expected)), 'D.REFERENCE_ANSWER', REPLAY.answer_differences(actual, shift(expected)))


def exceed(e, macros, caps):
    records = synthetic(2048, True)
    largest, truth = actual_maximum(records)
    require(truth['status'] == 'VALID' and largest == 2049, 'D.EXCEED_PRECONDITION', truth)
    directory = capture(e, 'exceed', records)
    for macro in macros:
        engine = e.engine(macro)
        for cap in caps:
            cell, text, dump = run_capture(e, engine, directory, cap, largest, 'exceed-m%d-c%d'%(macro,cap),
                                           complete=False, expected_exit=2)
            p, cost = cell['plan'], cell['engine']['ENGINE_COST']
            counts = cell['engine']['ENGINE_MEMBERSHIPS']
            require(cell['engine']['ENGINE_INPUT']['raw_bytes'] == p['raw_bytes'] and
                    int(counts['source_memberships']) > 2*int(p['N']), 'D.EXCEED_PRECONDITION', cell)
            require(int(cost['disk_peak']) > int(p['scratch_need']) and int(cost['disk_free_start']) > int(cost['disk_peak']),
                    'D.EXCEED_PRECONDITION', cost)
            require(cell['outcome'] == 'ESTIMATE_EXCEEDED' and not dump.exists(), 'D.EXCEED_OUTCOME', cell)
            measurement_assertions(cell, text, complete=False, stages=False)
            report_cell(e, cell, text, 'exceed-declared', macro, largest)
            undeclared, utext, udump = run_capture(e, engine, directory, cap, None, 'exceed-undeclared-m%d-c%d'%(macro,cap))
            require(undeclared['outcome'] == 'COMPLETED', 'D.UNDECLARED_MINIMUM', undeclared)
            report_cell(e, undeclared, utext, 'exceed-undeclared', macro, None)
            udump.unlink()
    shutil.rmtree(directory)


def measure(e, macros, caps):
    sort_engines = {}
    for name, records, close, errors, largest, truth in corpus(e):
        directory = capture(e, name, records, checkpoints=1 if name != 'sort-passes' else 64, close=close, errors=errors)
        answers = []
        for macro in macros:
            if name == 'sort-passes':
                if macro not in sort_engines:
                    sort_engines[macro] = e.build(macro, label='engine-sort-passes-m%d'%macro, flags=['-DENGINE_NORMALIZE_BUFFER_BYTES=224'])
                engine = sort_engines[macro]
            else:
                engine = e.engine(macro)
            for cap in caps:
                # Malformed writer evidence is already the independent adapter's
                # refusal above; wire-invalid inputs retain their expected cause.
                cell, text, dump = run_capture(e, engine, directory, cap, largest,
                        '%s-m%d-c%d'%(name,macro,cap), complete=truth['status']=='VALID')
                if truth['status'] != 'VALID':
                    require(cell['outcome'] == 'REFUSED' and
                            cell['engine']['ENGINE_OUTCOME'].get('verdict') == truth['reason'], 'D.INVALID_REFUSAL', (name, truth, cell))
                    require(cell['scratch_residual'] == 0 and cell['engine'].get('ENGINE_COST',{}).get('residual_charged')=='0', 'D.CLEANUP', cell)
                else:
                    check_mapping(cell['plan'], macro, (2097152 if cap==CAPS[0] else 8388608) if macro else 65536,
                                  'D.CAP_MAPPING' if macro else 'D.ORDINARY_CONFIG')
                    answer = dump.read_bytes()
                    if answers:
                        require(answer == answers[0], 'D.ANSWER_BYTES', name)
                    answers.append(answer)
                    if len(answers) == 1 and (name in ('source-dense-small','disordered-ordinals') or name.startswith('pure-accounting-v1-')):
                        check_small_reference(e, cell, dump, records, name)
                    report_cell(e, cell, text, name, macro, largest)
                if dump.exists():
                    dump.unlink()
        shutil.rmtree(directory)
    if e.args.exceed_witness:
        exceed(e, macros, caps)
    e.footer = 'D_SCRATCH PASS modes=0,1 declared_estimate=PASS sampling=complete residue=PASS exceed=PASS cleanup=0'


def scale(e, caps):
    for n in map(int, e.args.sizes.split(',')):
        records = synthetic(n)
        directory = capture(e, 'scale-%d'%n, records)
        # Generated records have exactly one lifetime of n calls plus its exit.
        # The terminal is a run record, never a lifetime cursor record.
        largest = n+1
        del records
        for cap in caps:
            cell, text, dump = run_capture(e, e.engine(1), directory, cap, largest, 'scale-%d-c%d'%(n,cap))
            check_mapping(cell['plan'], 1, 2097152 if cap==CAPS[0] else 8388608)
            report_cell(e, cell, text, 'scale-%d'%n, 1, largest)
            dump.unlink()
        if n == 1000000 and e.args.real_cap_control:
            real_cap_control(e, directory, largest)
        shutil.rmtree(directory)
    e.footer = 'D_SCALE PASS macro=1 caps=268435456,1073741824 charged=PASS control=RED cleanup=0'


def recording_rows(e, macros, caps):
    declarations = {}
    for item in e.args.largest_lifetime_records.split(','):
        name, value = item.split('=')
        require(name not in declarations and value.isdigit(), 'D.DECLARATION_USAGE')
        declarations[name] = int(value)
    require(declarations == {k:v[2] for k,v in RECORDINGS.items()}, 'D.FROZEN_DECLARATIONS', declarations)
    base_root = e.baseline(e.args.baseline)
    base_engine = e.build(0, root=base_root, label='engine-base')
    for name, (raw, n, largest, estimate) in RECORDINGS.items():
        directory = e.args.short_recordings / name
        ident = REPLAY.identity(directory)
        require(ident['identity'] == 'PASS' and ident['raw_bytes'] == raw, 'D.RECORDING_IDENTITY', ident)
        for cap in caps:
            baseline, btext, bdump = run_capture(e, base_engine, directory, cap, None, 'base-'+name+'-c%d'%cap,
                                                root=base_root, stages=False)
            base_answer = bdump.read_bytes()
            base_config = next(line for line in btext.splitlines() if line.startswith('ENGINE_CONFIG '))
            answers = e.out/'answers'
            answers.mkdir(exist_ok=True)
            bdump.rename(answers/(name+'-base-c%d.jsonl'%cap))
            for macro in macros:
                cell, text, dump = run_capture(e, e.engine(macro), directory, cap, largest, name+'-m%d-c%d'%(macro,cap))
                check_formula(cell['plan'], raw, n, largest, None, estimate)
                check_mapping(cell['plan'], macro, (2097152 if cap==CAPS[0] else 8388608) if macro else 65536,
                              'D.CAP_MAPPING' if macro else 'D.ORDINARY_CONFIG')
                require(dump.read_bytes() == base_answer, 'D.ORDINARY_ANSWER' if macro==0 else 'D.ANSWER_BYTES', name)
                config = next(line for line in text.splitlines() if line.startswith('ENGINE_CONFIG '))
                if macro==0:
                    require(config.encode()==base_config.encode(), 'D.ORDINARY_CONFIG', (base_config, config))
                with (e.out/'base-comparisons.jsonl').open('a') as f:
                    f.write(json.dumps(dict(recording=name, macro=macro, cap=cap, base_config=base_config,
                        candidate_config=config, base_bytes=len(base_answer), candidate_bytes=dump.stat().st_size,
                        actual_bytes_equal=True, base_sha256=hashlib.sha256(base_answer).hexdigest(),
                        candidate_sha256=hashlib.sha256(dump.read_bytes()).hexdigest()))+'\n')
                # The baseline literal lconfig is archived in its build closure;
                # actual charged behavior and byte comparison are also retained.
                require(int(cell['engine']['ENGINE_MEMBERSHIPS']['maximum_lifetime']) == largest, 'D.LIFETIME_DECLARATION', cell)
                report_cell(e, cell, text, name, macro, largest)
                print('D_BASE_EQUAL recording=%s macro=%d cap=%d bytes=%d equal=true base_buffer=65536 base_fan_in=8' %
                      (name, macro, cap, len(base_answer)), flush=True)
                dump.rename(answers/(name+'-m%d-c%d.jsonl'%(macro,cap)))
    e.footer = 'D_RECORDINGS PASS inputs=5 admission=checked declared_estimate=PASS ordinary_base=equal'


def hour_plan(e):
    p, line = e.plan(e.engine(e.args.macro), e.args.raw_bytes, e.args.allowance,
                     e.args.plan_largest, e.args.available_bytes)
    key = (e.args.raw_bytes, e.args.plan_largest)
    expected = {
        (91165148672, None): ('BUILD_STAGE_MINIMUM', 319145129216, 9948463957696),
        (91165148672, 28047003): ('WHOLE_RUN_ESTIMATE', 341173856096, 341173856096),
        (87629460416, None): ('BUILD_STAGE_MINIMUM', 306770220320, 9562631976760),
        (87629460416, 26731489): ('WHOLE_RUN_ESTIMATE', 326377626360, 326377626360),
    }
    require(e.args.available_bytes==380000000000 and e.args.allowance in CAPS, 'D.HOUR_SETTINGS')
    require(key in expected, 'D.HOUR_VECTOR', key)
    scope, need, whole = expected[key]
    require(p['scratch_scope'] == scope and p['scratch_need'] == str(need) and
            p['whole_run_estimate'] == str(whole), 'D.HOUR_PLAN', p)
    require(p['verdict'] == 'ADMISSIBLE' and p['input_reads'] == '0', 'D.HOUR_PLAN', p)
    print(line, flush=True)
    e.footer = 'D_HOUR_PLAN PASS verdict=ADMISSIBLE input_reads=0'


def rejected(e, label, assertion, action, precondition):
    try:
        action()
    except AssertionError as error:
        require(str(error).split()[0] == assertion, 'D.CONTROL_WRONG_ASSERTION', (label, assertion, str(error)))
        receipt = dict(mutant=label, built=True, reached=True, precondition=precondition,
                       control_type='CHECKER_SENSITIVITY' if 'receipt-' in label else 'CODE_MUTANT',
                       assertion=assertion, result='RED', detail=str(error))
        with (e.out / 'controls.jsonl').open('a') as f:
            f.write(json.dumps(receipt, sort_keys=True)+'\n')
        print('D_CONTROL RED mutant=%s built=1 reached=1 assertion=%s precondition=%s' %
              (label, assertion, str(precondition).replace(' ', '_')), flush=True)
    else:
        raise AssertionError('D.CONTROL_SURVIVED ' + label)


def policy_mutant(e, label, edits, raw, largest, assertion, predicate, *, cap=CAPS[0], macro=1, available=UINT64):
    root = e.mutant([('scratch_policy.h', old, new) for old, new in edits])
    helper = e.out / 'policy-main.c'
    helper.write_text('''#include "scratch_policy.h"
#include <stdlib.h>
int main(int argc, char **argv) {
    if (argc != 5) return 2;
    uint64_t raw = strtoull(argv[1], 0, 10), largest = strtoull(argv[2], 0, 10);
    scratch_plan p = scratch_policy(raw, strcmp(argv[2], "undeclared") != 0, largest, strtoull(argv[3], 0, 10));
    if (!strcmp(p.verdict, "ADMISSIBLE") && p.need > strtoull(argv[4], 0, 10)) p.verdict = "DISK_INSUFFICIENT";
    char text[2048]; scratch_receipt(&p, text, sizeof(text)); printf("ENGINE_PLAN %s\\n", text); return 0;
}
''')
    binary = e.out / 'policy-mutant'
    command = shlex.split(e.env.get('CC') or 'clang') + ['-std=c11', '-O2', '-Wall', '-Wextra', '-Werror', '-pedantic',
               ] + shlex.split(e.env.get('CFLAGS','')) + ['-DPGWT_P6_EXTERNAL_BUILD=%d'%macro, '-I'+str(root / 'tests/pure_pipeline_load'), str(helper), '-o', str(binary)]
    e.run(command, 'build-'+label, expected=0)
    code, text, err, sec = e.run([binary, str(raw), 'undeclared' if largest is None else str(largest), str(cap), str(available)],
                                'execute-'+label, expected=0)
    p = REPLAY.parse_lines(text)['ENGINE_PLAN']
    require(p['policy'] == 'D3' and p['raw_bytes'] == str(raw), 'D.CONTROL_REACH', label)
    if label == 'smaller-cap-both':
        _, smalltext, _, _ = e.run([binary, str(raw), str(largest), str(CAPS[0]), str(available)],
                                   'execute-smaller-cap', expected=0)
        small = REPLAY.parse_lines(smalltext)['ENGINE_PLAN']
        require(small['lifetime_buffer']=='2097152' and p['lifetime_buffer']==small['lifetime_buffer'],
                'D.CONTROL_REACH', (small,p))
    rejected(e, label, assertion, lambda: predicate(p), dict(raw=raw, L=largest, cap=cap, available=available, receipt=p))


def policy_controls(e):
    for term, coefficient in (('build',224), ('retained',104), ('W',936), ('indexes',5376), ('A',4680),
                              ('COW',6720), ('projection',6720), ('provenance',160)):
        unit = 'records' if term in ('build','retained') else 'largest'
        anchor = 'scratch_mul(%d, p.%s, &p.%s)' % (coefficient, unit, term)
        policy_mutant(e, 'delete-'+term, [(anchor, anchor.replace('(%d,'%coefficient, '(0,'))],
                    64000000, 10, 'D.STAGE_LEDGER', lambda p: term_assertions(p, 1000000, 10))
    policy_mutant(e, 'delete-build-branch', [('scratch_max(p.build, retained_stage)', 'retained_stage')],
        64000000, 10, 'D.STAGE_LEDGER',
        lambda p: require(p['scratch_need']=='291108864', 'D.STAGE_LEDGER', p))
    policy_mutant(e, 'declared-build-only', [('if (declared) {\n        p.need_valid', 'if (false) {\n        p.need_valid')],
        6400000, 100000, 'D.ESTIMATE_FORMULA', lambda p: require(p['scratch_need']=='765508864', 'D.ESTIMATE_FORMULA', p))
    for raw, need in ((6400000, 89508864), (169042328280801281, 591648149049913568)):
        policy_mutant(e, 'undeclared-whole-%d'%raw,
            [('else p.need_valid = build_ok && scratch_add(UINT64_C(67108864), p.build, &p.need);',
              'else { p.need_valid = p.whole_valid; p.need = p.whole; }')],
            raw, None, 'D.UNDECLARED_MINIMUM',
            lambda p, need=need: require(p['verdict']=='ADMISSIBLE' and p['scratch_need']==str(need), 'D.UNDECLARED_MINIMUM', p),
            available=need)
    for term, coefficient in (('build',224), ('retained',104)):
        old = 'scratch_mul(%d, p.records, &p.%s)'%(coefficient,term)
        policy_mutant(e, term+'-from-L', [(old, old.replace('p.records', 'p.largest'))], 64000000, 10,
            'D.ESTIMATE_UNIT', lambda p, term=term, coefficient=coefficient:
                require(p[term]==str(coefficient*1000000), 'D.ESTIMATE_UNIT', p))
    policy_mutant(e, 'stage-from-N', [('scratch_mul(936, p.largest, &p.W)', 'scratch_mul(936, p.records, &p.W)')],
        64000000, 10, 'D.ESTIMATE_UNIT', lambda p: require(p['W']=='9360', 'D.ESTIMATE_UNIT', p))
    policy_mutant(e, 'unchecked-arithmetic',
        [('if (b > UINT64_MAX - a) return false;', 'if (false) return false;'),
         ('if (a && b > UINT64_MAX / a) return false;', 'if (false) return false;')],
        169042328280801281, 2641286379387521, 'D.OVERFLOW_REFUSAL',
        lambda p: require(p['verdict']=='ESTIMATE_OVERFLOW', 'D.OVERFLOW_REFUSAL', p))
    policy_mutant(e, 'saturating-admission',
        [('if (!p.need_valid) p.verdict = "ESTIMATE_OVERFLOW";', 'if (!p.need_valid) { p.need = UINT64_MAX; p.need_valid = true; }')],
        UINT64, None, 'D.OVERFLOW_REFUSAL',
        lambda p: require(p['verdict']=='ESTIMATE_OVERFLOW', 'D.OVERFLOW_REFUSAL', p), available=UINT64)
    policy_mutant(e, 'restore-old-macro1', [('#if PGWT_P6_EXTERNAL_BUILD', '#if 0')],
        64, 1, 'D.CAP_MAPPING', lambda p: check_mapping(p, 1, 2097152))
    policy_mutant(e, 'smaller-cap-both',
        [('uint64_t q = (allowance - UINT64_C(16777216)) / 96;', 'uint64_t q = (UINT64_C(268435456) - UINT64_C(16777216)) / 96;')],
        64, 1, 'D.CAPS_DISTINCT',
        lambda p: require(p['lifetime_buffer']!='2097152', 'D.CAPS_DISTINCT', p), cap=CAPS[1])
    policy_mutant(e, 'map-macro0', [('#if PGWT_P6_EXTERNAL_BUILD', '#if 1')],
        64, 1, 'D.ORDINARY_CONFIG', lambda p: check_mapping(p, 0, 65536, 'D.ORDINARY_CONFIG'), macro=0)
    policy_mutant(e, 'below-minimum', [('allowance < UINT64_C(17170432)', 'allowance < UINT64_C(17170431)')],
        0, 0, 'D.MIN_ALLOWANCE', lambda p: require(p['verdict']=='ALLOWANCE_TOO_SMALL', 'D.MIN_ALLOWANCE', p), cap=17170431)
    policy_mutant(e, 'wrong-threshold', [('UINT64_C(16777216)) / 96', 'UINT64_C(16777216)) / 95')],
        0, 0, 'D.MAPPING_RANGE', lambda p: check_mapping(p, 1, 1048576, 'D.MAPPING_RANGE'), cap=218103807)
    policy_mutant(e, 'overflow-mapping', [('allowance - UINT64_C(16777216)', 'allowance + UINT64_C(16777216)')],
        0, 0, 'D.MAPPING_RANGE', lambda p: check_mapping(p, 1, 16777216, 'D.MAPPING_RANGE'), cap=UINT64)


def declaration_records():
    return [dict(kind=1,pid=7,seq=1,ts=10,flags=24), dict(kind=50,pid=7,seq=2,ts=20,end=20,flags=16),
            dict(kind=1,pid=7,seq=1,ts=30,flags=24), dict(kind=1,pid=7,seq=2,ts=31,flags=16),
            dict(kind=20,pid=7,seq=3,ts=32,end=38,val=2,flags=16),
            dict(kind=50,pid=7,seq=4,ts=40,end=40,flags=16), dict(kind=78,ts=50,end=50,pre1=50,flags=16)]


def read_observer(e):
    shim = e.out / 'read-observer.c'
    shim.write_text('''#define _DARWIN_C_SOURCE
#define _GNU_SOURCE
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <sys/uio.h>
#include <sys/statvfs.h>
#include <unistd.h>
int statvfs(const char *path, struct statvfs *out) {
    (void)path; out->f_bavail = 67108864; out->f_frsize = 1; return 0;
}
size_t d_observed_fread(void *p, size_t size, size_t n, FILE *file) {
    if (file == stdin) {
        char message[] = "D_INPUT_READ observed=1\\n";
        struct iovec report = {message, sizeof(message)-1};
        ssize_t reported = writev(2, &report, 1); (void)reported;
        struct iovec input = {p, size*n}; ssize_t got = readv(0, &input, 1);
        return got > 0 && size ? (size_t)got/size : 0;
    }
    return fread(p,size,n,file);
}
''')
    return shim


def early_refusal_shape(text, err, dump, scratch):
    require('DISK_INSUFFICIENT' in text and 'ENGINE_INPUT' not in text and 'D_PRODUCT_ALLOC' not in err and
            not dump.exists() and not list(scratch.iterdir()), 'D.EARLY_REFUSAL_SHAPE', (text, err))


def early_input(e, mutate=False, product=False):
    shim = read_observer(e)
    # Bind at every engine fread call site, before libc/fortify chooses a
    # symbol. Both observers use the same checked replacements as mutants.
    edits = [('engine.c', '#include "engine_io.h"',
              '#include "engine_io.h"\nsize_t d_observed_fread(void *, size_t, size_t, FILE *);\n'
              '#define fread(...) d_observed_fread(__VA_ARGS__)'),
             ('engine.c', '    accountant *a = ctx;\n    *out = NULL;',
              '    accountant *a = ctx;\n    fprintf(stderr, "D_PRODUCT_ALLOC observed=1\\n");\n    *out = NULL;')]
    if mutate:
        edits += [('engine.c', '    if (free_bytes < need) {',
                   '    if (free_bytes < need) {\n        unsigned char sentinel; (void)fread(&sentinel, 1, 1, stdin);')]
    if product:
        edits += [('engine.c', '    if (free_bytes < need) {',
                   '    if (free_bytes < need) {\n'
                   '        accountant probe = {.limit = 1};void *p = NULL;\n'
                   '        (void)account_alloc(&probe, 1, &p);account_release(&probe, p, 1);')]
    root = e.mutant(edits)
    instrumented = root / 'tests/pure_pipeline_load/engine.c'
    helper = e.out / 'build-observed.py'
    helper.write_text('import sys; sys.path.insert(0, '+repr(str(root/'tests/pure_pipeline_load'))+'); import replay; '
                      'from pathlib import Path; replay.build_engine(Path(sys.argv[1]), source=Path(sys.argv[2]), extra_flags=[sys.argv[3]], macro=0)\n')
    engine = e.out / ('engine-product' if product else 'engine-late' if mutate else 'engine-early')
    e.run([sys.executable, '-B', helper, engine, instrumented, shim], 'build-observer', expected=0)
    scratch = e.out / ('product-scratch' if product else 'late-scratch' if mutate else 'early-scratch')
    scratch.mkdir()
    dump = e.out / 'must-not-open.jsonl'
    sentinel = e.out / 'sentinel.raw'
    sentinel.write_bytes(b'VISIBLE_SENTINEL')
    command = [engine, '--allowance', str(CAPS[0]), '--ordinary-bytes', '64', '--raw-bytes', '64',
               '--scratch', scratch, '--writer-close', 'OK', '--writer-errors', '0', '--dump', dump]
    code, text, err, sec = e.run(command, 'readable-sentinel', input_path=sentinel, expected=0)
    if product:
        require(code == 0 and 'D_PRODUCT_ALLOC observed=1' in err and 'DISK_INSUFFICIENT' in text and
                'D_INPUT_READ' not in err and not dump.exists() and not list(scratch.iterdir()),
                'D.CONTROL_REACH', (text, err))
        rejected(e, 'early-product-allocation', 'D.EARLY_REFUSAL_SHAPE',
                 lambda: early_refusal_shape(text, err, dump, scratch),
                 'real account_alloc reached before disk refusal; D_PRODUCT_ALLOC observed=1; no read/dump')
        return
    early_refusal_shape(text, err, dump, scratch)
    readable_observed = 'D_INPUT_READ observed=1' in err
    # A separate open, unwritten pipe proves the ordering even without a byte
    # available to consume. A read attempt has an observer receipt before it
    # blocks; termination is based on that receipt, never timeout as a kill.
    pipe_log, pipe_err = e.out / 'unwritten.log', e.out / 'unwritten.err'
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    t = time.monotonic()
    with pipe_log.open('wb') as stdout, pipe_err.open('wb') as stderr:
        proc = subprocess.Popen(list(map(str, command)), stdin=subprocess.PIPE, stdout=stdout,
                                stderr=stderr, env=e.env)
        observed = False
        try:
            while proc.poll() is None and time.monotonic()-t < 5:
                observed = 'D_INPUT_READ observed=1' in pipe_err.read_text()
                if observed:
                    break
                e.check_ceiling()
                time.sleep(.02)
        finally:
            if proc.poll() is None:
                proc.kill()
            code = proc.wait()
            proc.stdin.close()
    e.save('unwritten.meta.json', dict(command=list(map(str,command)), stdin='open_unwritten_pipe',
             start=started, end=datetime.datetime.now(datetime.timezone.utc).isoformat(), seconds=time.monotonic()-t, exit=code, observed_read=observed,
             final_line=pipe_log.read_text().splitlines()[-1] if pipe_log.read_text().splitlines() else ''))
    require(not dump.exists() and not list(scratch.iterdir()) and 'D_PRODUCT_ALLOC' not in pipe_err.read_text(),
            'D.EARLY_REFUSAL_SHAPE')
    if mutate:
        require(readable_observed and observed, 'D.CONTROL_REACH', 'late read not observed in both witnesses')
    else:
        require(code==0 and not observed, 'D.ADMISSION_BEFORE_INPUT', (code, observed))
    # This same predicate is used by D2 GREEN, its child RED, and D6's CLI.
    require(not readable_observed and not observed, 'D.ADMISSION_BEFORE_INPUT',
            dict(readable=readable_observed, unwritten=observed, no_product_alloc=True, no_dump=True))


def live_sample_mutation():
    source = (HERE / 'engine_io.h').read_text()
    # Remove actual lifetime/sorter material sampling sites. Keep normalizer
    # sampling, phase boundaries, operations and receipt formatting unchanged.
    edits = []
    for line in source.splitlines(keepends=True):
        if 'sample_material(' not in line or line.startswith('static ') or 'normalize.' in line:
            continue
        start = line.index('sample_material(')
        end = line.index(';', start) + 1
        replacement = '(void)fd;' if line.strip().startswith('sample_material(fd,') else '(void)0;'
        changed = line[:start] + replacement + line[end:]
        if '"life.remove"' in line or '"life.close"' in line:
            changed = changed.replace('sample_disk(disk_dir);', '')
        edits.append(('engine_io.h', line, changed))
    edits += [
        ('engine_io.h',
         '    if (io_since_sample >= (UINT64_C(64) << 20)) {',
         '    if (false && io_since_sample >= (UINT64_C(64) << 20)) {'),
        ('engine_io.h',
         '    sample_disk(disk_dir);errno = 0;\n    int rc = io_status("life.fclose", fclose(file));\n    sample_disk(disk_dir);return rc;',
         '    errno = 0;\n    int rc = io_status("life.fclose", fclose(file));\n    return rc;'),
    ]
    return edits


def engine_controls(e, macros):
    records = declaration_records()
    largest, truth = actual_maximum(records)
    require(truth['status']=='VALID' and largest==4 and len(truth['lifetimes'])==2, 'D.CONTROL_PRECONDITION', truth)
    directory = capture(e, 'declaration-control', records, checkpoints=64)
    for macro in macros:
        green, text, dump = run_capture(e, e.engine(macro), directory, CAPS[0], largest, 'declaration-green-m%d'%macro)
        require(green['plan']['N']=='135' and green['engine']['ENGINE_INPUT']['ordinary_records']=='7', 'D.ESTIMATE_UNIT', green)
        green_answer = dump.read_bytes()
        dump.unlink()
        if macro == 0:
            mapped = e.mutant([('scratch_policy.h', '#if PGWT_P6_EXTERNAL_BUILD', '#if 1')])
            mapped_engine = e.build(0, root=mapped, label='engine-mapped-ordinary')
            redmap, maptext, mapdump = run_capture(e, mapped_engine, directory, CAPS[0], largest,
                'mapped-ordinary', complete=False)
            require(redmap['outcome']=='COMPLETED' and mapdump.read_bytes()==green_answer and
                    fields(maptext,'ENGINE_CONFIG')[0]['lifetime_buffer']=='2097152', 'D.CONTROL_REACH', redmap)
            rejected(e, 'mapped-ordinary-execution', 'D.ORDINARY_CONFIG',
                lambda: require(fields(maptext,'ENGINE_CONFIG')[0]['lifetime_buffer']=='65536', 'D.ORDINARY_CONFIG', maptext),
                'base configuration=65536/8; actual=2097152/16; actual answer bytes equal')
            mapdump.unlink()
        limited, ltext, ldump = run_capture(e, e.engine(macro), directory, CAPS[0], largest-1,
                    'declaration-limited-m%d'%macro, complete=False, expected_exit=2)
        require(limited['outcome']=='LIFETIME_DECLARATION_EXCEEDED' and
                limited['engine']['ENGINE_OUTCOME']['lifetime']=='1' and not ldump.exists(), 'D.LIFETIME_DECLARATION', limited)
        require(limited['scratch_residual']==0, 'D.CLEANUP', limited)
        root = e.mutant([('engine.c', 'if (c->declared && c->pass >= c->largest)', 'if (false && c->declared && c->pass >= c->largest)')])
        engine = e.build(macro, root=root, label='engine-no-declaration-m%d'%macro)
        red, rtext, rdump = run_capture(e, engine, directory, CAPS[0], largest-1,
                    'declaration-red-m%d'%macro, complete=False)
        require(red['outcome']=='COMPLETED' and int(red['engine']['ENGINE_MEMBERSHIPS']['maximum_lifetime'])==4,
                'D.CONTROL_REACH', red)
        rejected(e, 'remove-declaration-m%d'%macro, 'D.LIFETIME_DECLARATION',
            lambda: require(red['outcome']=='LIFETIME_DECLARATION_EXCEEDED', 'D.LIFETIME_DECLARATION', red),
            'two lifetimes; first=2 second=4 declared=3; true declaration=4 completes')
        rdump.unlink()
        # Checkpoint-inclusive N is observed through the real framing runner.
        for population, expression in (('ordinary', 'declared'), ('process', 'declared - 64')):
            root = e.mutant([('engine.c', 'scratch_policy(raw, have_largest, largest, allowance)',
                                        'scratch_policy('+expression+', have_largest, largest, allowance)')])
            engine = e.build(macro, root=root, label='engine-%s-N-m%d'%(population,macro))
            # Its scalar --plan must remain valid to reach execution: --ordinary-bytes
            # is deliberately supplied as seven, rather than total 135, raw slots.
            scratch = e.out / ('unit-scratch-m%d'%macro);scratch.mkdir()
            raw_path = e.out / 'checkpoint.raw'
            raw_path.write_bytes(b''.join(REPLAY.chunks(directory/'capture.stream.gz')))
            code, unittext, err, _ = e.run([engine, '--allowance', str(CAPS[0]), '--scratch', scratch,
                     '--ordinary-bytes','448','--raw-bytes','8640','--writer-close','OK','--writer-errors','0',
                     '--largest-lifetime-records','4'], 'checkpoint-%s-unit-m%d'%(population,macro), input_path=raw_path, expected=0)
            admission = fields(unittext, 'ENGINE_ADMISSION')[0]
            require('ENGINE_INPUT' in unittext, 'D.CONTROL_REACH', unittext)
            rejected(e, '%s-N-m%d'%(population,macro), 'D.ESTIMATE_UNIT',
                     lambda: require(admission['N']=='135', 'D.ESTIMATE_UNIT', admission),
                     'checkpoint-heavy: raw slots=135 ordinary=7 process=6 archive records=71; substituted='+population)
            scratch.rmdir();raw_path.unlink()
        # Sensitivity controls operate on a valid completed measurement receipt.
        corrupt = text.replace('retained_after='+fields(text,'ENGINE_LIFETIME')[0]['retained_after'], 'retained_after=1',1)
        rejected(e, 'residue-receipt-m%d'%macro, 'D.LIFETIME_RESIDUE',
                 lambda: measurement_assertions(green, corrupt), 'valid lifetime receipt; changed post-close bytes only')
        altered = copy.deepcopy(green)
        altered['engine']['ENGINE_COST']['scratch_need'] = str(int(green['engine']['ENGINE_COST']['disk_peak'])-1)
        rejected(e, 'estimate-receipt-m%d'%macro, 'D.SCRATCH_ESTIMATE',
                 lambda: measurement_assertions(altered, text), 'valid declared receipt; estimate=sampled_peak-1')
        # The dense witness independently requires every stage to be exercised.
        witness_records = synthetic(1024, True)
        witness_largest, witness_truth = actual_maximum(witness_records)
        require(witness_truth['status'] == 'VALID' and witness_largest == 1025, 'D.CONTROL_PRECONDITION')
        # Undeclared admission lets this dense witness complete above the informational estimate.
        witness = capture(e, 'stage-witness-m%d'%macro, witness_records)
        witness_green, witness_text, witness_dump = run_capture(e, e.engine(macro), witness, CAPS[0],
                None, 'stage-witness-m%d'%macro)
        exercised_assertions(witness_text)
        report_cell(e, witness_green, witness_text, 'stage-witness', macro, None)
        witness_dump.unlink()
        for name, edits, assertion in (
                ('no-live-sample', live_sample_mutation(), 'D.STAGE_SAMPLE'),
                ('no-operation-count', [('engine.c', '        ++stage_operations[i];', '        if (i != 1) ++stage_operations[i];')], 'D.STAGE_SAMPLE'),
                ('no-stage-entry', [('engine.c', '        ++stage_depth[id];', '        if (id != 1) ++stage_depth[id];')], 'D.STAGE_EXERCISED')):
            root = e.mutant(edits)
            engine = e.build(macro, root=root, label='engine-%s-m%d'%(name,macro))
            red, rtext, rdump = run_capture(e, engine, witness, CAPS[0], None,
                    '%s-m%d'%(name,macro), complete=False)
            require(red['outcome'] == 'COMPLETED', 'D.CONTROL_REACH', red)
            if name == 'no-live-sample':
                exercised_assertions(rtext)
                require(fields(rtext, 'ENGINE_STAGE')[1]['live_samples'] == '0', 'D.CONTROL_REACH', rtext)
            elif name == 'no-operation-count':
                require(fields(rtext, 'ENGINE_STAGE')[1]['operations'] == '0' and
                        int(fields(rtext, 'ENGINE_STAGE')[1]['live_samples']) > 0, 'D.CONTROL_REACH', rtext)
            else:
                require(fields(rtext, 'ENGINE_STAGE')[1]['operations'] == '0' and
                        fields(rtext, 'ENGINE_STAGE')[1]['live_samples'] == '0', 'D.CONTROL_REACH', rtext)
            rejected(e, '%s-m%d'%(name,macro), assertion,
                    (lambda: exercised_assertions(rtext)) if name == 'no-stage-entry' else
                    (lambda: measurement_assertions(red, rtext, declared=False)),
                    'completed dense 1024-call witness; real mutated instrumentation; stage lines in engine log')
            rdump.unlink()
        shutil.rmtree(witness)
    for declaration in (directory.name+'=136', directory.name+'=4,'+directory.name+'=4', directory.name+'=-1'):
        output=e.out/('usage-'+str(e.sequence))
        command=[sys.executable,'-B',HERE/'replay.py','--evidence-dir',directory.parent,'--recordings',directory.name,
            '--engine-command',str(e.engine(0)),'--allowances',str(CAPS[0]),'--modes','finished',
            '--output-dir',output,'--largest-lifetime-records',declaration]
        code, stdout, stderr, _=e.run(command,'runner-usage',expected=2)
        require(not list(output.glob('*-scratch')) and not (output/'replay.json').exists(), 'D.DECLARATION_USAGE', declaration)
    # Acknowledgement alterations all traverse the real runner and stop feed.
    for name, change in (('estimate','policy.need += 1;'),
                         ('declaration','largest += 1; policy = scratch_policy(raw, have_largest, largest, allowance);'),
                         ('scope','have_largest = false; policy = scratch_policy(raw, have_largest, largest, allowance);'),
                         ('configuration','policy.buffer *= 2;')):
        root = e.mutant([('engine.c', '    char receipt[2048];',
                '    if (!plan_only) { '+change+' }\n    char receipt[2048];')])
        engine = e.build(1, root=root, label='engine-plan-'+name)
        red, rtext, rdump = run_capture(e, engine, directory, CAPS[0], largest, 'plan-'+name,
                                      complete=False, expected_exit=1)
        require('ENGINE_ADMISSION' in rtext and red['fed_bytes']==0, 'D.CONTROL_REACH', red)
        rejected(e, 'plan-'+name, 'D.PLAN_MATCH',
                 lambda: require('D.PLAN_MATCH' not in red['problems'], 'D.PLAN_MATCH', red),
                 'scalar plan accepted; execution state changed before admission and acknowledgement; fed_bytes=0')
        if rdump.exists():
            rdump.unlink()
    shutil.rmtree(directory)
    early_input(e)
    early_input(e, product=True)
    # Execute the ordinary command-to-exit path for the late-read RED child.
    child_out = e.out / 'late-child'
    command = [sys.executable, '-B', HERE/'scratch_admission.py', '--end-to-end-control','late-input',
                '--out', child_out, '--work-bytes', str(e.args.work_bytes), '--keep-bytes',str(e.args.keep_bytes),
                '--log-bytes',str(e.args.log_bytes), '--seconds',str(e.args.seconds)]
    code, text, err, _ = e.run(command, 'late-child', expected=1)
    require('D_RED assertion=D.ADMISSION_BEFORE_INPUT' in text and ' PASS ' not in text, 'D.END_TO_END_RED', text)
    with (e.out/'controls.jsonl').open('a') as f:
        f.write(json.dumps(dict(mutant='late-input',built=True,reached=True,assertion='D.ADMISSION_BEFORE_INPUT',
                               result='RED',precondition='readable sentinel and open unwritten pipe; observer receipts; CLI exit 1'))+'\n')
    print('D_CONTROL RED mutant=late-input built=1 reached=1 assertion=D.ADMISSION_BEFORE_INPUT exit=1', flush=True)


def explicit_controls(e):
    for label, replacement in (('omit-mode', 'flags += []'),
                               ('contradict-mode', "flags += ['-DPGWT_P6_EXTERNAL_BUILD=0']")):
        root = e.mutant([('replay.py', "flags += ['-DPGWT_P6_EXTERNAL_BUILD=%d' % selection]", replacement)])
        engine = e.build(1, root=root, label='engine-'+label)
        p, line = e.plan(engine, 0)
        build = json.loads(engine.with_name(engine.name+'.build.json').read_text())
        rejected(e, label, 'D.EXPLICIT_MODE',
            lambda: require(p['macro']=='1' and build['command'].count('-DPGWT_P6_EXTERNAL_BUILD=1')==1,
                            'D.EXPLICIT_MODE', (p,build['command'])),
            'requested macro=1; engine built; scalar plan reaches effective selection')
    env = dict(e.env, CPPFLAGS='-DPGWT_P6_EXTERNAL_BUILD=0')
    code, text, err, _ = e.run([sys.executable,'-B',HERE/'replay.py','--build-engine',e.out/'must-not-build','--macro','1'],
                               'environment-contradiction',env=env)
    require(code!=0 and 'D.EXPLICIT_MODE' in err and not (e.out/'must-not-build').exists(), 'D.EXPLICIT_MODE',err)


def exceed_controls(e):
    records = synthetic(2048, True)
    largest, truth = actual_maximum(records)
    require(truth['status']=='VALID', 'D.EXCEED_PRECONDITION', truth)
    directory = capture(e, 'exceed-control', records)
    for name, new, declared, assertion in (
            ('lose-declared-exceed','if (false && have_largest && disk_peak > need) {',largest,'D.EXCEED_OUTCOME'),
            ('classify-undeclared','if (disk_peak > need) {',None,'D.UNDECLARED_MINIMUM')):
        root = e.mutant([('engine.c', 'if (have_largest && disk_peak > need) {', new)])
        engine = e.build(1, root=root, label='engine-'+name)
        red, text, dump = run_capture(e, engine, directory, CAPS[1], declared, name,
                              complete=False, expected_exit=0 if declared is not None else 2)
        counts = red['engine']['ENGINE_MEMBERSHIPS'];cost=red['engine']['ENGINE_COST']
        require(int(counts['source_memberships'])>2*int(red['plan']['N']) and
                int(cost['disk_peak'])>int(cost['scratch_need']) and int(cost['disk_free_start'])>int(cost['disk_peak']),
                'D.EXCEED_PRECONDITION', red)
        expected = 'ESTIMATE_EXCEEDED' if declared is not None else 'COMPLETED'
        rejected(e, name, assertion, lambda: require(red['outcome']==expected, assertion, red),
                 'successful dense normalization; P>2N; peak>estimate; ample real disk')
        if dump.exists():
            dump.unlink()
    shutil.rmtree(directory)


def real_cap_control(e, directory, largest):
    root = e.mutant([('engine.c',
        'pgwt_life_config lconfig = {memory, scratch, (size_t)policy.buffer, (unsigned)policy.fan_in};',
        'pgwt_life_config lconfig = {memory, scratch, 8388608, 16};')])
    engine = e.build(1, root=root, label='engine-forced-8M')
    red, text, dump = run_capture(e, engine, directory, CAPS[0], largest, 'real-cap-control', complete=False)
    refusal = red['engine'].get('RESOURCE_LIMIT', {})
    require(red['outcome']=='RESOURCE_LIMIT' and red['plan']['lifetime_buffer']=='2097152' and
            int(refusal.get('requested',0))>0 and not dump.exists() and
            fields(text,'ENGINE_CONFIG')[0]['lifetime_buffer']=='8388608' and
            int(red['engine']['ENGINE_INPUT']['ordinary_records'])==1000002 and
            red['scratch_residual']==0 and red['engine']['ENGINE_COST']['residual_charged']=='0', 'D.REAL_CAP_PRECONDITION', red)
    print('D_REAL_CAP '+next(line for line in text.splitlines() if line.startswith('RESOURCE_LIMIT ')),flush=True)
    rejected(e, 'force-8M-at-256MiB', 'D.CAP_COMPLETES',
             lambda: measurement_assertions(red,text),
             dict(refusal=refusal, planned_buffer=2097152, forced_buffer=8388608, accepted_dump=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ('compile','layouts','self-test','sanitize','timing','arithmetic','mapping','controls',
                 'measure','exceed-witness','real-cap-control','plan'):
        parser.add_argument('--'+flag, action='store_true')
    parser.add_argument('--macros', default='0,1')
    parser.add_argument('--macro', type=int, choices=(0,1), default=0)
    parser.add_argument('--allowances', default='268435456,1073741824')
    parser.add_argument('--allowance', type=int, default=268435456)
    parser.add_argument('--cases', choices=('all',), default='all')
    parser.add_argument('--sizes')
    parser.add_argument('--seed', type=int, default=202612026)
    parser.add_argument('--short-recordings', type=Path)
    parser.add_argument('--baseline')
    parser.add_argument('--largest-lifetime-records')
    parser.add_argument('--raw-bytes', type=int)
    parser.add_argument('--available-bytes', type=int)
    parser.add_argument('--end-to-end-control', choices=('late-input',))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--work-bytes', type=int, default=12884901888)
    parser.add_argument('--keep-bytes', type=int, default=67108864)
    parser.add_argument('--log-bytes', type=int, default=1048576)
    parser.add_argument('--seconds', type=int, default=3600)
    parser.add_argument('--timing-factor', default='6')
    args = parser.parse_args()
    if not (0 < args.work_bytes <= 12884901888 and 0 < args.keep_bytes <= 67108864 and
            0 < args.log_bytes <= 1048576 and 0 < args.seconds <= 3600):
        parser.error('D ceilings may be tightened, never increased')
    try:
        timing_factor = float(args.timing_factor)
    except ValueError:
        parser.error('D timing factor must be a number; may be tightened, never increased')
    if not 0 < timing_factor <= 6:
        parser.error('D timing factor may be tightened, never increased (0 < F <= 6)')
    if args.plan:
        try:
            args.plan_largest = int(args.largest_lifetime_records) if args.largest_lifetime_records is not None else None
        except ValueError:
            parser.error('plan declaration must be a scalar count')
    started=time.monotonic()
    e=None
    code=0
    try:
        e=Evidence(args)
        macros=tuple(map(int,args.macros.split(','))) if not args.compile else ()
        caps=tuple(map(int,args.allowances.split(',')))
        require(all(m in (0,1) for m in macros), 'D.EXPLICIT_MODE')
        if args.compile:
            require(args.macros=='unset,0,1' and args.layouts, 'D.COMPILE_SETTINGS')
            compile_rows(e)
        elif args.self_test:
            require(args.baseline and args.sanitize and args.timing and macros==(0,1), 'D.TIMING_SETTINGS')
            timing_row(e, args.timing_factor)
        elif args.plan:
            hour_plan(e)
        elif args.end_to_end_control:
            early_input(e, mutate=True)
        elif args.arithmetic or args.mapping or args.controls:
            require(args.arithmetic and args.mapping and args.controls and macros==(0,1), 'D.POLICY_SETTINGS')
            policy_rows(e,macros)
            if args.controls:
                policy_controls(e)
                engine_controls(e,macros)
                explicit_controls(e)
                exceed_controls(e)
            e.footer = 'D_POLICY PASS modes=0,1 controls=complete'
        elif args.short_recordings:
            require(macros==(0,1) and caps==CAPS and args.baseline, 'D.RECORDING_SETTINGS')
            recording_rows(e,macros,caps)
        elif args.measure and args.sizes:
            require(args.macro==1 and args.sizes=='100000,1000000' and caps==CAPS and args.real_cap_control, 'D.SCALE_SETTINGS')
            scale(e,caps)
        elif args.measure:
            require(macros==(0,1) and caps==CAPS and args.exceed_witness, 'D.MEASURE_SETTINGS')
            measure(e,macros,caps)
        else:
            parser.error('select a D qualification row')
    except AssertionError as error:
        code=1
        print(str(error),flush=True)
        print('D_RED assertion='+str(error).split()[0],flush=True)
    except Exception as error:
        code=1
        print('D_ERROR %s: %s'%(type(error).__name__,error),flush=True)
        raise
    finally:
        if e is not None:
            e.finish()
        # No PASS footer is emitted by the common CLI result-to-exit path.
    if code == 0 and e is not None and e.footer:
        print(e.footer, flush=True)
    return code


if __name__=='__main__':
    sys.exit(main())
