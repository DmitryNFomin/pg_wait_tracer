#!/usr/bin/env python3
"""Opt-in external-route memory qualification; invoke through check-lock.sh.

The seven product units use the unchanged rebuild_memory builder and gate.
All generated sources, binaries, transcripts and receipts live under --out.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import stat
import subprocess
import sys
import time

sys.dont_write_bytecode = True
import rebuild_memory as MEMORY

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TUS = (*MEMORY.DEFAULT_PRODUCT_TUS, MEMORY.CORE / 'pure_life_build.c')
SIZES = (100000, 1000000)
LIMIT = 67108864
LOG_LIMIT = 1048576
WORK_LIMIT = 12884901888
FAIL_LIMIT = 8589934592
FLAGS = ('-DPGWT_P6_EXTERNAL_BUILD=1',)


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def emit(event, **values):
    print(event + ' ' + json.dumps(values, sort_keys=True), flush=True)


def digest(path):
    value = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1048576), b''):
            value.update(block)
    return value.hexdigest()


def inventory(root):
    rows = []
    for path in sorted(root.rglob('*')):
        try:
            observed = path.stat()
        except FileNotFoundError:
            # A running cell retires scratch files between directory scans.
            continue
        if stat.S_ISREG(observed.st_mode):
            rows.append((path, observed.st_size))
    return rows


def bytes_kept(root):
    return sum(size for _, size in inventory(root))


def receipt(root, paths, name):
    rows = [dict(path=str(p), bytes=p.stat().st_size, sha256=digest(p)) for p in sorted(set(paths))]
    (root / (name + '.json')).write_text(json.dumps(rows, indent=2) + '\n')


def compiler():
    return shlex.split(os.environ.get('CC') or 'clang')


def provenance(out):
    sources = list(MEMORY.CORE.glob('*.c')) + list(MEMORY.CORE.glob('*.h'))
    sources += list(HERE.glob('rebuild_memory*'))
    sources += [Path(__file__), HERE / 'external_route_memory.c', ROOT / 'scripts/check-lock.sh',
                ROOT / 'scripts/check-lock.py']
    receipt(out, [p for p in sources if p.is_file()], 'consumed-source-closure')
    cc = compiler()
    executable = Path(shutil.which(cc[0])).resolve()
    tools = [executable, Path(sys.executable).resolve()]
    receipt(out, tools, 'tools')
    value = dict(command=sys.argv, cc=cc, cflags=os.environ.get('CFLAGS', ''),
                 compiler_version=subprocess.check_output(cc + ['--version'], text=True),
                 python=sys.version, flags=list(FLAGS), cwd=str(Path.cwd()),
                 commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                 tree=subprocess.check_output(['git', 'rev-parse', 'HEAD^{tree}'], text=True).strip(),
                 status=subprocess.check_output(['git', 'status', '--porcelain'], text=True))
    (out / 'provenance.json').write_text(json.dumps(value, indent=2) + '\n')


DECLARATIONS = '''
void r_memory_phase(const char *, unsigned, int);
void *r_memory_malloc(size_t);
void *r_memory_calloc(size_t, size_t);
void *r_memory_realloc(void *, size_t);
int r_memory_posix_memalign(void **, size_t, size_t);
size_t r_memory_fwrite(const void *, size_t, size_t, FILE *);
ssize_t r_memory_sort_write(int, const void *, size_t);
ssize_t r_memory_normalize_write(int, const void *, size_t, off_t);
void r_memory_canary_reached(unsigned);
#undef PGWT_REBUILD_PHASE
#define PGWT_REBUILD_PHASE(n,d,b) r_memory_phase(n,d,b)
#undef malloc
#define malloc r_memory_malloc
#undef calloc
#define calloc r_memory_calloc
#undef realloc
#define realloc r_memory_realloc
#undef posix_memalign
#define posix_memalign r_memory_posix_memalign
#undef fwrite
#define fwrite r_memory_fwrite
#define pgwt_sort_test_write r_memory_sort_write
#define pgwt_normalize_test_pwrite r_memory_normalize_write
'''


def mutate_lifetime(work, kind):
    source = (MEMORY.CORE / 'pure_life.c').read_text()
    signature = ('int pgwt_life_rebuild(const pgwt_life *trusted, pgwt_waits_cursor *complete,\n'
                 '                      const pgwt_life_cut *cut, pgwt_life **out)')
    require(source.count(signature) == 1, 'MUTANT_REBUILD_ANCHOR')
    source = source.replace(signature, signature.replace('int pgwt_life_rebuild(',
                                                        'static int r_memory_original_rebuild('))
    if kind == 'retain':
        before = '''
    extern uint64_t r_memory_records;
    const pgwt_waits_memory *memory = &trusted->waits->config.memory;
    void *retained = NULL;
    int rc = memory->alloc(memory->ctx, (size_t)r_memory_records, &retained);
    if (rc) { return rc; }
    printf("R_MEMORY_MUTANT reached=retention bytes=%" PRIu64 "\\n", r_memory_records);
'''
        # pure_life does not itself need inttypes.h; the generated copy does.
        source = '#include <inttypes.h>\n' + source
        after = 'memory->release(memory->ctx, retained, (size_t)r_memory_records);'
    else:
        family = int(kind)
        expression = ('p = malloc(8);', 'p = calloc(1, 8);', 'p = realloc(NULL, 8);',
                      'if (posix_memalign(&p, sizeof(void *), 8)) { return -2; }')[family]
        before = ('\n    void *p = NULL;\n    ' + expression +
                  '\n    if (!p) { return -2; }\n    int rc = 0;\n' +
                  f'    puts("R_MEMORY_MUTANT reached=libc family={family}");\n')
        after = 'free(p);'
    wrapper = signature + '\n{\n' + before + '''
    rc = r_memory_original_rebuild(trusted, complete, cut, out);
    ''' + after + '\n    return rc;\n}\n'
    anchor = 'int pgwt_life_replay(const pgwt_life *life, const pgwt_a_sink *sink)'
    require(source.count(anchor) == 1, 'MUTANT_REPLAY_ANCHOR')
    source = source.replace(anchor, wrapper + anchor)
    target = work / 'lifetime-mutant.c'
    target.write_text(source)
    return target


def build(work, kind=None, omit=None, canaries=False):
    work.mkdir()
    wrappers = []
    extras = list(FLAGS)
    if canaries:
        extras.append('-DR_MEMORY_CANARIES=1')
    mutant = mutate_lifetime(work, kind) if kind is not None else None
    for i, original in enumerate(TUS):
        source = mutant if mutant and original.name == 'pure_life.c' else original
        target = work / f'observed-{i}.c'
        text = DECLARATIONS + '#include ' + json.dumps(str(source)) + '\n'
        if canaries:
            text += (f'void r_memory_canary_{i}(void) {{\n'
                     f'    r_memory_canary_reached({i});\n'
                     '    volatile unsigned char *p = malloc(8);\n'
                     '    if (!p) { abort(); }\n'
                     '    p[0] = 1; free((void *)p);\n}\n')
        if i == omit:
            # This one object intentionally has no product allocation header.
            # It is linked into the unchanged builder through extra_flags.
            text = ('#ifdef __APPLE__\n#define _DARWIN_C_SOURCE\n#endif\n'
                    '#define _POSIX_C_SOURCE 200809L\n'
                    '#include <stdio.h>\n#include <stdlib.h>\n#include <sys/types.h>\n'
                    'void r_memory_canary_reached(unsigned);\n' +
                    text[text.index('#include ' + json.dumps(str(source))):])
            target.write_text(text)
            obj = work / 'omitted.o'
            command = compiler() + ['-std=c11', '-O2', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic',
                                    '-DPGWT_SORT_TEST', '-DPGWT_NORMALIZE_TEST',
                                    '-include', str(HERE / 'rebuild_memory_hooks.h'),
                                    '-I' + str(MEMORY.CORE), '-I' + str(HERE)]
            command += shlex.split(os.environ.get('CFLAGS', '')) + list(FLAGS)
            command += ['-c', str(target), '-o', str(obj)]
            emit('R_MEMORY_OMITTED_BUILD', command=command, index=i)
            subprocess.run(command, check=True)
            extras.append(str(obj))
        else:
            target.write_text(text)
            wrappers.append(target)
    binary = MEMORY.build(work, product_tus=wrappers, driver=HERE / 'external_route_memory.c',
                          extra_flags=extras)
    receipt(work, [p for p, _ in inventory(work)], 'build-receipt')
    return binary


def scratch_empty(path):
    require(path.is_dir() and not any(path.iterdir()), 'SCRATCH_NOT_EMPTY ' + str(path))


def cell(binary, out, scratch, name, n=None, buffer=65536, fan=8, report=False):
    scratch_empty(scratch)
    command = [str(binary), '--closure'] if n is None else [
        str(binary), '--synthetic', str(n), str(scratch), str(buffer), str(fan)]
    log, err = out / (name + '.log'), out / (name + '.err')
    start = time.monotonic()
    high = 0
    with log.open('wb') as stdout, err.open('wb') as stderr:
        with subprocess.Popen(command, stdout=stdout, stderr=stderr) as child:
            while child.poll() is None:
                high = max(high, bytes_kept(scratch))
                if high > FAIL_LIMIT or bytes_kept(out) > WORK_LIMIT:
                    child.terminate()
                    child.wait()
                    raise AssertionError('R_MEMORY_RESOURCE_LIMIT evidence preserved')
                time.sleep(1)
            status = child.returncode
    seconds = time.monotonic() - start
    value = dict(command=command, exit=status, seconds=seconds, scratch=str(scratch),
                 scratch_empty_before=True, scratch_empty_after=not any(scratch.iterdir()),
                 observed_scratch_high_water=high)
    (out / (name + '.receipt.json')).write_text(json.dumps(value, indent=2) + '\n')
    emit('R_MEMORY_CELL', name=name, **value)
    require(status == 0, 'CELL_EXECUTION ' + str(log))
    scratch_empty(scratch)
    text = log.read_text()
    require(text.endswith('MEMORY_DONE execution=0 residual_charged=0 residual_scratch=0\n'), 'CLEAN_CLOSE')
    observed = MEMORY.parse(text)
    observed['text'] = text
    observed['seconds'] = seconds
    observed['phase_observations'] = [json.loads(line.split(' ', 1)[1]) for line in text.splitlines()
                                      if line.startswith('R_MEMORY_PHASE ')]
    if n is not None:
        require(len(observed['rebuilds']) == 2, 'EMPTY_OPEN_AND_REBUILD')
        empty, sample = observed['rebuilds']
        require(empty['label'] == 'empty-open' and empty['records'] == 0, 'EMPTY_OPEN_IDENTITY')
        require(sample['records'] == n and sample['label'] == 'external', 'REBUILD_IDENTITY')
        require(len(observed['shapes']) == 1 and int(observed['shapes'][0]['rows']) == 5, 'FIXED_ROWS')
        require('active_supports_max=1\n' in text, 'FIXED_SUPPORT')
        phases = [p for p in observed['phase_observations'] if p['label'] == 'external']
        require(len(phases) == len(sample['phases']) + 1, 'PHASE_OBSERVER_CLOSURE')
        for p, original in zip(phases[1:], sample['phases']):
            require(all(p[k] == original[k] for k in ('id', 'phase', 'detail', 'entry', 'peak_delta',
                                                     'largest_request')), 'PHASE_OBSERVER_IDENTITY')
        total = phases[0]
        require(all(total[k] == sample[k] for k in ('entry', 'return_used', 'peak_delta', 'largest_request',
                                                  'libc', 'scratch_entry', 'scratch_peak')), 'TOTAL_OBSERVER_IDENTITY')
        if report:
            emit('R_MEMORY_EMPTY_OPEN', records=n, measurement=empty)
            emit('R_MEMORY_TOTAL', records=n, measurement=sample)
            for p in phases:
                emit('R_MEMORY_PHASE_TABLE', records=n, **p)
            for line in text.splitlines():
                if line.startswith('R_MEMORY_POPULATIONS '):
                    print(line, flush=True)
        observed['sample'] = sample
    receipt(out, [log, err], name + '-logs')
    return observed


def prune_build(binary):
    # Build inputs and executable have been hashed; all readers have finished.
    for p in binary.parent.iterdir():
        if p.suffix == '.o' or p == binary:
            p.unlink()


def timing(out, name, seconds):
    with (out / 'calibration.jsonl').open('a') as notes:
        notes.write(json.dumps(dict(name=name, seconds=seconds, utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))) + '\n')
        notes.flush()
    emit('R_MEMORY_TIMING', name=name, seconds=seconds)


class Provider:
    """The end-to-end child changes only this measurement/build provider."""
    def __init__(self, shared_scratch=None, lifetime_kind=None):
        self.shared_scratch = shared_scratch
        self.lifetime_kind = lifetime_kind

    def prepare(self, out):
        return build(out / 'qualification-build', kind=self.lifetime_kind)


def controls(out, scratch, clean):
    for field in ('peak_delta', 'largest_request'):
        pair = copy.deepcopy(clean)
        pair[1][field] += 1
        require(not MEMORY.gate(pair, 'R_' + field.upper() + '_PLUS_ONE'), 'CHECKER_CONTROL_SURVIVED')
        emit('R_MEMORY_CONTROL', assertion=field.upper() + '_EQUALITY', changed_bytes=1, rejected=True)
    binary = build(out / 'retain-build', kind='retain')
    retained = []
    for n, baseline in zip(SIZES, clean):
        require(baseline['largest_request'] >= n, 'RETENTION_LARGEST_PRECONDITION')
        mutant = cell(binary, out, scratch, 'retain-' + str(n), n)['sample']
        delta = mutant['peak_delta'] - baseline['peak_delta']
        require(delta == n, 'RETENTION_EXACT_DELTA')
        require(mutant['largest_request'] == baseline['largest_request'], 'RETENTION_LARGEST_UNCHANGED')
        require(all(mutant[k] == baseline[k] for k in ('entry', 'return_used', 'scratch_entry', 'libc')),
                'RETENTION_ENTRY_RETURN_LIBC')
        retained.append(mutant)
        emit('R_MEMORY_RETENTION', records=n, retained_bytes=n, peak_difference=delta,
             largest_request=mutant['largest_request'], precondition_margin=baseline['largest_request']-n,
             entry=mutant['entry'], return_used=mutant['return_used'], residual_charged=0)
    require(not MEMORY.gate(retained, 'R_RETAIN_1B'), 'RETENTION_CONTROL_SURVIVED')
    prune_build(binary)
    for family, name in enumerate(('malloc', 'calloc', 'realloc', 'posix_memalign')):
        binary = build(out / ('libc-' + name + '-build'), kind=str(family))
        pair = []
        for n in SIZES:
            observed = cell(binary, out, scratch, 'libc-' + name + '-' + str(n), n)
            sample = observed['sample']
            require(f'R_MEMORY_MUTANT reached=libc family={family}\n' in observed['text'], 'LIBC_SITE_NOT_REACHED')
            require(sample['libc'][family] > 0 and all(not v for i, v in enumerate(sample['libc'])
                                                      if i != family), 'LIBC_FAMILY_INTERCEPTION')
            pair.append(sample)
        require(not MEMORY.gate(pair, 'R_LIBC_' + name), 'LIBC_CONTROL_SURVIVED')
        emit('R_MEMORY_CONTROL', assertion='ZERO_LIBC', family=name, counters=[s['libc'] for s in pair], rejected=True)
        prune_build(binary)
    for omit in (None, *range(7)):
        name = 'closure-all' if omit is None else 'closure-omit-' + str(omit)
        binary = build(out / (name + '-build'), omit=omit, canaries=True)
        observed = cell(binary, out, scratch, name)
        require(len(observed['rebuilds']) == 1, 'CLOSURE_MEASUREMENT')
        sample = observed['rebuilds'][0]
        require('R_MEMORY_CLOSURE executed=7\n' in observed['text'], 'CLOSURE_EXECUTION')
        require(sample['libc'] == [7 if omit is None else 6, 0, 0, 0], 'CLOSURE_INTERCEPTION')
        require(all(f'R_MEMORY_CANARY reached={i}\n' in observed['text'] for i in range(7)), 'CLOSURE_TU_REACH')
        emit('R_MEMORY_CONTROL', assertion='SEVEN_TU_CLOSURE', omitted=omit, executed=7, intercepted=sample['libc'][0])
        prune_build(binary)
    bootstrap = out / 'end-to-end.py'
    bootstrap.write_text('import sys\nsys.dont_write_bytecode = True\n'
                         'sys.path.insert(0, ' + repr(str(HERE)) + ')\n'
                         'import external_route_memory as runner\n'
                         'sys.exit(runner.main(provider=runner.Provider(shared_scratch=runner.Path(' +
                         repr(str(scratch)) + '), lifetime_kind="retain")))\n')
    command = [sys.executable, '-B', str(bootstrap), '--macro', '1', '--sizes', '100000,1000000',
               '--controls', '--out', str(out / 'end-to-end-out')]
    stdout, stderr = out / 'end-to-end.log', out / 'end-to-end.err'
    scratch_empty(scratch)
    with stdout.open('wb') as log, stderr.open('wb') as err:
        status = subprocess.run(command, stdout=log, stderr=err).returncode
    scratch_empty(scratch)
    text = stdout.read_text()
    require(status == 1 and 'R_MEMORY REJECT assertion=FLATNESS\n' in text and 'R_MEMORY GREEN' not in text,
            'END_TO_END_RED_STATUS ' + str(status))
    receipt(out, [bootstrap, stdout, stderr], 'end-to-end')
    emit('R_MEMORY_CONTROL', assertion='END_TO_END_FLATNESS', exit=status, green_present=False)


def output_bound(out):
    receipt(out, [p for p, _ in inventory(out)], 'output-inventory')
    kept = bytes_kept(out)
    allocated_kib = int(subprocess.check_output(['du', '-sk', str(out)], text=True).split()[0])
    require(kept <= LIMIT and allocated_kib <= 65536, 'OUTPUT_BOUND')
    for fd in (1, 2):
        st = os.fstat(fd)
        if stat.S_ISREG(st.st_mode):
            require(st.st_size + 1024 <= LOG_LIMIT, 'OUTPUT_LOG_BOUND')
    print(f'R_MEMORY_OUTPUT kept_bytes={kept} limit_bytes={LIMIT} allocated_kib={allocated_kib}', flush=True)


def main(argv=None, *, provider=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--macro')
    parser.add_argument('--sizes')
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args(argv)
    invalid = ('macro' if args.macro != '1' else 'sizes' if args.sizes != '100000,1000000'
               else 'controls' if not args.controls else 'out' if args.out is None else None)
    if invalid:
        print('R_MEMORY INVALID argument=' + invalid, flush=True)
        return 2
    start = time.monotonic()
    out = args.out.resolve()
    try:
        require(not out.exists(), 'OUT_MUST_BE_FRESH')
        out.mkdir(parents=True)
        provenance(out)
        provider = provider or Provider()
        scratch = provider.shared_scratch or out / 'scratch'
        if provider.shared_scratch is None:
            scratch.mkdir()
        scratch_empty(scratch)
        emit('R_MEMORY_ATTRIBUTION', allocation_families='unavailable', scratch=str(scratch),
             charged_memory='requested_capacity', phase_observation='entry_return_peak_request_libc_scratch')
        binary = provider.prepare(out)
        pair_start = time.monotonic()
        pair = [cell(binary, out, scratch, 'qualification-' + str(n), n, report=True)['sample'] for n in SIZES]
        timing(out, 'clean-pair' if provider.lifetime_kind is None else 'provider-pair', time.monotonic()-pair_start)
        # This is the ordinary qualification, status and process-exit path.
        # The child with the real retained-byte provider exits here with RED.
        if not MEMORY.gate(pair, 'R-memory'):
            print('R_MEMORY REJECT assertion=FLATNESS', flush=True)
            prune_build(binary)
            return 1
        tiny = cell(binary, out, scratch, 'tiny', 100000, buffer=4096, fan=2, report=True)
        timing(out, 'tiny', tiny['seconds'])
        require(not any(tiny['sample']['libc']), 'TINY_ZERO_LIBC')
        require(any(s['runs'] > 1 and s['passes'] > 1 for s in tiny['sample']['external']), 'TINY_RUNS_PASSES')
        emit('R_MEMORY_TINY', seconds=tiny['seconds'], sorts=tiny['sample']['external'])
        prune_build(binary)
        controls(out, scratch, pair)
        scratch_empty(scratch)
        timing(out, 'complete-C', time.monotonic()-start)
        output_bound(out)
        print('R_MEMORY GREEN macro=1 sizes=100000,1000000 instrumented_tus=7', flush=True)
        return 0
    except (AssertionError, OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print('R_MEMORY ERROR ' + str(error), file=sys.stderr, flush=True)
        print('R_MEMORY INCOMPLETE', flush=True)
        return 2


if __name__ == '__main__':
    sys.exit(main())
