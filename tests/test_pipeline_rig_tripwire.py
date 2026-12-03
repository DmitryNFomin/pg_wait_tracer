#!/usr/bin/env python3
"""Exercise the exact always-run step-25 block in a scratch check script."""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BEGIN = '# BEGIN pipeline rig tripwire\n'
END = '# END pipeline rig tripwire\n'
NOTICE = 'STEP 25 pipeline rig NOT REGISTERED: contracts/pure-asof-v1 not on master'


def main():
    source = (ROOT / 'scripts/check.sh').read_text()
    assert source.count(BEGIN) == source.count(END) == 1, 'tripwire block missing/duplicated'
    block = source.split(BEGIN)[1].split(END)[0]
    assert '\nrun check_slow_25\n' in block, 'step 25 must execute unconditionally'
    assert '\nslow_step ' not in block, 'step 25 must run even with no changed paths'
    with tempfile.TemporaryDirectory(prefix='pgwt-rig-tripwire-') as temporary:
        root = Path(temporary)
        (root / 'scripts').mkdir()
        script = root / 'scripts/check.sh'
        script.write_text('set -uo pipefail\ncd "$(dirname "$0")/.."\n'
                          'fail=0\nstep() { :; }\n'
                          'run() { if ! "$@"; then fail=1; fi; }\n' + block + '\nexit "$fail"\n')
        contract = root / 'contracts/pure-asof-v1'
        for present in (False, True):
            if present:
                contract.mkdir(parents=True)
            proc = subprocess.run(['bash', str(script), '--fast'], capture_output=True, text=True)
            wanted = 1 if present else 0
            assert proc.returncode == wanted and not proc.stderr, proc
            if present:
                assert 'STEP 25' in proc.stdout and 'rig must now be registered' in proc.stdout, proc.stdout
                assert NOTICE not in proc.stdout, proc.stdout
            else:
                assert proc.stdout == NOTICE + '\n', proc.stdout
            print(f'TRIPWIRE contract={"present" if present else "absent"} exit={proc.returncode}: {proc.stdout.strip()}')
    print('STEP 25 tripwire self-test PASS')


if __name__ == '__main__':
    main()
