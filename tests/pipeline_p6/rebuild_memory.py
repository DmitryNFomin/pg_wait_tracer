#!/usr/bin/env python3
"""Opt-in P6 rebuild measurement and exact flat-memory gate (unit r2u1).

Not selected by --all, check.sh or the unit runner. Use through check-lock.sh.
Exit 1 is the intended RED result of --gate on the capped master rebuild.
All compiler scratch, executables and session files live outside the checkout.
"""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
CORE = ROOT / 'src/core'
SHORTS = ('03-barrier-audit', '04-frozen-validation', '05-checkpoint-validation',
          '06-injection-control', '10-no-barrier')
DEFAULT_PRODUCT_TUS = tuple(CORE / (name + '.c') for name in (
    'pure_stream', 'pure_sort', 'pure_normalize', 'pure_waits', 'pure_accounting', 'pure_life'))
PHASE_NAMES = ('W_evaluate', 'raw_ordinal_index', 'A_prepare', 'A_sweep', 'tape_build_indexes', 'cow_build')


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def build(work, *, product_tus=DEFAULT_PRODUCT_TUS, driver=None, extra_flags=()):
    wrappers = []
    for index, source in enumerate(product_tus):
        path = work / f'product-{index}.c'
        path.write_text('#ifdef __APPLE__\n#define _DARWIN_C_SOURCE\n#endif\n'
                        '#define _POSIX_C_SOURCE 200809L\n'
                        '#include "rebuild_memory_product.h"\n#include ' +
                        json.dumps(str(Path(source).resolve())) + '\n')
        wrappers.append(str(path))
    binary = work / 'memory-driver'
    command = shlex.split(os.environ.get('CC') or 'clang') + [
        '-std=c11', '-O2', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic',
        '-DPGWT_SORT_TEST', '-DPGWT_NORMALIZE_TEST', '-include', str(HERE / 'rebuild_memory_hooks.h'),
        '-I' + str(CORE), '-I' + str(HERE)] + shlex.split(os.environ.get('CFLAGS', '')) + list(extra_flags) + [
        str(driver or HERE / 'rebuild_memory_driver.c'), str(HERE / 'rebuild_memory_runtime.c'),
        str(HERE / 'rebuild_memory_probe.c')] + wrappers + ['-o', str(binary)]
    print('BUILD ' + shlex.join(command), flush=True)
    subprocess.run(command, check=True, timeout=300)
    return binary


def run(binary, arguments, scratch, *, recording=None, replay=None):
    command = [str(binary), *map(str, arguments)]
    print('RUN ' + shlex.join(command), flush=True)
    # File-backed stdout avoids buffering an input-sized reply in the parent
    # while its pipe is feeding the archive. Measured children stream inputs.
    with tempfile.TemporaryFile() as output:
        if recording is None:
            completed = subprocess.run(command, stdout=output, stderr=subprocess.PIPE, timeout=1800)
            status, error = completed.returncode, completed.stderr.decode()
        else:
            digest = hashlib.sha256()
            size = 0
            with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=output, stderr=subprocess.PIPE) as child:
                try:
                    for block in replay.chunks(recording['directory'] / 'capture.stream.gz'):
                        digest.update(block)
                        size += len(block)
                        child.stdin.write(block)
                    child.stdin.close()
                    child.stdin = None
                    _, error_bytes = child.communicate(timeout=1800)
                except BaseException:
                    child.kill()
                    child.wait()
                    raise
                status, error = child.returncode, error_bytes.decode()
            require(size == recording['raw_bytes'] and digest.hexdigest() == recording['raw_sha256'],
                    'fed archive identity differs')
        output.seek(0)
        text = output.read().decode()
    print(text, end='', flush=True)
    if status:
        raise RuntimeError(f'measurement execution={status}: {error}')
    require(not list(scratch.iterdir()), 'session scratch was not removed')
    require(text.endswith('MEMORY_DONE execution=0 residual_charged=0 residual_scratch=0\n'), 'cleanup evidence')
    return parse(text)


def parse(text):
    result = dict(rebuilds=[], external=[], shapes=[])
    rebuilds, events, rows = {}, {}, []
    for line in text.splitlines():
        head, _, body = line.partition(' ')
        if head == 'REBUILD_MEMORY':
            sample = json.loads(body)
            ident = sample['rebuild_id']
            require(ident > 0 and ident not in rebuilds, 'rebuild identity')
            require(sample['valid'] and not sample['execution'], 'invalid measurement')
            sample.update(phases=[], sorts=[], external=[], retired=[])
            rebuilds[ident] = sample
            result['rebuilds'].append(sample)
        elif head in ('REBUILD_PHASE', 'REBUILD_SORT'):
            rows.append((head, json.loads(body)))
        elif head == 'EXTERNAL_SORT_BEGIN':
            event = json.loads(body)
            require(event['id'] > 0 and event['id'] not in events, 'external invocation identity')
            events[event['id']] = dict(begin=event, end=None, retired=False)
        elif head in ('EXTERNAL_SORT', 'EXTERNAL_SORT_RETIRED'):
            event = json.loads(body)
            require(event['id'] in events, 'external completion without begin')
            pair = events[event['id']]
            require(pair['end'] is None, 'duplicate external completion')
            require(all(event[key] == pair['begin'][key] for key in ('rebuild_id', 'phase_id')),
                    'external owner identity')
            pair.update(end=event, retired=head == 'EXTERNAL_SORT_RETIRED')
        elif head == 'REBUILD_SHAPE':
            result['shapes'].append(dict(token.split('=', 1) for token in body.split()))
    for head, row in rows:
        require(row['rebuild_id'] in rebuilds, 'phase/sort without rebuild identity')
        rebuilds[row['rebuild_id']]['phases' if head == 'REBUILD_PHASE' else 'sorts'].append(row)
    for sample in rebuilds.values():
        ids = [p['id'] for p in sample['phases']]
        require(len(ids) == len(set(ids)) and all(i > 0 for i in ids), 'phase identity')
        for sort in sample['sorts']:
            require(sort['name'] and sort['phase_id'] in [0, *ids] and sort['calls'] > 0,
                    'resident sort inventory')
    for pair in events.values():
        begin, end = pair['begin'], pair['end']
        require(end is not None, 'external completion inventory')
        owner = begin['rebuild_id']
        require(owner == 0 or owner in rebuilds, 'external rebuild identity')
        if not pair['retired']:
            require(end['width'] == begin['width'] and end['width'] > 0 and
                    end['runs'] >= int(end['records'] > 0) and end['passes'] >= 0 and
                    (end['passes'] == 0 or end['runs'] > 1), 'external sort counters')
        if owner:
            sample = rebuilds[owner]
            require(begin['phase_id'] in [0, *(p['id'] for p in sample['phases'])], 'external phase identity')
            sample['retired' if pair['retired'] else 'external'].append(end)
        else:
            require(begin['phase_id'] == 0, 'normalizer phase identity')
            if not pair['retired']:
                result['external'].append(end)
    for sample in rebuilds.values():
        require(sample['external_completed'] == len(sample['external']) and
                sample['external_retired'] == len(sample['retired']) and
                sample['external_started'] == len(sample['external']) + len(sample['retired']),
                'external rebuild inventory')
    return result


def gate(samples, label):
    require(len(samples) == 2 and [s['records'] for s in samples] == [100000, 1000000], 'gate scale identity')
    for sample in samples:
        require(sample['valid'] and sample['execution'] == 0, 'gate requires successful rebuild measurements')
    a, b = samples
    green = (a['peak_delta'] == b['peak_delta'] and a['largest_request'] == b['largest_request']
             and not any(a['libc']) and not any(b['libc']))
    print(f'REBUILD_FLAT {"GREEN" if green else "RED"} scope={label}'
          f' peak_delta_100k={a["peak_delta"]} peak_delta_1M={b["peak_delta"]}'
          f' largest_request_100k={a["largest_request"]} largest_request_1M={b["largest_request"]}'
          f' libc_100k={sum(a["libc"])} libc_1M={sum(b["libc"])}', flush=True)
    return green


def controls(binary, scratch):
    for defect in range(6):
        samples = [run(binary, ['--control', n, defect], scratch)['rebuilds'][0]
                   for n in (100000, 1000000)]
        green = gate(samples, ('double_flat', 'double_temporary_1B_per_record',
                              'direct_malloc', 'direct_calloc', 'direct_realloc', 'direct_posix_memalign')[defect])
        require(green == (defect == 0), 'gate sensitivity control survived or flat double failed')
        require(all(s['return_used'] == s['entry'] for s in samples), 'double retained the temporary')
        if defect >= 2:
            require(all(s['libc'] == [int(i == defect - 2) for i in range(4)] for s in samples),
                    'allocation family shim not reached')
    # Separate logical controls prove both equality clauses matter even when
    # the other measured quantity stays equal. The temporary control above
    # is the executing reach/sensitivity proof for released memory.
    flat = dict(samples[0], libc=[0] * 4, peak_delta=4096, largest_request=4096)
    for field in ('peak_delta', 'largest_request'):
        a, b = dict(flat, records=100000), dict(flat, records=1000000)
        b[field] += 1
        require(not gate([a, b], 'assertion_' + field), field + ' equality clause survived')
    print('REBUILD_MEMORY_CONTROLS PASS temporary=released_before_return libc_families=4', flush=True)


def reach(binary, scratch):
    cells = []
    for buffer, fan in ((8388608, 16), (4096, 2)):
        observed = run(binary, ['--sort-reach', 4096, scratch, buffer, fan], scratch)
        require(observed['external'], 'normalizer sorts not reached')
        for index, sort in enumerate(observed['external']):
            print(f'SORT_REACH stage=normalizer sort={index} buffer_bytes={buffer} fan_in={fan}'
                  f' records={sort["records"]} width={sort["width"]}'
                  f' runs={sort["runs"]} passes={sort["passes"]}', flush=True)
        require(len(observed['rebuilds']) == 1, 'rebuild route not reached in sort cell')
        for sort in observed['rebuilds'][0]['sorts']:
            print(f'SORT_REACH stage=rebuild name={sort["name"]} phase_id={sort["phase_id"]}'
                  f' buffer_bytes={65536 if buffer == 8388608 else buffer} fan_in={fan}'
                  f' records={sort["records"]} runs={sort["runs"]} passes={sort["passes"]}'
                  f' calls={sort["calls"]}', flush=True)
        for sort in observed['rebuilds'][0]['external']:
            print(f'SORT_REACH stage=rebuild external_id={sort["id"]}'
                  f' rebuild_id={sort["rebuild_id"]} phase_id={sort["phase_id"]}'
                  f' buffer_bytes={65536 if buffer == 8388608 else buffer} fan_in={fan}'
                  f' records={sort["records"]} width={sort["width"]}'
                  f' runs={sort["runs"]} passes={sort["passes"]}', flush=True)
        cells.append(observed['external'])
    require(len(cells[0]) == len(cells[1]), 'normalizer sort inventory differs by buffer')
    for ordinary, tiny in zip(*cells):
        require((ordinary['records'], ordinary['width']) == (tiny['records'], tiny['width']), 'sort input shape changed')
        if tiny['records'] > 2:
            require(tiny['runs'] > 1 and tiny['passes'] > 1, 'tiny-buffer external sort did not reach multiple runs/passes')
    require(any(s['runs'] > 1 and s['passes'] > 1 for s in cells[1]), 'vacuous external reach gate')
    print('SORT_REACH PASS scope=normalizer_before_rebuild; rebuild_inventory=validated', flush=True)


def listing(path):
    # Read-only listing of the complete a1 tree: names, types, sizes, nanosecond
    # mtimes. Does not read the excluded hour archives or their tables.
    rows = []
    for root, dirs, names in os.walk(path, followlinks=False):
        for name in sorted(dirs + names):
            item = Path(root) / name
            st = item.lstat()
            rows.append([str(item.relative_to(path)), st.st_mode, st.st_size, st.st_mtime_ns])
    data = json.dumps(sorted(rows), separators=(',', ':'), ensure_ascii=False).encode()
    return hashlib.sha256(data).hexdigest()


def recordings(binary, scratch, evidence):
    spec = importlib.util.spec_from_file_location('p6_memory_replay', ROOT / 'tests/pure_pipeline_load/replay.py')
    replay = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(replay)
    before = listing(evidence)
    print('LISTING_BEFORE sha256=' + before, flush=True)
    measured = []
    try:
        for name in SHORTS:
            ident = replay.identity(evidence / name)
            require(ident['identity'] == 'PASS' and not ident['framing'], 'recording identity/framing: ' + name)
            print(f'RECORDING_IDENTITY name={name} raw_bytes={ident["raw_bytes"]} sha256={ident["raw_sha256"]}', flush=True)
            cell = run(binary, ['--recording', name, scratch, ident['ordinary_records'] * 64,
                               ident['writer_close'], ident['writer_errors']], scratch, recording=ident, replay=replay)
            measured.extend(cell['rebuilds'])
    finally:
        after = listing(evidence)
        print('LISTING_AFTER sha256=' + after, flush=True)
        require(before == after, 'kept-input listing changed')
    return measured


def table(samples):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator='\n')
    writer.writerow(('label', 'records', 'pid', 'invocation', 'phase', 'detail', 'entry_B', 'phase_peak_delta_B',
                     'peak_above_rebuild_entry_B',
                     'largest_request_B', 'scratch_peak_B', 'scratch_delta_B', 'scratch_peak_B_per_record',
                     'scratch_delta_B_per_record', 'libc_calls'))
    for sample in samples:
        require(all(any(p['phase'] == name for p in sample['phases']) for name in PHASE_NAMES),
                'required phase not reached: ' + sample['label'])
        phases = [dict(id=0, phase='rebuild', detail=0, entry=sample['entry'], peak_delta=sample['peak_delta'],
                       peak_above_rebuild_entry=sample['peak_delta'],
                       largest_request=sample['largest_request'])] + sample['phases']
        for p in phases:
            writer.writerow((sample['label'], sample['records'], sample['pid'], p['id'], p['phase'], p['detail'],
                             p['entry'], p['peak_delta'], p['peak_above_rebuild_entry'], p['largest_request'], sample['scratch_peak'],
                             sample['scratch_delta'], f'{sample["scratch_peak"] / sample["records"]:.6f}',
                             f'{sample["scratch_delta"] / sample["records"]:.6f}', sum(sample['libc'])))
    print('PHASE_TABLE_BEGIN\n' + output.getvalue() + 'PHASE_TABLE_END', flush=True)


def object_identity(work):
    compiler = shlex.split(os.environ.get('CC') or 'clang')
    flags = ['-std=c11', '-O2', '-Wall', '-Wextra', '-Werror', '-pedantic', '-I' + str(CORE)]
    for name in ('pure_waits', 'pure_accounting', 'pure_life', 'pure_sort'):
        old = subprocess.check_output(['git', 'show', '1df07957c2733a4500fbdefa6b42ff517aefdf56:src/core/' + name + '.c'], cwd=ROOT)
        source, obj = work / (name + '-identity.c'), work / (name + '.o')
        disassembly = []
        for content in (old, (CORE / (name + '.c')).read_bytes()):
            # Reuse identical source/object paths so tool headers cannot differ.
            source.write_bytes(content)
            subprocess.run(compiler + flags + ['-c', str(source), '-o', str(obj)], check=True, timeout=300)
            disassembly.append(subprocess.check_output(['objdump', '-d', str(obj)]))
        require(disassembly[0] == disassembly[1], 'default object code changed: ' + name)
        print(f'OBJECT_IDENTITY PASS source={name}.c baseline=1df07957 command="objdump -d"'
              f' sha256={hashlib.sha256(disassembly[1]).hexdigest()}', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ('gate', 'controls', 'measure', 'reach', 'object-identity'):
        parser.add_argument('--' + flag, action='store_true')
    parser.add_argument('--short-recordings', type=Path)
    args = parser.parse_args()
    if not any((args.gate, args.controls, args.measure, args.reach, args.object_identity)):
        parser.error('select an explicit opt-in mode')
    if args.short_recordings and not args.measure:
        parser.error('--short-recordings requires --measure')
    try:
        with tempfile.TemporaryDirectory(prefix='pgwt-p6-memory-') as name:
            work = Path(name)
            if args.object_identity:
                object_identity(work)
            if not any((args.gate, args.controls, args.measure, args.reach)):
                return 0
            binary = build(work)
            scratch = work / 'scratch'
            scratch.mkdir()
            if args.controls:
                controls(binary, scratch)
            if args.reach:
                reach(binary, scratch)
            samples = []
            if args.gate or args.measure:
                for n in (100000, 1000000):
                    cell = run(binary, ['--synthetic', n, scratch], scratch)
                    require(len(cell['rebuilds']) == 1 and len(cell['shapes']) == 1, 'synthetic measurement cardinality')
                    require(int(cell['shapes'][0]['rows']) == 5, 'fixed catalog/row shape changed')
                    sample = cell['rebuilds'][0]
                    require(sample['records'] == n, 'synthetic source record count')
                    samples.append(sample)
                print('REBUILD_FIXED_SHAPE catalog_rows=5 active_supports_max=1 source=streamed_disjoint_calls', flush=True)
            if args.measure and args.short_recordings:
                samples.extend(recordings(binary, scratch, args.short_recordings))
            if args.measure:
                table(samples)
            if args.gate:
                return 0 if gate(samples[:2], 'product') else 1
            return 0
    except (AssertionError, OSError, RuntimeError, subprocess.SubprocessError) as error:
        print('REBUILD_MEMORY_ERROR ' + str(error), file=sys.stderr, flush=True)
        return 2


if __name__ == '__main__':
    sys.exit(main())
