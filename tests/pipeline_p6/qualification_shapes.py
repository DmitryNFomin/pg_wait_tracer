"""Reduced qualification witnesses for unfinished scale shapes."""
import json
import tempfile
import os
from pipeline_p6 import mutants
from pathlib import Path
from pipeline_p0.oracle import Frozen, References
from pipeline_p0.protocol import equal
from pipeline_p6 import rig, cases, random_append, audited_coverage as coverage


@rig.isolated_references
def horizon_audit(work, binary, args, p3, build):
    root = Path(__file__).resolve().parents[2]
    frozen = Frozen(root, args)
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-horizon-oracle-') as name:
        refs = References(frozen.copy_tree(Path(name)/'expected', readonly=True))
        records = [coverage.store(1, 1)] + [coverage.failure(3, 10+i*2, i+2) for i in range(101)]
        actual = coverage.fixture('horizon-only-long-prefix', records, [209, 211], 212)
        removal = coverage.removed(actual, lambda r: r['kind'] == 60, 'horizon-without-drivers')
        for fixture in (removal, actual):
            refs.clear()
            key, models = random_append.regression_models(refs, fixture)
            windows, packet = random_append.packet_for(key, models, 1 << 40)
            answer = random_append.execute(binary, packet)
            measured, full = random_append.check_history(p3, refs, key, models, windows,
                                                        answer, 1 << 40, fixture['id'])
            cases.append_work_assertion(measured)
            cases.full_replay_assertion(full)
            if fixture is removal:
                cases.full_audit_assertion(full)
                equal('READY', answer['steps'][0]['route'], 'removed O1 horizon driver is an empty move')
                print('HORIZON_INPUT_REMOVAL PASS horizon_driver=gone complete_independent_and_B=equal replay_and_audit_work=bounded', flush=True)
            else:
                equal('O1_only_old_h', answer['steps'][0]['route_reason'], 'real O1-only horizon dependency uses B')
                for step in answer['steps']:
                    N = len(records)
                    M = N + 1
                    Z = len(step['actual'])
                    bound = 256*M*cases.logarithm(M+1)+16*Z
                    b_work = sum(step['rebuild_work'])
                    equal(True, 0 < b_work <= bound, 'horizon B includes exact raw merge work')
                    print('HORIZON_B_WORK work=' + str(b_work) + ' bound=' + str(bound) +
                          ' raw_visits=' + str(step['rebuild_work'][6]), flush=True)
                print('HORIZON_NUMERICS PASS records=' + str(len(records)) + ' complete_independent_W_A_F_B=equal', flush=True)
                print('HORIZON_REPLAY_WORK PASS bound=3Z+8P+64', flush=True)
                for sample in full:
                    print('HORIZON_AUDIT_SAMPLE ' + json.dumps(dict(sample, work=sum(sample['audit']),
                        bound=3*sum(sample['Z'])+8*sum(sample['P'])+64), sort_keys=True), flush=True)
                frozen.verify_unchanged()
                cases.full_audit_assertion(full)
                print('HORIZON_AUDIT_WORK PASS bound=3Z+8P+64', flush=True)
        frozen.verify_unchanged()

        if args.controls:
            definition = mutants.RAW_AUDIT_RESCAN
            source = (root/'src/core/pure_life.c').read_text()
            equal(1, source.count(definition['before']), 'raw audit control unique anchor')
            directory = work/definition['name']
            directory.mkdir()
            path = directory/'pure_life.c'
            path.write_text(source.replace(definition['before'], definition['after']))
            mutant = build(directory, os.environ.get('CC') or 'clang', life_source=path)
            altered = random_append.execute(mutant, packet)
            _, changed = random_append.check_history(p3, refs, key, models, windows,
                                                     altered, 1 << 40, fixture['id'])
            for left, right in zip(answer['steps'], altered['steps']):
                for field in ('before', 'trusted_again', 'actual', 'batch', 'accounting',
                              'comparison', 'cumulative', 'cumulative_segments',
                              'trailing', 'trailing_segments', 'range_keys'):
                    if field in left:
                        equal(left[field], right[field], 'raw rescan complete objects ' + field)
            for sample in changed:
                print('HORIZON_RESCAN_SAMPLE work=' + str(sum(sample['audit'])) +
                      ' bound=' + str(3*sum(sample['Z'])+8*sum(sample['P'])+64), flush=True)
            print(mutants.counter_decision(definition['name'], changed,
                cases.full_audit_assertion, 'FULL_AUDIT', executed=True,
                reached=all(s['audit'][6] >= len(records) for s in changed),
                numerical_equal=True, expected_witness=fixture['id'], actual_witness=fixture['id']) +
                ' complete_independent_and_B=equal', flush=True)
            frozen.verify_unchanged()
