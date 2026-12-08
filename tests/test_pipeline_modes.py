#!/usr/bin/env python3
"""Exercise the production check-step assertion and mode dispatch in scratch."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]


def main():
    source = (ROOT / 'scripts/check.sh').read_text()
    begin = '# BEGIN pipeline qualification assertion\n'
    end = '# END pipeline qualification assertion\n'
    assert source.count(begin) == source.count(end) == 1
    helper = source.split(begin)[1].split(end)[0]
    with tempfile.TemporaryDirectory(prefix='pgwt-pipeline-modes-') as tmp:
        scratch = Path(tmp)
        runner = scratch / 'runner.py'
        original = (ROOT / 'tests/test_pipeline_p1.py').read_text()
        original = original.replace('from pipeline_modes import ',
                                    'sys.path.insert(0, ' + repr(str(ROOT / 'tests')) + ')\nfrom pipeline_modes import ', 1)
        original = original.replace('ROOT = Path(__file__).resolve().parents[1]', 'ROOT = Path(' + repr(str(ROOT)) + ')', 1)
        # Cheap positive/missing/wrong-count/process-failure checks exercise the
        # same guard without repeating any product or mutation qualification.
        guard = scratch / 'guard.sh'
        guard.write_text('set -uo pipefail\n' + helper +
                         '\npipeline_qualification 14/14 "$@"\n')
        for label, marker, status, wanted in (
                ('complete', 'MODE=all MUTANTS=14/14 SELF_TEST=PASS', 0, 0),
                ('missing', 'ELAPSED seconds=1', 0, 1),
                ('incomplete', 'MODE=all MUTANTS=13/14 SELF_TEST=PASS', 0, 1),
                ('child-failure', 'MODE=all MUTANTS=14/14 SELF_TEST=PASS', 2, 2)):
            proc = subprocess.run(['bash', str(guard), sys.executable, '-B', '-c',
                                   f'print({marker!r}); raise SystemExit({status})'],
                                  capture_output=True, text=True, cwd=ROOT, timeout=1800)
            assert proc.returncode == wanted, proc.stdout + proc.stderr
            print(f'QUALIFICATION_GUARD {label} exit={proc.returncode} PASS', flush=True)
        # Real product checks still execute; only qualification dispatch is broken.
        bypass = original.replace('    args = parser.parse_args(argv)',
                                  '    args = parser.parse_args(argv)\n    args.all = False', 1)
        assert bypass != original
        runner.write_text(bypass)
        step = source.split('check_slow_26() {\n', 1)[1].split('\n}', 1)[0]
        assert '--all --seed 202612021 --generated 4096' in step and '--self-test' not in step
        step = step.replace('tests/test_pipeline_p1.py', '"' + str(runner) + '"')
        # Use the exact registered step and guard in isolation, as step 25 does.
        script = scratch / 'check.sh'
        script.write_text('set -uo pipefail\nfail=0\n'
                          'run() { if ! "$@"; then fail=1; fi; }\n'
                          'core_cflags="${CFLAGS:-} -fsanitize=address,undefined -fno-omit-frame-pointer"\n' +
                          helper + '\n' + step + '\nexit "$fail"\n')
        proc = subprocess.run(['bash', str(script)], capture_output=True, text=True, cwd=ROOT, timeout=1800)
        assert proc.returncode == 1 and 'MODE=unit MUTANTS=NOT_RUN SELF_TEST=NOT_RUN' in proc.stdout, proc.stdout + proc.stderr
        assert 'FAIL: pipeline qualification final line:' in proc.stdout, proc.stdout
        print('BYPASS --all=unit step=26 exit=1 PASS', flush=True)
        print(proc.stdout.splitlines()[-1], flush=True)
        # Skip one moved clean witness only in unit mode in the actual dispatcher.
        skipped = original.replace('    for name, check in stages:\n        invoke(name, check)',
                                   "    for name, check in stages:\n        if not all_mode and name == 'witnesses':\n            continue\n        invoke(name, check)", 1)
        assert skipped != original
        runner.write_text(skipped)
        proc = subprocess.run([sys.executable, '-B', str(runner), '--test-mode-completeness'],
                              capture_output=True, text=True, cwd=ROOT, timeout=1800)
        assert proc.returncode == 1 and 'MODE_COMPLETENESS mode=unit' in proc.stdout, proc.stdout + proc.stderr
        print('BYPASS unit skips moved witnesses runner_completeness exit=1 PASS', flush=True)
        print(proc.stdout.strip(), flush=True)
        # Every production runner probes its own real dispatch in both modes.
        for n in range(1, 6):
            proc = subprocess.run([sys.executable, '-B', str(ROOT / f'tests/test_pipeline_p{n}.py'),
                                   '--test-mode-completeness'], capture_output=True, text=True, cwd=ROOT, timeout=1800)
            assert proc.returncode == 0 and 'MODE_COMPLETENESS unit=all' in proc.stdout, proc.stdout + proc.stderr
            print(f'P{n} ' + next(line for line in proc.stdout.splitlines() if line.startswith('MODE_COMPLETENESS')), flush=True)
    print('PIPELINE mode tripwires PASS', flush=True)


if __name__ == '__main__':
    main()
