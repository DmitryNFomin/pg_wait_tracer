#!/usr/bin/env python3
"""Opt-in U3 external-W qualification. Run through scripts/check-lock.sh.

Oracle inputs and build artifacts are temporary and outside the checkout.
The pinned retained evaluator is a migration oracle, never numerical truth.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shlex
import struct
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tests'))
HERE = Path(__file__).resolve().parent
CORE = ROOT / 'src/core'
PIN = 'ecdcb1546e0d12ee3e1993dde15e38b14a32f5b0'
HASHES = {
    'pure_life.c': '1efccb59a422f190a35aac8a982b13b707309adbec9af7863290fbb1e7030d3a',
    'pure_waits.c': '4b8e2b1630612d35217245727f0f9a0b6376a6a4d74a1a2b07cdeb1aaf76b9c7',
    'pure_accounting.c': '93b92e43ccf09dd71468a07da085b28f41ffe2df49486c305633afd551aa8555',
    'pure_sort.c': '36242684cd485ab5524c4e7f60b6ed558f927451c0b0105a892db38590018cbd',
    'pure_waits.h': '84a101da094a03ce6674ef910361705e4de49d382aec1f599b6c0e98d8ecb773',
    'pure_accounting.h': 'dab1133f003fd553946fa0b488d4d3c7ebcfd8ec37031ca4ec548a5b4b01a861',
    'pure_sort.h': '5efcc41057641c5ba67f143e64fc27d188cf9a54c9d6a36b602c79cc7732308c',
}
FAMILIES = ('raw', 'sequence', 'event', 'failure', 'support', 'extent', 'fragment', 'source-tree',
            'anchor', 'matching', 'ownership', 'observation', 'note', 'source-membership', 'provenance', 'matching-group')
ACTIVE_BOUND = (1, 1, 2, 2, 4, 1, 1)
SHAPES = ('calls_points', 'retry_continuation', 'failure_groups', 'store_read_barrier_loss',
          'raw_anchors_overlap', 'latest_read_ties', 'same_word_chain')
# A distinct populated witness is selected for each family's retention control.
WITNESSES = dict(zip(FAMILIES, (0, 0, 3, 2, 4, 3, 3, 0, 5, 2, 4, 0, 1, 6, 6, 2)))
WIRE = struct.Struct('<6Q3I2H')


def require(ok, label):
    if not ok:
        raise AssertionError(label)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


MEMORY = module(HERE / 'rebuild_memory.py', 'u3_memory')


def build(work, *, mutant=None):
    pinned = work / 'pinned'
    pinned.mkdir()
    for name, digest in HASHES.items():
        data = subprocess.check_output(['git', 'show', PIN + ':src/core/' + name], cwd=ROOT)
        require(hashlib.sha256(data).hexdigest() == digest, 'pinned oracle hash ' + name)
        (pinned / name).write_bytes(data)
        print(f'ORACLE_PIN commit={PIN} path=src/core/{name} sha256={digest}', flush=True)
    compiler = shlex.split(os.environ.get('CC') or 'clang')
    flags = ['-std=c11', '-O2', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic', '-I' + str(CORE)]
    flags += shlex.split(os.environ.get('CFLAGS', ''))
    oracle = work / 'oracle.o'
    renames = ['pgwt_waits_evaluate', 'pgwt_waits_evaluate_retained',
               'pgwt_waits_retained_candidate', 'pgwt_waits_retained_call']
    subprocess.run(compiler + flags + ['-D' + n + '=oracle_' + n for n in renames] +
                   ['-c', str(pinned / 'pure_waits.c'), '-o', str(oracle)], check=True)
    # Both default forms must remain self-contained without the sorter.
    for define in ([], ['-DPGWT_P6_EXTERNAL_BUILD=0']):
        subprocess.run(compiler + flags + define + ['-c', str(CORE / 'pure_waits.c'),
                       '-o', str(work / 'default.o')], check=True)
    waits = work / 'waits-product.c'
    source = CORE / 'pure_waits.c'
    if mutant:
        before, after = mutant
        text = source.read_text()
        require(text.count(before) == 1, 'external mutant unique anchor')
        source = work / 'mutant-waits.c'
        source.write_text(text.replace(before, after))
    waits.write_text('''#include <stdio.h>
#include <sys/types.h>
int u3_mkstemp(char *);
FILE *u3_fdopen(int,const char *);
int u3_setvbuf(FILE *,char *,int,size_t);
int u3_seek(FILE *,off_t,int);
size_t u3_read(void *,size_t,size_t,FILE *);
size_t u3_write(const void *,size_t,size_t,FILE *);
int u3_flush(FILE *);
int u3_fclose(FILE *);
int u3_remove(const char *);
int u3_close(int);
#undef mkstemp
#undef fwrite
#undef remove
#define mkstemp u3_mkstemp
#define fdopen u3_fdopen
#define setvbuf u3_setvbuf
#define fseeko u3_seek
#define fread u3_read
#define fwrite u3_write
#define fflush u3_flush
#define fclose u3_fclose
#define remove u3_remove
#define close u3_close
#undef PGWT_REBUILD_PHASE
#define PGWT_REBUILD_PHASE(n,d,b) u3_phase(n,d,b)
#include ''' + json.dumps(str(source)) + '''
int u3_boundaries(void)
{
    x_work x;memset(&x,0,sizeof(x));off_t offset;
    if (x_offset(&x,UINT64_MAX,8,&offset) || x.rc!=-4) return 1;
    x.rc=0;
    if (!x_offset(&x,(UINT64_C(1)<<32)+1,8,&offset) || (uint64_t)offset!=((UINT64_C(1)<<32)+1)*8) return 2;
    return 0;
}
''')
    sorter = work / 'sort-product.c'
    sorter.write_text('''#define pgwt_sort_test_mkstemp u3_sort_create
#define pgwt_sort_test_read u3_sort_read
#define pgwt_sort_test_write u3_sort_write
#define pgwt_sort_test_seek u3_sort_seek
#define pgwt_sort_test_close u3_sort_close
#define pgwt_sort_test_unlink u3_sort_remove
#include ''' + json.dumps(str(CORE / 'pure_sort.c')) + '\n')
    hooks = work / 'family-hooks.h'
    hooks.write_text('void u3_family(const char *, __UINT64_TYPE__);\n'
                     'void u3_waits_work(__UINT64_TYPE__);\n'
                     '#define PGWT_WAITS_WORK(n) u3_waits_work(n)\n'
                     '''#define PGWT_P6_W_FAMILY(n,c) u3_family(n,c)
void u3_phase(const char *, unsigned, int);
void u3_mutant_reached(void);
''')
    return MEMORY.build(work, product_tus=(waits, sorter, CORE / 'pure_stream.c', CORE / 'pure_normalize.c'), driver=HERE / 'external_waits.c',
                        extra_flags=('-DPGWT_P6_EXTERNAL_BUILD=1', '-include', str(hooks), str(oracle)))


def run(binary, scratch, mode, n=0, shape=0, buffer=8388608, fan=16, control='-', data=None):
    command = [str(binary), mode, str(scratch), str(buffer), str(fan), str(n), str(shape), control]
    result = subprocess.run(command, input=data, capture_output=True, timeout=1800)
    text = result.stdout.decode()
    if result.returncode:
        raise RuntimeError(shlex.join(command) + f' exit={result.returncode}\n' + text[-6000:] + result.stderr.decode())
    require(not list(scratch.iterdir()), 'residual scratch')
    return text + result.stderr.decode()


def parse_inventory(text):
    values = {}
    for line in text.splitlines():
        if line.startswith('W_FAMILY '):
            fields = dict(p.split('=', 1) for p in line.split()[1:])
            require(fields['name'] not in values, 'duplicate inventory row')
            values[fields['name']] = int(fields['records'])
    require(tuple(values) == FAMILIES, 'complete spool/stream family inventory')
    return values


def anchors():
    old = subprocess.check_output(['git', 'show', PIN + ':src/core/pure_waits.c'], cwd=ROOT).decode()
    new = (CORE / 'pure_waits.c').read_text()
    rows = []
    for track in ('pipeline_p2', 'pipeline_p3', 'pipeline_p6'):
        definitions = module(ROOT / 'tests' / track / 'mutants.py', 'u3_' + track)
        seen = set()
        def visit(value):
            if id(value) in seen:
                return
            seen.add(id(value))
            if isinstance(value, dict):
                before = value.get('before', [])
                before = [before] if isinstance(before, str) else before
                for anchor in list(before) + [pair[0] for pair in value.get('edits', [])]:
                    if isinstance(anchor, str) and anchor in old:
                        rows.append((track, value.get('name'), old.count(anchor), new.count(anchor)))
                for item in value.values():
                    visit(item)
            elif isinstance(value, (list, tuple)):
                for item in value:
                    visit(item)
        for value in vars(definitions).values():
            visit(value)
    require(rows and all(a == b for _, _, a, b in rows), 'mutant-anchor counts changed ' + repr([r for r in rows if r[2] != r[3]]))
    # Default code itself, including all declarations, is byte-identical.
    start = new.index('#include "pure_waits.h"')
    require(new[start:start + len(old)] == old, 'existing W code changed')
    print(f'MUTANT_ANCHORS PASS definitions={len(rows)} before={sum(r[2] for r in rows)}'
          f' after={sum(r[3] for r in rows)} differences=0 additive=byte_identical', flush=True)


def smoke(binary, scratch):
    for shape in range(len(SHAPES)):
        text = run(binary, scratch, '--identity', 128, shape, 4096, 2)
        for line in text.splitlines():
            if line.startswith('p6_external_waits_identity '):
                print(line, flush=True)
    print('EXTERNAL_W_SMOKE PASS shapes=7 pinned_identity=equal', flush=True)


def fields(line):
    return dict(token.split('=', 1) for token in line.split()[1:])


def canonical_observations(observations):
    output = bytearray()
    def number(n):
        output.extend(struct.pack('<Q', int(n)))
    def word(s):
        value = s.encode() if s is not None else b''
        number(len(value) + 1 if s is not None else 0)
        output.extend(value)
    for observation in observations:
        o = observation
        number(0)
        for key in ('id', 'observed_at', 'episode'):
            number(o[key])
        number(o['word'] if type(o['word']) is int else 0)
        number(type(o['word']) is not int)
        number(o['no_kernel_wait'])
        for key in ('kind', 'word_status', 'timing_source', 'call_family', 'start_status', 'end_status', 'ownership'):
            word(o[key])
        for key in ('syscall', 'start', 'end', 'end_upper', 'duration_ns', 'call_seq'):
            number(o[key] is not None)
            if o[key] is not None:
                number(o[key])
        number(len(o['notes']))
        for note in o['notes']:
            word(note)
        number(len(o['source_seqs']))
        for seq in o['source_seqs']:
            number(seq)
    return bytes(output)


def independent_group(task, *, measurements=False):
    binary, fixtures = task
    p2 = module(ROOT / 'tests/test_pipeline_p2.py', 'u3_p2_worker')
    stream, waits = p2.oracle_modules()
    payload = bytearray()
    expected = []
    for fixture, frozen in fixtures:
        upstream, answer = p2.reference(fixture, stream, waits)
        if frozen is not None:
            require(answer == frozen, 'independent oracle disagrees with frozen answer ' + fixture['id'])
        if upstream['status'] != 'VALID':
            # Refusal ordering and invalid pointer short circuits are exercised
            # directly in C; no lifetime is salvaged for this case.
            continue
        stop = next(r['ts'] for r in upstream['run']['records'] if r['kind'] == 78)
        for life, truth in zip(upstream['lifetimes'], answer['lifetimes']):
            records = life['observations']
            payload.extend(struct.pack('<6Q', len(records), stop,
                                      life['exit_stamp'] if life['exit_stamp'] is not None else 2**64-1,
                                      0, 1, life['pid']))
            for i, record in enumerate(records):
                payload.extend(WIRE.pack(*(record.get(k, 0) for k in
                    ('ts', 'end', 'pre0', 'pre1', 'slp0', 'slp1', 'pid', 'val', 'seq', 'kind', 'flags'))))
                payload.extend(struct.pack('<Q', 2**32 + i))
            expected.append((fixture['id'], hashlib.sha256(canonical_observations(truth['observations'])).hexdigest()))
    with tempfile.TemporaryDirectory(prefix='pgwt-u3-worker-') as name:
        text = run(binary, Path(name), '--batch', buffer=4096, fan=2, data=bytes(payload))
    lines = [fields(line) for line in text.splitlines() if line.startswith('p6_external_waits_identity ')]
    require(len(lines) == len(expected), 'independent lifetime inventory')
    digest = hashlib.sha256()
    for row, (name, truth) in zip(lines, expected):
        require(row['observation_sha256'] == truth, 'INDEPENDENT_W ' + name + ' expected=' + truth + ' actual=' + row['observation_sha256'])
        require(row['differences'] == '0' and row['old_sha256'] == row['new_sha256'] and
                row['old_items'] == row['new_items'] and row['old_execution'] == row['new_execution'] == '0',
                'pinned identity ' + name)
        digest.update(bytes.fromhex(row['new_sha256']))
    result = len(lines), digest.digest()
    return (*result, text) if measurements else result


def histories(binary, seed, total, jobs):
    cases = module(HERE.parent / 'pipeline_p2/cases.py', 'u3_cases')
    generated, _ = cases.generated(seed, 4608)
    require(total <= len(generated), 'generated count exceeds declared corpus')
    fixtures = [(fixture, None) for _, fixture in generated[:total]]
    frozen = json.loads((ROOT / 'contracts/pure-waits-v1/expected.json').read_text())
    anchors = []
    for path in sorted((ROOT / 'contracts/pure-waits-v1/scenarios').glob('*.json')):
        fixture = json.loads(path.read_text())
        fixture['id'] = path.stem
        anchors.append((fixture, frozen[path.stem]))
    fixtures = anchors + fixtures
    tasks = [(binary, fixtures[i:i+32]) for i in range(0, len(fixtures), 32)]
    if jobs == 1:
        results = list(map(independent_group, tasks))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            results = list(pool.map(independent_group, tasks))
    digest = hashlib.sha256(b''.join(row[1] for row in results)).hexdigest()
    print(f'W_GENERATED jobs={jobs} seed={seed} histories={total} frozen={len(anchors)}', flush=True)
    print(f'W_RESULTS PASS seed={seed} histories={total} frozen={len(anchors)} lifetimes={sum(row[0] for row in results)}'
          f' sha256={digest} independent_W=equal pinned_S=equal differences=0', flush=True)


def scale(binary, scratch, *, controls=False, identity=False):
    samples = {}
    for buffer, fan in ((8388608, 16), (4096, 2)):
        reached = set()
        for shape, label in enumerate(SHAPES):
            print(f'W_SHAPE name={label} buffer={buffer} fan={fan} catalog_words=2'
                  f' active_dependency_bound={ACTIVE_BOUND[shape]} group_multiplicity_bound=4 path=fixed', flush=True)
            pair = []
            inventories = []
            for n in (100000, 1000000):
                text = run(binary, scratch, '--measure', n, shape, buffer, fan)
                parsed = MEMORY.parse(text)
                require(len(parsed['rebuilds']) == 1, 'stage measurement inventory')
                sample = parsed['rebuilds'][0]
                sample['canonical'], = [fields(line) for line in text.splitlines() if line.startswith('W_MEASURE_OUTPUT ')]
                require(sample['return_used'] == sample['entry'], 'stage charge balance')
                phase, = sample['phases']
                require(phase['phase'] == 'W_evaluate' and phase['entry'] == sample['entry'], 'W phase seam')
                require(len(sample['external']) == 6, 'external sort inventory')
                pair.append(sample)
                inventories.append(parse_inventory(text))
                if identity:
                    compared = run(binary, scratch, '--identity', n, shape, buffer, fan)
                    line, = [line for line in compared.splitlines() if line.startswith('p6_external_waits_identity ')]
                    print(f'W_SCALE_ORACLE shape={label} records={n} buffer={buffer} ' + line, flush=True)
                for name, event in zip(('sequence', 'event', 'failure', 'support', 'extent', 'fragment'), sample['external']):
                    if event['runs'] > 1 and event['passes'] > 1:
                        reached.add(name)
                    print(f'W_SORT shape={label} records={n} family={name} buffer={buffer} fan={fan}'
                          f' items={event["records"]} runs={event["runs"]} passes={event["passes"]}', flush=True)
                print(f'W_MEASURE shape={label} records={n} buffer={buffer} fan={fan}'
                      f' entry={sample["entry"]} return={sample["return_used"]} total_peak={sample["peak_delta"]}'
                      f' phase_peak={phase["peak_delta"]} largest={sample["largest_request"]}'
                      f' libc={sum(sample["libc"])} scratch_entry={sample["scratch_entry"]}'
                      f' scratch_peak={sample["scratch_peak"]} scratch_delta={sample["scratch_delta"]}'
                      f' scratch_peak_B_per_record={sample["scratch_peak"]/n:.6f}'
                      f' scratch_delta_B_per_record={sample["scratch_delta"]/n:.6f}', flush=True)
            require(MEMORY.gate(pair, f'W.{label}.buffer{buffer}'), 'W memory equality')
            require(pair[0]['phases'][0]['peak_delta'] == pair[1]['phases'][0]['peak_delta'] and
                    pair[0]['phases'][0]['largest_request'] == pair[1]['phases'][0]['largest_request'], 'W phase equality')
            samples[buffer, shape] = (pair, inventories)
        if buffer == 4096:
            require(reached == {'sequence', 'event', 'failure', 'support', 'extent', 'fragment'}, 'all scalable sort families reach runs>1/passes>1')
        for family in FAMILIES:
            shape = WITNESSES[family]
            pair, inventories = samples[buffer, shape]
            require(0 < inventories[0][family] < inventories[1][family], 'non-vacuous growing family ' + family)
            print(f'W_INVENTORY family={family} shape={SHAPES[shape]} buffer={buffer}'
                  f' count_100k={inventories[0][family]} count_1M={inventories[1][family]}', flush=True)
            if controls:
                changed = []
                for n in (100000, 1000000):
                    text = run(binary, scratch, '--measure', n, shape, buffer, 16 if buffer == 8388608 else 2, family)
                    inventory = parse_inventory(text)
                    require(inventory[family] == inventories[int(n == 1000000)][family], 'retention control reached intended family')
                    sample = MEMORY.parse(text)['rebuilds'][0]
                    canonical, = [fields(line) for line in text.splitlines() if line.startswith('W_MEASURE_OUTPUT ')]
                    require(canonical == pair[int(n == 1000000)]['canonical'], 'control numerical identity')
                    changed.append(sample)
                require(not MEMORY.gate(changed, f'W.retained.{family}.buffer{buffer}'), 'retention control survived ' + family)
                require(changed[0]['phases'][0]['peak_delta'] != changed[1]['phases'][0]['peak_delta'], 'family phase control survived')
                require(all(s['entry'] == s['return_used'] for s in changed), 'control released temporary')
                print(f'W_CONTROL RED family={family} buffer={buffer} reached=1 retained=1B_per_record released=1', flush=True)
    print('W_SCALE GREEN shapes=7 families=16 sizes=100000,1000000 buffers=8388608,4096 phase_and_total=flat libc=0', flush=True)

def work_control(work, clean):
    cases = module(ROOT / 'tests/pipeline_p2/cases.py', 'w3b_external_work_cases')
    fixtures = [(n, cases.scale_fixture('calls', n)) for n in (1000, 2000, 4000)]

    def growth(samples):
        require(all(n > 0 and w > 0 for n, w in samples), 'WORK missing instrumentation')
        # Growth half of tests/test_pipeline_p2.py:500-501; its absolute
        # constants calibrate resident work and do not apply externally.
        for (n, a), (m, b) in zip(samples, samples[1:3]):
            require(m == 2*n and 10*b <= 22*a, f'WORK growth calls {n}->{m}: {a}->{b}')

    anchor = '        w->note_count=0;source_insert(access,i);'
    replacement = ('        if (!i) u3_mutant_reached();\n'
                   '        for (size_t q=0;q<entry_count(access);++q) { '
                   'PGWT_WAITS_WORK(1);entry current=entry_read(access,q);'
                   'entry_write(access,q,&current); }\n' + anchor)
    for name in ('clean', 'quadratic', 'quadratic-uncharged'):
        if name == 'clean':
            binary = clean
        else:
            directory = work / name;directory.mkdir()
            fault = replacement if name == 'quadratic' else replacement.replace('PGWT_WAITS_WORK(1);', '')
            binary = build(directory, mutant=(anchor, fault))
        samples = []
        for n, fixture in fixtures:
            _, _, text = independent_group((binary, [(fixture, None)]), measurements=True)
            if name != 'clean':
                require('W_MUTANT_REACHED' in text, 'quadratic external mutant not reached')
            line, = [line for line in text.splitlines() if line.startswith('W_WORK ')]
            sample = fields(line)
            require(int(sample['records']) == n, 'external work input count')
            samples.append((n, int(sample['work'])))
            print(f'W_WORK_SAMPLE route=external name={name} ' + line, flush=True)
            io, = [fields(line) for line in text.splitlines() if line.startswith('W_IO ')]
            print(f'W_IO_SAMPLE route=external name={name} records={n} '
                  f'seek={io["seek"]} read={io["read"]} write={io["write"]}', flush=True)
        if name == 'clean':
            growth(samples)
            print('W_WORK_CONTROL PASS route=external name=clean assertion=WORK_growth', flush=True)
        elif name == 'quadratic':
            try:
                growth(samples)
            except AssertionError as error:
                require(str(error).startswith('WORK growth calls'),
                        'quadratic external unrelated assertion ' + str(error))
                print('W_WORK_CONTROL RED route=external name=quadratic built=1 reached=1 '
                      'assertion=WORK_growth ' + str(error), flush=True)
            else:
                raise AssertionError('quadratic external scale control survived')


def short_recordings(binary, scratch, evidence):
    replay = module(ROOT / 'tests/pure_pipeline_load/replay.py', 'u3_short_replay')
    before = MEMORY.listing(evidence)
    print('LISTING_BEFORE sha256=' + before, flush=True)
    try:
        for name in MEMORY.SHORTS:
            ident = replay.identity(evidence / name)
            require(ident['identity'] == 'PASS' and not ident['framing'], 'short recording identity ' + name)
            raw = b''.join(replay.chunks(ident['directory'] / 'capture.stream.gz'))
            require(hashlib.sha256(raw).hexdigest() == ident['raw_sha256'] and len(raw) == ident['raw_bytes'], 'fed recording bytes')
            payload = bytearray()
            offset = ordinal = n = 0
            while offset < len(raw):
                row = raw[offset:offset+64]
                require(len(row) == 64, 'short framing')
                kind = struct.unpack_from('<H', row, 60)[0]
                size = struct.unpack_from('<I', row, 56)[0] if kind == 90 else 64
                if kind != 90:
                    payload.extend(row)
                    payload.extend(struct.pack('<2Q', ordinal, offset))
                    n += 1
                offset += size
                ordinal += 1
            require(offset == len(raw) and n == ident['ordinary_records'], 'ordinary record inventory')
            writer = ('OK', 'ERROR', 'UNKNOWN').index(ident['writer_close'])
            data = struct.pack('<3Q', n, writer, int(ident['writer_errors'])) + payload
            print(f'RECORDING_IDENTITY name={name} raw_bytes={len(raw)} sha256={ident["raw_sha256"]}', flush=True)
            for buffer, fan in ((8388608, 16), (4096, 2)):
                text = run(binary, scratch, '--recording', buffer=buffer, fan=fan, data=data)
                parsed = MEMORY.parse(text)
                require(parsed['rebuilds'], 'recording lifetimes not reached')
                identities = [line for line in text.splitlines() if line.startswith('p6_external_waits_identity ')]
                require(len(identities) == len(parsed['rebuilds']), 'recording oracle inventory')
                for line in identities:
                    print(f'RECORDING_ORACLE name={name} buffer={buffer} ' + line, flush=True)
                current = None
                for line in text.splitlines():
                    if line.startswith('REBUILD_MEMORY '):
                        current = json.loads(line.partition(' ')[2])['label']
                    if line.startswith('W_FAMILY '):
                        print(f'W_SHORT_INVENTORY name={name} buffer={buffer} lifetime={current} ' + line, flush=True)
                for sample in parsed['rebuilds']:
                    phase, = sample['phases']
                    require(sample['entry'] == sample['return_used'] and phase['phase'] == 'W_evaluate' and not any(sample['libc']), 'recording balance/libc')
                    print(f'W_SHORT_RECORDING name={name} buffer={buffer} lifetime={sample["label"]} pid={sample["pid"]}'
                          f' records={sample["records"]} entry={sample["entry"]} return={sample["return_used"]}'
                          f' total_peak={sample["peak_delta"]} phase_peak={phase["peak_delta"]}'
                          f' largest={sample["largest_request"]} libc=0 scratch_entry={sample["scratch_entry"]}'
                          f' scratch_peak={sample["scratch_peak"]} scratch_delta={sample["scratch_delta"]}'
                          f' scratch_peak_B_per_record={sample["scratch_peak"]/max(1,sample["records"]):.6f}'
                          f' scratch_delta_B_per_record={sample["scratch_delta"]/max(1,sample["records"]):.6f}', flush=True)
                    for family, event in zip(('sequence', 'event', 'failure', 'support', 'extent', 'fragment'), sample['external']):
                        print(f'W_SHORT_SORT name={name} lifetime={sample["label"]} buffer={buffer} family={family}'
                              f' records={event["records"]} runs={event["runs"]} passes={event["passes"]}', flush=True)
    finally:
        after = MEMORY.listing(evidence)
        print('LISTING_AFTER sha256=' + after, flush=True)
        require(before == after, 'kept recording tree changed')
    print('W_SHORTS PASS recordings=5 all_lifetimes=separate identity=equal buffers=default,tiny', flush=True)


def semantic_kills(work, baseline):
    changes = {
        'W_ORDER': (
            'size_t i=ordered_id(access,WAIT_SEQUENCE,k);entry current=entry_read(access,i);entry *e=&current;',
            'size_t i=ordered_id(access,WAIT_SEQUENCE,ordered_count(access,WAIT_SEQUENCE)-1-k);u3_mutant_reached();entry current=entry_read(access,i);entry *e=&current;'),
        'W_LOST_SOURCES': (
            '        o.source_seqs=finish_sources(access,false);',
            '        o.source_seqs=finish_sources(access,false);\n'
            '        if (o.source_seqs.count>1) { u3_mutant_reached();source_erase(access,o.source_seqs.count-1,o.source_seqs.count);--o.source_seqs.count; }'),
        'W_STORE_ZERO': (
            'if (!rc && store_zero) *store_zero=zero;',
            'if (!rc && store_zero) { u3_mutant_reached();*store_zero=!zero; }'),
        'W_SOURCE_PAGING': (
            'x->source_tree_active ? x_selected_rank(x,index):x->single_rank',
            'x->source_tree_active ? x_selected_rank(x,(u3_mutant_reached(),0)):x->single_rank'),
    }
    for name, change in changes.items():
        directory = work / name
        directory.mkdir()
        scratch = directory / 'scratch'
        scratch.mkdir()
        shape = 6 if name in ('W_LOST_SOURCES', 'W_SOURCE_PAGING') else 0
        text = run(baseline, scratch, '--identity', 128, shape, 4096, 2)
        baseline_row, = [fields(line) for line in text.splitlines() if line.startswith('p6_external_waits_identity ')]
        require(baseline_row['differences'] == '0' and baseline_row['old_sha256'] == baseline_row['new_sha256'], 'semantic witness baseline')
        binary = build(directory, mutant=change)
        command = [str(binary), '--identity', str(scratch), '4096', '2', '128', str(shape)]
        result = subprocess.run(command, capture_output=True, text=True, timeout=300)
        require(result.returncode == 1 and 'W_MUTANT_REACHED' in result.stdout and
                'ASSERTION W_IDENTITY' in result.stderr, 'semantic kill must build/reach/named-assert ' + name + '\n' + result.stdout[-2000:] + result.stderr)
        line, = [fields(line) for line in result.stdout.splitlines() if line.startswith('p6_external_waits_identity ')]
        require(line['old_sha256'] == baseline_row['old_sha256'] and
                line['old_execution'] == line['new_execution'] == '0' and line['old_items'] == line['new_items'] and
                line['differences'] != '0' and line['old_sha256'] != line['new_sha256'], 'intended successful-execution difference ' + name)
        require(not list(scratch.iterdir()), 'semantic mutant cleanup')
        print(f'{name} KILLED assertion=W_IDENTITY built=1 reached=1 execution=0 counts=equal hashes=different', flush=True)


def publication_token_kill(work, baseline):
    directory = work / 'W_SOURCE_TOKEN'
    directory.mkdir()
    scratch = directory / 'scratch'
    scratch.mkdir()
    text = run(baseline, scratch, '--identity', 128, 0, 4096, 2)
    clean, = [fields(line) for line in text.splitlines()
              if line.startswith('p6_external_waits_identity ')]
    clean_publication, = [fields(line) for line in text.splitlines()
                          if line.startswith('W_PUBLICATION ')]
    require(clean['differences'] == clean_publication['token_differences'] == '0' and
            clean['old_sha256'] == clean['new_sha256'], 'token witness baseline')
    binary = build(directory, mutant=(
        'if (!rc) *out=(pgwt_waits_result){PGWT_STREAM_VALID,in->source_token};',
        '(void)in; if (!rc) { u3_mutant_reached();*out=(pgwt_waits_result){PGWT_STREAM_VALID,out}; }'))
    result = subprocess.run([str(binary), '--identity', str(scratch), '4096', '2', '128', '0'],
                            capture_output=True, text=True, timeout=300)
    require(result.returncode == 1 and 'W_MUTANT_REACHED' in result.stdout and
            'ASSERTION W_IDENTITY' in result.stderr,
            'token kill must build/reach/named-assert\n' + result.stdout[-2000:] + result.stderr)
    row, = [fields(line) for line in result.stdout.splitlines()
            if line.startswith('p6_external_waits_identity ')]
    publication, = [fields(line) for line in result.stdout.splitlines()
                    if line.startswith('W_PUBLICATION ')]
    require(row['old_execution'] == row['new_execution'] == '0' and
            row['old_items'] == row['new_items'] == clean['old_items'] and
            row['differences'] == publication['token_differences'] == '1' and
            row['old_sha256'] == row['new_sha256'] == clean['old_sha256'] and
            row['observation_sha256'] == clean['observation_sha256'] and
            publication['old_verdict'] == publication['new_verdict'] == clean_publication['old_verdict'] and
            publication['old_zero'] == publication['new_zero'] == clean_publication['old_zero'],
            'source token alone differs on successful external publication')
    require(not list(scratch.iterdir()), 'token mutant cleanup')
    print('W_SOURCE_TOKEN KILLED assertion=W_IDENTITY built=1 reached=1 execution=0 '
          'token_differences=1 observations=equal verdict=equal store_zero=equal hashes=equal', flush=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build-only', action='store_true')
    parser.add_argument('--smoke', action='store_true')
    parser.add_argument('--anchors', action='store_true')
    parser.add_argument('--generated', type=int)
    parser.add_argument('--seed', type=int, default=202612026)
    parser.add_argument('--jobs', type=int, choices=(1, 4), default=1)
    parser.add_argument('--scale', action='store_true')
    parser.add_argument('--identity-scale', action='store_true')
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--injections', action='store_true')
    parser.add_argument('--kills', action='store_true')
    parser.add_argument('--short-recordings', type=Path)
    args = parser.parse_args()
    if args.generated is not None and not 0 <= args.generated <= 4096:
        parser.error('--generated must be between 0 and 4096')
    if args.identity_scale and not args.scale:
        parser.error('--identity-scale requires --scale')
    if args.controls and not args.scale:
        parser.error('--controls requires --scale')
    if not any((args.build_only, args.smoke, args.anchors, args.generated is not None, args.scale, args.injections, args.kills, args.short_recordings)):
        parser.error('select an explicit qualification mode')
    try:
        if args.anchors:
            anchors()
        if args.build_only or args.smoke or args.generated is not None or args.scale or args.injections or args.kills or args.short_recordings:
            with tempfile.TemporaryDirectory(prefix='pgwt-p6-u3-') as name:
                work = Path(name)
                binary = build(work)
                print('EXTERNAL_W_BUILD PASS strict_C11=clang default=unchanged external=linked', flush=True)
                scratch = work / 'scratch'
                scratch.mkdir()
                if args.smoke:
                    smoke(binary, scratch)
                if args.generated is not None:
                    histories(binary, args.seed, args.generated, args.jobs)
                if args.injections:
                    text = run(binary, scratch, '--faults', buffer=4096, fan=2)
                    print('\n'.join(line for line in text.splitlines() if line.startswith(('W_', 'RESIDUAL', 'RESOURCE_LIMIT'))), flush=True)
                if args.kills:
                    semantic_kills(work, binary)
                    publication_token_kill(work, binary)
                if args.short_recordings:
                    short_recordings(binary, scratch, args.short_recordings)
                if args.scale:
                    scale(binary, scratch, controls=args.controls, identity=args.identity_scale)
                    if args.controls:
                        work_control(work, binary)
        return 0
    except (AssertionError, OSError, subprocess.SubprocessError, RuntimeError) as error:
        print('EXTERNAL_W_ERROR ' + str(error), file=sys.stderr, flush=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())
