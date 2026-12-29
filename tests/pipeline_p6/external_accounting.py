#!/usr/bin/env python3
"""Opt-in U4 accounting stage qualification. Run through scripts/check-lock.sh.

Oracle sources come only from the pinned squash commit, hash checked before
compilation. All build, tape, fixture and report scratch is outside the tree.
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
import struct
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORE = ROOT / 'src/core'
PIN = 'ecdcb1546e0d12ee3e1993dde15e38b14a32f5b0'
HASHES = {
    'pure_accounting.c': '93b92e43ccf09dd71468a07da085b28f41ffe2df49486c305633afd551aa8555',
    'pure_waits.c': '4b8e2b1630612d35217245727f0f9a0b6376a6a4d74a1a2b07cdeb1aaf76b9c7',
}

PINNED_HEADERS = {
    'pure_waits.h': '84a101da094a03ce6674ef910361705e4de49d382aec1f599b6c0e98d8ecb773',
    'pure_accounting.h': 'dab1133f003fd553946fa0b488d4d3c7ebcfd8ec37031ca4ec548a5b4b01a861',
    'pure_sort.h': '5efcc41057641c5ba67f143e64fc27d188cf9a54c9d6a36b602c79cc7732308c',
}


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


MEMORY = module(HERE / 'rebuild_memory.py', 'a_external_memory')


def build(work, *, sanitize=False, mutant=None, shared_mutant=None):
    flags = ['-std=c11', '-O2', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic', '-I' + str(CORE)]
    if sanitize:
        flags += ['-fsanitize=address,undefined', '-fno-omit-frame-pointer', '-fno-sanitize-recover=all']
    compiler = shlex.split(os.environ.get('CC') or 'clang')
    for name, digest in PINNED_HEADERS.items():
        data = subprocess.check_output(['git', 'show', PIN + ':src/core/' + name], cwd=ROOT)
        assert hashlib.sha256(data).hexdigest() == digest and (CORE / name).read_bytes() == data
        (work / name).write_bytes(data)
    sources = {}
    for name, digest in HASHES.items():
        data = subprocess.check_output(['git', 'show', PIN + ':src/core/' + name], cwd=ROOT)
        assert hashlib.sha256(data).hexdigest() == digest, 'oracle hash: ' + name
        sources[name] = data.decode()
        print('ORACLE_PIN PASS source=' + name + ' sha256=' + digest, flush=True)
    names = sorted(set(re.findall(r'\b(pgwt_(?:accounting|waits|life)_[a-z0-9_]+)\s*\(', ''.join(sources.values()))))
    prefix = ''.join('#define ' + name + ' oracle_' + name + '\n' for name in names)
    objects = []
    for name, source in sources.items():
        path = work / ('oracle-' + name)
        path.write_text(prefix + source)
        obj = path.with_suffix('.o')
        subprocess.run(compiler + flags + ['-c', str(path), '-o', str(obj)], check=True)
        objects.append(str(obj))
    declarations = '''
#include <stdio.h>
#include <sys/types.h>
void p6_a_phase(const char *,unsigned,int);
#undef PGWT_REBUILD_PHASE
#define PGWT_REBUILD_PHASE(n,d,b) p6_a_phase(n,d,b)
void pgwt_a_external_mutant_reached(void);
int pgwt_a_external_reorder(const void *,const void *);
int p6_a_mkstemp(char *);
FILE *p6_a_fdopen(int,const char *);
int p6_a_fseeko(FILE *,off_t,int);
size_t p6_a_fread(void *,size_t,size_t,FILE *);
size_t p6_a_fwrite(const void *,size_t,size_t,FILE *);
int p6_a_fflush(FILE *);
int p6_a_close(int);
int p6_a_fclose(FILE *);
int p6_a_remove(const char *);
int p6_a_setvbuf(FILE *,char *,int,size_t);
'''
    wrapper = work / 'accounting-io.c'
    text = (CORE / 'pure_accounting.c').read_text()
    if mutant or shared_mutant:
        candidate = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
        committed = subprocess.check_output(['git', 'show', candidate + ':src/core/pure_accounting.c'],
                                            cwd=ROOT, text=True)
        assert text == committed, 'controls require committed candidate source'
        text = committed
    if shared_mutant:
        before, after = shared_mutant
        assert text.count(before) == 1, 'unique shared mutant anchor'
        text = text.replace(before, after, 1)
    if mutant:
        before, after = mutant
        prefix, separator, external = text.partition('/* Private, call-scoped disk tables.')
        assert separator and external.count(before) == 1, 'unique external mutant anchor'
        text = prefix + separator + external.replace(before, after)
    source = work / 'external-accounting-product.c'
    source.write_text(text)
    wrapper.write_text(declarations + ''.join('#undef ' + name + '\n#define ' + name + ' p6_a_' + name + '\n'
        for name in ('mkstemp', 'fdopen', 'fseeko', 'fread', 'fwrite', 'fflush', 'fclose', 'remove', 'setvbuf', 'close')) +
        '#include ' + json.dumps(str(source)) + '\n')
    sorter = work / 'sort-io.c'
    sorter.write_text(''.join('#define pgwt_sort_test_' + name + ' p6_a_sort_' + name + '\n'
        for name in ('mkstemp', 'read', 'write', 'close', 'unlink', 'seek')) +
        '#include ' + json.dumps(str(CORE / 'pure_sort.c')) + '\n')
    extra = ['-DPGWT_P6_EXTERNAL_BUILD=1', '-DPGWT_A_EXTERNAL_TEST', *objects]
    if sanitize:
        extra += ['-fsanitize=address,undefined', '-fno-omit-frame-pointer', '-fno-sanitize-recover=all']
    return MEMORY.build(work, product_tus=(wrapper, sorter, CORE / 'pure_stream.c'),
                        driver=HERE / 'external_accounting.c', extra_flags=extra)


def command(binary, args, *, data=None, expected=0, include_stderr=False):
    result = subprocess.run([str(binary), *map(str, args)], input=data, capture_output=True, timeout=3600)
    text, error = result.stdout.decode(), result.stderr.decode()
    if result.returncode != expected or 'runtime error:' in error or 'Sanitizer' in error:
        raise AssertionError(f'command={args} execution={result.returncode}\n{text[-10000:]}\n{error}')
    return text + (error if include_stderr else '')


def identity(binary, scratch, *, n=64, seed=202612026):
    text = command(binary, ['--identity', n, seed, scratch, 4096, 2])
    print(text, end='', flush=True)
    text = command(binary, ['--identity', 512, seed | (1 << 63), scratch, 4096, 2])
    assert 'A_DICTIONARY_FALLBACK PASS' in text
    print(text, end='', flush=True)


def scale(binary, scratch, buffers):
    all_samples = {}
    semantics = [0, 0, 0, 0, 0]
    for shape in (0, 1):
        for buffer, fan in buffers:
            samples = []
            inventories = []
            active_peaks = []
            catalogs = []
            word_counts = []
            for n in (100000, 1000000):
                text = command(binary, ['--scale', n, shape, scratch, buffer, fan, 0, 202612026])
                print(text, end='', flush=True)
                parsed = MEMORY.parse(text)
                assert len(parsed['rebuilds']) == 1
                sample = parsed['rebuilds'][0]
                assert sample['entry'] == sample['return_used'] > 0
                assert {p['phase'] for p in sample['phases']} == {'A_prepare', 'A_sweep', 'A_tail'}
                samples.append(sample)
                family_by_id, pending = {}, None
                for line in text.splitlines():
                    if line.startswith('A_SORT_FAMILY name='):
                        pending = line.split('=', 1)[1]
                    elif line.startswith('EXTERNAL_SORT_BEGIN '):
                        event = json.loads(line.split(' ', 1)[1])
                        family_by_id[event['id']] = pending
                assert set(family_by_id.values()) == {'sequence', 'loss61', 'loss68', 'eligible', 'raw_start',
                    'snapshot', 'event', 'word', 'union_mask', 'count', 'row_candidate'}
                for event in sample['external']:
                    print(f'A_SORT_REACH shape={shape} records={n} family={family_by_id[event["id"]]}'
                          f' buffer={buffer} fan={fan} runs={event["runs"]} passes={event["passes"]}', flush=True)
                inventory = dict((name, int(count)) for name, count in re.findall(r'A_FAMILY name=(\S+) records=(\d+)', text))
                assert len(inventory) == 20
                inventories.append(inventory)
                semantic = re.search(r'A_SEMANTICS classes=(\d+) causes=(\d+) categories=(\d+) reasons=(\d+) qualifications=(\d+)', text)
                assert semantic
                semantics = [a | int(b) for a, b in zip(semantics, semantic.groups())]
                word_counts.append(int(re.search(r"dictionary_slots=(\d+)", text).group(1)))
                catalogs.append(int(re.search(r"A_SHAPE catalog_rows=(\d+)", text).group(1)))
                active_peaks.append(int(re.search(r"A_ACTIVE peak=(\d+)", text).group(1)))
                print(f'A_MEASURE shape={shape} records={n} buffer={buffer} fan={fan}'
                      f' scratch_B_per_record={sample["scratch_peak"] / n:.6f}', flush=True)
            assert active_peaks[0] == active_peaks[1] > 0, active_peaks
            assert catalogs[0] == catalogs[1] >= 5, catalogs
            assert word_counts[0] == word_counts[1] > 0, word_counts
            assert MEMORY.gate(samples, f'A_shape{shape}_buffer{buffer}_fan{fan}')
            for a, b in zip(samples[0]['phases'], samples[1]['phases']):
                assert (a['phase'], a['peak_delta'], a['largest_request']) == (b['phase'], b['peak_delta'], b['largest_request']), (a, b)
            for name in inventories[0]:
                assert inventories[0][name] > 0 and inventories[1][name] > inventories[0][name], name
            for sample in (samples if buffer == 4096 else samples[1:]):
                for event in sample['external']:
                    assert event['records'] > 0
                    # The word dictionary has fixed true cardinality, rather
                    # than a scalable tape after its reduction.
                    assert event['runs'] > 1 and event['passes'] > 1, event
            all_samples[(shape, buffer, fan)] = samples
    assert semantics == [31, 31, 63, 63, 127], semantics
    print('A_SEMANTICS PASS classes=5 causes=5 count_categories=6 preparation_reasons=6 qualifications=7', flush=True)
    print('A_FAMILY_MATRIX GREEN shapes=2 sizes=100000,1000000 phases=A_prepare,A_sweep,A_tail libc=0', flush=True)
    return all_samples


def controls(binary, scratch, baseline):
    buffer, fan = 65536, 16
    names = ("raw", "sequence", "loss61", "loss68", "eligible", "original_mask", "union_mask", "support",
             "snapshot", "pair", "event", "segment", "count", "row_candidate", "word", "word_count", "heap",
             "raw_start", "provenance_join", "ended_support")
    for family in range(1, 21):
        samples = []
        reached = []
        for n in (100000, 1000000):
            text = command(binary, ['--scale', n, 1, scratch, buffer, fan, family, 202612026])
            parsed = MEMORY.parse(text)
            sample = parsed['rebuilds'][0]
            assert sample['entry'] == sample['return_used'] and not any(sample['libc'])
            samples.append(sample)
            counts = dict((name, int(count)) for name, count in re.findall(r'A_FAMILY name=(\S+) records=(\d+)', text))
            reached.append(counts[names[family - 1]])
        label = names[family - 1]
        assert 0 < reached[0] < reached[1], (label, reached)
        phase = 'A_sweep' if label in ('segment', 'word_count', 'heap', 'ended_support') else 'A_prepare'
        phases = [next(p for p in sample['phases'] if p['phase'] == phase) for sample in samples]
        assert phases[0]['peak_delta'] != phases[1]['peak_delta'], (label, phase, phases)
        print(f'A_RETENTION_REACHED family={label} records_100k={reached[0]} records_1M={reached[1]}'
              f' phase={phase} buffer={buffer} fan={fan}', flush=True)
        # The word_count family counts its historical update records,
        # while its dictionary has fixed true cardinality.
        green = MEMORY.gate(samples, 'A_retain_' + label)
        assert not green, 'family control survived: ' + label
    print('A_CONTROLS PASS released_before_return=20', flush=True)


def batch_worker(task):
    binary, data = task
    with tempfile.TemporaryDirectory(prefix='pgwt-a-worker-') as name:
        text = command(binary, ['--batch', name], data=data)
    assert 'A_BATCH PASS' in text
    return text


def histories(binary, seed, count, jobs):
    p3 = module(ROOT / 'tests/test_pipeline_p3.py', 'a_identity_histories')
    packets = []
    for _, fixture in p3.CASES.generated(seed, 4096):
        try:
            data, close, errors = p3.WIRE.encode(fixture)
        except p3.WIRE.Malformed:
            data, close, errors = b'\x00', 'OK', 0
        packets.append(struct.pack('<3Q', len(data), ('OK', 'ERROR', 'UNKNOWN').index(close),
                                   (2**64 - 1) if errors is None else errors) + data)
        if len(packets) == count:
            break
    tasks = [(str(binary), b''.join(packets[i:i+32])) for i in range(0, len(packets), 32)]
    if jobs == 1:
        outputs = list(map(batch_worker, tasks))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            outputs = list(pool.map(batch_worker, tasks))
    identities = [line for text in outputs for line in text.splitlines() if line.startswith('A_IDENTITY')]
    digest = hashlib.sha256(('\n'.join(identities) + '\n').encode()).hexdigest()
    assert identities and all('differences=0' in line for line in identities)
    print(f'A_HISTORIES PASS seed={seed} histories={len(packets)} jobs={jobs} lifetimes={len(identities)} sha256={digest}', flush=True)
    print(identities[0], flush=True)
    return digest


def kills(work, *, sanitize=False):
    candidate = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    committed_runner = subprocess.check_output(
        ['git', 'show', candidate + ':tests/pipeline_p6/external_accounting.py'], cwd=ROOT)
    assert committed_runner == Path(__file__).read_bytes(), 'controls require committed recipes'
    mutations = {
        'A.identity': ('item.tag=PGWT_A_SUPPORT;item.id=i;',
                       'item.tag=PGWT_A_SUPPORT;item.id=i+1;pgwt_a_external_mutant_reached();'),
        'A.endpoint': ('item.value.support.s=v.s;item.value.support.e=v.e;',
                       'item.value.support.s=v.s+1;item.value.support.e=v.e;pgwt_a_external_mutant_reached();'),
        'A.winner': ('TRY(heap_clean(access));', 'pgwt_a_external_mutant_reached();(void)&heap_clean;'),
        'A.lost_sources': ('item.observation_id=opt(o->id);item.value.observation=*o;',
                           'item.observation_id=opt(o->id);item.value.observation=*o;item.value.observation.source_seqs.count=0;pgwt_a_external_mutant_reached();'),
        'A.W_order': ('return p->sink->emit(p->sink->ctx,&item);',
                      'return pgwt_a_external_reorder(p->sink,&item);'),
    }
    # A1c retargets these two to the emission of the shared observation
    # reducer; their anchors no longer exist in the external section.
    shared = {'A.lost_sources', 'A.W_order', 'A.winner', 'A.identity', 'A.endpoint'}
    for name, patch in mutations.items():
        directory = work / name
        directory.mkdir()
        if name in shared:
            binary = build(directory, sanitize=sanitize, shared_mutant=patch)
        else:
            binary = build(directory, sanitize=sanitize, mutant=patch)
        scratch = directory / 'scratch'
        scratch.mkdir()
        text = command(binary, ['--identity', 64, 202612027, scratch, 4096, 2], expected=1)
        assert 'A_MUTANT_REACHED' in text and 'A_IDENTITY' in text
        line = next(line for line in text.splitlines() if line.startswith('A_IDENTITY'))
        assert 'old_execution=0 new_execution=0' in line and 'differences=0' not in line, line
        assert not list(scratch.iterdir())
        scope = (' function=sweep' if name == 'A.winner' else
                 ' function=output_supports' if name in ('A.identity', 'A.endpoint') else
                 ' function=observation' if name in shared else '')
        print(f'A_KILL PASS name={name} candidate={candidate}{scope} reached=1 assertion=complete_ordered_identity execution=1', flush=True)


def a1a_controls(work):
    """Exercise the shared faults on their original complete P3 witnesses.

    This is slice sensitivity, not a second reach matrix. The frozen gate
    remains responsible for complete receipts and mutation equivalence.
    """
    oa = module(HERE / 'ordinary_accounting.py', 'a1a_ordinary')
    consumer = module(HERE / 'consumer_accounting.py', 'a1a_consumer')
    p3 = module(ROOT / 'tests/test_pipeline_p3.py', 'a1a_p3')
    manifest = module(ROOT / 'tests/pipeline_p3/mutants.py', 'a1a_manifest')
    candidate = oa.revision('HEAD')
    assert oa.show(candidate, 'tests/pipeline_p3/mutants.py') == (ROOT / 'tests/pipeline_p3/mutants.py').read_bytes()
    print('A1A_CANDIDATE commit=' + candidate, flush=True)
    source = oa.show(candidate, 'src/core/pure_accounting.c').decode()
    fixtures = {p.stem: json.loads(p.read_text()) for p in
                sorted((ROOT / 'contracts/pure-accounting-v1/scenarios').glob('*.json'))}
    refs = p3.references()
    names = ('M36.omit-qualification', 'M37.positive-empty-mask',
             'M38.ignore-hook4-mask', 'M40.scheduler-envelope',
             'M40.witness-envelope', 'M66.extend-boundary',
             'M71.post-stop-diagnostic-evidence', 'M74.closed-address-edge')
    definitions = {d['name']: d for d in manifest.MUTANTS}
    clean_dir = work / 'a1a-clean'
    clean_binary = consumer.build(clean_dir, candidate, external=True)
    substitute = consumer.build(work / 'a1a-substitute', oa.PIN, external=False)
    substituted = False
    for name in names:
        definition = definitions[name]
        fixture = p3.witness(definition, fixtures)
        wanted = p3.reference(fixture, refs)[2]
        clean, _ = consumer.run(clean_binary, 'external', fixture, p3)
        assert clean['exec'] == 'OK' and all(clean['checks'].values())
        p3.equal(wanted, clean['result'], name + ' external baseline')
        before, after = definition['before'], definition['after']
        assert isinstance(before, str) and source.count(before) == 1, name + ' shared anchor'
        changed = source.replace(before, after, 1)
        binary = consumer.build(work / ('a1a-' + name), candidate, changed,
                                shared=clean_dir, external=True)
        actual, _ = consumer.run(binary, 'external', fixture, p3)
        p3.mutation_decision(definition, wanted, clean, actual)
        assert all(actual['checks'].values()), name + ' unrelated invariant'
        print('A1A_CONTROL RED key=A:P3.contract:' + name +
              ' candidate=' + candidate + ' route=external built=1 reached=1 execution=OK assertion=' + definition['field'], flush=True)
        if not substituted:
            # Replace the actual candidate response with a fresh S execution.
            # S has no external API, so obtain that response on its batch API.
            # Its unmutated response fails the reach check before comparison.
            original, _ = consumer.run(substitute, 'batch', fixture, p3)
            assert original['exec'] == 'OK' and all(original['checks'].values())
            p3.equal(wanted, original['result'], name + ' S baseline')
            try:
                p3.mutation_decision(definition, wanted, clean, original)
            except p3.Infrastructure as error:
                assert name + ' UNREACHED' in str(error), str(error)
                print('A1A_CONTROL RED name=S-for-candidate assertion=UNREACHED'
                      ' candidate=' + candidate + ' key=' + name +
                      ' source=S source_route=batch substituted_route=external reason=UNREACHED', flush=True)
            else:
                raise AssertionError('S-for-candidate sensitivity control survived')
            substituted = True


def a1b_controls(work, baseline_binary, *, sanitize=False):
    """Fault the two shared bodies and the feed admission on real state.

    S substitutions run for every A1b key. An unmutated S response fails
    UNREACHED before sensitivity is compared; report that actual check.
    """
    oa = module(HERE / 'ordinary_accounting.py', 'a1b_ordinary')
    consumer = module(HERE / 'consumer_accounting.py', 'a1b_consumer')
    p3 = module(ROOT / 'tests/test_pipeline_p3.py', 'a1b_p3')
    manifest_path = ROOT / 'tests/pipeline_p3/mutants.py'
    candidate = oa.revision('HEAD')
    assert oa.show(candidate, 'tests/pipeline_p3/mutants.py') == manifest_path.read_bytes()
    source = oa.show(candidate, 'src/core/pure_accounting.c').decode()
    assert source == (CORE / 'pure_accounting.c').read_text()
    manifest = module(manifest_path, 'a1b_manifest')
    definitions = {d['name']: d for d in manifest.MUTANTS}
    fixtures = {p.stem: json.loads(p.read_text()) for p in
                sorted((ROOT / 'contracts/pure-accounting-v1/scenarios').glob('*.json'))}
    refs = p3.references()
    names = ('M20.raw63-named', 'M29.exclude-raw-remainder', 'M70.first67-from-zero',
             'M81.omit-pre67-support', 'M81.use-unsequenced-witness',
             'M87.require-W-for-raw-conflict', 'M88.preceding-span-start')
    print('A1B_CANDIDATE commit=' + candidate, flush=True)
    clean_dir = work / 'a1b-clean'
    clean_binary = consumer.build(clean_dir, candidate, external=True)
    substitute = consumer.build(work / 'a1b-substitute', oa.PIN, external=False)
    for name in names:
        definition = definitions[name]
        fixture = p3.witness(definition, fixtures)
        wanted = p3.reference(fixture, refs)[2]
        clean, _ = consumer.run(clean_binary, 'external', fixture, p3)
        assert clean['exec'] == 'OK' and all(clean['checks'].values())
        p3.equal(wanted, clean['result'], name + ' external baseline')
        before, after = definition['before'], definition['after']
        assert isinstance(before, str) and source.count(before) == 1, name + ' shared anchor'
        binary = consumer.build(work / ('a1b-' + name), candidate, source.replace(before, after, 1),
                                shared=clean_dir, external=True)
        actual, _ = consumer.run(binary, 'external', fixture, p3)
        p3.mutation_decision(definition, wanted, clean, actual)
        assert all(actual['checks'].values()), name + ' unrelated invariant'
        print('A1B_CONTROL RED key=A:P3.contract:' + name + ' candidate=' + candidate +
              ' function=raw_supports route=external built=1 reached=1 execution=OK assertion=' +
              definition['field'], flush=True)
        original, _ = consumer.run(substitute, 'batch', fixture, p3)
        assert original['exec'] == 'OK' and all(original['checks'].values())
        p3.equal(wanted, original['result'], name + ' S baseline')
        try:
            p3.mutation_decision(definition, wanted, clean, original)
        except p3.Infrastructure as error:
            assert name + ' UNREACHED' in str(error), str(error)
            print('A1B_CONTROL RED name=S-for-candidate key=' + name + ' candidate=' + candidate +
                  ' assertion=UNREACHED source=S source_route=batch'
                  ' substituted_route=external reason=UNREACHED', flush=True)
        else:
            raise AssertionError('S-for-candidate control survived: ' + name)

    # Two disjoint positive raw spans require the ascending-start comparator.
    # The independent reference evaluates this complete witness, not a digest
    # fabricated for the deliberately reversed comparator.
    fixture = json.loads(json.dumps(p3.witness(definitions['M87.require-W-for-raw-conflict'], fixtures)))
    fixture['id'] = 'a1b-disjoint-raw'
    fixture['records'][1].update(ts=25, end=35)
    fixture['records'][-1].update(ts=35, end=35, pre1=35)
    fixture['windows'] = [[10, 36], [10, 20], [25, 35]]
    wanted = p3.reference(fixture, refs)[2]
    clean, _ = consumer.run(clean_binary, 'external', fixture, p3)
    assert clean['exec'] == 'OK' and all(clean['checks'].values())
    p3.equal(wanted, clean['result'], 'raw_start_cmp baseline')
    before = '    int c=CMP(x->value.r.ts,y->value.r.ts);return c ? c:CMP(x->rank,y->rank);'
    after = '    pgwt_a_mutant_reached();int c=CMP(y->value.r.ts,x->value.r.ts);return c ? c:CMP(x->rank,y->rank);'
    assert source.count(before) == 1
    binary = consumer.build(work / 'a1b-reverse-start', candidate, source.replace(before, after, 1),
                            shared=clean_dir, external=True)
    actual, _ = consumer.run(binary, 'external', fixture, p3)
    definition = dict(name='A1b.reverse-raw-start', witness=fixture['id'], field='classes')
    p3.mutation_decision(definition, wanted, clean, actual)
    assert all(actual['checks'].values()), 'raw_start_cmp unrelated invariant'
    print('A1B_CONTROL RED name=reverse-raw-start candidate=' + candidate +
          ' function=raw_start_cmp route=external built=1 reached=1 execution=OK assertion=classes', flush=True)

    before = '    if (result->verdict!=in->upstream || result->source_token!=in->source_token) return -4;'
    for label, after in (
            ('token', '    if (result->verdict!=in->upstream) return -4;pgwt_a_external_mutant_reached();'),
            ('verdict', '    if (result->source_token!=in->source_token) return -4;pgwt_a_external_mutant_reached();')):
        directory = work / ('a1b-feed-' + label)
        directory.mkdir()
        binary = build(directory, sanitize=sanitize, shared_mutant=(before, after))
        scratch = directory / 'scratch'
        scratch.mkdir()
        clean_text = command(baseline_binary, ['--feed-result', scratch, label])
        assert 'assertion=FEED_RESULT_MATCH result=GREEN' in clean_text
        print(clean_text, end='', flush=True)
        text = command(binary, ['--feed-result', scratch, label], expected=1)
        assert 'A_MUTANT_REACHED' in text and 'assertion=FEED_RESULT_MATCH result=RED' in text, text
        assert not list(scratch.iterdir())
        print('A1B_CONTROL RED name=feed-' + label + '-mismatch candidate=' + candidate +
              ' function=raw_support_phase route=external built=1 reached=1 assertion=FEED_RESULT_MATCH', flush=True)


def a1c_controls(work):
    """Fault the shared observation reducer on its original P3 witnesses.

    Each key's recipe is applied to the committed candidate and must reach
    the shared reducer on the external consumer route, execute and fail its
    original named assertion. S substitutions fail UNREACHED, the check that
    rejects an unmutated response before sensitivity is compared.
    """
    oa = module(HERE / 'ordinary_accounting.py', 'a1c_ordinary')
    consumer = module(HERE / 'consumer_accounting.py', 'a1c_consumer')
    p3 = module(ROOT / 'tests/test_pipeline_p3.py', 'a1c_p3')
    manifest_path = ROOT / 'tests/pipeline_p3/mutants.py'
    candidate = oa.revision('HEAD')
    assert oa.show(candidate, 'tests/pipeline_p3/mutants.py') == manifest_path.read_bytes()
    source = oa.show(candidate, 'src/core/pure_accounting.c').decode()
    assert source == (CORE / 'pure_accounting.c').read_text()
    manifest = module(manifest_path, 'a1c_manifest')
    definitions = {d['name']: d for d in manifest.MUTANTS + manifest.PRODUCT}
    fixtures = {p.stem: json.loads(p.read_text()) for p in
                sorted((ROOT / 'contracts/pure-accounting-v1/scenarios').glob('*.json'))}
    refs = p3.references()
    # The keys that were not killed externally before the reducer was shared,
    # and M91's input-immutability assertion.
    names = ('M05.earlier-zero', 'M08.redundant-completion', 'M12.double-disposition',
             'M24.substitute-latch-word', 'M71.thread-hits-as-waits',
             'M73.barrier-end-for-disposition', 'M73.barrier-end-for-support',
             'M90.loss-is-end-bound', 'M91.mutate-waits-runtime', 'X04.excluded-anchor-membership')
    print('A1C_CANDIDATE commit=' + candidate, flush=True)
    clean_binary = consumer.build(work / 'a1c-clean', candidate, external=True)
    substitute = consumer.build(work / 'a1c-substitute', oa.PIN, external=False)
    for name in names:
        definition = definitions[name]
        fixture = p3.witness(definition, fixtures)
        wanted = p3.reference(fixture, refs)[2]
        clean, _ = consumer.run(clean_binary, 'external', fixture, p3)
        assert clean['exec'] == 'OK' and all(clean['checks'].values())
        p3.equal(wanted, clean['result'], name + ' external baseline')
        changed = source
        befores = definition['before'] if isinstance(definition['before'], list) else [definition['before']]
        afters = definition['after'] if isinstance(definition['after'], list) else [definition['after']]
        for before, after in zip(befores, afters):
            assert changed.count(before) == 1, name + ' shared anchor'
            changed = changed.replace(before, after, 1)
        anchor = 'static int observation(void *ctx,pgwt_waits_action action,const pgwt_waits_observation *o)\n{'
        start = changed.index(anchor)
        body = changed[start:changed.index('\n}\n', start)]
        assert 'pgwt_a_mutant_reached()' in body, name + ' fault outside the shared reducer'
        binary = consumer.build(work / ('a1c-' + name), candidate, changed,
                                shared=work / 'a1c-clean', external=True)
        actual, _ = consumer.run(binary, 'external', fixture, p3)
        p3.mutation_decision(definition, wanted, clean, actual)
        field = definition['field']
        assert all(v for k, v in actual['checks'].items() if not (field == 'input_unchanged' and k == field)), \
            name + ' unrelated invariant'
        print('A1C_CONTROL RED key=A:' + ('P3.product:' if name.startswith('X') else 'P3.contract:') + name +
              ' candidate=' + candidate + ' function=observation route=external built=1 reached=1'
              ' execution=OK assertion=' + field, flush=True)
        original, _ = consumer.run(substitute, 'batch', fixture, p3)
        assert original['exec'] == 'OK' and all(original['checks'].values())
        p3.equal(wanted, original['result'], name + ' S baseline')
        try:
            p3.mutation_decision(definition, wanted, clean, original)
        except p3.Infrastructure as error:
            assert name + ' UNREACHED' in str(error), str(error)
            print('A1C_CONTROL RED name=S-for-candidate key=' + name + ' candidate=' + candidate +
                  ' assertion=UNREACHED source=S source_route=batch'
                  ' substituted_route=external reason=UNREACHED', flush=True)
        else:
            raise AssertionError('S-for-candidate control survived: ' + name)


def a2a_controls(work):
    """Fault the shared snapshot constructor and authority on real P3 witnesses.

    Every A2a key's recipe is applied to the committed candidate; its hit must
    lie in add_snapshot or collect_snapshots, and it must reach, execute and
    fail its original named assertion on the external consumer route. One
    extra fault swaps the counters inside add_snapshot itself. S substitutions
    fail UNREACHED, the check that rejects an unmutated response first.
    """
    oa = module(HERE / 'ordinary_accounting.py', 'a2a_ordinary')
    consumer = module(HERE / 'consumer_accounting.py', 'a2a_consumer')
    p3 = module(ROOT / 'tests/test_pipeline_p3.py', 'a2a_p3')
    manifest_path = ROOT / 'tests/pipeline_p3/mutants.py'
    candidate = oa.revision('HEAD')
    assert oa.show(candidate, 'tests/pipeline_p3/mutants.py') == manifest_path.read_bytes()
    source = oa.show(candidate, 'src/core/pure_accounting.c').decode()
    assert source == (CORE / 'pure_accounting.c').read_text()
    manifest = module(manifest_path, 'a2a_manifest')
    definitions = {d['name']: d for d in manifest.MUTANTS + manifest.PRODUCT}
    fixtures = {p.stem: json.loads(p.read_text()) for p in
                sorted((ROOT / 'contracts/pure-accounting-v1/scenarios').glob('*.json'))}
    refs = p3.references()
    names = ('M08.discard-boundary', 'M19.ignore-endpoints', 'M30.counter-snapshots', 'M31.also-at-start',
             'M32.reason3-snapshot', 'M39.errno-snapshot', 'M39.syscall-snapshot', 'M41.diagnostic-split',
             'M42.terminal-pre1', 'M43.omit-retry', 'M43.omit-timeout', 'M48.first', 'M48.last',
             'M48.maximum', 'M48.minimum', 'M49.agreement-is-conflict', 'M50.outer-endpoints-only',
             'M68.drop-interior-snapshot', 'M75.skip-conflicted-adjacency', 'M77.also-at-start',
             'M77.omit-reason2-end', 'X05.bridge-conflicting-snapshots')
    # A fault inside the constructor itself: the two counters trade places.
    # Witness 30 has unequal run-queue and sleep deltas; witness 48 has none.
    swap = dict(name='A2a.swap-snapshot-counters', witness=30, field='scheduler',
                before='    snapshot s={0};s.t=t;s.p=rq;s.s=asleep;return snapshot_append(access,&s);',
                after='    snapshot s={0};s.t=t;s.p=asleep;s.s=rq;if (rq!=asleep) pgwt_a_mutant_reached();'
                      'return snapshot_append(access,&s);')
    bodies = {'add_snapshot': 'static int add_snapshot(accounting_access access,uint64_t t,uint64_t rq,uint64_t asleep)\n{',
              'collect_snapshots': 'static int collect_snapshots(accounting_access access)\n{'}
    print('A2A_CANDIDATE commit=' + candidate, flush=True)
    clean_binary = consumer.build(work / 'a2a-clean', candidate, external=True)
    substitute = consumer.build(work / 'a2a-substitute', oa.PIN, external=False)
    for definition in [definitions[name] for name in names] + [swap]:
        name = definition['name']
        fixture = p3.witness(definition, fixtures)
        wanted = p3.reference(fixture, refs)[2]
        clean, _ = consumer.run(clean_binary, 'external', fixture, p3)
        assert clean['exec'] == 'OK' and all(clean['checks'].values())
        p3.equal(wanted, clean['result'], name + ' external baseline')
        changed = source
        befores = definition['before'] if isinstance(definition['before'], list) else [definition['before']]
        afters = definition['after'] if isinstance(definition['after'], list) else [definition['after']]
        for before, after in zip(befores, afters):
            assert changed.count(before) == 1, name + ' shared anchor'
            changed = changed.replace(before, after, 1)
        functions = []
        for function, anchor in bodies.items():
            start = changed.index(anchor)
            if 'pgwt_a_mutant_reached()' in changed[start:changed.index('\n}\n', start)]:
                functions.append(function)
        assert functions, name + ' fault outside the shared snapshot functions'
        binary = consumer.build(work / ('a2a-' + name), candidate, changed,
                                shared=work / 'a2a-clean', external=True)
        actual, _ = consumer.run(binary, 'external', fixture, p3)
        p3.mutation_decision(definition, wanted, clean, actual)
        assert all(actual['checks'].values()), name + ' unrelated invariant'
        key = ('A:P3.product:' if name.startswith('X') else 'A:P3.contract:') + name if name in names else name
        print('A2A_CONTROL RED key=' + key + ' candidate=' + candidate + ' function=' + ','.join(functions) +
              ' route=external built=1 reached=1 execution=OK assertion=' + definition['field'], flush=True)
        original, _ = consumer.run(substitute, 'batch', fixture, p3)
        assert original['exec'] == 'OK' and all(original['checks'].values())
        p3.equal(wanted, original['result'], name + ' S baseline')
        try:
            p3.mutation_decision(definition, wanted, clean, original)
        except p3.Infrastructure as error:
            assert name + ' UNREACHED' in str(error), str(error)
            print('A2A_CONTROL RED name=S-for-candidate key=' + name + ' candidate=' + candidate +
                  ' assertion=UNREACHED source=S source_route=batch'
                  ' substituted_route=external reason=UNREACHED', flush=True)
        else:
            raise AssertionError('S-for-candidate control survived: ' + name)


def a2b_controls(work):
    """Fault the shared event constructor, endpoints and event authority.

    X01.lost-endpoint, whose fault lies in endpoints, must reach, execute and
    fail its original named assertion on the external consumer route. Three
    further faults, one inside add_event and two inside collect_events, change
    only boundary roles. The query result does not carry roles, so they are
    asserted on the boundary items of the prepared stream by P3's existing
    check of stamps and roles; the query result must stay equal. S
    substitutions fail UNREACHED, the check that rejects an unmutated response
    first.
    """
    oa = module(HERE / 'ordinary_accounting.py', 'a2b_ordinary')
    consumer = module(HERE / 'consumer_accounting.py', 'a2b_consumer')
    p3 = module(ROOT / 'tests/test_pipeline_p3.py', 'a2b_p3')
    manifest_path = ROOT / 'tests/pipeline_p3/mutants.py'
    candidate = oa.revision('HEAD')
    assert oa.show(candidate, 'tests/pipeline_p3/mutants.py') == manifest_path.read_bytes()
    source = oa.show(candidate, 'src/core/pure_accounting.c').decode()
    assert source == (CORE / 'pure_accounting.c').read_text()
    manifest = module(manifest_path, 'a2b_manifest')
    definitions = {d['name']: d for d in manifest.MUTANTS + manifest.PRODUCT}
    fixtures = {p.stem: json.loads(p.read_text()) for p in
                sorted((ROOT / 'contracts/pure-accounting-v1/scenarios').glob('*.json'))}
    refs = p3.references()
    roles_assertion = 'all evidence boundaries and roles'
    barrier = ('        raw r;raw_visit(access);TRY(raw_read(access,RAW_ARRIVAL,i,&r));'
               'if (barrier(&r.r)) TRY(add_event(access,r.r.ts,0,0,8));')
    mask = '        interval m;raw_visit(access);TRY(interval_read(masks,i,&m));TRY(endpoints(access,m.s,m.e,i,4,3,4));'
    controls = (
        # v1 "lost endpoint": the end event of a support is retyped.
        dict(definitions['X01.lost-endpoint'], serves='lost-endpoint'),
        # v1 "roles": the snapshot-pair role is dropped inside add_event.
        # Witness 4 has a pair at its window start (roles 1|2|16).
        dict(name='A2b.drop-pair-role', witness=4, field=roles_assertion, serves='roles',
             before='    return event_append(access,t,index,type,roles);',
             after='    if (roles==16) { pgwt_a_mutant_reached();roles=0; }\n'
                   '    return event_append(access,t,index,type,roles);'),
        # v1 "equal stamps": a barrier event that shares its stamp with a
        # support endpoint is dropped from the group. Witness 38 has a barrier
        # at a support and mask endpoint (roles 2|4|8).
        dict(name='A2b.drop-shared-stamp-barrier', witness=38, field=roles_assertion, serves='equal-stamps',
             before=barrier,
             after='        raw r;raw_visit(access);TRY(raw_read(access,RAW_ARRIVAL,i,&r));if (barrier(&r.r)) { '
                   'bool shared=false;for (uint64_t z=0;z<support_count(access);++z) { support q;'
                   'TRY(support_read(access,z,&q));if (q.s==r.r.ts || q.e==r.r.ts) shared=true; }'
                   'if (shared && r.r.ts>=p->a.value && r.r.ts<=p->b) pgwt_a_mutant_reached();'
                   'else TRY(add_event(access,r.r.ts,0,0,8)); }'),
        # v1 "original mask endpoints": events taken as a union index would
        # give them, which drops a zero-length original mask. Witness 37 has
        # a zero-length loss inside its window (roles 2|4|8|16).
        dict(name='A2b.union-drops-empty-mask', witness=37, field=roles_assertion, serves='original-mask-endpoints',
             before=mask,
             after='        interval m;raw_visit(access);TRY(interval_read(masks,i,&m));'
                   'if (m.s>=m.e && m.s>=p->a.value && m.s<=p->b) { pgwt_a_mutant_reached();continue; }'
                   'TRY(endpoints(access,m.s,m.e,i,4,3,4));'),
    )
    bodies = {'add_event': 'static int add_event(accounting_access access,uint64_t t,uint64_t index,'
                           'unsigned type,unsigned roles)\n{',
              'endpoints': 'static int endpoints(accounting_access access,uint64_t s,uint64_t e,uint64_t idx,'
                           'unsigned begin,unsigned end,unsigned role)\n{',
              'collect_events': 'static int collect_events(accounting_access access)\n{'}

    def roles_decision(definition, wanted, fixture, clean, actual):
        name = definition['name']
        if clean['exec'] != 'OK' or p3.difference(wanted, clean['result']):
            raise p3.Infrastructure(name + ' bad baseline (not a kill)')
        p3.check_prepared(fixture, clean['prepared'], refs)
        if actual['exec'] != 'OK':
            raise p3.Infrastructure(name + ' unrelated execution refusal (not a kill)')
        if actual['stats']['mutant_reached'] is not True:
            raise p3.Infrastructure(name + ' UNREACHED (not a kill)')
        p3.equal(wanted, actual['result'], name + ' query result unchanged')
        try:
            p3.check_prepared(fixture, actual['prepared'], refs)
        except AssertionError as error:
            if not str(error).startswith(roles_assertion + ' '):
                raise
            print(name + ' KILLED witness=' + str(definition['witness']) + ' assertion=' + roles_assertion +
                  ' difference=' + str(error)[len(roles_assertion) + 1:], flush=True)
        else:
            raise AssertionError(name + ' SURVIVED')

    print('A2B_CANDIDATE commit=' + candidate, flush=True)
    clean_binary = consumer.build(work / 'a2b-clean', candidate, external=True)
    substitute = consumer.build(work / 'a2b-substitute', oa.PIN, external=False)
    for definition in controls:
        name = definition['name']
        prepared = definition['field'] == roles_assertion
        decide = ((lambda d, w, c, a: roles_decision(d, w, fixture, c, a)) if prepared else
                  (lambda d, w, c, a: p3.mutation_decision(d, w, c, a)))
        fixture = p3.witness(definition, fixtures)
        wanted = p3.reference(fixture, refs)[2]
        clean, _ = consumer.run(clean_binary, 'external', fixture, p3, inspect=prepared)
        assert clean['exec'] == 'OK' and all(clean['checks'].values())
        p3.equal(wanted, clean['result'], name + ' external baseline')
        assert source.count(definition['before']) == 1, name + ' shared anchor'
        changed = source.replace(definition['before'], definition['after'], 1)
        functions = []
        for function, anchor in bodies.items():
            start = changed.index(anchor)
            if 'pgwt_a_mutant_reached()' in changed[start:changed.index('\n}\n', start)]:
                functions.append(function)
        assert len(functions) == 1, name + ' fault outside one shared event function'
        binary = consumer.build(work / ('a2b-' + name), candidate, changed,
                                shared=work / 'a2b-clean', external=True)
        actual, _ = consumer.run(binary, 'external', fixture, p3, inspect=prepared)
        decide(definition, wanted, clean, actual)
        assert all(actual['checks'].values()), name + ' unrelated invariant'
        key = 'A:P3.product:' + name if name.startswith('X') else name
        print('A2B_CONTROL RED key=' + key + ' serves=' + definition['serves'] + ' candidate=' + candidate +
              ' function=' + functions[0] + ' witness=' + str(definition['witness']) +
              ' route=external built=1 reached=1 execution=OK assertion=' + definition['field'], flush=True)
        original, _ = consumer.run(substitute, 'batch', fixture, p3, inspect=prepared)
        assert original['exec'] == 'OK' and all(original['checks'].values())
        p3.equal(wanted, original['result'], name + ' S baseline')
        try:
            decide(definition, wanted, clean, original)
        except p3.Infrastructure as error:
            assert name + ' UNREACHED' in str(error), str(error)
            print('A2B_CONTROL RED name=S-for-candidate key=' + key + ' candidate=' + candidate +
                  ' assertion=UNREACHED source=S source_route=batch'
                  ' substituted_route=external reason=UNREACHED', flush=True)
        else:
            raise AssertionError('S-for-candidate control survived: ' + name)


def a3a_controls(work):
    """Fault each shared heap/multiplicity authority on its frozen witness.

    Witness 7 expires a named winner. Its native heap fixture also exposes
    reversed insertion priority, which ordinary preparation does not expose.
    Witness 33 has overlapping loss extents, so omitting decrements changes
    classes. Word-count mutation equivalence is measured separately on the
    zero-length-loss and empty-barrier witnesses by the frozen boundary gate.
    """
    oa = module(HERE / 'ordinary_accounting.py', 'a3a_ordinary')
    consumer = module(HERE / 'consumer_accounting.py', 'a3a_consumer')
    p3 = module(ROOT / 'tests/test_pipeline_p3.py', 'a3a_p3')
    candidate = oa.revision('HEAD')
    source = oa.show(candidate, 'src/core/pure_accounting.c').decode()
    assert source == (CORE / 'pure_accounting.c').read_text()
    path = HERE / 'boundary_translations.json'
    assert oa.show(candidate, str(path.relative_to(ROOT))) == path.read_bytes()
    translations = json.loads(path.read_text())
    fixtures = {p.stem: json.loads(p.read_text()) for p in
                sorted((ROOT / 'contracts/pure-accounting-v1/scenarios').glob('*.json'))}
    refs = p3.references()
    controls = (
        ('heap-retain-expired', 'heap_clean', 7, 'classes', 'expired-winner,stale-active-support'),
        ('heap-reverse-priority', 'heap_add', 7, 'segment', 'reversed-priority'),
        ('multiplicity-decrement', 'multiplicity', 33, 'classes', 'omitted-decrement,overlapping-masks'),
    )
    print('A3A_CANDIDATE commit=' + candidate, flush=True)
    clean_dir = work / 'a3a-clean'
    clean_binary = consumer.build(clean_dir, candidate, external=True)
    substitute = consumer.build(work / 'a3a-substitute', oa.PIN, external=False)
    for name, function, witness, field, serves in controls:
        key = 'A:G1.supplementary:' + name
        definition = dict(name=name, witness=witness, field=field)
        fixture = p3.witness(definition, fixtures)
        if field == 'segment':
            # The consumer object itself depends on heap_fixture. Never share
            # an ordinary consumer object with this native segment fixture.
            oracle = consumer.build(work / 'a3a-heap-oracle', oa.PIN,
                                    external=False, heap_fixture=True)
            shared = None
            edit, = translations[key]['edits']
            before, after = edit['anchor'], edit['replacement']
        else:
            oracle = substitute
            shared = clean_dir
            if function == 'multiplicity':
                before = 'if (!*n) return -4;--*n;'
                after = 'if (!*n) return -4;pgwt_a_mutant_reached();'
            else:
                edit, = translations[key]['edits']
                before, after = edit['anchor'], edit['replacement']
        assert source.count(before) == 1, name + ' shared anchor'
        start = source.index('static int ' + function + '(')
        end = source.index('\n}', start) if function != 'multiplicity' else source.index('\n/*', start)
        assert start < source.index(before) < end, name + ' fault outside authority'
        binary = consumer.build(work / ('a3a-' + name), candidate, source.replace(before, after, 1),
                                shared=shared, external=True, heap_fixture=field == 'segment')
        if field == 'segment':
            row = dict(original_assertion=field, witness=witness, heap_fixture=True)
            measured = consumer.measure(binary, 'external', fixture, row, p3, refs,
                                        work / 'a3a-heap-measure', oracle=oracle)
            def decide(value):
                oa.require(value['execution_ok'] and value['input_unchanged'] and value['source_token_equal'],
                           name + ' unrelated invariant (not a kill)')
                oa.require(value['reached'], name + ' UNREACHED (not a kill)')
                oa.require(value['killed'] and value['original_named_difference'], name + ' SURVIVED segment')
            decide(measured)
            print(name + ' KILLED witness=7 assertion=segment', flush=True)
            original = consumer.measure(oracle, 'batch', fixture, row, p3, refs,
                                        work / 'a3a-heap-substitute', oracle=oracle)
            try:
                decide(original)
            except RuntimeError as error:
                assert name + ' UNREACHED' in str(error), str(error)
            else:
                raise AssertionError('S-for-candidate control survived: ' + name)
        else:
            wanted = p3.reference(fixture, refs)[2]
            clean, _ = consumer.run(clean_binary, 'external', fixture, p3)
            actual, _ = consumer.run(binary, 'external', fixture, p3)
            p3.mutation_decision(definition, wanted, clean, actual)
            assert all(actual['checks'].values()), name + ' unrelated invariant'
            original, _ = consumer.run(substitute, 'batch', fixture, p3)
            try:
                p3.mutation_decision(definition, wanted, clean, original)
            except p3.Infrastructure as error:
                assert name + ' UNREACHED' in str(error), str(error)
            else:
                raise AssertionError('S-for-candidate control survived: ' + name)
        print('A3A_CONTROL RED key=' + key + ' serves=' + serves + ' candidate=' + candidate +
              ' function=' + function + ' witness=' + str(witness) +
              ' route=external built=1 reached=1 execution=OK assertion=' + field, flush=True)
        print('A3A_CONTROL RED name=S-for-candidate key=' + key + ' candidate=' + candidate +
              ' assertion=UNREACHED source=S source_route=batch substituted_route=external reason=UNREACHED',
              flush=True)


def a3b_controls(work):
    """Fault each A3b authority where its original answer changes.

    Wide totals need add's upper limbs; witness 3 has nonzero opening counters;
    witness 42 lacks an exact endpoint pair; witness 89 has overlapping causes.
    These expose truncation, closing totals, carry-forward and duplicate segments.
    The frozen gate still owns the complete 24-key, 113-witness comparison.
    """
    oa = module(HERE / 'ordinary_accounting.py', 'a3b_ordinary')
    consumer = module(HERE / 'consumer_accounting.py', 'a3b_consumer')
    p3 = module(ROOT / 'tests/test_pipeline_p3.py', 'a3b_p3')
    manifest = module(ROOT / 'tests/pipeline_p3/mutants.py', 'a3b_manifest')
    candidate = oa.revision('HEAD')
    source = oa.show(candidate, 'src/core/pure_accounting.c').decode()
    assert source == (CORE / 'pure_accounting.c').read_text()
    recipe_path = HERE / 'boundary_translations.json'
    assert oa.show(candidate, str(recipe_path.relative_to(ROOT))) == recipe_path.read_bytes()
    definitions = {d['name']: d for d in manifest.MUTANTS + manifest.PRODUCT}
    fixtures = {p.stem: json.loads(p.read_text()) for p in
                sorted((ROOT / 'contracts/pure-accounting-v1/scenarios').glob('*.json'))}
    refs = p3.references()
    clean_dir = work / 'a3b-clean'
    clean_binary = consumer.build(clean_dir, candidate, external=True)
    for name, function in (('X07.truncated-sums', 'add'), ('M03.closing-values', 'arithmetic'),
                           ('M42.carry-forward', 'find_pair'), ('M89.sum-overlapping-supports', 'sweep')):
        definition = definitions[name]
        fixture = p3.witness(definition, fixtures)
        wanted = p3.reference(fixture, refs)[2]
        before, after = definition['before'], definition['after']
        assert source.count(before) == 1, name + ' shared anchor'
        start = source.index('static int ' + function + '(') if function != 'arithmetic' else source.index('static unsigned arithmetic(')
        end = source.index('\n}', start)
        assert start < source.index(before) < end, name + ' fault outside authority'
        binary = consumer.build(work / ('a3b-' + name), candidate, source.replace(before, after, 1),
                                shared=clean_dir, external=True)
        clean, _ = consumer.run(clean_binary, 'external', fixture, p3)
        actual, _ = consumer.run(binary, 'external', fixture, p3)
        p3.mutation_decision(definition, wanted, clean, actual)
        assert all(actual['checks'].values()), name + ' unrelated invariant'
        key = 'A:P3.' + ('product:' if name.startswith('X') else 'contract:') + name
        print('A3B_CONTROL RED key=' + key + ' candidate=' + candidate + ' function=' + function +
              ' witness=' + str(definition['witness']) + ' route=external built=1 reached=1 execution=OK assertion=' +
              definition['field'], flush=True)


def a4a_controls(work):
    """Fault both shared authorities against independent counts answers.

    Witness 35 has a positive-duration completion crossing a mask, so erasing
    its stamp loses that completion. Witness 86 has a zero-duration completion
    inside a mask, so extending its support incorrectly reclassifies it.
    """
    oa = module(HERE / 'ordinary_accounting.py', 'a4a_ordinary')
    consumer = module(HERE / 'consumer_accounting.py', 'a4a_consumer')
    p3 = module(ROOT / 'tests/test_pipeline_p3.py', 'a4a_p3')
    manifest = module(ROOT / 'tests/pipeline_p3/mutants.py', 'a4a_manifest')
    candidate = oa.revision('HEAD')
    source = oa.show(candidate, 'src/core/pure_accounting.c').decode()
    assert source == (CORE / 'pure_accounting.c').read_text()
    recipe_path = ROOT / 'tests/pipeline_p3/mutants.py'
    assert oa.show(candidate, str(recipe_path.relative_to(ROOT))) == recipe_path.read_bytes()
    definitions = {d['name']: d for d in manifest.MUTANTS}
    fixtures = {p.stem: json.loads(p.read_text()) for p in
                sorted((ROOT / 'contracts/pure-accounting-v1/scenarios').glob('*.json'))}
    refs = p3.references()
    clean_dir = work / 'a4a-clean'
    clean_binary = consumer.build(clean_dir, candidate, external=True)
    substitute = consumer.build(work / 'a4a-substitute', PIN, external=False)
    for name, function in (('M86.zero-support-inside-mask', 'masked'),
                           ('M35.erase-completion', 'output_supports')):
        definition = definitions[name]
        fixture = p3.witness(definition, fixtures)
        wanted = p3.reference(fixture, refs)[2]
        before, after = definition['before'], definition['after']
        assert source.count(before) == 1, name + ' shared anchor'
        start = source.index('static int ' + function + '(')
        end = source.index('\n}', start)
        assert start < source.index(before) < end, name + ' fault outside authority'
        binary = consumer.build(work / ('a4a-' + name), candidate, source.replace(before, after, 1),
                                shared=clean_dir, external=True)
        clean, _ = consumer.run(clean_binary, 'external', fixture, p3)
        actual, _ = consumer.run(binary, 'external', fixture, p3)
        p3.mutation_decision(definition, wanted, clean, actual)
        assert all(actual['checks'].values()), name + ' unrelated invariant'
        key = 'A:P3.contract:' + name
        print('A4A_CONTROL RED key=' + key + ' candidate=' + candidate + ' function=' + function +
              ' witness=' + str(definition['witness']) + ' route=external built=1 reached=1 execution=OK assertion=' +
              definition['field'], flush=True)
        original, _ = consumer.run(substitute, 'batch', fixture, p3)
        try:
            p3.mutation_decision(definition, wanted, clean, original)
        except p3.Infrastructure as error:
            assert name + ' UNREACHED' in str(error), str(error)
            print('A4A_CONTROL RED name=S-for-candidate key=' + key + ' candidate=' + candidate +
                  ' assertion=UNREACHED source=S source_route=batch substituted_route=external reason=' +
                  str(error), flush=True)
        else:
            raise AssertionError('S-for-candidate control survived: ' + name)


def a4b_controls(work):
    """Expose duplicate candidates and word attribution on witness 85.

    A scratch probe records the row count at unique_rows entry, each row
    emission and each word-bearing count emission. The repeated candidates
    make accepting duplicates observable; the count words make erasure visible.
    """
    oa = module(HERE / 'ordinary_accounting.py', 'a4b_ordinary')
    candidate = oa.revision('HEAD')
    source = oa.show(candidate, 'src/core/pure_accounting.c').decode()
    assert source == (CORE / 'pure_accounting.c').read_text()
    recipe_path = ROOT / 'tests/pipeline_p3/mutants.py'
    assert oa.show(candidate, str(recipe_path.relative_to(ROOT))) == recipe_path.read_bytes()
    fixture_path = ROOT / 'contracts/pure-accounting-v1/scenarios/85-counts-by-word.json'
    witness = ('85-counts-by-word', oa.packet(json.loads(fixture_path.read_text())))
    unique = '        if (!n || rowcmp(&v,&kept,NULL)) {'
    countout = '        item.value.count.word=v.word;TRY(item_emit(access,&item));'
    patches = (
        ('unique_rows', unique,
         '        if (!n || (pgwt_a_mutant_reached(),rowcmp(&v,&kept,NULL),true)) {'),
        ('output_tail', countout,
         '        item.value.count.word=(pgwt_a_word){false,0};pgwt_a_mutant_reached();TRY(item_emit(access,&item));'),
    )
    probe = '''static void a4b_probe(const char *name,uint64_t value)
{
    const char *path=getenv("PGWT_A4B_PROBE");
    if (!path) abort();
    FILE *f=fopen(path,"a");if (!f) abort();
    fprintf(f,"%s=%" PRIu64 "\\n",name,value);if (fclose(f)) abort();
}
'''
    declaration = 'static const char *const classes[]='
    assert source.count(declaration) == 1
    measured = source.replace(declaration, probe + declaration, 1)
    anchor = '    TRY(row_sort(access));uint64_t n=0;pgwt_a_row kept={0};'
    assert measured.count(anchor) == 1
    measured = measured.replace(anchor,
        '    a4b_probe("candidates",row_count(access));\n' + anchor, 1)
    anchor = '    pgwt_a_item item={0};item.tag=PGWT_A_ROW;item.id=id;item.value.row=*row;'
    assert measured.count(anchor) == 1
    measured = measured.replace(anchor,
        '    a4b_probe("emitted_rows",1);\n' + anchor, 1)
    assert measured.count(countout) == 1
    measured = measured.replace(countout,
        '        a4b_probe("word_bearing_counts",v.word.known ? 1:0);\n' + countout, 1)
    clean_dir = work / 'a4b-clean'
    clean = oa.build(clean_dir, candidate=candidate, macro='1', reach=True)
    instrumented = oa.build(work / 'a4b-probe', candidate=candidate, macro='1', reach=True,
                            accounting=measured, shared=clean_dir)
    substitute = oa.build(work / 'a4b-substitute', candidate=PIN, macro='0', reach=True)
    preconditions = {}
    for route in ('batch', 'external'):
        path = work / ('a4b-preconditions-' + route + '.txt')
        previous = os.environ.get('PGWT_A4B_PROBE')
        os.environ['PGWT_A4B_PROBE'] = str(path)
        try:
            oa.compare_corpus(instrumented, [witness], jobs=1, routes=(route,), families=False)
        finally:
            if previous is None:
                del os.environ['PGWT_A4B_PROBE']
            else:
                os.environ['PGWT_A4B_PROBE'] = previous
        counts = dict(candidates=0, emitted_rows=0, word_bearing_counts=0)
        for line in path.read_text().splitlines():
            name, value = line.split('=')
            counts[name] += int(value)
        assert counts['candidates'] > counts['emitted_rows'] > 0
        assert counts['word_bearing_counts'] > 0
        preconditions[route] = counts
        oa.compare_corpus(clean, [witness], jobs=1, routes=(route,), families=False)
    for function, before, after in patches:
        assert source.count(before) == 1, function + ' shared anchor'
        changed = source.replace(before, after, 1)
        start = changed.index('static int ' + function + '(')
        end = changed.index('\n}', start)
        assert start < changed.index(after) < end, function + ' fault outside authority'
        binary = oa.build(work / ('a4b-' + function), candidate=candidate, macro='1', reach=True,
                          accounting=changed, shared=clean_dir)
        assertion = 'A4B_AUTHORITY_SENSITIVITY ' + function

        def sensitive(status, lines):
            values = [oa.fields(line) for line in lines]
            oa.require(status == 1 and values and
                       all(v['old_execution'] == v['new_execution'] == '0' for v in values) and
                       any(int(v['hits']) > 0 and int(v['differences']) > 0 for v in values),
                       assertion)

        for route in ('batch', 'external'):
            counts = preconditions[route]
            print('A4B_PRECONDITION candidate=' + candidate + ' function=' + function +
                  ' witness=85-counts-by-word route=' + route +
                  ''.join(' ' + name + '=' + str(value) for name, value in counts.items()) +
                  ' candidates_gt_emitted=1 word_bearing_counts_positive=1 execution=OK'
                  ' assertion=complete_ordered_A measurement=scratch-probe', flush=True)
            with tempfile.TemporaryDirectory(prefix='pgwt-a4b-control-') as scratch:
                status, lines = oa.run_binary(binary, ['--batch', route, scratch], witness[1])
                sensitive(status, lines)
            try:
                oa.compare_corpus(binary, [witness], jobs=1, routes=(route,), families=False)
            except oa.Difference as error:
                assert str(error).startswith('complete_ordered_A:'), str(error)
                print('A4B_CONTROL RED candidate=' + candidate + ' function=' + function +
                      ' witness=85-counts-by-word route=' + route +
                      ' built=1 reached=1 execution=OK assertion=complete_ordered_A', flush=True)
            else:
                raise AssertionError('A4b authority control survived: ' + function + '/' + route)
            with tempfile.TemporaryDirectory(prefix='pgwt-a4b-substitute-') as scratch:
                status, lines = oa.run_binary(substitute, ['--batch', 'batch', scratch], witness[1])
                try:
                    sensitive(status, lines)
                except RuntimeError as error:
                    assert str(error) == assertion, str(error)
                    print('A4B_CONTROL RED name=S-for-candidate candidate=' + candidate +
                          ' function=' + function + ' substituted_route=' + route +
                          ' source=S source_route=batch assertion=' + assertion, flush=True)
                else:
                    raise AssertionError('A4b S-for-candidate control survived: ' + function)


def a3b_retained_winner_control(work):
    """Skip the shared cleanup on the retained-region family at every macro."""
    oa = module(HERE / 'ordinary_accounting.py', 'a3b_retained_ordinary')
    candidate = oa.revision('HEAD')
    source = oa.show(candidate, 'src/core/pure_accounting.c').decode()
    anchor = 'TRY(heap_clean(access));'
    oa.require(source.count(anchor) == 1, 'A3B_RETAINED_WINNER_UNIQUE_ANCHOR')
    changed = source.replace(anchor, 'pgwt_a_external_mutant_reached();(void)&heap_clean;', 1)
    for macro in ('unset', '0', '1'):
        clean_dir = work / ('a3b-winner-clean-' + macro)
        clean = oa.build(clean_dir, candidate=candidate, macro=macro)
        mutant = oa.build(work / ('a3b-winner-mutant-' + macro), candidate=candidate, macro=macro,
                          accounting=changed, shared=clean_dir)
        with tempfile.TemporaryDirectory(prefix='pgwt-a3b-winner-') as name:
            arguments = ['--family', 'retained_region', name, 64, 0, 202612026]
            clean_rc, _ = oa.run_binary(clean, arguments)
            mutant_rc, lines = oa.run_binary(mutant, arguments)
            values = [oa.fields(line) for line in lines]
            affected = [v for v in values if int(v['hits']) > 0 and int(v['differences']) > 0 and
                        v['old_execution'] == v['new_execution'] == '0']
            oa.require(clean_rc == 0 and mutant_rc == 1 and affected, 'complete_ordered_A retained_region A.winner')
            v = affected[0]
            print('A3B_RETAINED_WINNER RED candidate=' + candidate + ' macro=' + macro +
                  ' function=sweep route=retained_region assertion=complete_ordered_A clean_rc=' + str(clean_rc) +
                  ' mutant_rc=' + str(mutant_rc) + ' hits=' + v['hits'] + ' differences=' + v['differences'] +
                  ' old_execution=' + v['old_execution'] + ' new_execution=' + v['new_execution'], flush=True)


def short_recordings(binary, scratch, directory):
    replay = module(ROOT / 'tests/pure_pipeline_load/replay.py', 'a_short_replay')
    before = MEMORY.listing(directory)
    for name in MEMORY.SHORTS:
        ident = replay.identity(directory / name)
        assert ident['identity'] == 'PASS' and not ident['framing']
        source = b''.join(replay.chunks(directory / name / 'capture.stream.gz'))
        ordinary = bytearray()
        at = 0
        while at < len(source):
            kind = struct.unpack_from('<H', source, at + 60)[0]
            if kind == 90:
                at += struct.unpack_from('<I', source, at + 56)[0]
            else:
                ordinary += source[at:at + 64]
                at += 64
        assert at == len(source) and len(ordinary) == ident['ordinary_records'] * 64
        close = ('OK', 'ERROR', 'UNKNOWN').index(ident['writer_close'])
        errors = None if ident['writer_errors'] == 'unknown' else int(ident['writer_errors'])
        packet = struct.pack('<3Q', len(ordinary), close, 2**64-1 if errors is None else errors) + ordinary
        text = command(binary, ['--recording', scratch], data=packet)
        print(f'A_SHORT_RECORDING name={name} sha256={ident["raw_sha256"]}', flush=True)
        print(text, end='', flush=True)
        assert 'A_SHORT_LIFETIME' in text
    assert before == MEMORY.listing(directory)
    print('A_SHORT_RECORDINGS PASS recordings=5 all_lifetimes=separate input_listing=unchanged', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ('build-only', 'identity', 'large-identity', 'histories', 'matrix', 'controls', 'failures', 'kills'):
        parser.add_argument('--' + flag, action='store_true')
    parser.add_argument('--sanitize', action='store_true')
    parser.add_argument('--seed', type=int, default=202612026)
    parser.add_argument('--generated', type=int, default=4096)
    parser.add_argument('--jobs', type=int, choices=(1, 4), default=1)
    parser.add_argument('--keep-build', type=Path)
    parser.add_argument('--short-recordings', type=Path)
    args = parser.parse_args()
    def run(work):
        binary = build(work, sanitize=args.sanitize)
        scratch = work / 'scratch'
        scratch.mkdir(exist_ok=True)
        if args.build_only:
            print('A_BUILD PASS strict_C11=clang sanitizer=' + str(args.sanitize), flush=True)
        if args.identity:
            identity(binary, scratch)
        if args.large_identity:
            for shape in (0, 1):
                for n in (100000, 1000000):
                    print(command(binary, ['--scale-identity', n, shape, scratch, 4096, 2, 0, args.seed]), end='', flush=True)
        if args.histories:
            histories(binary, args.seed, args.generated, args.jobs)
        if args.matrix:
            scale(binary, scratch, ((65536, 16), (4096, 2)))
        if args.controls:
            controls(binary, scratch, None)
        if args.failures:
            print(command(binary, ['--failures', scratch], include_stderr=True), end='', flush=True)
        if args.kills:
            kills(work, sanitize=args.sanitize)
            a1a_controls(work)
            a1b_controls(work, binary, sanitize=args.sanitize)
            a1c_controls(work)
            a2a_controls(work)
            a2b_controls(work)
            a3a_controls(work)
            a3b_controls(work)
            a3b_retained_winner_control(work)
            a4a_controls(work)
            a4b_controls(work)
        if args.short_recordings:
            short_recordings(binary, scratch, args.short_recordings)
    if args.keep_build:
        args.keep_build.mkdir(exist_ok=True)
        run(args.keep_build)
    else:
        with tempfile.TemporaryDirectory(prefix='pgwt-external-a-') as name:
            run(Path(name))
    return 0


if __name__ == '__main__':
    sys.exit(main())
