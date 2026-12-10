"""Released-cache regression and controls, using the ordinary P6 builder."""
from pathlib import Path
import resource
import subprocess


def cell(binary, work, count, label, *, red=False, nofile=None, inflate=False):
    def descriptor_limit():
        _, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
        resource.setrlimit(resource.RLIMIT_NOFILE, (nofile, hard))

    result = subprocess.run(
        [str(binary), '--p6-concurrency-inflate' if inflate else '--p6-concurrency', str(count)], cwd=work,
        capture_output=True, text=True, timeout=3600,
        preexec_fn=descriptor_limit if nofile is not None else None)
    if result.stderr:
        raise RuntimeError(label + ' execution diagnostic: ' + result.stderr[-2000:])
    lines = result.stdout.splitlines()
    if len(lines) != 1 or not lines[0].startswith('CONCURRENCY '):
        raise RuntimeError(label + ' invalid execution: ' + result.stdout[-2000:] + result.stderr[-2000:])
    fields = dict(part.split('=', 1) for part in lines[0].split() if '=' in part)
    if fields['used'] != '0':
        raise AssertionError(label + ' cleanup: ' + lines[0])
    if red:
        # A build/crash/hot-file/setup failure cannot kill the control. Require
        # the same production resource assertion after successful serial work.
        if (result.returncode != 1 or fields['rc'] != '0' or
                fields['serial'] != str(count) or int(fields['built']) < 2 or
                fields['assertion'] not in ('CHARGED_BYTES', 'CACHE_BYTES', 'OPEN_DESCRIPTORS')):
            raise AssertionError(label + ' did not fail the intended resource gate: ' + lines[0])
        if inflate and (fields['assertion'] != 'CHARGED_BYTES' or fields['inflated_charge'] != '1048576'):
            raise AssertionError('inflated charge did not reach CHARGED_BYTES: ' + lines[0])
        if label == 'skip-release' and fields['reached'] != 'true':
            raise AssertionError('skip-release edit was not reached')
    elif result.returncode or 'CONCURRENCY PASS ' not in lines[0] or fields['checked'] != str(2 * count):
        raise AssertionError(label + ' failed: ' + lines[0] + result.stderr[-2000:])
    print(label + (' RLIMIT_NOFILE=' + str(nofile) if nofile is not None else '') + ' ' + lines[0], flush=True)


def suite(work, binary, compiler, build, *, controls=False):
    print('CONCURRENCY_COMPILER ' + compiler, flush=True)
    for count in (256, 1024):
        cell(binary, work, count, 'released')
    cell(binary, work, 1024, 'released', nofile=256)
    if not controls:
        return
    cell(binary, work, 256, 'inflated-charge', red=True, inflate=True)
    root = Path(__file__).resolve().parents[2]
    source = subprocess.run(
        ['git', 'show', '6e84a30a:src/core/pure_life.c'], cwd=root,
        capture_output=True, text=True, check=True).stdout
    before = 'int released = file_release(call->files);'
    if source.count(before) != 1:
        raise RuntimeError('skip-release anchor missing or ambiguous')
    variants = {
        'pre-fix-8b46ebb8': subprocess.run(
            ['git', 'show', 'c1bc9210:src/core/pure_life.c'], cwd=root,
            capture_output=True, text=True, check=True).stdout,
        'skip-release': source.replace(
            before, 'pgwt_a_mutant_reached();file_unlink(call->files);int released = 0;'),
    }
    for label, changed in variants.items():
        directory = work / label
        directory.mkdir()
        path = directory / 'pure_life.c'
        path.write_text(changed)
        mutant = build(directory, compiler, life_source=path)
        cell(mutant, directory, 256, label, red=True)


def main():
    # Standalone entry keeps the two-compiler matrix serial and limits native
    # execution to one process. All artifacts live outside the checkout.
    import sys
    import tempfile
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import test_pipeline_p6 as p6
    with tempfile.TemporaryDirectory(prefix='pgwt-p6-concurrency-') as name:
        for label, compiler in (('clang', 'clang'), ('gcc16', '/opt/homebrew/bin/gcc-16')):
            work = Path(name) / label
            work.mkdir()
            binary = p6.build(work, compiler)
            suite(work, binary, compiler, p6.build, controls=True)
    print('CONCURRENCY_MATRIX PASS compilers=clang,gcc16', flush=True)


if __name__ == '__main__':
    main()
