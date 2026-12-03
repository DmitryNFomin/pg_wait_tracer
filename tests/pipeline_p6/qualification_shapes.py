"""Reduced qualification witnesses for unfinished scale shapes."""
import json
import tempfile
from pathlib import Path
from pipeline_p0.oracle import Frozen, References
from pipeline_p0.protocol import equal
from pipeline_p6 import rig, cases, random_append, audited_coverage as coverage


@rig.isolated_references
def horizon_audit(work, binary, args, p3):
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
                print('HORIZON_NUMERICS PASS records=' + str(len(records)) + ' complete_independent_W_A_F_B=equal', flush=True)
                print('HORIZON_REPLAY_WORK PASS bound=3Z+8P+64', flush=True)
                for sample in full:
                    print('HORIZON_AUDIT_SAMPLE ' + json.dumps(dict(sample, work=sum(sample['audit']),
                        bound=3*sum(sample['Z'])+8*sum(sample['P'])+64), sort_keys=True), flush=True)
                frozen.verify_unchanged()
                cases.full_audit_assertion(full)
                print('HORIZON_AUDIT_WORK PASS bound=3Z+8P+64', flush=True)
        frozen.verify_unchanged()
