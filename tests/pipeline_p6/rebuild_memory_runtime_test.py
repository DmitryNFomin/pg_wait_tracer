#!/usr/bin/env python3
"""Standalone U1R assertions and scratch-only defect controls; use check-lock.sh."""
import contextlib
import io
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
import rebuild_memory as memory

HERE = Path(__file__).resolve().parent
RUNTIME = HERE / 'rebuild_memory_runtime.c'
DRIVER = HERE / 'rebuild_memory_runtime_test.c'


def require(ok, name):
    if not ok:
        raise AssertionError(name)


def patch(text, old, new):
    require(text.count(old) == 1, 'control_anchor_' + old)
    return text.replace(old, new)


def unit_build(work, source, flags):
    runtime = work / 'runtime.c'
    runtime.write_text(source)
    binary = work / 'unit'
    command = shlex.split(os.environ.get('CC') or 'clang') + [
        '-std=c11', '-O2', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic',
        '-DP6_RUNTIME_UNIT', '-DP6_RUNTIME_SOURCE="' + str(runtime) + '"',
        '-I' + str(memory.CORE), '-I' + str(HERE), *flags, str(DRIVER), '-o', str(binary)]
    subprocess.run(command, check=True, timeout=300)
    return binary


def execute(binary, *args):
    return subprocess.run([str(binary), *map(str, args)], capture_output=True, text=True, timeout=120)


def unit_controls(work, flags):
    source = RUNTIME.read_text()
    binary = unit_build(work, source, flags)
    for case in ('slots', 'retire', 'inventory'):
        completed = execute(binary, case)
        require(completed.returncode == 0 and completed.stdout.endswith('UNIT_GREEN\n'), 'unit_' + case)
    overflow = execute(binary, 'overflow')
    require(overflow.returncode < 0 and 'MEMORY_SEAM_ERROR' in overflow.stderr, 'concurrent_overflow_guard')
    print('GREEN concurrent_capacity_overflow fails_loudly=MEMORY_SEAM_ERROR', flush=True)
    consumed = patch(source, 'static uint64_t external_id, rebuild_id;',
                     'static uint64_t external_id, rebuild_id; static unsigned lifetime_external_count;')
    consumed = patch(consumed,
                     'for (unsigned i=0;i<EXTERNAL_SORTS;++i) if (!external[i].handle) return &external[i];',
                     'if (lifetime_external_count<EXTERNAL_SORTS) return &external[lifetime_external_count];')
    consumed = patch(consumed, '*s=(external_sort){handle,',
                     '++lifetime_external_count;*s=(external_sort){handle,')
    binary = unit_build(work, consumed, flags)
    completed = execute(binary, 'slots')
    require(completed.returncode == 1 and completed.stderr.strip() == 'ASSERT free_slot_reuse',
            'free_slot_control_not_named_assertion: ' + completed.stderr)
    print('RED free_slot_reuse built=yes reached=17th_open ASSERT free_slot_reuse exit=1', flush=True)
    controls = (
        ('repeated_address_retirement', 'slots',
         'active ? rebuild_id:0,0,depth', 'active ? rebuild_id:0,1,depth'),
        ('unfinished_close_retirement', 'retire',
         'if (external[i].handle==p)', 'if (external[i].handle==p && n==0)'),
        ('interleaved_exact_inventory', 'inventory',
         'if (active && s->rebuild_id==rebuild_id) ++external_completed;',
         'if (active && s->rebuild_id==rebuild_id) ++external_completed; ++sort_count;'),
        ('consecutive_rebuild_inventory', 'inventory',
         'phase_count=depth=sort_count=0;', 'phase_count=depth=0;'),
    )
    for name, case, old, new in controls:
        binary = unit_build(work, patch(source, old, new), flags)
        completed = execute(binary, case)
        require(completed.returncode == 1 and completed.stderr.strip() == 'ASSERT ' + name,
                'control_not_named_assertion_' + name + ': ' + completed.stderr)
        print(f'RED {name} built=yes reached=yes ASSERT {name} exit=1', flush=True)
    binary = unit_build(work, source, flags)
    for case, names in (('slots', ('free_slot_reuse', 'repeated_address_retirement')),
                        ('retire', ('unfinished_close_retirement',)),
                        ('inventory', ('interleaved_exact_inventory', 'consecutive_rebuild_inventory'))):
        require(execute(binary, case).returncode == 0, 'restored_' + case)
        for name in names:
            print('GREEN ' + name, flush=True)


ADDED_PRODUCT = r'''
#include <stdint.h>
#include <string.h>
int p6_added_product(unsigned allocate, const char *scratch)
{
    PGWT_REBUILD_PHASE("added_product",73,1);
    if (allocate) {
        void *(*volatile direct)(size_t)=malloc;
        void *p=direct(17);
        if (!p) return -1;
        memset(p,73,17);free(p);
    }
    char path[4096];
    int n=snprintf(path,sizeof(path),"%s/added-XXXXXX",scratch);
    if (n<0 || (size_t)n>=sizeof(path)) return -1;
    int fd=mkstemp(path);
    if (fd<0) return -1;
    FILE *f=fdopen(fd,"wb");
    if (!f) return -1;
    char bytes[262144]={0};
    size_t written=fwrite(bytes,1,sizeof(bytes),f);
    int closed=fclose(f), removed=remove(path);
    PGWT_REBUILD_PHASE("added_product",73,0);
    return written==sizeof(bytes) && !closed && !removed ? 73:-1;
}
'''


def integration_assertions(text, allocation):
    observed = memory.parse(text)
    require(len(observed['external']) == 3, 'normalizer_inventory')
    samples = observed['rebuilds']
    require(len(samples) == 2, 'real_rebuild_count')
    for sample in samples:
        require([(s['name'], s['records'], s['calls']) for s in sample['sorts']] ==
                [('resident.first', 2, 1), ('resident.last', 3, 1)], 'resident_exact_inventory')
        require(len(sample['external']) == 1 and len(sample['retired']) == 40, 'real_external_inventory')
        event = sample['external'][0]
        phase = next(p for p in sample['phases'] if p['phase'] == 'external_test')
        require(event['rebuild_id'] == sample['rebuild_id'] and event['phase_id'] == phase['id'] and
                event['records'] == 4096 and event['runs'] > 1 and event['passes'] > 1,
                'real_external_reach')
        require(any(p['phase'] == 'added_product' and p['detail'] == 73 for p in sample['phases']),
                'added_product_marker')
        require(sample['scratch_peak'] == 262144, 'added_product_disk_interposition')
        require(sample['libc'] == [allocation, 0, 0, 0], 'added_product_libc_interposition')
        require(sample['return_used'] == sample['entry'] == 0, 'real_charge_cleanup')
    with contextlib.redirect_stdout(io.StringIO()) as output:
        green = memory.gate(samples, 'added_product')
    require(green == (allocation == 0), 'added_product_libc_gate')
    return output.getvalue().strip()


def integration(work, flags):
    added = work / 'added.c'
    added.write_text(ADDED_PRODUCT)
    tus = (memory.CORE / 'pure_sort.c', added)
    with contextlib.redirect_stdout(io.StringIO()):
        binary = memory.build(work, product_tus=tus, driver=DRIVER, extra_flags=flags)
    scratch = work / 'scratch'
    scratch.mkdir()
    completed = execute(binary, 0, scratch)
    require(completed.returncode == 0, 'real_driver: ' + completed.stderr)
    require(not list(scratch.iterdir()), 'real_scratch_cleanup')
    text = completed.stdout
    print(integration_assertions(text, 0), flush=True)
    for sample in memory.parse(text)['rebuilds']:
        event = sample['external'][0]
        print(f'RUNTIME_REACH GREEN rebuild_id={sample["rebuild_id"]} external_id={event["id"]}'
              f' phase_id={event["phase_id"]} records={event["records"]}'
              f' runs={event["runs"]} passes={event["passes"]} resident=2 retired=40', flush=True)
    # Exercise the runner's reach() path with actual rebuild external events.
    # Only its transport is substituted; real product output was generated above.
    original_run = memory.run
    reached = memory.parse(text)
    reached['rebuilds'] = reached['rebuilds'][:1]
    memory.run = lambda *a, **k: reached
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            memory.reach(binary, scratch)
        runner = (HERE / 'rebuild_memory.py').read_text()
        broken = patch(runner, "        for sort in observed['rebuilds'][0]['external']:\n",
                       "        for sort in observed['rebuilds'][0]['external']:\n"
                       "            require(sort['passes'] == 0 and sort['runs'] <= 1, 'unexpected external rebuild sort')\n")
        namespace = dict(__file__=str(HERE / 'rebuild_memory.py'), __name__='u1r_broken_runner')
        exec(compile(broken, '<external-prohibition-control>', 'exec'), namespace)
        namespace['run'] = memory.run
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                namespace['reach'](binary, scratch)
        except AssertionError as error:
            require(str(error) == 'unexpected external rebuild sort', 'external_prohibition_assertion')
            print('RED external_rebuild_prohibition built=yes reached=yes ASSERT unexpected external rebuild sort', flush=True)
        else:
            raise AssertionError('external_prohibition_survived')
    finally:
        memory.run = original_run
    print('GREEN external_rebuild_prohibition real_external_reach runs>1 passes>1 reach_accepts=yes', flush=True)
    completed = execute(binary, 1, scratch)
    require(completed.returncode == 0, 'added_driver: ' + completed.stderr)
    require(not list(scratch.iterdir()), 'added_scratch_cleanup')
    print(integration_assertions(completed.stdout, 1), flush=True)
    print('RED added_product_libc_gate built=yes reached=yes REBUILD_FLAT RED', flush=True)
    print('GREEN added_product_libc_gate added_product_symbol_marker_allocation_disk', flush=True)

    # Recompile scratch-only runtime defects. The product and expected inventory
    # stay identical, and a normal exit is mandatory before the parser assertion.
    source = RUNTIME.read_text()
    variants = (
        ('misattributed_external_open',
         'active ? rebuild_id:0,0,depth ? stack[depth-1]:0', '0,0,0'),
        ('dropped_external_event', 'printf("EXTERNAL_SORT {', 'if (!s->rebuild_id) printf("EXTERNAL_SORT {'),
        ('misattributed_external_event',
         's->id,s->rebuild_id,s->phase_id,count,width,',
         's->id,s->rebuild_id+(s->rebuild_id!=0),s->phase_id,count,width,'),
        ('misattributed_external_phase',
         's->id,s->rebuild_id,s->phase_id,count,width,',
         's->id,s->rebuild_id,s->phase_id+(s->rebuild_id!=0),count,width,'),
    )
    for name, old, new in variants:
        changed = work / (name + '.c')
        changed.write_text(patch(source, old, new))
        # build() must use its normal wrapping/interposition path for every TU.
        # Substitute only runtime input in the compiler command, leaving build's
        # public API and all product/driver paths under test.
        original_subprocess_run = subprocess.run
        def compile_variant(command, *args, **kwargs):
            command = [str(changed) if part == str(RUNTIME) else part for part in command]
            return original_subprocess_run(command, *args, **kwargs)
        subprocess.run = compile_variant
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                binary = memory.build(work, product_tus=tus, driver=DRIVER, extra_flags=flags)
        finally:
            subprocess.run = original_subprocess_run
        completed = execute(binary, 0, scratch)
        require(completed.returncode == 0, name + '_crash_is_not_a_kill: ' + completed.stderr)
        try:
            integration_assertions(completed.stdout, 0)
        except AssertionError as error:
            expected = {'dropped_external_event': 'external completion inventory',
                        'misattributed_external_open': 'external rebuild inventory'}.get(name, 'external owner identity')
            require(str(error) == expected, name + '_wrong_assertion: ' + str(error))
            print(f'RED {name} built=yes reached=yes ASSERT {expected} exit=0', flush=True)
        else:
            raise AssertionError(name + '_survived')
        integration_assertions(text, 0)
        print('GREEN ' + name, flush=True)


def main():
    flags = shlex.split(os.environ.get('CFLAGS', ''))
    try:
        with tempfile.TemporaryDirectory(prefix='pgwt-p6-u1r-') as name:
            work = Path(name)
            unit_controls(work, flags)
            integration(work, ('-DP6_U1R_REQUIRED_FLAG=73',))  # build() also consumes CFLAGS
        print('REBUILD_MEMORY_RUNTIME_TEST PASS', flush=True)
        return 0
    except (AssertionError, OSError, subprocess.SubprocessError) as error:
        print('RUNTIME_TEST_ERROR ' + str(error), file=sys.stderr, flush=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())
