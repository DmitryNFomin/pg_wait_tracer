#!/usr/bin/env python3
"""Exercise step 25's exact invocation, mode guard and mandatory cohorts."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BEGIN = '# BEGIN pipeline rig registration\n'
END = '# END pipeline rig registration\n'


def main():
    source = (ROOT / 'scripts/check.sh').read_text()
    assert source.count(BEGIN) == source.count(END) == 1, 'rig registration missing/duplicated'
    block = source.split(BEGIN)[1].split(END)[0]
    invocation = 'run pipeline_qualification 24/24 python3 -B tests/test_pipeline_p0.py --all --seed 202612020 --jobs 8'
    assert block.count(invocation) == 1, 'full r4 rig invocation missing/changed'
    assert block.count(' check_slow_25\n') == 1, 'step 25 scheduler registration missing'
    assert not any(flag in block for flag in ('--section', '--sample', '--separation-sample')), 'partial rig registered'
    for dependency in ('tests/pipeline_p0/*', 'src/core/*', 'contracts/pure-stream-v1/*',
                       'contracts/pure-waits-v1/*', 'contracts/pure-accounting-v1/*',
                       'contracts/pure-checkpoint-v1/*', 'contracts/pure-asof-v1/*',
                       'scripts/check.sh', 'tests/unit_tests.list'):
        assert dependency in block, 'missing rig dependency: ' + dependency
    entries = [line.strip() for line in (ROOT / 'tests/unit_tests.list').read_text().splitlines() if not line.startswith('#')]
    assert entries.count('test_pipeline_p0.py') == 1, 'rig unit registration missing/duplicated'
    helper = source.split('# BEGIN pipeline qualification assertion\n')[1].split('# END pipeline qualification assertion\n')[0]
    with tempfile.TemporaryDirectory(prefix='pgwt-rig-registration-') as name:
        scratch = Path(name)
        runner = scratch / 'rig.py'
        runner.write_text('import sys\n'
                          'assert sys.argv[1:] == ["--all", "--seed", "202612020", "--jobs", "8"]\n'
                          'print("MODE=all MUTANTS=24/24 SELF_TEST=PASS")\n')
        script = scratch / 'step.sh'
        stubbed = block.replace('tests/test_pipeline_p0.py', '"' + str(runner) + '"')
        script.write_text('set -uo pipefail\nfail=0\n'
                          'run() { if ! "$@"; then fail=1; fi; }\n'
                          'slow_step() { "$3"; }\n' + helper + '\n' + stubbed + '\nexit "$fail"\n')
        proc = subprocess.run(['bash', str(script)], capture_output=True, text=True, cwd=ROOT, timeout=1800)
        assert proc.returncode == 0 and proc.stdout.strip() == 'MODE=all MUTANTS=24/24 SELF_TEST=PASS', proc
        # The exact step must reject a runner that quietly switches to unit.
        runner.write_text('print("MODE=unit MUTANTS=NOT_RUN SELF_TEST=NOT_RUN")\n')
        proc = subprocess.run(['bash', str(script)], capture_output=True, text=True, cwd=ROOT, timeout=1800)
        assert proc.returncode == 1 and 'FAIL: pipeline qualification final line:' in proc.stdout, proc
    # These probes exercise the actual dispatcher and actual cohort builder.
    for flag, marker in (('--test-mode-completeness', 'MODE_COMPLETENESS unit=all'),
                         ('--test-cohort-inventory', 'COHORT_INVENTORY classes=25 histories=3086 streams=2094 PASS')):
        proc = subprocess.run([sys.executable, '-B', str(ROOT / 'tests/test_pipeline_p0.py'), flag],
                              capture_output=True, text=True, cwd=ROOT / 'tests', timeout=1800)
        assert proc.returncode == 0 and marker in proc.stdout, proc.stdout + proc.stderr
    print('STEP 25 registration PASS invocation=full mode_assertion=PASS cohorts=25 histories=3086 streams=2094')


if __name__ == '__main__':
    main()
