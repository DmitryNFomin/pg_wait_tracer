"""Shared product-manifest verification and strict qualification reporting."""
import subprocess
import sys


def verify_modes(stages, dispatch):
    """Probe the real dispatch with spies, before running expensive checks.

    This checks wiring, not product answers: a unit-only omission must fail even
    if the remaining product checks pass. No mutants or self-test controls run.
    """
    expected = [name for name, _ in stages]
    assert expected and len(expected) == len(set(expected)), 'duplicate/empty product manifest'
    for all_mode in (False, True):
        seen = []
        dispatch(stages, all_mode, lambda name, check: seen.append(name))
        assert seen == expected, f'MODE_COMPLETENESS mode={"all" if all_mode else "unit"} expected={expected} actual={seen}'
    print('MODE_COMPLETENESS unit=all product_stages=' + ','.join(expected) + ' PASS', flush=True)


def execute_products(stages, all_mode, dispatch):
    verify_modes(stages, dispatch)
    completed = []
    def invoke(name, check):
        check()
        completed.append(name)
    dispatch(stages, all_mode, invoke)
    assert completed == [name for name, _ in stages], 'MODE_COMPLETENESS incomplete product execution'
    print('PRODUCT_STAGES ' + ','.join(completed) + ' PASS', flush=True)


def finish_mode(all_mode, killed=0, total=0):
    if all_mode:
        assert total > 0 and killed == total, 'incomplete mutation qualification'
        print(f'MODE=all MUTANTS={killed}/{total} SELF_TEST=PASS', flush=True)
    else:
        print('MODE=unit MUTANTS=NOT_RUN SELF_TEST=NOT_RUN', flush=True)


def shard_result(flag, command, root):
    # Hang detector only, not a budget: a loaded host may take much longer.
    proc = subprocess.run(command, capture_output=True, text=True, cwd=root, timeout=1800)
    return flag, proc


def collect_shard(future):
    flag, proc = future.result()
    print('SHARD ' + flag + ' BEGIN', flush=True)
    print(proc.stdout, end='', flush=True)
    if proc.stderr:
        sys.stderr.write(proc.stderr)
    if proc.returncode == 1:
        raise AssertionError('SHARD ' + flag + ' exit=1')
    if proc.returncode:
        raise RuntimeError('SHARD ' + flag + ' exit=' + str(proc.returncode))
    print('SHARD ' + flag + ' exit=0 PASS', flush=True)
    return proc.stdout


def mutation_count(output, expected):
    """Count reached kill decisions, rather than trusting a summary constant."""
    names = [line.split()[0] for line in output.splitlines() if ' KILLED witness=' in line]
    assert len(names) == len(set(names)) == expected, f'incomplete mutant shard: {len(names)}/{expected}'
    return len(names)
