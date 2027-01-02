#!/usr/bin/env python3
"""P6 qualification, with explicit partial-step entry points.

Exit 0: selected implemented checks pass; 1: assertion/incomplete full gate;
2: build/import/crash/infrastructure. Nothing is written into the checkout.
"""
import argparse
import copy
from contextlib import ExitStack
from concurrent.futures import ProcessPoolExecutor
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


P3 = module(ROOT / 'tests/test_pipeline_p3.py', 'p6_p3')
P2 = module(ROOT / 'tests/test_pipeline_p2.py', 'p6_p2')
PROTOCOL = module(ROOT / 'tests/pipeline_p0/protocol.py', 'p6_protocol')
CASES = module(ROOT / 'tests/pipeline_p6/cases.py', 'p6_cases')
MUTANTS = module(ROOT / 'tests/pipeline_p6/mutants.py', 'p6_mutants')


def build(work, compiler, extra='', life_source=None, accounting_source=None, objects=()):
    header = work / 'life_counter.h'
    # Interpose the real removal only in P6, so a failed removal actually leaves
    # the file in place. The ordinary PGWT_LIFE_IO hook reports errors but still
    # calls libc and therefore cannot detect a missing cleanup retry.
    life = work / 'life_remove.c'
    life.write_text('#define _POSIX_C_SOURCE 200809L\n#include <stdio.h>\n'
                    'int pgwt_life_test_remove(const char *);\n'
                    '#define remove(path) pgwt_life_test_remove(path)\n#include ' +
                    json.dumps(str(life_source or ROOT / 'src/core/pure_life.c')) + '\n')
    # -include puts this header before every translation unit's own first
    # line. A system header here would lock glibc's features.h under strict
    # -std=c11 before a unit's _POSIX_C_SOURCE is seen (Linux: mkstemp,
    # fdopen, dirfd undeclared). The compiler's __UINT64_TYPE__ is the type
    # <stdint.h> names uint64_t, so the hook declarations stay identical.
    header.write_text('void pgwt_life_test_work(unsigned, __UINT64_TYPE__);\n'
                      '#define PGWT_LIFE_WORK(k,n) pgwt_life_test_work(k,n)\n'
                      'int pgwt_life_test_io(unsigned);\n'
                      '#define PGWT_LIFE_IO(k) pgwt_life_test_io(k)\n'
                      'void pgwt_a_mutant_reached(void);\n'
                      'void pgwt_life_test_batch_work(__UINT64_TYPE__);\n'
                      'void pgwt_p6_migration_control_reached(void);\n'
                      '#define PGWT_WAITS_WORK(n) pgwt_life_test_batch_work(n)\n'
                      'void pgwt_life_test_route(const char *);\n'
                      '#define PGWT_LIFE_ROUTE(s) pgwt_life_test_route(s)\n'
                      'void pgwt_life_test_row(unsigned);\n'
                      '#define PGWT_LIFE_ROW(r) pgwt_life_test_row(r)\n')
    command = (shlex.split(compiler) + ['-std=c11', '-O2', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic',
               '-DPGWT_ACCOUNTING_TEST'] + shlex.split(os.environ.get('CFLAGS', '')) + shlex.split(extra) +
               ['-include', str(header), '-I' + str(ROOT / 'src/core'),
                str(ROOT / 'tests/pipeline_p6/driver.c')] +
               [str(ROOT / 'src/core' / (name + '.c')) for name in
                ('pure_stream', 'pure_waits')] +
               [str(accounting_source or ROOT / 'src/core/pure_accounting.c')] +
               [str(life)] + list(map(str,objects)) +
               ['-o', str(work / 'driver')])
    result = subprocess.run(command, capture_output=True, text=True, timeout=300)
    if result.returncode:
        raise P3.Infrastructure('BUILD_ERROR: ' + result.stdout + result.stderr)
    return work / 'driver'


def observed_waits(prepared, upstream):
    if upstream['status'] != 'VALID':
        return copy.deepcopy(upstream)
    lives = []
    for item in prepared:
        if item['tag'] == 0:
            index = len(lives)
            life = item['value']
            lives.append(dict(pid=life['pid'], lifetime_index=life['index'],
                              exit_stamp=upstream['lifetimes'][index]['exit_stamp'], observations=[]))
        elif item['tag'] == 1:
            lives[-1]['observations'].append(item['value'])
    return dict(status='VALID', lifetimes=lives)


WORKER_REFS = None


def rebuild_group(task):
    global WORKER_REFS
    binary, old, group = task
    if WORKER_REFS is None:
        WORKER_REFS = P3.references()
    parts = []
    actual = P3.run(Path(binary), group, inspect=True)
    previous = P3.run(Path(old), group, inspect=True) if old else [None] * len(group)
    for fixture, result, baseline in zip(group, actual, previous):
        P3.require(result['exec'] == 'OK', 'LIFE generated execution ' + fixture['id'])
        upstream, waits, wanted = P3.reference(fixture, WORKER_REFS)
        PROTOCOL.equal(wanted, result['result'], 'LIFE generated accounting ' + fixture['id'])
        PROTOCOL.equal(waits, observed_waits(result['prepared'], upstream),
                       'LIFE generated waits ' + fixture['id'])
        P3.check_prepared(fixture, result['prepared'], WORKER_REFS)
        for field in ('exec', 'result', 'prepared') if old else ():
            PROTOCOL.equal(baseline[field], result[field], 'OLD_NEW ' + field + ' ' + fixture['id'])
        parts.append(P3.canonical([result['result'], result['prepared']]).encode())
    return parts


def old_new_group(task):
    old, binary, group = task
    previous = P3.run(Path(old), group, inspect=True)
    retained = P3.run(Path(binary), group, inspect=True)
    parts = []
    for fixture, a, b in zip(group, previous, retained):
        PROTOCOL.equal(a['exec'], b['exec'], 'OLD_NEW execution ' + fixture['id'])
        PROTOCOL.equal(a['result'], b['result'], 'OLD_NEW result ' + fixture['id'])
        PROTOCOL.equal(a['prepared'], b['prepared'], 'OLD_NEW representation ' + fixture['id'])
        parts.append(P3.canonical([a['result'], a['prepared']]).encode())
    return parts


def ordered_groups(function, tasks, jobs, *, mp_context=None, capture_workers=True):
    if jobs == 1:
        yield from map(function, tasks)
    else:
        from pipeline_p6 import migration
        configuration=migration.worker_capture() if capture_workers else None
        with ProcessPoolExecutor(max_workers=jobs,mp_context=mp_context,
                initializer=migration.initialize_worker,initargs=(configuration,)) as pool:
            yield from pool.map(function, tasks)


def step1(work, binary, seed, generated, jobs, old_new=True):
    # old_new=False is the default unit mode: the same anchors, rebuilt
    # histories and range checks, without the git-history OLD_NEW baseline
    # (unit tiers run in shallow or .git-less trees; check step 31 and --all
    # run --step1 with OLD_NEW).
    refs = P3.references()
    fixtures, expected = P3.load(refs)
    wfixtures, wexpected = P2.load(refs[0], refs[1])
    digest = hashlib.sha256()
    old_hash = hashlib.sha256()
    old = None
    if old_new:
        old_dir = work / 'old'
        P3.sources(old_dir)
        for name in ('pure_stream.c', 'pure_stream.h', 'pure_waits.c', 'pure_waits.h',
                     'pure_accounting.c', 'pure_accounting.h'):
            source = subprocess.run(['git', 'show', 'a9514d30:src/core/' + name], cwd=ROOT,
                                    capture_output=True, check=True)
            (old_dir / name).write_bytes(source.stdout)
        old = P3.build(old_dir)
    objects = 0
    all_fixtures = list(fixtures.values())
    actual = P3.run(binary, all_fixtures, inspect=True)
    previous = P3.run(old, all_fixtures, inspect=True) if old else [None] * len(all_fixtures)
    for name, result, baseline in zip(fixtures, actual, previous):
        P3.require(result['exec'] == 'OK', 'LIFE execution ' + name + ': ' + str(result['exec']))
        PROTOCOL.equal(expected[name], result['result'], 'LIFE accounting ' + name)
        P3.check_prepared(fixtures[name], result['prepared'], refs)
        digest.update(P3.canonical([result['result'], result['prepared']]).encode())
        for field in ('exec', 'result', 'prepared') if old else ():
            PROTOCOL.equal(baseline[field], result[field], 'OLD_NEW ' + field + ' ' + name)
        old_hash.update(P3.canonical([result['result'], result['prepared']]).encode())
        objects += len(result['result'])
    wf = [dict(f, windows=[[0, P3.MAX]]) for f in wfixtures.values()]
    actual = P3.run(binary, wf, inspect=True)
    previous = P3.run(old, wf, inspect=True) if old else [None] * len(wf)
    for name, fixture, result, baseline in zip(wfixtures, wf, actual, previous):
        P3.require(result['exec'] == 'OK', 'LIFE waits execution ' + name)
        upstream = P3.reference(fixture, refs)[0]
        observed = observed_waits(result['prepared'], upstream)
        PROTOCOL.equal(wexpected[name], observed, 'LIFE waits ' + name)
        digest.update(P3.canonical(observed).encode())
        for field in ('exec', 'result', 'prepared') if old else ():
            PROTOCOL.equal(baseline[field], result[field], 'OLD_NEW ' + field + ' ' + name)
        old_hash.update(P3.canonical([result['result'], result['prepared']]).encode())
    P3.require(objects == 212 and len(wf) == 95, 'LIFE incomplete anchor corpus')
    print('LIFE anchors_W=95 anchors_A=212 differences=0', flush=True)
    histories = [f for _, f in itertools.islice(
        P3.CASES.generated(seed, 65536 if generated > 4096 else 4096), generated)]
    if 'pipeline_p6.migration' in sys.modules:
        sys.modules['pipeline_p6.migration'].capture_fixtures(binary,histories,P3)
    tasks = [(str(binary), str(old) if old else None, histories[start:start + 32])
             for start in range(0, len(histories), 32)]
    for parts in ordered_groups(rebuild_group, tasks, jobs):
        for part in parts:
            digest.update(part)
            old_hash.update(part)
    print(f'LIFE_REBUILD histories={len(histories)} differences=0 hash={digest.hexdigest()}', flush=True)
    # The unmodified four entry points are built independently with their
    # original P3 driver. Compare the complete A representation, not a few sums.
    union = all_fixtures + wf + histories
    if old:
        print(f'OLD_NEW union=STEP1 fixtures={len(union)} differences=0 hash={old_hash.hexdigest()}', flush=True)
    else:
        print('OLD_NEW union=STEP1 NOT_RUN mode=default (run --step1 for the git-history baseline)', flush=True)
    print('RANGE_EQUIVALENCE anchors_and_generated=PASS', flush=True)


def scale_samples(binary):
    samples = []
    for n in (100000, 1000000):
        started = time.monotonic()
        run = subprocess.run([str(binary), '--p6-scale', str(n)], capture_output=True, text=True,
                             cwd=binary.parent, timeout=600)
        if run.returncode:
            raise P3.Infrastructure('SCALE execution (not a kill): ' + run.stdout + run.stderr)
        value = PROTOCOL.loads(run.stdout)
        P3.require(value['N'] == n, 'scale request identity')
        samples.append(value)
        measured = {k: v for k, v in value.items() if k not in ('cumulative', 'trailing', 'advanced_cumulative', 'advanced_trailing')}
        measured['live_hash'] = hashlib.sha256(P3.canonical([value['cumulative'], value['trailing']]).encode()).hexdigest()
        print('WINDOW_SAMPLE ' + P3.canonical(measured) + f' elapsed_seconds={time.monotonic()-started:.3f}'
              f' load_average={os.getloadavg()}', flush=True)
    return samples


def step2(work, binary, compiler, controls):
    samples = scale_samples(binary)
    CASES.window_visits_assertion(samples)
    for sample in samples:
        for key in ('cumulative', 'trailing'):
            PROTOCOL.equal(CASES.live_scale_answer(sample['N'], key == 'trailing'), sample[key],
                           'LIVE scale independent geometry ' + key)
            PROTOCOL.equal(CASES.live_scale_answer(sample['N'], key == 'trailing', advance=1), sample['advanced_' + key],
                           'LIVE W advance independent geometry ' + key)
    CASES.live_summary_assertion(samples)
    for sample in samples:
        for key in ('project', 'range'):
            print(f'WINDOW_BOUND N={sample["N"]} path={key} work={sum(sample[key])}'
                  f' bound={CASES.range_bound(sample["N"], key == "project")} data_items={sample[key][1]}', flush=True)
    print('WINDOW_VISITS PASS', flush=True)
    P3.require(samples[0]['retained'] == samples[1]['retained'], 'retained rebuild memory grows with history')
    print(f'REBUILD_RESIDENT bytes_100k={samples[0]["retained"]} bytes_1M={samples[1]["retained"]}', flush=True)
    for sample in samples:
        bound = 128 * (CASES.window_shape(sample['N'])['catalogs'] + 1) * CASES.logarithm(sample['N'] + 2)
        print(f'LIVE_SUMMARY_BOUND N={sample["N"]} cumulative={sum(sample["cumulative_work"])}'
              f' trailing={sum(sample["trailing_work"])} bound={bound} resume_retained={sample["resume_retained"]}'
              f' resume_peak={sample["resume_peak"]} advance={sum(sample["advance"])}'
              f' advance_retained={sample["advance_retained"]} advance_peak={sample["advance_peak"]}', flush=True)
    print('LIVE_SUMMARY PASS scope=unchanged_resume', flush=True)
    print('RESIDENT_FLAT PASS scope=unchanged_resume', flush=True)
    if controls:
        definition = MUTANTS.FULL_SCAN_RANGE
        source = (ROOT / 'src/core/pure_life.c').read_text()
        if source.count(definition['before']) != 1:
            raise P3.Infrastructure('mutant anchor missing/ambiguous')
        directory = work / 'full-scan-mutant'
        directory.mkdir()
        path = directory / 'pure_life.c'
        path.write_text(source.replace(definition['before'], definition['after']))
        mutant = build(directory, compiler, life_source=path)
        changed = scale_samples(mutant)
        decision = MUTANTS.counter_decision(definition['name'], changed, CASES.window_visits_assertion,
            'WINDOW_VISITS project', executed=True,
            reached=all(a['project'][1] > c['project'][1] for c, a in zip(samples, changed)),
            numerical_equal=all(c['hash'] == a['hash'] for c, a in zip(samples, changed)),
            expected_witness=tuple(s['N'] for s in samples), actual_witness=tuple(s['N'] for s in changed))
        print(decision + ' witness=' + definition['witness'] + ' numerical_JSON=identical', flush=True)
        definition = MUTANTS.FULL_HISTORY_SUMMARY
        if source.count(definition['before']) != 1:
            raise P3.Infrastructure('live summary mutant anchor missing/ambiguous')
        directory = work / 'full-history-summary-mutant'
        directory.mkdir()
        path = directory / 'pure_life.c'
        path.write_text(source.replace(definition['before'], definition['after']))
        mutant = build(directory, compiler, life_source=path)
        changed = scale_samples(mutant)
        decision = MUTANTS.counter_decision(definition['name'], changed, CASES.live_summary_assertion,
            'LIVE_SUMMARY', executed=True,
            reached=all(a['cumulative_work'][1] > c['cumulative_work'][1] for c, a in zip(samples, changed)),
            numerical_equal=all(PROTOCOL.first_difference(c[k], a[k]) is None
                                for c, a in zip(samples, changed) for k in ('hash', 'cumulative', 'trailing')),
            expected_witness=tuple(s['N'] for s in samples), actual_witness=tuple(s['N'] for s in changed))
        print(decision + ' witness=' + definition['witness'] + ' numerical_JSON=identical', flush=True)


def resource_foundation(binary):
    refs = P3.references()
    fixtures, _ = P3.load(refs)
    chosen = [f for name, f in fixtures.items() if int(name.split('-')[0]) in (33, 69, 90)]
    chosen.append(P3.CASES.long_sources())
    injections = 0
    for fixture in chosen:
        total, _ = P3.resource_fixture(binary, fixture)
        injections += total
    print(f'RESOURCE_FOUNDATION witnesses={len(chosen)} injections={injections} cleanup=PASS'
          ' scope=rebuild_project_replay_allocations_and_adapter_callbacks', flush=True)


def limit_diagnostic(binary):
    import re
    refs = P3.references()
    fixtures, _ = P3.load(refs)
    fixture = next(f for name, f in fixtures.items() if int(name.split('-')[0]) == 33)
    peak = P3.run(binary, [fixture])[0]['stats']['peak']
    PROTOCOL.equal('OK', P3.run(binary, [fixture], limit=peak)[0]['exec'], 'limit exact fit')
    limit = peak-1
    result = subprocess.run([str(binary)], input=P3.request_bytes(fixture, limit, {}, False),
                            capture_output=True, cwd=binary.parent, timeout=60)
    if result.returncode:
        raise P3.Infrastructure('limit diagnostic execution: ' + result.stderr.decode())
    answer = PROTOCOL.loads(result.stdout)
    PROTOCOL.equal('LIMIT', answer['exec'], 'one-under loud refusal')
    PROTOCOL.equal(None, answer['result'], 'no figures after limit')
    PROTOCOL.equal(0, answer['stats']['used'], 'limit cleanup')
    match = re.fullmatch(rb'RESOURCE_LIMIT limit=(\d+) used=(\d+) requested=(\d+)\n', result.stderr)
    P3.require(match is not None, 'exact RESOURCE_LIMIT diagnostic')
    measured_limit, used, requested = map(int, match.groups())
    P3.require(measured_limit == limit and used <= limit and used+requested > limit,
               'limit diagnostic must capture failing allocation before cleanup')
    print(f'LIMIT_DIAGNOSTIC PASS limit={limit} used={used} requested={requested}'
          ' exact_fit=PASS one_under=LIMIT cleanup=0', flush=True)


def waits_samples(binary):
    samples = []
    for n in (100000, 1000000):
        started = time.monotonic()
        result = subprocess.run([str(binary), '--p6-w-scale', str(n)], capture_output=True, text=True,
                                cwd=binary.parent, timeout=600)
        if result.returncode:
            raise P3.Infrastructure('W scale execution (not a kill): ' + result.stderr)
        sample = PROTOCOL.loads(result.stdout)
        bound = 128 * (1 + 1 + 1) * CASES.logarithm(n + 2)
        audit_bound = 3 + 8 * (n + 4) + 64
        print('W_SCALE_SAMPLE ' + P3.canonical(sample) + f' append_bound={bound} audit_bound={audit_bound}'
              f' elapsed_seconds={time.monotonic()-started:.3f} load_average={os.getloadavg()}', flush=True)
        P3.require(sample['N'] == n and sample['sources'] == n+1, 'W scale complete provenance')
        samples.append(sample)
    return samples


def waits_scale(work, binary, compiler, controls):
    samples = waits_samples(binary)
    CASES.waits_scale_assertion(samples)
    CASES.null_waits_sink_assertion(samples)
    print('NULL_WAITS_SINK PASS base_and_incremental zero_observation_and_provenance_work')
    print('W_SCALE_COUNTERS PASS shape=long_same_word_sources complete_batch_object=equal', flush=True)
    if controls:
        for definition, assertion in ((MUTANTS.WHOLE_PREFIX, 'W_APPEND'), (MUTANTS.RESIDENT_INDEX, 'W_RESIDENT'),
                                      (MUTANTS.NULL_WAITS_SINK, 'NULL_WAITS_SINK')):
            source = (ROOT / 'src/core/pure_life.c').read_text()
            for before, after in definition.get('edits', [(definition.get('before'), definition.get('after'))]):
                if source.count(before) != 1:
                    raise P3.Infrastructure(definition['name'] + ' missing/ambiguous anchor')
                source = source.replace(before, after)
            directory = work / definition['name']
            directory.mkdir()
            path = directory / 'pure_life.c'
            path.write_text(source)
            mutant = build(directory, compiler, life_source=path)
            changed = waits_samples(mutant)
            if assertion == 'W_APPEND':
                reached = all(s['work'][6] > 0 for s in changed)
            elif assertion == 'W_RESIDENT':
                reached = all(s['before'] > c['before'] for s, c in zip(changed, samples))
            else:
                reached = all(all(any(v) for v in s['null_waits']) for s in changed)
            gate = CASES.null_waits_sink_assertion if assertion == 'NULL_WAITS_SINK' else CASES.waits_scale_assertion
            decision = MUTANTS.counter_decision(definition['name'], changed, gate,
                assertion, executed=True, reached=reached,
                numerical_equal=all(c['sources'] == a['sources'] for c, a in zip(samples, changed)),
                expected_witness=tuple(s['N'] for s in samples), actual_witness=tuple(s['N'] for s in changed))
            print(decision + ' complete_batch_object=equal', flush=True)


def a_append_samples(binary, context=False, fault=False, failure=False, exit_case=False, touching=False, masks=False, horizon=False, loss=False):
    samples = []
    for n in (100000, 1000000):
        started = time.monotonic()
        load = os.getloadavg()
        result = subprocess.run([str(binary), '--p6-loss-scale' if loss else '--p6-horizon-scale' if horizon else '--p6-mask-scale' if masks else '--p6-touching-scale' if touching else '--p6-exit-scale' if exit_case else '--p6-failure-scale' if failure else '--p6-sc-fault-scale' if fault else '--p6-sc-scale' if context else '--p6-a-scale', str(n)], capture_output=True, text=True,
                                cwd=binary.parent, timeout=600)
        if result.returncode:
            raise P3.Infrastructure('A append scale execution (not a kill): ' + result.stdout + result.stderr)
        sample = PROTOCOL.loads(result.stdout)
        PROTOCOL.equal(n, sample['N'], 'A scale request identity')
        for field in ('cumulative', 'trailing'):
            expected = CASES.loss_scale_answer(n, field == 'trailing') if loss else CASES.horizon_scale_answer(n, field == 'trailing') if horizon else CASES.mask_scale_answer(n, field == 'trailing') if masks else CASES.exit_scale_answer(n, field == 'trailing') if exit_case else CASES.failure_scale_answer(n, field == 'trailing') if failure else CASES.append_scale_answer(n, field == 'trailing', 102 if context else None, touching=touching)
            PROTOCOL.equal(expected, sample['batch_'+field], 'A scale independent complete batch ' + field)
            if not fault:
                PROTOCOL.equal(expected, sample[field], 'A append scale independent geometry ' + field)
        measured = {k: v for k, v in sample.items() if k not in ('cumulative', 'trailing', 'batch_cumulative', 'batch_trailing')}
        bound = 128*(1+(5 if failure else 4)+1)*CASES.logarithm(n+3)+8*sample['work'][2]
        print(('LOSS_B_SAMPLE ' if loss else 'HORIZON_B_SAMPLE ' if horizon else 'MASK_APPEND_SAMPLE ' if masks else 'TOUCHING_APPEND_SAMPLE ' if touching else 'EXIT_APPEND_SAMPLE ' if exit_case else 'FAILURE_APPEND_SAMPLE ' if failure else 'SC_APPEND_SAMPLE ' if context else 'A_APPEND_SAMPLE ') + P3.canonical(measured) +
              (' route=kind61 rounds=3' if loss else ' route=O1_only_old_h delta=1' if horizon else f' bound={bound} d=1 t={5 if failure else 4} r=0')+
              f' elapsed_seconds={time.monotonic()-started:.3f} load_start={load} load_end={os.getloadavg()}', flush=True)
        if 'Z' in sample:
            replay_costs = [sum(v) for v in sample['replay']]
            replay_bounds = [3*z+8*p+64 for z, p in zip(sample['Z'], sample['P'])]
            audit_cost = sum(sample['audit'])
            audit_bound = CASES.full_audit_bound(sample)
            qualified = all(w <= b for w, b in zip(replay_costs, replay_bounds)) and audit_cost <= audit_bound
            print('REPLAY_AUDIT_BUDGET ' + ('PASS' if qualified else 'UNQUALIFIED') +
                  f' N={n} replay={replay_costs} bounds={replay_bounds} audit={audit_cost} audit_bound={audit_bound}', flush=True)
        samples.append(sample)
    return samples


def indexed_scale(work, binary, compiler, controls, args, masks=False):
    from pipeline_p6 import qualification_shapes
    qualification_shapes.indexed_geometry(args, masks)
    label = 'MASK_SNAPSHOT_INDEX' if masks else 'TOUCHING_INDEX'
    samples = a_append_samples(binary, touching=not masks, masks=masks)
    CASES.a_append_scale_assertion(samples)
    CASES.comparison_scale_assertion(samples)
    CASES.full_replay_assertion(samples)
    CASES.full_audit_assertion(samples)
    P3.require(all(s['range'][1] and s['range'][5] and s['project'][1]
                   for s in samples), label+' scale must fetch nonempty indexed evidence')
    print(label+' PASS N=100000,1000000 nonempty_range=PASS independent_complete_summaries=equal '
          'complete_replay_and_range_vs_B=equal append_comparison_replay_audit=bounded resident=flat', flush=True)
    if controls:
        definition = MUTANTS.FULL_SCAN_RANGE
        source = (ROOT/'src/core/pure_life.c').read_text()
        P3.require(source.count(definition['before']) == 1, label+' range control unique anchor')
        directory = work/(label+'-full-range');directory.mkdir()
        path = directory/'pure_life.c'
        path.write_text(source.replace(definition['before'], definition['after']))
        mutant = build(directory, compiler, life_source=path)
        changed = a_append_samples(mutant, touching=not masks, masks=masks)
        print(MUTANTS.counter_decision('CONTROL-'+label+'-full-range', changed,
            CASES.window_visits_assertion, 'WINDOW_VISITS', executed=True,
            reached=all(c['project'][1] > a['project'][1] for a, c in zip(samples, changed)),
            numerical_equal=all(c['replay_hash'] == a['replay_hash'] for a, c in zip(samples, changed)),
            expected_witness=(100000,1000000), actual_witness=tuple(s['N'] for s in changed))+
            ' independent_complete_summaries_and_B=equal', flush=True)


def batch_scale(binary, args, loss=False):
    from pipeline_p6 import qualification_shapes
    qualification_shapes.batch_geometry(args,loss)
    samples = a_append_samples(binary,horizon=not loss,loss=loss)
    CASES.full_replay_assertion(samples);CASES.full_audit_assertion(samples)
    for sample in samples:
        P3.require(sample['replacement'][6] >= (3 if loss else 1)*sample['N'], 'B must retain its complete raw walk')
        PROTOCOL.equal(3 if loss else 1,sample['batch_rounds'],'batch scale replacement rounds')
        P3.require(sample['warm'][1:] == [0]*6 and not sample['used'], 'horizon cached summary and cleanup')
        P3.require(sample['peak'] <= 1073741824, 'horizon B configured cap')
    for sample in samples:
        print('B_DESCRIPTOR_SAMPLE N='+str(sample['N'])+' calls='+str(sample['replacement'][5])+
              ' sum_per_B_bounds='+str(CASES.batch_descriptor_bound(sample))+
              ' rounds='+str(sample['batch_rounds'])+' bound=0.1(N+P+Z)+512_per_B',flush=True)
    CASES.batch_descriptor_assertion(samples)
    CASES.batch_work_assertion(samples)
    for sample in samples:
        for index,m in enumerate(sample['replacement_metrics']):
            M=m['N']+m['O']+m['P']+1
            print('B_WORK_SAMPLE N='+str(m['N'])+' replacement='+str(index+1)+
                ' work='+str(sum(m['work']))+' bound='+str(256*M*CASES.logarithm(M+1)+16*m['Z'])+
                ' R=0_stricter physical_calls='+str(m['io_calls'])+
                ' descriptor_bound='+str((m['N']+m['P']+m['Z'])//10+512),flush=True)
    for field in ('before','retained'):
        PROTOCOL.equal(samples[0][field],samples[1][field],'horizon fixed catalogs resident '+field)
    CASES.window_visits_assertion(samples)
    print(('LOSS_B_SCALE PASS N=100000,1000000 route=kind61 rounds=3 ' if loss else
           'HORIZON_B_SCALE PASS N=100000,1000000 route=O1_only_old_h ')+ 'candidate_null_before_B=PASS '
          'complete_independent_summaries_and_B=equal replay_audit=bounded resident=flat B_peak=within_cap',flush=True)


def exit_scale(work, binary, compiler, controls):
    result = subprocess.run([str(binary), '--p6-exit-scale', '100'], capture_output=True,
                            text=True, cwd=binary.parent, timeout=600)
    if result.returncode:
        raise P3.Infrastructure('exit footprint execution: ' + result.stderr)
    footprint = PROTOCOL.loads(result.stdout)
    W = 60000000310
    changed = CASES.append_changed_pending(footprint['footprint_old'], footprint['footprint_new'],
        dict(W=W, h=300, Sc=W), dict(W=W+10, h=W+2, Sc=W+10))
    PROTOCOL.equal(4, changed, 'exit exact changed-old-object footprint')
    samples = a_append_samples(binary, exit_case=True)
    CASES.a_append_scale_assertion(samples)
    CASES.comparison_scale_assertion(samples)
    CASES.full_replay_assertion(samples)
    CASES.full_audit_assertion(samples)
    print('EXIT_INCREMENTAL PASS records=100k,1M append_and_comparison=bounded fresh_B_and_independent_geometry=equal footprint=4 resident=flat', flush=True)
    if controls:
        definition = MUTANTS.FULL_COMPARISON
        source = (ROOT / 'src/core/pure_life.c').read_text()
        if source.count(definition['before']) != 1:
            raise P3.Infrastructure('exit comparison control missing/ambiguous anchor')
        directory = work / 'exit-full-comparison'
        directory.mkdir()
        path = directory / 'pure_life.c'
        path.write_text(source.replace(definition['before'], definition['after']))
        mutant = build(directory, compiler, life_source=path)
        altered = a_append_samples(mutant, exit_case=True)
        print(MUTANTS.counter_decision('CONTROL-exit-full-comparison', altered,
            CASES.comparison_scale_assertion, 'CHANGED_BLOCKS', executed=True,
            reached=all(s['comparison'][6] >= s['N'] for s in altered),
            numerical_equal=all(PROTOCOL.first_difference(c[k], a[k]) is None
                for c, a in zip(samples, altered) for k in ('cumulative', 'trailing', 'replay_hash')),
            expected_witness=(100000, 1000000), actual_witness=tuple(s['N'] for s in altered)), flush=True)


def a_append_scale(work, binary, compiler, controls, context=False):
    result = subprocess.run([str(binary), '--p6-branches'], cwd=work, timeout=600)
    if result.returncode:
        raise P3.Infrastructure('comparison branches execution (not a kill)')
    samples = a_append_samples(binary, context)
    CASES.full_replay_assertion(samples)
    CASES.full_audit_assertion(samples)
    CASES.a_append_scale_assertion(samples)
    if context:
        CASES.sc_scale_assertion(samples)
        for sample in samples:
            bound=128*2*CASES.logarithm(sample['N']+3)+8*sample['sc_work'][2]
            print('SC_CONTEXT_BOUND N=' + str(sample['N']) + ' work=' + str(sum(sample['sc_work'])) +
                  ' bound=' + str(bound) + ' d=0 t=1 ancient_segment=[99,101)', flush=True)
        print('SC_CONTEXT PASS prior_accounting_append=true exact_batch_and_independent_geometry=equal', flush=True)
    CASES.comparison_scale_assertion(samples)
    print('CHANGED_BLOCKS PASS shared_generations=100k,1M fixed_delta=1 preserved=true direct=null', flush=True)
    print('A_APPEND_SCALE PASS complete_batch_windows_and_range_evidence=equal independent_live=equal', flush=True)
    print('A_RESIDENT_FLAT PASS fixed_rows_and_dependencies=5 before_retained_and_candidate_peak=flat', flush=True)
    if controls:
        definition = MUTANTS.WHOLE_PREFIX
        source = (ROOT / 'src/core/pure_life.c').read_text()
        for before, after in definition['edits']:
            if source.count(before) != 1:
                raise P3.Infrastructure('A append repeated-work control missing/ambiguous anchor')
            source = source.replace(before, after)
        directory = work / ('sc-whole-prefix-mutant' if context else 'a-whole-prefix-mutant')
        directory.mkdir()
        path = directory / 'pure_life.c'
        path.write_text(source)
        mutant = build(directory, compiler, life_source=path)
        changed = a_append_samples(mutant, context)
        if context:
            print(MUTANTS.counter_decision('CONTROL-Sc-whole-prefix-replay', changed, CASES.sc_scale_assertion,
                'SC_CONTEXT', executed=True, reached=all(s['sc_work'][6] >= s['N'] for s in changed),
                numerical_equal=all(PROTOCOL.first_difference(c[k], a[k]) is None
                    for c, a in zip(samples, changed) for k in ('cumulative', 'trailing')),
                expected_witness=(100000,1000000), actual_witness=tuple(s['N'] for s in changed)), flush=True)
            sc_semantic_control(work, binary, compiler, samples)
            return
        print(MUTANTS.counter_decision('PRODUCT-A-whole-prefix-replay', changed, CASES.a_append_scale_assertion,
            'A_APPEND', executed=True, reached=all(s['work'][6] > 0 for s in changed),
            numerical_equal=all(PROTOCOL.first_difference(c[k], a[k]) is None
                for c, a in zip(samples, changed) for k in ('cumulative', 'trailing')),
            expected_witness=(100000, 1000000), actual_witness=tuple(s['N'] for s in changed)), flush=True)

        definition = MUTANTS.FULL_COMPARISON
        source = (ROOT / 'src/core/pure_life.c').read_text()
        if source.count(definition['before']) != 1:
            raise P3.Infrastructure('comparison control missing/ambiguous anchor')
        directory = work / 'full-comparison-mutant'
        directory.mkdir()
        path = directory / 'pure_life.c'
        path.write_text(source.replace(definition['before'], definition['after']))
        mutant = build(directory, compiler, life_source=path)
        changed = a_append_samples(mutant)
        print(MUTANTS.counter_decision(definition['name'], changed, CASES.comparison_scale_assertion,
            'CHANGED_BLOCKS', executed=True, reached=all(s['comparison'][6] >= s['N'] for s in changed),
            numerical_equal=all(PROTOCOL.first_difference(c[k], a[k]) is None
                for c, a in zip(samples, changed) for k in ('cumulative', 'trailing')),
            expected_witness=(100000, 1000000), actual_witness=tuple(s['N'] for s in changed)), flush=True)


def replay_audit(work, binary, compiler, controls):
    result = subprocess.run([str(binary), '--p6-dictionary-check'], cwd=work, timeout=60)
    if result.returncode:
        raise P3.Infrastructure('packed dictionary-code guard check')
    samples = a_append_samples(binary)
    CASES.full_replay_assertion(samples)
    CASES.full_audit_assertion(samples)
    print('FULL_REPLAY PASS generations=base,COW bound=3Z+8P+64 complete_B_fingerprint=equal', flush=True)
    print('FULL_AUDIT PASS bound=3Z+8P+3R+15I+4Q+64+J comparison=equal', flush=True)
    if not controls:
        return
    for definition, gate, intended, marker in (
            (MUTANTS.FULL_REPLAY_RESCAN, CASES.full_replay_assertion, 'FULL_REPLAY', 'replay_reached'),
            (MUTANTS.FULL_AUDIT_RESCAN, CASES.full_audit_assertion, 'FULL_AUDIT', 'audit_reached')):
        source = (ROOT / 'src/core/pure_life.c').read_text()
        if source.count(definition['before']) != 1:
            raise P3.Infrastructure(definition['name'] + ' missing/ambiguous anchor')
        directory = work / definition['name']
        directory.mkdir()
        path = directory / 'pure_life.c'
        path.write_text(source.replace(definition['before'], definition['after']))
        mutant = build(directory, compiler, life_source=path)
        changed = a_append_samples(mutant)
        print(MUTANTS.counter_decision(definition['name'], changed, gate, intended,
            executed=True, reached=all(s[marker] for s in changed),
            numerical_equal=all(PROTOCOL.first_difference(c[k], a[k]) is None
                for c, a in zip(samples, changed)
                for k in ('replay_hash', 'Z', 'P', 'cumulative', 'trailing', 'batch_cumulative', 'batch_trailing')),
            expected_witness=(100000, 1000000), actual_witness=tuple(s['N'] for s in changed)) +
            ' complete_representation_fingerprints_and_numerics=equal', flush=True)


def sc_semantic_control(work, binary, compiler, samples):
    definition = MUTANTS.LOST_SC
    source = (ROOT / 'src/core/pure_life.c').read_text()
    if source.count(definition['before']) != 1:
        raise P3.Infrastructure('Sc control missing/ambiguous anchor')
    directory = work / 'lost-sc-mutant'
    directory.mkdir()
    path = directory / 'pure_life.c'
    path.write_text(source.replace(definition['before'], definition['after']))
    mutant = build(directory, compiler, life_source=path)
    changed = a_append_samples(mutant, context=True, fault=True)
    for clean, wrong in zip(samples, changed):
        for field in ('batch_cumulative', 'batch_trailing', 'trailing'):
            PROTOCOL.equal(clean[field], wrong[field], 'Sc unchanged complete object ' + field)
        wanted = copy.deepcopy(clean['cumulative'])
        row = next(r for r in wanted['rows'] if r['class'] == 'outside_wait')
        wrong_row = next(r for r in wrong['cumulative']['rows'] if r['class'] == 'outside_wait')
        PROTOCOL.equal(66, row['scheduler']['split_ns'], 'Sc baseline strict eligibility')
        PROTOCOL.equal(64, wrong_row['scheduler']['split_ns'], 'Sc stale eligibility reached')
        row['scheduler'] = copy.deepcopy(wrong_row['scheduler'])
        PROTOCOL.equal(wanted, wrong['cumulative'], 'Sc intended scheduler difference only')
    def gate(values):
        for value in values:
            expected = next(r for r in value['batch_cumulative']['rows'] if r['class'] == 'outside_wait')
            actual = next(r for r in value['cumulative']['rows'] if r['class'] == 'outside_wait')
            if PROTOCOL.first_difference(expected['scheduler'], actual['scheduler']) is not None:
                raise AssertionError('SC_ELIGIBILITY cached scheduler did not advance')
    print(MUTANTS.counter_decision(definition['name'], changed, gate, 'SC_ELIGIBILITY',
        executed=True, reached=all(s['sc_reached'] for s in changed), numerical_equal=True,
        expected_witness=(100000,1000000), actual_witness=tuple(s['N'] for s in changed)) +
        ' complete_batch=equal only_cumulative_outside_scheduler=changed', flush=True)
    result = subprocess.run([str(mutant), '--p6-a-scale', '100'], capture_output=True, text=True,
                            cwd=mutant.parent, timeout=600)
    if result.returncode:
        raise P3.Infrastructure('Sc input-removal control execution (not a kill): ' + result.stderr)
    removed = PROTOCOL.loads(result.stdout)
    PROTOCOL.equal(False, removed['sc_reached'], 'Sc input-removal reach')
    for field in ('cumulative', 'trailing'):
        PROTOCOL.equal(CASES.append_scale_answer(100, field == 'trailing'), removed[field], 'Sc feature-removal complete object')
    print('SC_FEATURE_REMOVAL PASS empty_Sc_advance=removed reach=false complete_figures=equal', flush=True)


def append_controls(work, compiler, args):
    from types import SimpleNamespace
    definition = MUTANTS.FORCED_ORDINARY_B
    source = (ROOT / 'src/core/pure_life.c').read_text()
    if source.count(definition['before']) != 1:
        raise P3.Infrastructure('forced B control missing/ambiguous anchor')
    directory = work / 'forced-ordinary-B'
    directory.mkdir()
    path = directory / 'pure_life.c'
    path.write_text(source.replace(definition['before'], definition['after']))
    mutant = build(directory, compiler, life_source=path)
    selected = SimpleNamespace(**dict(vars(args), generated=16, jobs=1))
    rig = module(ROOT / 'tests/pipeline_p6/rig.py', 'p6_rig_control')
    measurements = rig.append_suite(work, mutant, selected, P3, qualify=False)
    reached = any(m['label'] == 'calls:0:0' and m['reason'] == 'CONTROL_forced_ordinary_B' for m in measurements)
    print(MUTANTS.counter_decision(definition['name'], measurements, CASES.append_route_assertion,
        'APPEND_ROUTE', executed=True, reached=reached, numerical_equal=True,
        expected_witness='calls:0:0', actual_witness='calls:0:0' if reached else None), flush=True)
    try:
        CASES.append_route_assertion(measurements)
    except AssertionError as error:
        print('CONTROL_FAIL: ' + str(error), flush=True)

    definition = MUTANTS.FORCED_EXIT_B
    source = (ROOT / 'src/core/pure_life.c').read_text()
    if source.count(definition['before']) != 1:
        raise P3.Infrastructure('exit B control missing/ambiguous anchor')
    directory = work / 'forced-exit-B'
    directory.mkdir()
    path = directory / 'pure_life.c'
    path.write_text(source.replace(definition['before'], definition['after']))
    mutant = build(directory, compiler, life_source=path)
    measurements = rig.append_suite(work, mutant, selected, P3, qualify=False)
    witness = next((row for row in measurements if row['reason'] == 'CONTROL_forced_exit_B'
                    and not row['departures']), None)
    print(MUTANTS.counter_decision(definition['name'], measurements, CASES.append_route_assertion,
        'APPEND_ROUTE', executed=True, reached=witness is not None, numerical_equal=True,
        expected_witness=witness['label'] if witness else 'ordinary-exit',
        actual_witness=witness['label'] if witness else None), flush=True)
    try:
        CASES.append_route_assertion(measurements)
    except AssertionError as error:
        print('CONTROL_FAIL: ' + str(error), flush=True)

    definition = MUTANTS.NEAREST_FAILURE
    source = (ROOT / 'src/core/pure_life.c').read_text()
    if source.count(definition['before']) != 1:
        raise P3.Infrastructure('nearest-failure control missing/ambiguous anchor')
    directory = work / 'matching-mutant'
    directory.mkdir()
    path = directory / 'pure_life.c'
    path.write_text(source.replace(definition['before'], definition['after']))
    mutant = build(directory, compiler, life_source=path)
    clean_dir = work / 'matching-clean'
    clean_dir.mkdir()
    clean = build(clean_dir, compiler)
    rig.matching_control_suite(work, clean, mutant, args, P3)

    definition=MUTANTS.WRONG_F_COUNT
    source=(ROOT/'src/core/pure_life.c').read_text()
    if source.count(definition['before'])!=1:
        raise P3.Infrastructure('F count control missing/ambiguous anchor')
    directory=work/'count-finality-mutant';directory.mkdir()
    path=directory/'pure_life.c';path.write_text(source.replace(definition['before'],definition['after']))
    mutant=build(directory,compiler,life_source=path)
    rig.count_finality_control_suite(work,clean,mutant,args,P3)


def existing_product_edits(work,binary,compiler,args):
    """Run the nine existing controls before counting their inventory entries."""
    directory=work/'product-existing';directory.mkdir()
    step2(directory,binary,compiler,True)
    waits_scale(directory,binary,compiler,True)
    a_append_scale(directory,binary,compiler,True,context=True)
    append_controls(directory,compiler,args)
    definition=MUTANTS.LOST_ANCHOR
    source=(ROOT/'src/core/pure_life.c').read_text()
    if source.count(definition['before'])!=1:
        raise P3.Infrastructure('product anchor edit missing/ambiguous')
    anchor=directory/'product-anchor';anchor.mkdir()
    path=anchor/'pure_life.c';path.write_text(source.replace(definition['before'],definition['after']))
    mutant=build(anchor,compiler,life_source=path)
    rig=module(ROOT/'tests/pipeline_p6/rig.py','p6_product_rig')
    rig.range_evidence_suite(directory,binary,args,P3,mutant)
    return {'whole-prefix-replay','lost-anchor-link','nearest-failure-match','lost-Sc-advance',
            'full-scan-range-cursor','lifetime-sized-resident-index','wrong-F-count-finality',
            'observation-traversal-null-waits-sink','full-history-cumulative-summary-refresh'}


def closure_samples(binary):
    samples=[]
    for n in (100000,1000000):
        started=time.monotonic();load=os.getloadavg()
        result=subprocess.run([str(binary),'--p6-closure-scale',str(n)],capture_output=True,text=True,cwd=binary.parent,timeout=600)
        if result.returncode:
            raise P3.Infrastructure('closure scale execution (not a kill): '+result.stderr)
        sample=PROTOCOL.loads(result.stdout)
        PROTOCOL.equal(n,sample['N'],'closure request identity')
        for field in ('cumulative','trailing'):
            PROTOCOL.equal(CASES.closure_scale_answer(n,field=='trailing'),sample[field],'closure independent complete '+field)
        before=sample.pop('old');after=sample.pop('actual')
        for items,total in ((before,n),(after,n+1)):
            sources=next(i['value']['source_seqs'] for i in items if i['tag']==1)
            PROTOCOL.equal(total,len(sources),'closure complete provenance count')
            P3.require(all(v==i+1 for i,v in enumerate(sources)),'closure complete provenance identity')
        W=60000000010+3*n
        sample['t']=CASES.append_changed_pending(before,after,dict(W=W,h=2,Sc=W),dict(W=W+10,h=W+2,Sc=W+10))
        sample['hash']=hashlib.sha256(P3.canonical(after).encode()).hexdigest()
        bound=128*(1+sample['t']+1)*CASES.logarithm(n+3)+8*sample['work'][2]
        measured={k:v for k,v in sample.items() if k not in ('cumulative','trailing')}
        print('CLOSURE_SAMPLE '+P3.canonical(measured)+f' bound={bound} d=1 t={sample["t"]} p={sample["work"][2]}'
              f' elapsed_seconds={time.monotonic()-started:.3f} load_start={load} load_end={os.getloadavg()}',flush=True)
        samples.append(sample)
    return samples


def closure_scale(work,binary,compiler,controls):
    samples=closure_samples(binary)
    CASES.full_replay_assertion(samples)
    CASES.full_audit_assertion(samples)
    print('CLOSURE_FULL_REPLAY_AUDIT PASS replay_bound=3Z+8P+64 audit_bound=3Z+8P+3R+15I+4Q+64+J complete_B_fingerprint=equal',flush=True)
    CASES.closure_scale_assertion(samples)
    print('CLOSURE_APPEND PASS complete_batch_representation_and_live=equal independent_geometry=equal',flush=True)
    print('CLOSURE_RESIDENT PASS historical_sources=100k,1M fixed_boundaries_and_active_dependencies=true',flush=True)
    if controls:
        source=(ROOT/'src/core/pure_life.c').read_text()
        for before,after in MUTANTS.WHOLE_PREFIX['edits']:
            if source.count(before)!=1:
                raise P3.Infrastructure('closure prefix control missing/ambiguous anchor')
            source=source.replace(before,after)
        directory=work/'closure-prefix-mutant';directory.mkdir()
        path=directory/'pure_life.c';path.write_text(source)
        mutant=build(directory,compiler,life_source=path)
        changed=closure_samples(mutant)
        print(MUTANTS.counter_decision('CONTROL-closure-whole-prefix-replay',changed,CASES.closure_scale_assertion,
            'CLOSURE_APPEND',executed=True,reached=all(s['work'][6]>=s['N'] for s in changed),
            numerical_equal=all(PROTOCOL.first_difference(c[k],a[k]) is None
                for c,a in zip(samples,changed) for k in ('cumulative','trailing','hash')),
            expected_witness=(100000,1000000),actual_witness=tuple(s['N'] for s in changed)),flush=True)


def failure_scale(work,binary,compiler,controls):
    result=subprocess.run([str(binary),'--p6-failure-scale','100'],capture_output=True,text=True,cwd=binary.parent,timeout=600)
    if result.returncode:
        raise P3.Infrastructure('failure footprint execution (not a kill): '+result.stderr)
    footprint=PROTOCOL.loads(result.stdout)
    W=60000000310
    t=CASES.append_changed_pending(footprint['footprint_old'],footprint['footprint_new'],
        dict(W=W,h=296,Sc=W),dict(W=W+10,h=W+3,Sc=W+10))
    PROTOCOL.equal(5,t,'failure group exact changed-old-object footprint')
    print('FAILURE_FOOTPRINT PASS changed_old_objects=5 all_earlier_groups=unchanged',flush=True)
    samples=a_append_samples(binary,failure=True)
    CASES.full_replay_assertion(samples)
    CASES.full_audit_assertion(samples)
    CASES.failure_scale_assertion(samples)
    print('FAILURE_GROUPS_APPEND PASS 100k_and_1M_records complete_W_and_batch_windows=equal independent_geometry=equal d=1 t=5',flush=True)
    print('FAILURE_GROUPS_RESIDENT PASS historical_groups_grow fixed_live_multiplicity_and_rows=true',flush=True)
    if controls:
        source=(ROOT/'src/core/pure_life.c').read_text()
        for before,after in MUTANTS.WHOLE_PREFIX['edits']:
            if source.count(before)!=1:
                raise P3.Infrastructure('failure prefix control missing/ambiguous anchor')
            source=source.replace(before,after)
        directory=work/'failure-prefix-mutant';directory.mkdir()
        path=directory/'pure_life.c';path.write_text(source)
        mutant=build(directory,compiler,life_source=path)
        changed=a_append_samples(mutant,failure=True)
        print(MUTANTS.counter_decision('CONTROL-failure-whole-prefix-replay',changed,CASES.failure_scale_assertion,
            'FAILURE_APPEND',executed=True,reached=all(s['work'][6]>=s['N'] for s in changed),
            numerical_equal=all(PROTOCOL.first_difference(c[k],a[k]) is None
                for c,a in zip(samples,changed) for k in ('cumulative','trailing','batch_cumulative','batch_trailing')),
            expected_witness=(100000,1000000),actual_witness=tuple(s['N'] for s in changed)),flush=True)


def append_migration(work,binary,args):
    old_dir=work/'migration-old'
    P3.sources(old_dir)
    for name in ('pure_stream.c','pure_stream.h','pure_waits.c','pure_waits.h','pure_accounting.c','pure_accounting.h'):
        result=subprocess.run(['git','show','a9514d30:src/core/'+name],cwd=ROOT,capture_output=True,check=True)
        (old_dir/name).write_bytes(result.stdout)
    old=P3.build(old_dir)
    rig=module(ROOT/'tests/pipeline_p6/rig.py','p6_migration_rig')
    inputs=iter(rig.append_migration_inputs(args))
    def tasks():
        while True:
            group=list(itertools.islice(inputs,32))
            if not group:
                break
            yield str(old),str(binary),group
    digest=hashlib.sha256();count=0
    try:
        for parts in ordered_groups(old_new_group,tasks(),args.jobs):
            for part in parts:
                digest.update(part);count+=1
            if count%512==0:
                print('OLD_NEW_APPEND_PROGRESS fixtures='+str(count),flush=True)
    finally:
        inputs.close()
    print('OLD_NEW union=APPEND_PREFIXES histories='+str(args.generated)+' fixtures='+str(count)+
          ' differences=0 hash='+digest.hexdigest(),flush=True)


def b_cost(work,binary):
    digest=hashlib.sha256();total=0
    for shape in ('calls','touching','masks','failures','closure','catalog','horizon','loss'):
        for n in (100000,1000000):
            path=work/('B-cost-'+shape+'-'+str(n)+'.jsonl')
            started=time.monotonic();load=os.getloadavg()
            run=subprocess.run([str(binary),'--p6-b-cost',shape,str(n),str(path)],
                cwd=work,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,timeout=600)
            if run.returncode:
                raise P3.Infrastructure('B_COST scale execution exit='+str(run.returncode)+' '+shape+' '+run.stderr)
            metrics=[PROTOCOL.loads(line) for line in path.read_text().splitlines()]
            CASES.batch_cost_assertion(metrics)
            sizes=([n] if shape=='catalog' else [n,n+1,n+1] if shape=='horizon' else
                [n,n+1,n+2,n+3,n+3] if shape=='loss' else [n,n+1])
            PROTOCOL.equal(sizes,[m['N'] for m in metrics],'B_COST exact complete build inventory '+shape)
            for index,m in enumerate(metrics):
                M=m['N']+m['O']+m['P']+1
                print('B_COST_SAMPLE shape='+shape+' N='+str(n)+' build='+str(index+1)+
                    ' complete_N='+str(m['N'])+' physical_calls='+str(m['work'][4])+
                    ' descriptor_bound='+str((m['N']+m['P']+m['Z'])//10+512)+
                    ' logical_seeks='+str(m['work'][5])+' work='+str(sum(m['work']))+
                    ' work_bound='+str(256*M*CASES.logarithm(M+1)+16*m['Z'])+' R=0_stricter',flush=True)
                digest.update(P3.canonical([shape,n,index,m]).encode());total+=1
            print('B_COST_SHAPE shape='+shape+' N='+str(n)+' builds='+str(len(metrics))+
                f' elapsed_seconds={time.monotonic()-started:.3f} load_start={load} load_end={os.getloadavg()}',flush=True)
    print('B_COST PASS shapes=8 scales=100000,1000000 builds='+str(total)+
        ' physical_descriptors_and_complete_work=bounded hash='+digest.hexdigest(),flush=True)


def b_catalog_access(work,binary,compiler):
    import filecmp
    directory=work/'catalog-access-old';directory.mkdir()
    source=directory/'pure_life.c'
    from pipeline_p6 import history
    old_text=history.pure_life('82510a65').decode()
    source.write_text(old_text)
    previous=build(directory,compiler,life_source=source)
    retained=None
    for n in (100000,1000000):
        paths=[]
        for label,candidate in (('previous',previous),('sequential',binary)):
            path=work/(label+'-catalog-'+str(n)+'.bin');paths.append(path)
            started=time.monotonic();load=os.getloadavg()
            run=subprocess.run([str(candidate),'--p6-b-catalog-dump',str(n),str(path)],
                cwd=work,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,timeout=600)
            if run.returncode:
                raise P3.Infrastructure('catalog B byte execution exit='+str(run.returncode)+' '+run.stderr)
            print('B_CATALOG_ACCESS N='+str(n)+' source='+label+
                f' elapsed_seconds={time.monotonic()-started:.3f} load_start={load} load_end={os.getloadavg()}',flush=True)
        P3.require(filecmp.cmp(paths[0],paths[1],shallow=False),'catalog B complete typed bytes')
        P3.require(paths[1].stat().st_size>n,'catalog B nonempty complete bytes')
        digest=hashlib.sha256()
        with paths[1].open('rb') as stream:
            for block in iter(lambda:stream.read(1<<20),b''): digest.update(block)
        print('B_CATALOG_BYTES N='+str(n)+' initial_and_after_append=equal bytes='+
            str(paths[1].stat().st_size)+' differences=0 hash='+digest.hexdigest(),flush=True)
        paths[0].unlink()
        if n==100000: retained=paths[1]
        else: paths[1].unlink()
    source=(ROOT/'src/core/pure_life.c').read_text()
    begin='static int cow_initialize_catalog(life_tape *t)\n'
    end='static int cow_replace('
    old_function=old_text[old_text.index(begin):old_text.index(end,old_text.index(begin))]
    before=source[source.index(begin):source.index(end,source.index(begin))]
    anchor='        rc = cow_select(t, PGWT_A_ROW, i, &rows[i]);'
    P3.require(old_function.count(anchor)==1 and source.count(before)==1,'catalog row-walk control unique anchors')
    old_function=old_function.replace(anchor,'        pgwt_a_mutant_reached();\n'+anchor)
    directory=work/'catalog-access-control';directory.mkdir()
    path=directory/'pure_life.c';path.write_text(source.replace(before,old_function))
    mutant=build(directory,compiler,life_source=path)
    metrics_path=directory/'metrics.jsonl';typed=directory/'typed.bin'
    started=time.monotonic();load=os.getloadavg()
    for command in ([str(mutant),'--p6-b-cost','catalog','100000',str(metrics_path)],
                    [str(mutant),'--p6-b-catalog-dump','100000',str(typed)]):
        run=subprocess.run(command,cwd=directory,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,timeout=600)
        if run.returncode:
            raise P3.Infrastructure('catalog row-walk control execution exit='+str(run.returncode)+' '+run.stderr)
    metrics=[PROTOCOL.loads(line) for line in metrics_path.read_text().splitlines()]
    P3.require(len(metrics)==1,'catalog row-walk exact initial B inventory')
    print(MUTANTS.counter_decision('CONTROL-B-catalog-row-walk',metrics,
        CASES.batch_cost_assertion,'B_DESCRIPTORS',executed=True,reached=all(m['reached'] for m in metrics),
        numerical_equal=filecmp.cmp(retained,typed,shallow=False),expected_witness=100000,actual_witness=metrics[0]['N'])+
        ' physical_calls='+str(metrics[0]['work'][4])+' bound='+str((metrics[0]['N']+metrics[0]['P']+metrics[0]['Z'])//10+512)+
        f' elapsed_seconds={time.monotonic()-started:.3f} load_start={load} load_end={os.getloadavg()}',flush=True)
    retained.unlink();typed.unlink()
    print('B_CATALOG_ACCESS PASS complete_W_A_and_sources=byte_identical continuation_after_B=equal',flush=True)


def b_access_preprocessed(directory, compiler, source):
    """Ask the selected builder for its exact translation-unit invocation."""
    directory.mkdir()
    path = directory / 'pure_life.c'
    path.write_text(source)
    class InvocationCaptured(BaseException):
        pass
    command = None
    native_run = subprocess.run
    def capture(argv, **kwargs):
        nonlocal command
        command = list(map(str, argv))
        raise InvocationCaptured()
    try:
        subprocess.run = capture
        try:
            build(directory, compiler, life_source=path)
        except InvocationCaptured:
            pass
    finally:
        subprocess.run = native_run
    P3.require(command is not None, 'B preprocessing missing build invocation')
    leaf = str(directory / 'life_remove.c')
    P3.require(command.count(leaf) == 1, 'B preprocessing lifetime translation unit')
    output = command.index('-o')
    flags = command[:output] + command[output+2:]
    inputs = []
    options_with_value = {'-include', '-imacros', '-I', '-D', '-U', '-isystem',
                          '-iquote', '-idirafter', '-isysroot', '--sysroot',
                          '-Xclang', '-Xpreprocessor', '-x', '-target', '-arch'}
    previous = None
    for arg in flags:
        if (previous in options_with_value or arg.startswith('-') or
                not arg.endswith(('.c', '.o', '.a')) or arg == leaf):
            inputs.append(arg)
        previous = arg
    flags = inputs
    result = native_run(flags + ['-E', '-P'], capture_output=True, timeout=300)
    if result.returncode:
        raise P3.Infrastructure('B preprocessing failed: ' + result.stderr.decode())
    return result.stdout


def b_access(work, binary, args, compiler):
    """Previous B versus sequential B, retaining independent numerical checks."""
    import filecmp
    from pipeline_p6 import rig, random_append
    old_dir=work/'b-access-old';old_dir.mkdir()
    source=old_dir/'pure_life.c'
    from pipeline_p6 import history
    source.write_bytes(history.pure_life('82510a65'))
    old=build(old_dir,compiler,life_source=source)
    refs=P3.references()
    fixtures,_=P3.load(refs);waits,_=P2.load(refs[0],refs[1])
    histories=(f for _,f in itertools.islice(P3.CASES.generated(args.seed,
        65536 if args.generated>4096 else 4096),args.generated))
    prefixes=rig.append_migration_inputs(args)
    union=itertools.chain(fixtures.values(),(dict(f,windows=[[0,P3.MAX]]) for f in waits.values()),
        histories,prefixes)
    digest=hashlib.sha256();count=0
    def tasks():
        while True:
            group=list(itertools.islice(union,32))
            if not group: break
            # B's complete representation is window-independent. Compare it
            # once per identical lifetime input; ordinary qualification keeps
            # every original query window and its independent answers.
            group=[dict(f,windows=[[0,P3.MAX]]) for f in group]
            yield str(old),str(binary),group
    try:
        for parts in ordered_groups(old_new_group,tasks(),args.jobs):
            for part in parts:
                digest.update(part);count+=1
            if count%512==0:
                print('B_ACCESS_PROGRESS fixtures='+str(count),flush=True)
    finally:
        prefixes.close()
    print('B_ACCESS_OBJECTS fixtures='+str(count)+' differences=0 bytes=canonical_complete_W_A query_window=full hash='+
        digest.hexdigest(),flush=True)
    original=random_append.execute
    transitions=0
    def compare(candidate,packet):
        nonlocal transitions
        actual=original(candidate,packet)
        previous=original(old,packet)
        fields=('before','trusted_again','actual','batch','accounting','comparison',
            'cumulative','cumulative_segments','trailing','trailing_segments','route',
            'range_keys','range_diffs','range_invalid','project_mismatch')
        a=[{k:step[k] for k in fields if k in step} for step in previous['steps']]
        b=[{k:step[k] for k in fields if k in step} for step in actual['steps']]
        PROTOCOL.equal(P3.canonical(a),P3.canonical(b),'B_ACCESS complete append bytes')
        transitions+=len(b)
        return actual
    random_append.execute=compare
    try:
        random_append.suite(work,binary,args,P3,count=args.random_histories)
    finally:
        random_append.execute=original
    print('B_ACCESS_APPEND transitions='+str(transitions)+' differences=0 independent_F_W_A=equal',flush=True)
    samples=[]
    for n in (100000,1000000):
        paths=[];values=[]
        for label,candidate in (('previous',old),('sequential',binary)):
            path=work/(label+'-B.bin');paths.append(path)
            started=time.monotonic();load=os.getloadavg()
            run=subprocess.run([str(candidate),'--p6-b-loss-dump',str(n),str(path)],
                cwd=work,capture_output=True,text=True,timeout=600)
            if run.returncode:
                raise P3.Infrastructure('B_ACCESS scale execution exit='+str(run.returncode)+' '+run.stderr)
            value=PROTOCOL.loads(run.stdout);values.append(value)
            print('B_ACCESS_SCALE N='+str(n)+' source='+label+' exit='+str(run.returncode)+
                f' elapsed_seconds={time.monotonic()-started:.3f} load_start={load} load_end={os.getloadavg()}',flush=True)
        P3.require(filecmp.cmp(paths[0],paths[1],shallow=False),'B_ACCESS full typed replay bytes')
        P3.require(paths[0].stat().st_size>n,'B_ACCESS nonempty complete replay')
        for field in ('cumulative','trailing','batch_cumulative','batch_trailing'):
            PROTOCOL.equal(values[0][field],values[1][field],'B_ACCESS scale '+field)
            PROTOCOL.equal(CASES.loss_scale_answer(n,'trailing' in field),values[1][field],
                'B_ACCESS independent scale geometry '+field)
        CASES.batch_descriptor_assertion([values[1]]);CASES.batch_work_assertion([values[1]])
        samples.append(values[1])
        print('B_ACCESS_BYTES N='+str(n)+' replacements=3 bytes='+str(paths[0].stat().st_size)+
            ' differences=0 complete_typed_representation_and_sources=equal',flush=True)
        for path in paths: path.unlink()
    definition='            if (!rc && !raw_key) rc = cow_key(t, &item, tree, nodes[i].key);'
    source=(ROOT/'src/core/pure_life.c').read_text()
    P3.require(source.count(definition)==1,'B per-item lookup control unique anchor')
    directory=work/'b-access-control';directory.mkdir()
    path=directory/'pure_life.c'
    path.write_text(source.replace(definition,
        '            if (raw_key) { pgwt_a_mutant_reached();raw_key=false; }\n'+definition))
    external = '        t->key_ready = true;'
    P3.require(source.count(external)==1,'B per-item external lookup control unique anchor')
    path.write_text(path.read_text().replace(external,
        '        pgwt_a_mutant_reached(); t->key_ready = false;'))
    mutant=build(directory,compiler,life_source=path)
    changed=a_append_samples(mutant,loss=True)
    print(MUTANTS.counter_decision('CONTROL-B-per-item-ordinal-lookups',changed,
        CASES.batch_descriptor_assertion,'B_DESCRIPTORS',executed=True,
        reached=all(all(m['reached'] for m in v['replacement_metrics']) for v in changed),
        numerical_equal=all(a['replay_hash']==b['replay_hash'] and all(a[k]==b[k]
            for k in ('cumulative','trailing','batch_cumulative','batch_trailing')) for a,b in zip(samples,changed)),
        expected_witness=(100000,1000000),actual_witness=tuple(v['N'] for v in changed)),flush=True)
    def complete_cost_gate(values):
        CASES.batch_cost_assertion([dict(m,exec=0) for value in values for m in value['replacement_metrics']])
    print(MUTANTS.counter_decision('CONTROL-B-cost-per-item-ordinal-lookups',changed,
        complete_cost_gate,'B_DESCRIPTORS',executed=True,
        reached=all(all(m['reached'] for m in v['replacement_metrics']) for v in changed),
        numerical_equal=all(a['replay_hash']==b['replay_hash'] for a,b in zip(samples,changed)),
        expected_witness=(100000,1000000),actual_witness=tuple(v['N'] for v in changed)),flush=True)
    definition='    cow_sort(nodes, count);'
    source=(ROOT/'src/core/pure_life.c').read_text()
    P3.require(source.count(definition)==1,'B repeated work control unique anchor')
    directory=work/'b-work-control';directory.mkdir()
    path=directory/'pure_life.c'
    path.write_text(source.replace(definition,'''    pgwt_a_mutant_reached();
    for (size_t repeat=0;repeat<count/8+1;++repeat) cow_sort(nodes, count);'''))
    # Equality includes flags and instrumentation selected by the actual builder.
    # The inventory carrier bounds sort multiplicity; sorter comparisons and
    # merge passes remain unobserved by the lifetime work counters.
    skipped = (b_access_preprocessed(work/'b-sort-clean-preprocess', compiler, source) ==
               b_access_preprocessed(work/'b-sort-mutant-preprocess', compiler, path.read_text()))
    if skipped:
        for name in ('CONTROL-B-repeated-key-sort', 'CONTROL-B-cost-repeated-key-sort'):
            print(name+' NOT-APPLICABLE reason=resident-arm carrier=complete_sort_inventory',flush=True)
    else:
        mutant=build(directory,compiler,life_source=path)
        started=time.monotonic();load=os.getloadavg()
        run=subprocess.run([str(mutant),'--p6-loss-scale','100000'],cwd=directory,
            capture_output=True,text=True,timeout=600)
        if run.returncode:
            raise P3.Infrastructure('B repeated work execution exit='+str(run.returncode)+' '+run.stderr)
        changed=PROTOCOL.loads(run.stdout)
        print(MUTANTS.counter_decision('CONTROL-B-repeated-key-sort',[changed],
            CASES.batch_work_assertion,'B_WORK',executed=True,
            reached=all(m['reached'] for m in changed['replacement_metrics']),
            numerical_equal=changed['replay_hash']==samples[0]['replay_hash'] and all(changed[k]==samples[0][k]
                for k in ('cumulative','trailing','batch_cumulative','batch_trailing')),
            expected_witness=100000,actual_witness=changed['N'])+
            f' elapsed_seconds={time.monotonic()-started:.3f} load_start={load} load_end={os.getloadavg()}',flush=True)
        print(MUTANTS.counter_decision('CONTROL-B-cost-repeated-key-sort',[changed],
            complete_cost_gate,'B_WORK',executed=True,
            reached=all(m['reached'] for m in changed['replacement_metrics']),
            numerical_equal=changed['replay_hash']==samples[0]['replay_hash'],
            expected_witness=100000,actual_witness=changed['N']),flush=True)
    if skipped:
        print('B_ACCESS PASS bound=unchanged prior_B_bytes=identical logical_and_physical_calls=bounded sorter_work=not_observed repeated_key_sort=not_applicable',flush=True)
    else:
        print('B_ACCESS PASS bound=unchanged prior_B_bytes=identical logical_and_physical_calls=bounded',flush=True)


def remove_cleanup(work, binary):
    result = subprocess.run([str(binary), '--p6-remove-cleanup'], cwd=work,
                            capture_output=True, text=True, timeout=120)
    print(result.stdout, end='', flush=True)
    P3.require(result.returncode == 0, 'REMOVE_CLEANUP failed: ' + result.stderr)


def self_test():
    from pipeline_p6 import frontier
    frontier.self_test()
    full = [dict(N='self', Z=[10, 11], P=[0, 0], R=[3, 4], I=[0, 1], output=[10, 11],
                 replay=[[94, 0, 0, 0, 0, 0, 0], [97, 0, 0, 0, 0, 0, 0]],
                 audit=[171, 0, 0, 0, 0, 0, 0])]
    CASES.full_replay_assertion(full)
    CASES.full_audit_assertion(full)
    with_lookup=copy.deepcopy(full)
    with_lookup[0]['direct']=dict(D=1,H=1,S=1,E=0,T=0,C=False)
    PROTOCOL.equal(181,CASES.full_audit_bound(with_lookup[0]),'direct lookup counted operations')
    for label, change, gate in (
            ('replay-one-over', lambda s: s[0]['replay'][0].__setitem__(0, 95), CASES.full_replay_assertion),
            ('audit-one-over', lambda s: s[0]['audit'].__setitem__(0, 172), CASES.full_audit_assertion),
            ('missing-output-charge', lambda s: s[0]['output'].__setitem__(0, 9), CASES.full_replay_assertion)):
        altered = copy.deepcopy(full)
        change(altered)
        try:
            gate(altered)
        except AssertionError:
            print('SELF_FULL_WORK name=' + label + ' rejected=PASS', flush=True)
        else:
            raise AssertionError('full work gate accepted ' + label)
    descriptor = dict(N='self', batch_rounds=3, replacement=[0]*7,
        replacement_metrics=[dict(N=11,P=2,Z=10,calls=514,io_calls=514) for _ in range(3)])
    descriptor['replacement'][5]=1542
    descriptor['replacement'][4]=1542
    CASES.batch_descriptor_assertion([descriptor])
    # Spare budget in later replacements must not hide an early per-B overrun.
    descriptor['replacement_metrics'][0]['calls']=515
    descriptor['replacement_metrics'][1]['calls']=0
    descriptor['replacement'][5]=1029
    try:
        CASES.batch_descriptor_assertion([descriptor])
    except AssertionError as error:
        P3.require('B_DESCRIPTORS' in str(error),'descriptor intended assertion')
        print('SELF_B_DESCRIPTORS per_replacement_one_over=rejected spare_later_budget=ignored PASS',flush=True)
    else:
        raise AssertionError('B descriptor gate accepted per-replacement overrun')
    descriptor['replacement_metrics'][0]['calls']=514
    descriptor['replacement_metrics'][1]['calls']=514
    descriptor['replacement'][5]=1542
    descriptor['replacement_metrics'][0]['io_calls']=515
    descriptor['replacement_metrics'][1]['io_calls']=0
    descriptor['replacement'][4]=1029
    try:
        CASES.batch_descriptor_assertion([descriptor])
    except AssertionError as error:
        P3.require('B_DESCRIPTORS' in str(error),'physical descriptor intended assertion')
        print('SELF_B_PHYSICAL_DESCRIPTORS one_over=rejected spare_later_budget=ignored PASS',flush=True)
    else:
        raise AssertionError('B descriptor gate accepted physical per-replacement overrun')
    batch=dict(N='self',batch_rounds=1,replacement=[14496,0,0,0,0,0,0],
        replacement_metrics=[dict(N=11,O=0,P=2,Z=10,work=[14496,0,0,0,0,0,0])])
    CASES.batch_work_assertion([batch])
    batch['replacement'][0]+=1
    batch['replacement_metrics'][0]['work'][0]+=1
    try:
        CASES.batch_work_assertion([batch])
    except AssertionError as error:
        P3.require('B_WORK' in str(error),'B work intended assertion')
        print('SELF_B_WORK one_over=rejected PASS',flush=True)
    else:
        raise AssertionError('B work gate accepted per-replacement overrun')
    cost=dict(N=11,O=0,P=2,Z=10,exec=0,work=[0,0,0,0,514,0,11])
    CASES.batch_cost_assertion([cost])
    for label,work in (('B_DESCRIPTORS',[0,0,0,0,515,0,11]),('B_WORK',[14485,0,0,0,1,0,11]),
                       ('B_COST',[0,0,0,0,0,0,0])):
        altered=dict(cost,work=work)
        try:
            CASES.batch_cost_assertion([altered])
        except AssertionError as error:
            P3.require(label in str(error),'all-shape B cost intended assertion')
            condition='missing_instrumentation' if label=='B_COST' else 'one_over'
            print('SELF_B_COST gate='+label+' '+condition+'=rejected PASS',flush=True)
        else:
            raise AssertionError('all-shape B cost gate accepted '+label)
    supports = [dict(tag=2, observation_id=7, raw_ordinal=None, value=dict(interval=[1, 2])),
                dict(tag=2, observation_id=None, raw_ordinal=7, value=dict(interval=[3, 4]))]
    cut = dict(h=0, Sc=0)
    PROTOCOL.equal(0, CASES.append_changed_pending(supports, supports, cut, cut),
                   'unchanged raw and observation supports have t=0')
    changed_supports = copy.deepcopy(supports)
    changed_supports[1]['value']['interval'][1] = 5
    PROTOCOL.equal(1, CASES.append_changed_pending(supports, changed_supports, cut, cut),
                   'only the changed raw support contributes to t')
    print('SELF_FOOTPRINT separate_raw_and_observation_identity unchanged_t=0 changed_t=1 PASS', flush=True)
    def semantic(**overrides):
        options = dict(executed=True, reached=True, expected_witness='source-A:1',
                       actual_witness='source-A:1', baseline_equal=True,
                       different=True, intended_difference=True)
        options.update(overrides)
        return MUTANTS.semantic_decision('CONTROL', 'COMPLETION_CATEGORY', **options)
    P3.require('KILLED' in semantic(), 'positive semantic kill control')
    for label, wanted, overrides in (
            ('survivor', 1, dict(different=False)),
            ('crash', 2, dict(executed=False)),
            ('unreached', 2, dict(reached=False)),
            ('other-request', 2, dict(actual_witness='source-B:1')),
            ('wrong-baseline', 2, dict(baseline_equal=False)),
            ('unrelated', 2, dict(intended_difference=False))):
        actual = 0
        try:
            semantic(**overrides)
        except AssertionError:
            actual = 1
        except ValueError:
            actual = 2
        PROTOCOL.equal(wanted, actual, 'P6 production semantic kill decision ' + label)
        print('SELF_SEMANTIC name=' + label + ' classification=' + str(actual) + ' PASS', flush=True)
    samples = [dict(N=n, work=[1, 0, 0, 0, 0, 0, 0], replay=[1, 0, 0, 0, 0, 0, 0],
                    before=123, retained=123, peak=123) for n in (100000, 1000000)]
    CASES.waits_scale_assertion(samples)
    changed = copy.deepcopy(samples)
    changed[1]['work'][0] = 128*3*CASES.logarithm(1000002)+1
    def decide(values=changed, **overrides):
        options = dict(executed=True, reached=True, numerical_equal=True,
                       expected_witness='source-A', actual_witness='source-A')
        options.update(overrides)
        return MUTANTS.counter_decision('CONTROL', values, CASES.waits_scale_assertion, 'W_APPEND', **options)
    P3.require('KILLED' in decide(), 'positive counter kill control')
    controls = [('survivor', 1, lambda: decide(samples)),
                ('crash', 2, lambda: decide(executed=False)),
                ('upstream-rejection', 2, lambda: decide(executed=False)),
                ('unreachable', 2, lambda: decide(reached=False)),
                ('another-request-reach', 2, lambda: decide(actual_witness='source-B')),
                ('unrelated-numerical-difference', 2, lambda: decide(numerical_equal=False))]
    unrelated = copy.deepcopy(samples)
    unrelated[1]['replay'][0] = 3+8*(1000000+4)+65
    controls.append(('unrelated-resource-assertion', 2, lambda: decide(unrelated)))
    for label, wanted, function in controls:
        actual = 0
        try:
            function()
        except (AssertionError, PROTOCOL.Difference):
            actual = 1
        except ValueError:
            actual = 2
        PROTOCOL.equal(wanted, actual, 'P6 production kill-decision classification ' + label)
        print(f'SELF_CONTROL name={label} classification={actual} PASS', flush=True)
    for label, before, after in (('bool-int', {'n': 1}, {'n': True}),
                                  ('float-int', {'n': 1}, {'n': 1.0}),
                                  ('missing-field', {'a': None}, {}),
                                  ('array-order', [0, 1], [1, 0])):
        try:
            PROTOCOL.equal(before, after, label)
        except PROTOCOL.Difference:
            print('SELF_COMPARATOR name=' + label + ' rejected=PASS', flush=True)
        else:
            raise AssertionError('typed production comparator accepted ' + label)
    from pipeline_p6 import migration
    from types import SimpleNamespace
    import multiprocessing
    import shutil
    import sqlite3
    import struct
    profile=SimpleNamespace(seed=202612026,generated=4096,random_histories=600,
        b_access=True,resource_foundation=True)
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-migration-self-') as name:
        work=Path(name)
        path=work/'inventory.sqlite3'
        for kind,count in migration.CAPTURE_COUNTS.items():
            migration.store(path,(str(i).encode() for i in range(count)),kind=kind)
        migration.capture_inventory(path,profile,P3,True)
        # Every family must reject a single lost packet, even when still nonempty.
        baseline=migration.inventory(path)
        for kind in baseline:
            with sqlite3.connect(path) as connection:
                key,=connection.execute('SELECT key FROM coverage WHERE kind=? LIMIT 1',(kind,)).fetchone()
                connection.execute('DELETE FROM coverage WHERE kind=? AND key=?',(kind,key))
            try:
                migration.capture_inventory(path,profile,P3,True)
            except AssertionError as error:
                P3.require('capture inventory mismatch' in str(error),'migration intended exact-count guard')
            else: raise AssertionError('migration accepted one missing '+kind+' input')
            with sqlite3.connect(path) as connection:
                connection.execute('INSERT INTO coverage VALUES (?,?)',(kind,key))
        def rejected_inventory(label):
            try:
                migration.capture_inventory(path,profile,P3,True)
            except AssertionError as error:
                P3.require('capture inventory mismatch' in str(error),'migration intended '+label+' guard')
                print('SELF_OLD_NEW '+label+'=rejected PASS',flush=True)
            else: raise AssertionError('migration accepted '+label)
        with sqlite3.connect(path) as connection:
            missing=list(connection.execute("SELECT kind,key FROM coverage WHERE kind='candidate'"))
            connection.execute("DELETE FROM coverage WHERE kind='candidate'")
        rejected_inventory('missing_family')
        with sqlite3.connect(path) as connection:
            connection.executemany('INSERT INTO coverage VALUES (?,?)',missing)
        migration.store(path,[b'0'],kind='unexpected')
        rejected_inventory('extra_family')
        with sqlite3.connect(path) as connection:
            connection.execute("DELETE FROM coverage WHERE kind='unexpected'")
        extra=b'extra capture probe'
        migration.store(path,[extra])
        rejected_inventory('extra_packet')
        with sqlite3.connect(path) as connection:
            key=hashlib.sha256(extra).digest()
            connection.execute('DELETE FROM coverage WHERE key=?',(key,))
            connection.execute('DELETE FROM inputs WHERE key=?',(key,))
        migration.capture_inventory(path,profile,P3,True)
        print('SELF_OLD_NEW exact_inventory every_family_one_missing=rejected PASS',flush=True)
        # The frozen counts name the inputs they came from: the in-tree contract
        # inputs must match them, and each changed input must refuse by name.
        contracts=SimpleNamespace(
            checkpoint_reference=ROOT/'contracts/pure-checkpoint-v1/reference',
            checkpoint_scenarios=ROOT/'contracts/pure-checkpoint-v1/scenarios',
            asof_reference=ROOT/'contracts/pure-asof-v1/reference',
            asof_scenarios=ROOT/'contracts/pure-asof-v1/scenarios')
        def refused_input(inputs,pinned,key):
            try:
                migration.require_inputs(inputs,P3,pinned)
            except P3.Infrastructure as error:
                named=[k for k in migration.INPUT_IDENTITIES if ' '+k+' pinned=' in ' '+str(error).split(': ',1)[1]]
                P3.require(named==[key],'input refusal names exactly '+key+': '+str(error))
            else: raise AssertionError('migration accepted a changed '+key)
        identities=migration.require_inputs(contracts,P3)
        for key in identities:
            refused_input(contracts,dict(identities,**{key:'0'*64}),key)
        fewer=work/'asof-scenarios-one-removed';shutil.copytree(contracts.asof_scenarios,fewer)
        sorted(fewer.glob('*.json'))[-1].unlink()
        refused_input(SimpleNamespace(**dict(vars(contracts),asof_scenarios=fewer)),None,'asof-scenarios')
        print('SELF_OLD_NEW input_identities='+str(len(identities))+' in_tree_contracts=pinned'
              ' each_changed_input=refused_by_name one_scenario_removed=refused PASS',flush=True)
        binary=work/'echo-packets'
        binary.write_text('#!/bin/sh\nexec cat\n');binary.chmod(0o700)
        packets=[struct.pack('<BB14Q',0,1,i,*([0]*13)) for i in range(5)]
        expected=migration.CAPTURE_COUNTS
        parent_count=expected['original']-len(packets)+1
        serial=None
        for method in multiprocessing.get_all_start_methods():
            for jobs,enabled in ((1,True),(4,True),(4,False)):
                capture_path=work/(method+'-'+str(jobs)+'-'+str(enabled)+'.sqlite3')
                shutil.copyfile(path,capture_path)
                with sqlite3.connect(capture_path) as connection:
                    connection.execute("DELETE FROM coverage WHERE kind='original' AND key IN "
                        "(SELECT key FROM coverage WHERE kind='original' ORDER BY key LIMIT ?)",(len(packets),))
                with migration.Capture(capture_path,binary):
                    # A parent request makes the old >0 guard pass on the mutant.
                    migration.capture_probe((str(binary),packets[0]))
                    hashes=list(ordered_groups(migration.capture_probe,
                        ((str(binary),packet) for packet in packets[1:]),jobs,
                        mp_context=multiprocessing.get_context(method),capture_workers=enabled))
                if serial is None: serial=hashes
                PROTOCOL.equal(serial,hashes,'worker capture preserves complete execution/results')
                coverage=migration.inventory(capture_path)
                if enabled:
                    migration.capture_inventory(capture_path,profile,P3,True)
                    print('SELF_OLD_NEW_WORKERS start='+method+' jobs='+str(jobs)+
                        ' worker_requests=4 exact_original='+str(expected['original'])+' result_hashes=equal PASS',flush=True)
                else:
                    PROTOCOL.equal(dict(expected,original=parent_count),coverage,
                        'drop-worker control reached only the missing-worker state')
                    try:
                        migration.capture_inventory(capture_path,profile,P3,True)
                    except AssertionError as error:
                        P3.require('capture inventory mismatch' in str(error),'drop-worker intended assertion')
                        print('CONTROL-OLD-NEW-drop-worker-capture start='+method+
                            ' jobs=4 executed=4 parent_capture='+str(parent_count)+
                            ' expected='+str(expected['original'])+' actual='+str(coverage['original'])+' '+
                            'gate=OLD_NEW_CAPTURE_INVENTORY red=KILLED',flush=True)
                    else: raise AssertionError('drop-worker capture control survived')
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-remove-') as name:
        work = Path(name)
        remove_cleanup(work, build(work, os.environ.get('CC') or 'clang'))
    print('SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--step1', action='store_true')
    parser.add_argument('--step2', action='store_true')
    parser.add_argument('--compare', action='store_true')
    parser.add_argument('--rig-rebuild', action='store_true')
    parser.add_argument('--w-resume', action='store_true')
    parser.add_argument('--live', action='store_true')
    parser.add_argument('--live-limit', type=int)
    parser.add_argument('--live-all-windows', action='store_true')
    parser.add_argument('--life-context', action='store_true')
    parser.add_argument('--resource-foundation', action='store_true')
    parser.add_argument('--limit-diagnostic', action='store_true')
    parser.add_argument('--w-scale', action='store_true')
    parser.add_argument('--io-resources', action='store_true')
    parser.add_argument('--remove-cleanup', action='store_true')
    parser.add_argument('--concurrency', action='store_true')
    parser.add_argument('--append-diff', action='store_true')
    parser.add_argument('--random-append', action='store_true')
    parser.add_argument('--frontier-edits', action='store_true')
    parser.add_argument('--product-edits', action='store_true')
    parser.add_argument('--audit-coverage', action='store_true')
    parser.add_argument('--frontier-coverage', action='store_true')
    parser.add_argument('--contract-waits', action='store_true')
    parser.add_argument('--contract-accounting', action='store_true')
    parser.add_argument('--contract-filter')
    parser.add_argument('--random-histories', type=int, default=600)
    parser.add_argument('--old-new-append', action='store_true')
    parser.add_argument('--old-new-native', action='store_true')
    parser.add_argument('--old-new-all', action='store_true')
    parser.add_argument('--old-new-inventory-only', action='store_true')
    parser.add_argument('--old-new-control', action='store_true')
    parser.add_argument('--a-scale', action='store_true')
    parser.add_argument('--touching-scale', action='store_true')
    parser.add_argument('--mask-scale', action='store_true')
    parser.add_argument('--replay-audit', action='store_true')
    parser.add_argument('--sc-scale', action='store_true')
    parser.add_argument('--closure-scale', action='store_true')
    parser.add_argument('--failure-scale', action='store_true')
    parser.add_argument('--horizon-work', action='store_true')
    parser.add_argument('--horizon-scale', action='store_true')
    parser.add_argument('--loss-scale', action='store_true')
    parser.add_argument('--catalog-scale', action='store_true')
    parser.add_argument('--exit-scale', action='store_true')
    parser.add_argument('--rig-stream', action='store_true')
    parser.add_argument('--range-evidence', action='store_true')
    parser.add_argument('--sample-per-class', type=int)
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--b-access', action='store_true')
    parser.add_argument('--b-cost', action='store_true')
    parser.add_argument('--b-catalog-access', action='store_true')
    parser.add_argument('--all', action='store_true')
    parser.add_argument('--round', type=int, default=1)
    parser.add_argument('--seed', type=int, default=202612026)
    parser.add_argument('--generated', type=int, default=4096)
    parser.add_argument('--jobs', type=int, choices=(1, 4), default=4)
    parser.add_argument('--long', action='store_true')
    parser.add_argument('--self-test', action='store_true')
    for name in ('checkpoint-reference', 'checkpoint-scenarios', 'asof-reference', 'asof-answers', 'asof-scenarios'):
        parser.add_argument('--' + name, type=Path)
    args = parser.parse_args()
    started = time.monotonic()
    load = os.getloadavg()
    if args.old_new_inventory_only:
        # Diagnostic only: the --old-new-all capturing suites, then the exact
        # inventory gate. It skips the captured comparison and native supplement.
        if args.all or args.long:
            parser.error('--old-new-inventory-only is not a qualification mode')
        args.old_new_all=True
    selections=('old_new_control','old_new_native','old_new_all','b_catalog_access','b_cost','b_access','step1','step2',
        'compare','rig_rebuild','w_resume','live','life_context','resource_foundation','limit_diagnostic',
        'w_scale','io_resources','remove_cleanup','concurrency','append_diff','random_append','frontier_edits','product_edits',
        'audit_coverage','frontier_coverage','contract_waits','contract_accounting','old_new_append',
        'a_scale','touching_scale','mask_scale','replay_audit','sc_scale','closure_scale','failure_scale',
        'exit_scale','horizon_work','horizon_scale','loss_scale','catalog_scale','rig_stream','range_evidence','self_test')
    # No selection is the default unit mode (tests/unit_tests.list): self-test,
    # then step 1 without the git-history OLD_NEW baseline. Complete
    # qualification is --all (or --long); check step 31 adds --step1 OLD_NEW.
    default=not (args.all or args.long) and not any(getattr(args,name) for name in selections)
    full=args.all or args.long
    if default:
        if args.contract_filter is not None or args.controls:
            parser.error('the default unit mode takes no filter or controls')
        args.self_test=True
        print('MODE=default selections=self_test,step1_without_OLD_NEW',flush=True)
    if full:
        if args.contract_filter is not None:
            parser.error('complete qualification requires every contract alternative')
        if args.long and args.generated==4096: args.generated=65536
        for flag in ('old_new_all','b_catalog_access','b_cost','b_access','contract_waits','contract_accounting',
                     'frontier_edits','product_edits','controls','resource_foundation','limit_diagnostic',
                     'io_resources','concurrency','touching_scale','mask_scale','catalog_scale','replay_audit',
                     'closure_scale','failure_scale','exit_scale','horizon_scale','loss_scale','a_scale','self_test'):
            setattr(args,flag,True)
    if args.round != 1 or args.generated < 1 or args.random_histories < 1:
        parser.error('P6 requires round 1 and nonempty corpora')
    if args.old_new_all:
        if args.generated<4096 or args.random_histories<600 or args.sample_per_class is not None or args.live_limit is not None:
            parser.error('complete qualification requires generated>=4096, random>=600 and unsampled reference corpora')
        if args.long and args.generated<65536:
            parser.error('long qualification requires generated>=65536')
        args.live_all_windows=True
        for flag in ('step1','compare','rig_rebuild','w_resume','live','life_context','append_diff',
                     'rig_stream','range_evidence','frontier_coverage','audit_coverage','horizon_work'):
            setattr(args,flag,True)
    try:
        if args.old_new_all:
            # Before any build or suite: the frozen inventory names its inputs.
            from pipeline_p6 import migration
            migration.require_inputs(args,P3)
            migration.expected_inventory(args,P3)
        if args.self_test:
            self_test()
            if not full and not default: return 0
        with tempfile.TemporaryDirectory(prefix='pgwt-p6-') as name, ExitStack() as capture_stack:
            work = Path(name)
            binary = build(work, os.environ.get('CC') or 'clang')
            if default:
                import pipeline_build_hooks
                from types import SimpleNamespace
                pipeline_build_hooks.suite(work, 6, p6=SimpleNamespace(build=build))
            if args.remove_cleanup:
                remove_cleanup(work, binary)
            if args.concurrency:
                from pipeline_p6 import concurrency
                concurrency.suite(work, binary, os.environ.get('CC') or 'clang', build, controls=args.controls)
            if args.old_new_all or args.old_new_native or args.old_new_control:
                from pipeline_p6 import migration
            if args.old_new_control and not (args.old_new_all or args.old_new_native):
                migration.native_control(work,os.environ.get('CC') or 'clang',P3,build,ROOT)
            if args.old_new_native and not args.old_new_all:
                native_hash=migration.native_suite(work,os.environ.get('CC') or 'clang',P3,build,ROOT)
            if args.old_new_all:
                migration.expected_inventory(args,P3)
                capture=migration.Capture(work/'migration.sqlite3',binary)
                capture_stack.enter_context(capture)
                from pipeline_p6 import frontier
                frontier.extra_jobs(binary,args,P3)
            if args.b_catalog_access:
                b_catalog_access(work,binary,os.environ.get('CC') or 'clang')
            if args.b_cost:
                b_cost(work,binary)
            if args.b_access:
                b_access(work,binary,args,os.environ.get('CC') or 'clang')
            if args.contract_waits:
                from pipeline_p6 import contract_mutants
                contract_mutants.waits_suite(work, os.environ.get('CC') or 'clang', P2, P3, args.contract_filter)
            if args.contract_accounting:
                from pipeline_p6 import contract_mutants
                contract_mutants.accounting_suite(work, os.environ.get('CC') or 'clang', P3, args.contract_filter)
            product_outcomes=set()
            if args.append_diff or args.random_append or args.frontier_edits or args.product_edits:
                from pipeline_p6 import random_append
                binaries = {}
                if args.controls:
                    for defect, definition in (('B1', MUTANTS.EMPTY_MASK_WINDOW), ('B2', MUTANTS.VIRTUAL_EQUALITY),
                                               ('B3', MUTANTS.STALE_FRAGMENT_SUMMARY)):
                        source = (ROOT / 'src/core/pure_life.c').read_text()
                        if source.count(definition['before']) != 1:
                            raise P3.Infrastructure(definition['name'] + ' missing/ambiguous anchor')
                        directory = work / definition['name']
                        directory.mkdir()
                        path = directory / 'pure_life.c'
                        path.write_text(source.replace(definition['before'], definition['after']))
                        binaries[defect] = build(directory, os.environ.get('CC') or 'clang', life_source=path)
                    definition = MUTANTS.APPEND_FRAGMENT_LOOP
                    source = (ROOT / 'src/core/pure_life.c').read_text()
                    for before, after in definition['edits']:
                        if source.count(before) != 1:
                            raise P3.Infrastructure(definition['name'] + ' missing/ambiguous anchor')
                        source = source.replace(before, after)
                    directory = work / definition['name']
                    directory.mkdir()
                    path = directory / 'pure_life.c'
                    path.write_text(source)
                    work_mutant = build(directory, os.environ.get('CC') or 'clang', life_source=path)
                    definition = MUTANTS.LOST_ANCHOR
                    source = (ROOT / 'src/core/pure_life.c').read_text()
                    if source.count(definition['before']) != 1:
                        raise P3.Infrastructure('random range control missing/ambiguous anchor')
                    directory = work / 'random-range-control'
                    directory.mkdir()
                    path = directory / 'pure_life.c'
                    path.write_text(source.replace(definition['before'], definition['after']))
                    range_mutant = build(directory, os.environ.get('CC') or 'clang', life_source=path)
                def check_controls(jobs):
                    if args.controls:
                        random_append.defect_controls(work, jobs, binaries)
                        random_append.work_control(jobs, work_mutant)
                        random_append.range_control(jobs, range_mutant)
                    if args.frontier_edits or args.product_edits:
                        from pipeline_p6 import frontier
                        complete_jobs=frontier.extra_jobs(binary,args,P3)+jobs
                        compiler=os.environ.get('CC') or 'clang'
                        if args.frontier_edits:
                            frontier.suite(work,complete_jobs,compiler,build,clean_binary=binary,p3=P3,p2=P2)
                        if args.product_edits:
                            from pipeline_p6 import product_edits
                            directory=work/'product-extra';directory.mkdir()
                            product_outcomes.update(product_edits.semantic_suite(directory,complete_jobs,compiler,build))
                            product_outcomes.update(product_edits.resource_suite(directory,binary,compiler,build))
                control = check_controls if args.controls or args.frontier_edits or args.product_edits else None
                random_append.suite(work, binary, args, P3, count=args.random_histories, controls=control)
            if args.horizon_work:
                from pipeline_p6 import qualification_shapes
                qualification_shapes.horizon_audit(work, binary, args, P3, build)
            if args.horizon_scale:
                batch_scale(binary, args)
            if args.loss_scale:
                batch_scale(binary, args, loss=True)
            if args.catalog_scale:
                from pipeline_p6 import catalog_scale
                catalog_scale.suite(work,binary,os.environ.get('CC') or 'clang',build,args.controls)
            if args.replay_audit:
                replay_audit(work, binary, os.environ.get('CC') or 'clang', args.controls)
            if args.limit_diagnostic:
                limit_diagnostic(binary)
            if args.range_evidence:
                changed = None
                if args.controls:
                    definition = MUTANTS.LOST_ANCHOR
                    source = (ROOT / 'src/core/pure_life.c').read_text()
                    if source.count(definition['before']) != 1:
                        raise P3.Infrastructure('anchor mutant edit missing/ambiguous')
                    directory = work / 'anchor-mutant'
                    directory.mkdir()
                    path = directory / 'pure_life.c'
                    path.write_text(source.replace(definition['before'], definition['after']))
                    changed = build(directory, os.environ.get('CC') or 'clang', life_source=path)
                rig = module(ROOT / 'tests/pipeline_p6/rig.py', 'p6_rig')
                rig.range_evidence_suite(work, binary, args, P3, changed)
            if args.step1 or default:
                step1(work, binary, args.seed, args.generated, args.jobs, old_new=not default)
            if args.step2:
                step2(work, binary, os.environ.get('CC') or 'clang', args.controls)
            if args.resource_foundation:
                resource_foundation(binary)
            if args.w_scale:
                waits_scale(work, binary, os.environ.get('CC') or 'clang', args.controls)
            if args.io_resources:
                completed = subprocess.run([str(binary), '--p6-io-resources'], cwd=work, timeout=600)
                if completed.returncode:
                    raise P3.Infrastructure('I/O resource driver exited ' + str(completed.returncode))
                completed = subprocess.run([str(binary), '--p6-io-retry'], cwd=work, timeout=1800)
                if completed.returncode:
                    raise P3.Infrastructure('Persistent I/O retry driver exited ' + str(completed.returncode))
            if args.compare:
                rig = module(ROOT / 'tests/pipeline_p6/rig.py', 'p6_rig')
                rig.comparison_suite(work, binary, args)
            if args.rig_rebuild:
                rig = module(ROOT / 'tests/pipeline_p6/rig.py', 'p6_rig')
                rig.rebuild_suite(work, binary, args)
            if args.rig_stream:
                rig = module(ROOT / 'tests/pipeline_p6/rig.py', 'p6_rig')
                rig.stream_suite(work, binary, args, P3)
            if args.w_resume:
                rig = module(ROOT / 'tests/pipeline_p6/rig.py', 'p6_rig')
                rig.w_resume_suite(work, binary, args)
            if args.live:
                rig = module(ROOT / 'tests/pipeline_p6/rig.py', 'p6_rig')
                rig.live_suite(work, binary, args)
            if args.life_context:
                rig = module(ROOT / 'tests/pipeline_p6/rig.py', 'p6_rig')
                rig.life_context_suite(work, binary, args)
            if args.a_scale:
                a_append_scale(work, binary, os.environ.get('CC') or 'clang', args.controls)
            if args.touching_scale:
                indexed_scale(work, binary, os.environ.get('CC') or 'clang', args.controls, args)
            if args.mask_scale:
                indexed_scale(work, binary, os.environ.get('CC') or 'clang', args.controls, args, masks=True)
            if args.sc_scale:
                a_append_scale(work, binary, os.environ.get('CC') or 'clang', args.controls, context=True)
            if args.closure_scale:
                closure_scale(work,binary,os.environ.get('CC') or 'clang',args.controls)
            if args.failure_scale:
                failure_scale(work,binary,os.environ.get('CC') or 'clang',args.controls)
            if args.exit_scale:
                exit_scale(work,binary,os.environ.get('CC') or 'clang',args.controls)
            if args.old_new_append:
                append_migration(work,binary,args)
            if args.append_diff:
                rig = module(ROOT / 'tests/pipeline_p6/rig.py', 'p6_rig')
                rig.append_suite(work, binary, args, P3)
                if args.controls:
                    append_controls(work, os.environ.get('CC') or 'clang', args)
            if args.product_edits:
                product_outcomes.update(existing_product_edits(work,binary,os.environ.get('CC') or 'clang',args))
                P3.require(len(product_outcomes)==19,'product inventory must contain nineteen distinct faults')
                print('PRODUCT_INVENTORY '+json.dumps(sorted(product_outcomes)),flush=True)
                print('PRODUCT_MUTANTS killed=19 survived=0 invalid=0',flush=True)
            if args.frontier_coverage:
                from pipeline_p6 import frontier_coverage
                frontier_coverage.suite(work,binary,args,P3)
            if args.audit_coverage:
                from pipeline_p6 import audited_coverage
                audited_coverage.suite(work,binary,args,P3)
            if args.old_new_inventory_only:
                capture_stack.close()
                migration.require_inputs(args,P3)
                coverage=migration.capture_inventory(capture.path,args,P3,True)
                print('OLD_NEW_CAPTURE_INVENTORY '+json.dumps(coverage,sort_keys=True)+
                      ' scope=inventory_only comparison=not_run',flush=True)
            elif args.old_new_all:
                capture_stack.close()
                count,input_hash,result_hash=migration.captured_suite(work,capture.path,args,P3,ordered_groups,ROOT,complete=True)
                native_hash=migration.native_suite(work,os.environ.get('CC') or 'clang',P3,build,ROOT)
                combined=hashlib.sha256((native_hash+input_hash+result_hash).encode()).hexdigest()
                print('OLD_NEW union=ALL differences=0 captured='+str(count)+' native_states=52 hash='+combined,flush=True)
            if full:
                print('RIG classes=25 fixed=19 candidate=REAL_WA differences=0',flush=True)
                print('RESOURCE PASS allocations_callbacks_all_IO_phases_exact_limits_cleanup',flush=True)
                print('SCALE_COUNTERS PASS complete_append_range_live_B_replay_audit_shapes',flush=True)
                print('RANGE_EQUIVALENCE PASS full_and_indexed_against_complete_batch_and_independent_geometry',flush=True)
                print('FULL_QUALIFICATION PASS round=1 mode='+('long' if args.long else 'all')+
                    ' generated='+str(args.generated)+' jobs='+str(args.jobs)+' hash='+combined,flush=True)
    except (AssertionError, PROTOCOL.Difference) as error:
        print('FAIL: ' + str(error), flush=True)
        return 1
    except (OSError, ValueError, P3.Infrastructure, subprocess.TimeoutExpired) as error:
        print('INFRASTRUCTURE: ' + str(error), flush=True)
        return 2
    except Exception as error:
        print('INFRASTRUCTURE: ' + type(error).__name__ + ': ' + str(error), flush=True)
        return 2
    finally:
        print(f'TIMING elapsed_seconds={time.monotonic()-started:.3f} load_start={load} load_end={os.getloadavg()}', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
