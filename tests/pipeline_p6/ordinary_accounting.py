#!/usr/bin/env python3
"""O_A: compare all ordinary A entry points with immutable, pinned S W input.

Use scripts/check-lock.sh. All extracted sources, object files and tapes are
outside the checkout. S is migration evidence, never independent truth.
Exit 1 is a semantic difference; build, execution and protocol failures exit 2.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shlex
import struct
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tests'))
PIN = 'ecdcb1546e0d12ee3e1993dde15e38b14a32f5b0'
U4 = '4d157d43beb97d2d852011ade16b79fe85cbf57f'
# Verbatim pin receipt P6-r2-oracle-pin-ecdcb154.txt. Each source used as an
# oracle is obtained with git show, then checked against these values.
HASHES = {
    'pure_life.c': '1efccb59a422f190a35aac8a982b13b707309adbec9af7863290fbb1e7030d3a',
    'pure_waits.c': '4b8e2b1630612d35217245727f0f9a0b6376a6a4d74a1a2b07cdeb1aaf76b9c7',
    'pure_accounting.c': '93b92e43ccf09dd71468a07da085b28f41ffe2df49486c305633afd551aa8555',
    'pure_sort.c': '36242684cd485ab5524c4e7f60b6ed558f927451c0b0105a892db38590018cbd',
    'pure_waits.h': '84a101da094a03ce6674ef910361705e4de49d382aec1f599b6c0e98d8ecb773',
    'pure_accounting.h': 'dab1133f003fd553946fa0b488d4d3c7ebcfd8ec37031ca4ec548a5b4b01a861',
    'pure_sort.h': '5efcc41057641c5ba67f143e64fc27d188cf9a54c9d6a36b602c79cc7732308c',
}
ROUTES = ('batch', 'retained_region', 'retained_observation')
SHORTS = ('03-barrier-audit', '04-frozen-validation', '05-checkpoint-validation',
          '06-injection-control', '10-no-barrier')
DEFAULT_SHORTS = Path('/Users/dmitryfomin/pgwt-cache/long-recording-20261202/a1')
BYPASS = ('            TRY(push(p->m,&p->segments,&s));',
          '            pgwt_a_mutant_reached();s.reasons^=1u<<9;\n            TRY(push(p->m,&p->segments,&s));')


class Difference(AssertionError):
    pass


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


@lru_cache(maxsize=None)
def show(rev, path):
    return subprocess.check_output(['git', 'show', rev + ':' + path], cwd=ROOT)


def revision(rev):
    return subprocess.check_output(['git', 'rev-parse', '--verify', rev + '^{commit}'], cwd=ROOT, text=True).strip()


def compile_command(command):
    result = subprocess.run(command, capture_output=True, text=True, timeout=300)
    if result.returncode:
        raise RuntimeError('BUILD_ERROR (not a kill): ' + shlex.join(command) + '\n' + result.stdout + result.stderr)


def require_dependencies(roles, candidate):
    for name in ('pure_stream.c', 'pure_sort.c'):
        require(roles['oracle'][name]['revision'] == PIN and
                roles['oracle'][name]['sha256'] == hashlib.sha256(show(PIN, 'src/core/' + name)).hexdigest(),
                'ORACLE_DEPENDENCY_OWNERSHIP ' + name)
        require(roles['candidate'][name]['revision'] == candidate and
                roles['candidate'][name]['sha256'] == hashlib.sha256(show(candidate, 'src/core/' + name)).hexdigest(),
                'CANDIDATE_DEPENDENCY_OWNERSHIP ' + name)


def build(work, *, candidate='HEAD', macro='unset', sanitize=False, accounting=None,
          reach=False, coverage=False, shared=None, _dependency_control=None):
    """Compile independent oracle objects and candidate accounting, in process.

    Shared objects are reusable only for the same candidate/macro/compiler
    inventory. Mutation callers retain that exact build directory.
    """
    work.mkdir(parents=True, exist_ok=True)
    compiler = shlex.split(os.environ.get('CC') or 'clang')
    flags = ['-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic',
             '-I' + str(work), '-I' + str(ROOT / 'src/core')]
    if macro != 'unset':
        flags += ['-DPGWT_P6_EXTERNAL_BUILD=' + macro]
    if sanitize:
        flags += ['-fsanitize=address,undefined', '-fno-omit-frame-pointer', '-fno-sanitize-recover=all']
    cflags = shlex.split(os.environ.get('CFLAGS', ''))
    require(not any('PGWT_P6_EXTERNAL_BUILD' in f for f in cflags), 'select macro only with --macros')
    flags += cflags
    oracle = {}
    roles = {'oracle': {}, 'candidate': {}}
    inventory = []
    headers = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', candidate, 'src/core'], cwd=ROOT, text=True).splitlines()
    for path in headers:
        if path.endswith('.h'):
            data = show(candidate, path)
            (work / Path(path).name).write_bytes(data)
            inventory.append([candidate, path, hashlib.sha256(data).hexdigest()])
    for name, digest in HASHES.items():
        data = show(PIN, 'src/core/' + name)
        require(hashlib.sha256(data).hexdigest() == digest, 'ORACLE_PIN mismatch: ' + name)
        inventory.append([PIN, 'src/core/' + name, digest])
        if name.endswith('.h'):
            require((work / name).read_bytes() == data, 'frozen header differs: ' + name)
        if name in ('pure_waits.c', 'pure_accounting.c'):
            oracle[name] = data.decode()
    # Oracle dependencies have their own symbols as well as their own bytes.
    # Linking one candidate sort object into both reducers silently makes S
    # depend on the very implementation it is meant to check.
    for name in ('pure_stream.c', 'pure_sort.c'):
        selected = candidate if _dependency_control == 'oracle' and name == 'pure_sort.c' else PIN
        data = show(selected, 'src/core/' + name)
        oracle[name] = data.decode()
        roles['oracle'][name] = dict(revision=selected, sha256=hashlib.sha256(data).hexdigest())
        inventory.append([selected, 'src/core/' + name, hashlib.sha256(data).hexdigest()])
    symbols = sorted(set(re.findall(r'\b(pgwt_(?:accounting|waits|life|stream|sort)_[a-z0-9_]+)\s*\(', ''.join(oracle.values()))))
    prefix = ''.join('#define ' + name + ' oracle_' + name + '\n' for name in symbols)
    objects = []
    for name, source in oracle.items():
        obj = (shared or work) / ('oracle-' + name[:-2] + '.o')
        if shared is None:
            path = work / ('oracle-' + name)
            path.write_text(prefix + source)
            compile_command(compiler + flags + ['-c', str(path), '-o', str(obj)])
        objects.append(obj)
    for name in ('pure_stream.c', 'pure_sort.c'):
        obj = (shared or work) / (name[:-2] + '.o')
        if shared is None:
            selected = PIN if _dependency_control == 'candidate' and name == 'pure_sort.c' else candidate
            data = show(selected, 'src/core/' + name)
            path = work / name
            path.write_bytes(data)
            roles['candidate'][name] = dict(revision=selected, sha256=hashlib.sha256(data).hexdigest())
            inventory.append([selected, 'src/core/' + name, hashlib.sha256(data).hexdigest()])
            compile_command(compiler + flags + ['-c', str(path), '-o', str(obj)])
        objects.append(obj)
    source = show(candidate, 'src/core/pure_accounting.c').decode() if accounting is None else accounting
    path = work / 'candidate-accounting.c'
    # Declarations are test-only, ahead of the unmodified or patched candidate.
    declarations = ('#ifdef __APPLE__\n#define _DARWIN_C_SOURCE\n#endif\n#define _POSIX_C_SOURCE 200809L\n'
                    'void pgwt_a_mutant_reached(void);\nvoid pgwt_p2_mutant_reached(void);\n'
                    'void pgwt_p6_migration_control_reached(void);\nvoid pgwt_a_external_mutant_reached(void);\n'
                    'int pgwt_a_external_reorder(const void *,const void *);\n')
    path.write_text(declarations + source)
    obj = work / 'candidate-accounting.o'
    cov_flags = ['-fprofile-instr-generate', '-fcoverage-mapping'] if coverage else []
    compile_command(compiler + flags + cov_flags + ['-c', str(path), '-o', str(obj)])
    objects.append(obj)
    driver = HERE / ('a_reach.c' if reach else 'ordinary_accounting.c')
    driver_obj = (shared or work) / driver.with_suffix('.o').name
    if shared is None:
        compile_command(compiler + flags + ['-c', str(driver), '-o', str(driver_obj)])
    objects.append(driver_obj)
    binary = work / 'driver'
    compile_command(compiler + flags + cov_flags + list(map(str, objects)) + ['-o', str(binary)])
    inventory += [[candidate, 'src/core/pure_accounting.c', hashlib.sha256(source.encode()).hexdigest()],
                  ['working-tree', str(driver.relative_to(ROOT)), hashlib.sha256(driver.read_bytes()).hexdigest()],
                  ['working-tree', 'tests/pipeline_p6/ordinary_accounting.c', hashlib.sha256((HERE / 'ordinary_accounting.c').read_bytes()).hexdigest()]]
    if shared is not None:
        shared_inventory = json.loads((shared / 'build-inventory.json').read_text())
        roles = shared_inventory['dependency_roles']
    for role, prefix in (('oracle', 'oracle-'), ('candidate', '')):
        for name in ('pure_stream.c', 'pure_sort.c'):
            obj = (shared or work) / (prefix + name[:-2] + '.o')
            digest = hashlib.sha256(obj.read_bytes()).hexdigest()
            if shared is not None:
                require(digest == roles[role][name]['object_sha256'],
                        'SHARED_DEPENDENCY_OBJECT ' + role + ':' + name)
            roles[role][name]['object_sha256'] = digest
    require_dependencies(roles, candidate)
    (work / 'build-inventory.json').write_text(json.dumps(dict(compiler=compiler, flags=flags, coverage=cov_flags,
                                                            dependency_roles=roles,
                                                            shared=str(shared) if shared else None, sources=inventory), indent=2))
    return binary


def packet(fixture):
    p3 = module(ROOT / 'tests/test_pipeline_p3.py', 'oa_wire')
    try:
        data, close, errors = p3.WIRE.encode(fixture)
    except p3.WIRE.Malformed:
        data, close, errors = b'\x00', 'OK', 0
    return struct.pack('<3Q', len(data), ('OK', 'ERROR', 'UNKNOWN').index(close),
                       2**64 - 1 if errors is None else errors) + data


def corpus(seed=202612026, generated=4096):
    p3 = module(ROOT / 'tests/test_pipeline_p3.py', 'oa_corpus')
    cases = []
    for contract in ('pure-stream-v1', 'pure-waits-v1', 'pure-accounting-v1'):
        paths = sorted((ROOT / 'contracts' / contract / 'scenarios').glob('*.json'))
        require(paths, 'missing frozen corpus: ' + contract)
        for path in paths:
            cases.append((contract + '/' + path.stem, packet(json.loads(path.read_text()))))
    for _, fixture in p3.CASES.generated(seed, 4096 if generated <= 4096 else generated):
        if generated <= 0:
            break
        cases.append((fixture['id'], packet(fixture)))
        generated -= 1
    return cases


def recordings(directory):
    replay = module(ROOT / 'tests/pure_pipeline_load/replay.py', 'oa_recordings')
    for name in SHORTS:
        path = directory / name
        ident = replay.identity(path)
        require(ident['identity'] == 'PASS' and not ident['framing'], 'recording identity: ' + name)
        source = b''.join(replay.chunks(path / 'capture.stream.gz'))
        ordinary = bytearray()
        at = 0
        while at < len(source):
            kind = struct.unpack_from('<H', source, at + 60)[0]
            width = struct.unpack_from('<I', source, at + 56)[0] if kind == 90 else 64
            require(width > 0 and at + width <= len(source), 'recording framing: ' + name)
            if kind != 90:
                ordinary += source[at:at + width]
            at += width
        require(at == len(source) and len(ordinary) == ident['ordinary_records'] * 64, 'recording ordinary length')
        close = ('OK', 'ERROR', 'UNKNOWN').index(ident['writer_close'])
        errors = 2**64 - 1 if ident['writer_errors'] == 'unknown' else int(ident['writer_errors'])
        print('O_A_INPUT recording=' + name + ' sha256=' + ident['raw_sha256'], flush=True)
        yield name, struct.pack('<3Q', len(ordinary), close, errors) + ordinary


def run_binary(binary, args, data=None, env=None):
    result = subprocess.run([str(binary), *map(str, args)], input=data, capture_output=True, timeout=3600, env=env)
    text, error = result.stdout.decode(), result.stderr.decode()
    require(result.returncode in (0, 1, 3) and not error,
            'EXECUTION_ERROR (not a kill) rc=' + str(result.returncode) + '\n' + text[-2000:] + '\n' + error)
    lines = [line for line in text.splitlines() if line.startswith('O_A route=')]
    require(lines and text.splitlines()[-1].startswith('O_A_DONE '), 'missing complete comparison output')
    return result.returncode, lines


def fields(line):
    return dict(word.split('=', 1) for word in line.split()[1:])


def worker(task):
    binary, route, data = task
    with tempfile.TemporaryDirectory(prefix='pgwt-oa-worker-') as name:
        return run_binary(binary, ['--batch', route, name], data)


def stable_lines(lines):
    # Hit counts are instrumentation, not accounting output; preserve every
    # semantic digest, route, item count, outcome and token assertion.
    return [' '.join(line.split()[:-1]) for line in lines]


def compare_corpus(binary, cases, *, jobs=1, routes=ROUTES, families=True, log=None):
    outputs = []
    for route in routes:
        tasks = [(str(binary), route, packet) for _, packet in cases]
        if jobs == 1:
            chunks = list(map(worker, tasks))
        else:
            with ProcessPoolExecutor(max_workers=jobs) as pool:
                chunks = list(pool.map(worker, tasks))
        for rc, lines in chunks:
            outputs += lines
            require(rc != 3, 'O_A execution failure (not a semantic RED): ' + lines[-1])
            if rc == 1:
                raise Difference('complete_ordered_A: ' + next((l for l in lines if fields(l)['old_sha256'] != fields(l)['new_sha256'] or
                                                               fields(l)['source_token_new'] != '1'), lines[-1]))
        if families:
            # Both U4 shapes, long tapes, >64-word dictionary fallback and
            # tail/overlap/snapshot/loss variations retain the exact U4 recipes.
            for shape in (0, 1):
                for mode, n, seed in (('--family', 64, 202612026), ('--family', 512, 202612026 | (1 << 63)),
                                      ('--family', 4096, 202612027), ('--family-tail', 64, 202612026),
                                      ('--family-tail', 512, 202612027)):
                    with tempfile.TemporaryDirectory(prefix='pgwt-oa-family-') as name:
                        rc, lines = run_binary(binary, [mode, route, name, n, shape, seed])
                    outputs += lines
                    require(rc != 3, 'O_A family execution failure: ' + lines[-1])
                    if rc == 1:
                        raise Difference('complete_ordered_A family: ' + lines[-1])
    require(outputs and all(fields(l)['differences'] == '0' and fields(l)['source_token_old'] == fields(l)['source_token_new'] == '1' for l in outputs), 'O_A difference/token identity')
    if log is not None:
        log.write_text('\n'.join(outputs) + '\n')
    digest = hashlib.sha256(('\n'.join(stable_lines(outputs)) + '\n').encode()).hexdigest()
    return digest, len(outputs)


def controls(work, *, sanitize=False, candidate='HEAD'):
    clean = work / 'control-clean'
    binary = build(clean, candidate=candidate, macro='0', sanitize=sanitize)
    source = show(candidate, 'src/core/pure_accounting.c').decode()
    require(source.count(BYPASS[0]) == 1, 'unique ordinary sweep control anchor')
    changed = work / 'control-mutant'
    mutant = build(changed, candidate=candidate, macro='0', accounting=source.replace(*BYPASS), shared=clean, sanitize=sanitize)
    with tempfile.TemporaryDirectory(prefix='pgwt-oa-control-') as scratch:
        args = ['--family', 'batch', scratch, 64, 0, 202612026]
        baseline_rc, _ = run_binary(binary, args)
        rc, lines = run_binary(mutant, args)
        values = fields(lines[0])
        require(baseline_rc == 0 and rc == 1 and int(values['hits']) > 0 and int(values['differences']) > 0 and
                values['old_execution'] == values['new_execution'] == '0', 'ordinary bypass control did not build/reach/kill')
        print('O_A_CONTROL RED name=candidate-only-sweep macro=0 built=1 reached=1 assertion=complete_ordered_A differences=' + values['differences'], flush=True)
        token_anchor = '    if (!rc) *out=(pgwt_waits_result){in->upstream,in->source_token};'
        require(source.count(token_anchor) == 1, 'unique token-only control anchor')
        token_source = source.replace(token_anchor, '    if (!rc) { pgwt_a_mutant_reached();*out=(pgwt_waits_result){in->upstream,NULL}; }')
        token_binary = build(work / 'control-token', candidate=candidate, macro='0', accounting=token_source,
                             shared=clean, sanitize=sanitize)
        rc, lines = run_binary(token_binary, args)
        value = fields(lines[0])
        require(rc == 1 and int(value['hits']) > 0 and value['old_sha256'] == value['new_sha256'] and
                value['source_token_new'] == '0', 'separate token identity control survived')
        print('O_A_CONTROL RED name=source-token-only macro=0 built=1 reached=1 assertion=source_token sha256=equal token=different', flush=True)
    substitute = build(work / 'control-substitute', candidate=PIN, macro='0', sanitize=sanitize)
    digest, n = compare_corpus(substitute, corpus(generated=0), families=True)
    print(f'O_A_CONTROL PASS name=S-for-candidate trivially_equal=1 comparisons={n} sha256={digest} differences=0', flush=True)
    for role, assertion in (('oracle', 'ORACLE_DEPENDENCY_OWNERSHIP'), ('candidate', 'CANDIDATE_DEPENDENCY_OWNERSHIP')):
        try:
            build(work / ('wrong-dependency-' + role), candidate=candidate, macro='0',
                  sanitize=sanitize, _dependency_control=role)
        except RuntimeError as error:
            require(str(error).startswith(assertion), 'unrelated dependency control')
            print(f'O_A_CONTROL RED name=wrong-{role}-dependency assertion={assertion}', flush=True)
        else:
            raise RuntimeError('dependency control survived ' + role)


def retained_controls(work, macros, *, sanitize=False, candidate='HEAD'):
    source = show(candidate, 'src/core/pure_accounting.c').decode()
    controls = (
        ('retained_region', 'item.value.segment.asleep=segments[i].asleep;rc=emit(&p,&item);',
         'item.value.segment.asleep=segments[i].asleep+1;pgwt_a_mutant_reached();rc=emit(&p,&item);'),
        ('retained_observation', 'support_out->value.support.s=v->s;support_out->value.support.e=v->e;',
         'pgwt_a_mutant_reached();support_out->value.support.s=v->s+1;support_out->value.support.e=v->e;'),
    )
    for macro in macros:
        clean = work / ('retained-clean-' + macro)
        baseline = build(clean, candidate=candidate, macro=macro, sanitize=sanitize)
        substitute = build(work / ('retained-substitute-' + macro), candidate=PIN,
                           macro=macro, sanitize=sanitize)
        for route, anchor, replacement in controls:
            require(source.count(anchor) == 1, 'unique direct retained control ' + route)
            mutant = build(work / (route + '-' + macro), candidate=candidate, macro=macro,
                           accounting=source.replace(anchor, replacement, 1), shared=clean,
                           sanitize=sanitize)
            with tempfile.TemporaryDirectory(prefix='pgwt-oa-retained-control-') as name:
                arguments = ['--family', route, name, 64, 0, 202612026]
                clean_rc, _ = run_binary(baseline, arguments)
                rc, lines = run_binary(mutant, arguments)
                values = [fields(line) for line in lines]
                def sensitive(status, comparisons):
                    require(clean_rc == 0 and status == 1 and any(int(v['hits']) > 0 and
                            int(v['differences']) > 0 and v['old_execution'] == v['new_execution'] == '0'
                            for v in comparisons), 'DIRECT_RETAINED_SENSITIVITY ' + route)
                sensitive(rc, values)
                print(f'O_A_CONTROL RED macro={macro} name={route} built=1 reached=1 '
                      'assertion=complete_ordered_A', flush=True)
                try:
                    status, comparisons = run_binary(substitute, arguments)
                    sensitive(status, [fields(line) for line in comparisons])
                except RuntimeError as error:
                    require(str(error) == 'DIRECT_RETAINED_SENSITIVITY ' + route, 'unrelated retained failure')
                    print(f'O_A_CONTROL RED macro={macro} name=S-for-candidate-{route} '
                          'assertion=DIRECT_RETAINED_SENSITIVITY', flush=True)
                else:
                    raise RuntimeError('S-for-candidate retained sensitivity control survived ' + route)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', default='HEAD')
    parser.add_argument('--macros', default='unset,0,1')
    parser.add_argument('--all', action='store_true')
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--build-only', action='store_true')
    parser.add_argument('--sanitize', action='store_true')
    parser.add_argument('--generated', type=int, default=4096)
    parser.add_argument('--seed', type=int, default=202612026)
    parser.add_argument('--jobs', type=int, choices=(1, 4), default=1)
    parser.add_argument('--short-recordings', type=Path, default=DEFAULT_SHORTS)
    parser.add_argument('--out', type=Path, help='optional evidence directory outside the checkout')
    args = parser.parse_args()
    require(args.generated in (0, 4096, 65536), 'generated must be 0, 4096 or 65536')
    macros = args.macros.split(',')
    require(macros and len(macros) == len(set(macros)) and all(m in ('unset', '0', '1') for m in macros), 'invalid macro matrix')
    if args.out:
        require(not args.out.resolve().is_relative_to(ROOT), '--out must be outside checkout')
        args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='pgwt-ordinary-a-') as name:
        work = Path(name)
        if args.all or not (args.build_only or args.controls):
            cases = corpus(args.seed, args.generated) + list(recordings(args.short_recordings))
        candidate = revision(args.candidate)
        prior = None
        if args.all or args.build_only or not args.controls:
            for macro in macros:
                directory = work / ('macro-' + macro)
                binary = build(directory, candidate=candidate, macro=macro, sanitize=args.sanitize)
                print(f'O_A_BUILD PASS candidate={candidate} macro={macro} strict_C11=1 sanitize={int(args.sanitize)}', flush=True)
                if args.out:
                    (args.out / ('inventory-' + macro + '.json')).write_bytes((directory / 'build-inventory.json').read_bytes())
                if not args.build_only:
                    log = args.out / ('comparisons-' + macro + '.txt') if args.out else None
                    digest, n = compare_corpus(binary, cases, jobs=args.jobs, log=log)
                    require(prior is None or digest == prior, 'macro canonical digests differ')
                    prior = digest
                    print(f'O_A_RESULT PASS candidate={candidate} macro={macro} jobs={args.jobs} generated={args.generated} comparisons={n} sha256={digest} differences=0 source_token=equal', flush=True)
        if args.controls:
            controls(work, sanitize=args.sanitize, candidate=candidate)
            retained_controls(work, macros, sanitize=args.sanitize, candidate=candidate)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Difference as exc:
        print('O_A_DIFFERENCE assertion=' + str(exc), file=sys.stderr, flush=True)
        sys.exit(1)
    except (RuntimeError, subprocess.SubprocessError, OSError) as exc:
        print('O_A_ERROR ' + str(exc), file=sys.stderr, flush=True)
        sys.exit(2)
