#!/usr/bin/env python3
"""Opt-in macro-1 builds; native P6 and build-hook checkers retain the verdict.

External-build phase hooks count in the same child as each positive lifetime
open/rebuild. The public boundary refuses publication if its counter did not
advance. Sort events independently enforce the 512-byte minimum's width bound.
"""
import argparse
from contextlib import contextmanager
import ast
import importlib.util
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import threading
import uuid

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / 'src/core'
CONTROL_ROUTE = None
sys.path.insert(0, str(ROOT / 'tests'))


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


COUNTER = r'''
#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
static uint64_t e1_phases, e1_events, e1_positive_calls, e1_waits, e1_accounting;
static size_t e1_width;
static int e1_registered;
static void e1_receipt(void)
{
    const char *path = getenv("E1_REACH_FILE");
    if (!path) return;
    FILE *f = fopen(path, "a");
    if (!f) _Exit(2);
    int n = fprintf(f, "E1_REACH phases=%llu positives=%llu sort_events=%llu max_width=%zu waits=%llu accounting=%llu\n",
                    (unsigned long long)e1_phases, (unsigned long long)e1_positive_calls,
                    (unsigned long long)e1_events, e1_width,
                    (unsigned long long)e1_waits, (unsigned long long)e1_accounting);
    int closed = fclose(f);
    if (n < 0 || closed) _Exit(2);
}
static void e1_register(void)
{
    if (!e1_registered) {
        if (atexit(e1_receipt)) _Exit(2);
        e1_registered = 1;
    }
}
uint64_t e1_external_count(void) { return e1_phases; }
uint64_t e1_external_waits(void) { return e1_waits; }
uint64_t e1_external_accounting(void) { return e1_accounting; }
void e1_external_entry(unsigned kind)
{
    e1_register();
    if (kind) ++e1_accounting;
    else ++e1_waits;
}
void e1_external_positive(void) { e1_register(); ++e1_positive_calls; }
void e1_external_sort(unsigned kind, const void *sort, uint64_t count, size_t width)
{
    (void)kind; (void)sort; (void)count;
    e1_register(); ++e1_events;
    if (width > e1_width) e1_width = width;
    if (!width || width > 248) {
        fprintf(stderr, "E1_WIDTH FAIL width=%zu maximum=248\n", width);
        exit(1);
    }
}
#ifndef PGWT_REBUILD_PHASE
#define PGWT_REBUILD_PHASE(n,d,b) ((void)0)
#endif
void e1_external_phase(const char *name, unsigned detail, int begin)
{
    (void)name; (void)detail;
    PGWT_REBUILD_PHASE(name, detail, begin);
    e1_register();
    if (begin) ++e1_phases;
}
#undef PGWT_REBUILD_PHASE
#define PGWT_REBUILD_PHASE(n,d,b) e1_external_phase(n,d,b)
'''
LIFE_DECL = '''extern __UINT64_TYPE__ e1_external_count(void);
extern void e1_external_positive(void);
extern __UINT64_TYPE__ e1_external_waits(void);
extern __UINT64_TYPE__ e1_external_accounting(void);
static void e1_assert_reach(const char *, const void *, __UINT64_TYPE__, __UINT64_TYPE__, __UINT64_TYPE__);
'''
LIFE_CHECK = r'''
static void e1_assert_reach(const char *name, const void *value, uint64_t before, uint64_t waits, uint64_t accounting)
{
    if (!strcmp(name, "pgwt_waits_machine_rebuild")) {
        const pgwt_waits_machine *machine = value;
        if (machine && machine->input.upstream == PGWT_STREAM_VALID && machine->input.has_lifetime) {
            e1_external_positive();
            if (e1_external_count() == before || e1_external_waits() == waits) {
                fprintf(stderr, "E1_EXTERNAL_REACH FAIL operation=%s missing_external_entry_or_phase\n", name);
                exit(1);
            }
        }
    }
    if (!strcmp(name, "pgwt_life_open") || !strcmp(name, "pgwt_life_rebuild")) {
        const pgwt_life *life = value;
        if (life && life->waits->input.upstream == PGWT_STREAM_VALID && life->waits->input.has_lifetime) {
            e1_external_positive();
            if (e1_external_count() == before || e1_external_accounting() == accounting ||
                (!strcmp(name, "pgwt_life_rebuild") && e1_external_waits() == waits)) {
                fprintf(stderr, "E1_EXTERNAL_REACH FAIL operation=%s missing_external_entry_or_phase\n", name);
                exit(1);
            }
        }
    }
}
'''


def instrument_life(text):
    if CONTROL_ROUTE == 'waits':
        before = 'pgwt_waits_evaluate_external(&env, &m->input, &cursor, &sink, &result, &m->store_zero)'
        require(text.count(before) == 1, 'E1 waits control anchor')
        text = text.replace(before, 'pgwt_waits_evaluate_retained(&m->input, &cursor, &m->config.memory, &sink, &result, &m->store_zero)')
        text = text.replace('pgwt_b_env env = life_lb_env(&m->config);\n        rc =', 'pgwt_b_env env = life_lb_env(&m->config);\n        (void)env;\n        rc =')
    if CONTROL_ROUTE == 'accounting':
        before = 'pgwt_accounting_prepare_external(&env, &m->input, &cursor, &feed, &sink, &result)'
        require(text.count(before) == 1, 'E1 accounting control anchor')
        text = text.replace(before, 'pgwt_accounting_prepare(&m->input, &cursor, &feed, &m->config.memory, &sink, &result)')
        text = text.replace('pgwt_b_env env = life_lb_env(&m->config);\n    LTRY', 'pgwt_b_env env = life_lb_env(&m->config);\n    (void)env;\n    LTRY')
    require(text.count('#define LIFE_OUTPUT_CALL(') == 1, 'E1 life public-boundary anchor')
    start = text.index('#define LIFE_OUTPUT_CALL(')
    end = text.index('LIFE_CALL(pgwt_waits_machine_close', start)
    body = text[start:end]
    anchor = 'life_call call;life_call_begin(&call);'
    require(body.count(anchor) == 1 and body.count('return released;') == 1,
            'E1 life boundary body anchor')
    body = body.replace(anchor, 'uint64_t e1_before=e1_external_count(), e1_w=e1_external_waits(), e1_a=e1_external_accounting(); ' + anchor)
    body = body.replace('return released;',
        'if (!released) { e1_assert_reach(#name, out ? *out : NULL, e1_before, e1_w, e1_a); } return released;')
    # Native feature macros must remain before the first system include.
    return LIFE_DECL + text[:start] + body + text[end:] + LIFE_CHECK


def materialize(path, directory, seen=None):
    """Keep the caller's exact mutant and include layers; instrument its leaf."""
    seen = {} if seen is None else seen
    path = Path(path).resolve()
    if path in seen:
        return seen[path]
    text = path.read_text()
    target = directory / ('e1-life-' + str(len(seen)) + '.c')
    seen[path] = target
    if '#define LIFE_OUTPUT_CALL(' in text:
        text = instrument_life(text)
    else:
        found = False
        pattern = r'(#\s*(?:include\s+|define\s+PGWT_HOOKS_SOURCE\s+))"([^"\n]+\.c)"'
        hook_source = re.search(r'^#\s*define\s+PGWT_HOOKS_SOURCE\s+"', text, re.MULTILINE)
        def replace(match):
            nonlocal found
            # The disk helper includes the designated leaf through this
            # macro; keep its own relative headers in their native location.
            if hook_source and re.match(r'#\s*include', match[1]):
                return match[0]
            source = Path(match[2])
            if not source.is_absolute():
                source = path.parent / source
            require(source.is_file(), 'E1 source include missing ' + str(source))
            child = materialize(source, directory, seen)
            found = True
            return match[1] + json.dumps(str(child))
        text = re.sub(pattern, replace, text)
        require(found, 'E1 cannot find caller lifetime leaf ' + str(path))
    target.write_text(text)
    return target


def oracle(path):
    """Only exact in-tree baseline bytes authorize a native oracle build."""
    data = Path(path).read_bytes()
    return any(data == baseline.read_bytes() for baseline in (Path(__file__).parent / 'baselines').rglob('*')
               if baseline.is_file())


def instrument_entries(argv, work):
    result = []
    for arg in argv:
        path = Path(arg)
        if path.suffix == '.c' and path.is_file():
            text = path.read_text()
            for kind, function in enumerate(('pgwt_waits_evaluate_external', 'pgwt_accounting_prepare_external')):
                pattern = r'(int ' + function + r'\([^;{}]*\)\s*\{)'
                if re.search(pattern, text):
                    require(len(re.findall(pattern, text)) == 1, 'E1 external entry anchor ' + function)
                    text = 'extern void e1_external_entry(unsigned);\n' + re.sub(pattern,
                        lambda m: m[0] + '\n    e1_external_entry(' + str(kind) + ');', text)
                    target = work / ('e1-entry-' + path.name)
                    target.write_text(text)
                    arg = str(target)
        result.append(arg)
    return result


def read_reach(path, *, accounting_required=True):
    require(path.is_file(), 'E1_EXTERNAL_REACH missing receipt')
    rows = []
    pattern = r'E1_REACH phases=(\d+) positives=(\d+) sort_events=(\d+) max_width=(\d+) waits=(\d+) accounting=(\d+)'
    for line in path.read_text().splitlines():
        match = re.fullmatch(pattern, line)
        require(match is not None, 'E1_EXTERNAL_REACH malformed receipt')
        phases, positives, events, width, waits, accounting = map(int, match.groups())
        if phases or waits or accounting or positives:
            require(positives > 0 and phases > 0 and events > 0 and 0 < width <= 248 and accounting + waits > 0,
                    'E1_EXTERNAL_REACH incomplete receipt ' + line)
        rows.append((phases, positives, events, width, waits, accounting))
    require(any(row[1] > 0 for row in rows), 'E1_EXTERNAL_REACH no positive external calls')
    totals = dict(runs=len(rows), phases=sum(r[0] for r in rows), positives=sum(r[1] for r in rows),
                sort_events=sum(r[2] for r in rows), max_width=max(r[3] for r in rows),
                waits=sum(r[4] for r in rows), accounting=sum(r[5] for r in rows))
    require(totals['waits'] > 0, 'E1_EXTERNAL_REACH no external waits entries')
    if accounting_required:
        require(totals['accounting'] > 0, 'E1_EXTERNAL_REACH no external accounting entries')
    return totals


def accounting_required(native_args):
    # These three native selections use only pgwt_waits_machine_* (contract
    # transport, waits_scale, and rig.w_resume_suite). Any lifetime selection,
    # including a combination with one of them, requires both entry totals.
    tree = ast.parse((ROOT / 'tests/test_pipeline_p6.py').read_text())
    inventories = [node.value for node in ast.walk(tree) if isinstance(node, ast.Assign) and
                   any(isinstance(target, ast.Name) and target.id == 'selections' for target in node.targets)]
    require(len(inventories) == 1, 'E1 native selection inventory')
    names = ast.literal_eval(inventories[0]) + ('all', 'long')
    parser = argparse.ArgumentParser(add_help=False)
    for name in names:
        parser.add_argument('--' + name.replace('_', '-'), action='store_true')
    selected, _ = parser.parse_known_args(native_args)
    active = {name for name in names if getattr(selected, name)}
    return not (active and active <= {'contract_waits', 'w_scale', 'w_resume'})


def sources(work):
    lb = work / 'e1-external-build.c'
    sorter = work / 'e1-external-sort.c'
    lb.write_text(COUNTER + '\n#include ' + json.dumps(str(CORE / 'pure_life_build.c')) + '\n')
    sorter.write_text('void e1_external_sort(unsigned,const void *,__UINT64_TYPE__,__SIZE_TYPE__);\n'
        '#define PGWT_REBUILD_SORT_EVENT(k,s,n,w) e1_external_sort(k,s,n,w)\n'
        '#include ' + json.dumps(str(CORE / 'pure_sort.c')) + '\n')
    if CONTROL_ROUTE == 'sort-hook':
        sorter.write_text(sorter.read_text().replace('#define PGWT_REBUILD_SORT_EVENT(', '#define E1_UNUSED_SORT_EVENT('))
    return lb, sorter


def no_competing(flags):
    expanded = []
    for number, flag in enumerate(flags):
        if flag in ('-D', '-U') and number + 1 < len(flags):
            expanded.append(flag + flags[number + 1])
        else:
            expanded.append(flag)
    require(not any(re.match(r'-[DU]PGWT_P6_EXTERNAL_BUILD(?:=|$)', flag) for flag in expanded),
            'E1 competing PGWT_P6_EXTERNAL_BUILD definition')


# Native contract suites compile in worker threads while other workers run
# candidates. Dispatch only this thread's compiler call through its guard.
_RUN_LOCK = threading.RLock()
_RUN_LOCAL = threading.local()
_RUN_USERS = 0
_RUN_BASE = None


def dispatch_run(command, **kwargs):
    handler = getattr(_RUN_LOCAL, 'handler', None)
    return (handler or _RUN_BASE)(command, **kwargs)


@contextmanager
def compiler_calls(handler):
    global _RUN_USERS, _RUN_BASE
    with _RUN_LOCK:
        if not _RUN_USERS:
            _RUN_BASE = subprocess.run
            subprocess.run = dispatch_run
        previous = getattr(_RUN_LOCAL, 'handler', None)
        _RUN_LOCAL.handler = handler
        _RUN_USERS += 1
        original = _RUN_BASE
    try:
        yield original
    finally:
        with _RUN_LOCK:
            _RUN_LOCAL.handler = previous
            _RUN_USERS -= 1
            if not _RUN_USERS:
                subprocess.run = _RUN_BASE


def wrap_build(native, macro):
    def build(work, compiler, extra='', life_source=None, accounting_source=None, objects=()):
        if life_source is not None and oracle(life_source):
            print('E1_ORACLE native baseline=' + str(life_source), file=sys.stderr, flush=True)
            return native(work, compiler, extra=extra, life_source=life_source,
                          accounting_source=accounting_source, objects=objects)
        no_competing(shlex.split(extra) + shlex.split(os.environ.get('CFLAGS', '')))
        generated = work / 'e1-src'
        generated.mkdir(exist_ok=True)
        lb, sorter = sources(generated)
        candidate = materialize(life_source or CORE / 'pure_life.c', generated)
        selected = tuple(objects) + (lb, sorter)
        flags = extra + ' -DPGWT_P6_EXTERNAL_BUILD=' + macro
        seen = []
        def enforce(command, **kwargs):
            argv = list(map(str, command))
            require(argv.count('-DPGWT_P6_EXTERNAL_BUILD=' + macro) == 1 and
                    str(lb) in argv and str(sorter) in argv, 'E1 build flag/source omission')
            # Native build owns life_remove.c, which must include this candidate.
            require(argv.count(str(work / 'life_remove.c')) == 1 and
                    json.dumps(str(candidate)) in (work / 'life_remove.c').read_text(),
                    'E1 mutant source substitution')
            argv = instrument_entries(argv, generated)
            seen.append(argv)
            print('E1_BUILD ' + json.dumps(argv), file=sys.stderr, flush=True)
            return command_run(argv, **kwargs)
        with compiler_calls(enforce) as command_run:
            binary = native(work, compiler, extra=flags, life_source=candidate,
                            accounting_source=accounting_source, objects=selected)
        require(len(seen) == 1, 'E1 build call not observed')
        return binary
    build.native = native
    return build


def wrap_contract(native, macro):
    def contract(directory, compiler, p3, definition=None, *, extra_sources=(), extra_flags=()):
        no_competing(list(extra_flags) + shlex.split(os.environ.get('CFLAGS', '')))
        generated = directory / 'e1-src'
        generated.mkdir(exist_ok=True)
        lb, sorter = sources(generated)
        seen = []
        def enforce(command, **kwargs):
            argv = list(map(str, command))
            require(argv.count('-DPGWT_P6_EXTERNAL_BUILD=' + macro) == 1 and
                    str(lb) in argv and str(sorter) in argv and str(directory / 'pure_life.c') in argv,
                    'E1 contract flag/source omission')
            path = directory / 'pure_life.c'
            candidate = materialize(path, generated)
            argv[argv.index(str(path))] = str(candidate)
            argv = instrument_entries(argv, generated)
            seen.append(argv)
            print('E1_BUILD ' + json.dumps(argv), file=sys.stderr, flush=True)
            return command_run(argv, **kwargs)
        with compiler_calls(enforce) as command_run:
            result = native(directory, compiler, p3, definition,
                extra_sources=tuple(extra_sources) + (lb, sorter),
                extra_flags=tuple(extra_flags) + ('-DPGWT_P6_EXTERNAL_BUILD=' + macro, '-I' + str(CORE)))
        require(len(seen) == 1, 'E1 contract build call not observed')
        return result
    contract.native = native
    return contract


def install(p6, macro):
    p6.build = wrap_build(p6.build, macro)
    # Native builders own their transport and header selection. Only generated
    # translation units go into the private directory, after transformation.
    from pipeline_p6 import contract_mutants
    for name in ('waits_build', 'accounting_build'):
        setattr(contract_mutants, name, wrap_contract(getattr(contract_mutants, name), macro))
    return p6.build


def rejection_controls(build, work, p6):
    baseline = next((Path(__file__).parent / 'baselines').glob('*.c'))
    current = (CORE / 'pure_life.c').read_text()
    pinned = baseline.read_text()
    changed_byte = ('X' if pinned[0] != 'X' else 'Y') + pinned[1:]
    for name, text in (
        ('changed-baseline', changed_byte),
        ('missing-anchor', current.replace('#define LIFE_OUTPUT_CALL(', '#define E1_REMOVED_OUTPUT_CALL('))):
        directory = work / name
        directory.mkdir()
        path = directory / 'candidate.c'
        path.write_text(text)
        try:
            build(directory, os.environ.get('CC') or 'clang', life_source=path)
        except AssertionError as error:
            require('cannot find caller lifetime leaf' in str(error), 'E1 unrelated rejection ' + str(error))
            print('E1_WRAPPER_CONTROL RED name=' + name + ' assertion=' + str(error), flush=True)
        else:
            raise AssertionError('E1 wrapper control survived ' + name)


    from pipeline_p6 import contract_mutants
    builders = [('native', build.native, wrap_build, None),
                ('waits', contract_mutants.waits_build.native, wrap_contract, p6.P2.sources),
                ('accounting', contract_mutants.accounting_build.native, wrap_contract, p6.P3.sources)]
    for kind, native, wrapper, seed in builders:
        for omitted in ('macro', 'external-build', 'sorter', 'lifetime'):
            directory = work / ('omit-' + kind + '-' + omitted)
            if seed:
                seed(directory)
            else:
                directory.mkdir()
            def broken(*args, **kwargs):
                guard = _RUN_LOCAL.handler
                def remove(command, **options):
                    argv = list(map(str, command))
                    target = {
                        'macro': '-DPGWT_P6_EXTERNAL_BUILD=1',
                        'external-build': str(directory / 'e1-src/e1-external-build.c'),
                        'sorter': str(directory / 'e1-src/e1-external-sort.c'),
                        'lifetime': str(directory / ('life_remove.c' if kind == 'native' else 'pure_life.c')),
                    }[omitted]
                    require(argv.count(target) == 1, 'E1 omission control target ' + target)
                    argv.remove(target)
                    return guard(argv, **options)
                with compiler_calls(remove):
                    return native(*args, **kwargs)
            try:
                guarded = wrapper(broken, '1')
                if seed:
                    guarded(directory, os.environ.get('CC') or 'clang', p6.P3)
                else:
                    guarded(directory, os.environ.get('CC') or 'clang')
            except AssertionError as error:
                intended = ('E1 mutant source substitution' if kind == 'native' and omitted == 'lifetime'
                            else 'E1 ' + ('build' if kind == 'native' else 'contract') + ' flag/source omission')
                require(str(error) == intended, 'E1 unrelated omission rejection ' + str(error))
                print('E1_WRAPPER_CONTROL RED name=' + kind + '-missing-' + omitted +
                      ' assertion=' + str(error), flush=True)
            else:
                raise AssertionError('E1 omission control survived ' + kind + '/' + omitted)

    # A transport control may deliberately fail before cc is invoked. Keep
    # its original infrastructure exception rather than inventing a build miss.
    prebuild = p6.P3.Infrastructure('E1 prebuild control')
    def before_compiler(*args, **kwargs):
        raise prebuild
    for kind, wrapper in (('native', wrap_build), ('contract', wrap_contract)):
        directory = work / ('prebuild-' + kind)
        directory.mkdir()
        try:
            guarded = wrapper(before_compiler, '1')
            if kind == 'native':
                guarded(directory, os.environ.get('CC') or 'clang')
            else:
                guarded(directory, os.environ.get('CC') or 'clang', p6.P3)
        except p6.P3.Infrastructure as error:
            require(error is prebuild, 'E1 prebuild error replaced')
            print('E1_WRAPPER_CONTROL RED name=' + kind + '-prebuild-error-preserved'
                  ' assertion=' + str(error), flush=True)
        else:
            raise AssertionError('E1 prebuild control survived ' + kind)

    receipt = work / 'reach-control.txt'
    receipt.write_text('E1_REACH phases=1 positives=1 sort_events=1 max_width=1 waits=1 accounting=1\n')
    read_reach(receipt)
    for key in ('waits', 'accounting'):
        receipt.write_text('E1_REACH phases=1 positives=1 sort_events=1 max_width=1 ' +
                           ('waits=0 accounting=1' if key == 'waits' else 'waits=1 accounting=0') + '\n')
        try:
            read_reach(receipt)
        except AssertionError as error:
            require(str(error) == 'E1_EXTERNAL_REACH no external ' + key + ' entries',
                    'E1 unrelated total reach rejection ' + str(error))
            print('E1_WRAPPER_CONTROL RED name=missing-' + key + '-total assertion=' + str(error), flush=True)
        else:
            raise AssertionError('E1 total reach control survived ' + key)


def main():
    global CONTROL_ROUTE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', choices=('p6', 'hooks'))
    parser.add_argument('--control-macro', choices=('0',))
    parser.add_argument('--control-route', choices=('waits', 'accounting', 'sort-hook'))
    parser.add_argument('--wrapper-controls', action='store_true')
    args, native_args = parser.parse_known_args()
    CONTROL_ROUTE = args.control_route
    macro = args.control_macro or '1'
    p6 = load(ROOT / 'tests/test_pipeline_p6.py', 'test_pipeline_p6')
    build = install(p6, macro)
    run_id = uuid.uuid4().hex
    metadata = argparse.ArgumentParser(add_help=False)
    metadata.add_argument('--jobs', type=int, choices=(1, 4), default=4 if args.target == 'p6' else 1)
    recorded, _ = metadata.parse_known_args(native_args)
    jobs = recorded.jobs
    print('E1_RUN ' + json.dumps(dict(id=run_id, macro=macro, jobs=int(jobs), target=args.target)), flush=True)
    with tempfile.TemporaryDirectory(prefix='e1-external-') as name:
        work = Path(name)
        if args.wrapper_controls:
            rejection_controls(build, work, p6)
        previous = os.environ.get('E1_REACH_FILE')
        receipt = work / 'reach.txt'
        os.environ['E1_REACH_FILE'] = str(receipt)
        run_exit = 1
        reach = {}
        try:
            if args.target == 'hooks':
                require(not native_args, 'E1 hooks takes no native argv')
                hooks = load(ROOT / 'tests/pipeline_build_hooks.py', 'e1_native_hooks')
                hooks.suite(work, 6, p6=p6, mutants=True)
                verdict = 0
            else:
                sys.argv = ['test_pipeline_p6.py'] + native_args
                verdict = p6.main()
            require(verdict == 0, 'E1 native run did not end cleanly exit=' + str(verdict))
            reach = read_reach(receipt, accounting_required=(args.target == 'hooks' or accounting_required(native_args)))
            run_exit = 0
            return verdict
        finally:
            print('E1_RUN_END ' + json.dumps(dict(id=run_id, macro=macro, jobs=int(jobs), exit=run_exit, **reach)), flush=True)
            try:
                if previous is not None and receipt.is_file():
                    with Path(previous).open('a') as dest:
                        dest.write(receipt.read_text())
            finally:
                if previous is None:
                    os.environ.pop('E1_REACH_FILE', None)
                else:
                    os.environ['E1_REACH_FILE'] = previous


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (AssertionError, OSError, subprocess.SubprocessError) as error:
        print('E1_EXTERNAL_ERROR ' + str(error), file=sys.stderr)
        sys.exit(1)
