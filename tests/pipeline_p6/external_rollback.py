#!/usr/bin/env python3
"""Bounded slice-T proof runner; invoke through scripts/check-lock.sh.

New files only. Generated recipes, checked copies and evidence are external.
Unfinished witness modes fail explicitly; no incomplete witness gets PASS.
"""
import argparse
import datetime
import difflib
import hashlib
import gzip
import importlib.util
import json
import os
import re
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import struct
import sys
import time
import types

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / 'tests/pipeline_p6'
CORE = ROOT / 'src/core'
ENTRIES = dict(zip(('pgwt_waits_evaluate_external', 'pgwt_accounting_prepare_external',
                    'pgwt_life_build_ordinals', 'pgwt_life_build_indexes', 'pgwt_life_build_cow'),
                   ('t_entry_waits', 't_entry_accounting', 't_entry_ordinals', 't_entry_indexes', 't_entry_cow')))


PRINTED_ASSERTIONS = []

HELPERS = ('pgwt_waits_retained_call', 'pgwt_waits_retained_candidate', 'pgwt_accounting_retained_region', 'pgwt_accounting_retained_observation', 'pgwt_accounting_live_build', 'pgwt_accounting_live_clone', 'pgwt_accounting_live_adjust', 'pgwt_accounting_live_adjust_pair', 'pgwt_accounting_live_catalog', 'pgwt_accounting_live_arithmetic', 'pgwt_accounting_live_context', 'pgwt_accounting_live_retain', 'pgwt_accounting_live_reclip', 'pgwt_accounting_live_render', 'pgwt_accounting_live_checkpoint', 'pgwt_accounting_live_segments', 'pgwt_accounting_live_close')

def require(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def assertion(name, count):
    require(count > 0, name + ' zero reach')
    line=f'T_ASSERT id={name} reached={count} checked={count} PASS'
    print(line, flush=True)
    PRINTED_ASSERTIONS.append(line)


class Run:
    def __init__(self, args):
        self.args = args
        self.out = args.out.resolve()
        require(not self.out.exists(), 'OUT must be fresh: ' + str(self.out))
        require(not self.out.is_relative_to(ROOT), 'OUT must be outside checkout')
        self.out.mkdir(parents=True)
        self.start = time.monotonic()
        self.deadline = self.start + args.seconds
        self.commands = []
        self.high = 0
        self.log_high = 0
        self.logical_high = 0
        self.counter = 0
        self.closure = {}
        self.track([Path(__file__), HERE/'external_rollback.c'])

    def sizes(self):
        total = 0
        logical = 0
        for path in self.out.rglob('*'):
            if path.is_file():
                try:
                    stat = path.stat()
                    size = stat.st_size
                except FileNotFoundError:
                    continue  # Product may remove a spill between enumeration and stat.
                logical += size
                total += stat.st_blocks * 512  # Allocated disk, including sparse-file tests.
                if path.suffix == '.log':
                    self.log_high = max(self.log_high, size)
                    require(size <= self.args.log_bytes, 'TQ log ceiling ' + str(path))
        self.high = max(self.high, total)
        self.logical_high = max(self.logical_high, logical)
        require(total <= self.args.scratch_bytes, 'TQ scratch ceiling')

    def invoke(self, command, *, cwd=None, env=None, capture_output=False, text=False, timeout=None, **kw):
        # Also satisfies the existing builder/concurrency subprocess.run API.
        self.counter += 1
        stem = self.out / f'command-{self.counter:03}'
        begin, started = stamp(), time.monotonic()
        remaining = self.deadline - started
        require(remaining > 0, 'TQ seconds ceiling')
        limit = min(remaining, timeout or remaining)
        timed = False
        pending = None
        last_size_check=started-0.1
        with stem.with_suffix('.log').open('wb') as log:
            proc = subprocess.Popen(command, cwd=cwd or ROOT, env=env,
                                    stdout=log, stderr=subprocess.STDOUT,
                                    start_new_session=True, **kw)
            try:
                while proc.poll() is None:
                    now=time.monotonic()
                    if now-last_size_check>=0.1:
                        self.sizes();last_size_check=now
                    if time.monotonic() - started > limit:
                        timed = True
                        raise TimeoutError('TQ child seconds ceiling')
                    try:
                        proc.wait(timeout=0.01)
                    except subprocess.TimeoutExpired:
                        pass
            except BaseException as exc:
                pending = exc
            finally:
                if proc.poll() is None:
                    os.killpg(proc.pid, signal.SIGTERM)
                    try:
                        proc.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        os.killpg(proc.pid, signal.SIGKILL)
                        proc.wait()
        output = stem.with_suffix('.log').read_bytes()
        if self.args.sanitize:
            require(not re.search(rb'(?:ERROR: (?:AddressSanitizer|LeakSanitizer)|runtime error:|SUMMARY: (?:AddressSanitizer|UndefinedBehaviorSanitizer)|AddressSanitizer:DEADLYSIGNAL)',output),
                    'T.QUALIFICATION sanitizer report '+str(stem.with_suffix('.log')))
        self.log_high=max(self.log_high,len(output))
        require(len(output)<=self.args.log_bytes,'TQ log ceiling after child completion')
        self.sizes()
        record = dict(command=list(map(str, command)), cwd=str(cwd or ROOT), pid=proc.pid, start=begin,
                      end=stamp(), seconds=time.monotonic()-started, exit=proc.returncode,
                      timed_out=timed, environment={key:env[key] for key in ('T_REACH_FILE','T_EVENTS_FILE','T_MKSTEMP_MODE','T_RECORD_EVENTS','T_SECOND_FAULT','T_FAILPOINTS','T_REPEAT_FAILURES','T_HISTORY_DIR','T_HISTORY_AUX','T_COMPOSITION','T_HEAP_PERTURB') if env and key in env},
                      output_sha256=hashlib.sha256(output).hexdigest(),final=output.decode(errors='replace').splitlines()[-1:] or [''],
                      assertions=[line for line in output.decode(errors='replace').splitlines() if line.startswith('T_ASSERT')])
        kept_log=stem.with_suffix('.log')
        if proc.returncode==0 and len(output)>16384:
            with gzip.open(str(kept_log)+'.gz','wb') as compressed:
                compressed.write(output)
            kept_log.unlink()
            kept_log=Path(str(kept_log)+'.gz')
        record['log']=str(kept_log)
        stem.with_suffix('.json').write_text(json.dumps(record, indent=2)+'\n')
        self.commands.append(record)
        print('T_COMMAND ' + json.dumps(record), flush=True)
        self.sizes()
        if pending is not None:
            raise pending
        value = output.decode(errors='replace') if text else output
        return subprocess.CompletedProcess(command, proc.returncode, value, '' if text else b'')

    def track(self, paths):
        for path in paths:
            path = Path(path).resolve()
            if path.is_file() and str(path) not in self.closure:
                digest=sha(path)
                self.closure[str(path)]=digest
                if path.suffix in ('.c','.h','.py'):
                    snapshots=self.out/'closure-sources'
                    snapshots.mkdir(exist_ok=True)
                    snapshot=snapshots/(digest+path.suffix)
                    if not snapshot.exists():
                        snapshot.write_bytes(path.read_bytes())

    def finish(self):
        self.track([Path(__file__), HERE / 'external_rollback.c'])
        pending=list(sys.modules.values())
        visited=set()
        while pending:
            module=pending.pop()
            if id(module) in visited:
                continue
            visited.add(id(module))
            path=getattr(module,'__file__',None)
            if path and Path(path).resolve().is_relative_to(ROOT):
                self.track([path])
                pending.extend(value for value in vars(module).values() if isinstance(value,types.ModuleType))
        self.sizes()
        require(sum(p.stat().st_size for p in self.out.rglob('*') if p.is_file()) <= self.args.keep_bytes,
                'TQ keep ceiling')
        (self.out / 'closure.json').write_text(json.dumps(self.closure, indent=2)+'\n')
        (self.out / 'resources.json').write_text(json.dumps(dict(scratch_high=self.high,
            log_high=self.log_high,logical_high=self.logical_high,scratch_accounting="allocated st_blocks * 512",seconds=time.monotonic()-self.start), indent=2)+'\n')


def config_literals(sources):
    # Exact statements, independent of the copies and the configuration
    # repair. Reused native selections depend on all three zero operands.
    statements = {
        'concurrency.c': ('pgwt_life_config config = {memory, ".", 0, 8};',),
        'io_retry.c': ('pgwt_life_config config = {memory, ".", 0, 8};',
                       'p6_retry.config = (pgwt_life_config){memory, ".", 0, 8};'),
    }
    checked=0
    for name, required in statements.items():
        for statement in required:
            require(sources[name].count(statement) == 1,
                    'T.CONFIG zero literal statement count ' + name + ': ' + statement)
            checked+=1
    return checked


def config_literal_control():
    clean = {name: (HERE / name).read_text() for name in ('concurrency.c', 'io_retry.c')}
    config_literals(clean)
    for name, anchor, label in (
        ('concurrency.c', 'pgwt_life_config config = {memory, ".", 0, 8};', 'concurrency'),
        ('io_retry.c', 'pgwt_life_config config = {memory, ".", 0, 8};', 'io-open'),
        ('io_retry.c', 'p6_retry.config = (pgwt_life_config){memory, ".", 0, 8};', 'io-retry')):
        changed = dict(clean)
        changed[name] = clean[name].replace(anchor, anchor.replace('0, 8', '512, 8'), 1)
        try:
            config_literals(changed)
        except AssertionError as error:
            require(str(error).startswith('T.CONFIG zero literal statement count'), 'T.CONFIG unrelated control')
            print('T_CONTROL RED name=zero-literal-' + label + ' assertion=' + str(error), flush=True)
        else:
            raise AssertionError('T.CONFIG zero literal control survived ' + label)


def copies(run):
    base = run.out / 'checked'
    for directory in ('pipeline_p6', 'pipeline_p3', 'pipeline_p2'):
        dest = base / directory
        dest.mkdir(parents=True)
        for path in (ROOT / 'tests' / directory).iterdir():
            if path.suffix in ('.c', '.h') and path.name != 'external_rollback.c':
                shutil.copyfile(path, dest / path.name)
                run.track([path])
    shutil.copyfile(ROOT / 'tests/pipeline_build_hooks.h', base / 'pipeline_build_hooks.h')
    run.track([ROOT / 'tests/pipeline_build_hooks.h'])
    checked=config_literals({name: (base / 'pipeline_p6' / name).read_text()
                             for name in ('concurrency.c', 'io_retry.c')})
    assertion('T.CONFIG_LITERALS',checked)
    return base / 'pipeline_p6/driver.c'


def reuse_build(run, *, skip_release=False):
    sys.path.insert(0, str(ROOT / 'tests'))
    p6 = load(ROOT / 'tests/test_pipeline_p6.py', 't_p6')
    driver = copies(run)
    work = run.out / 'build'
    work.mkdir()
    entry = work / 'entry.c'
    life_source=None
    if skip_release:
        original=(CORE/'pure_life.c').read_text()
        anchor='int released = file_release(call->files);'
        require(original.count(anchor)==1,'T.CONCURRENCY skip-release anchor')
        changed=original.replace(anchor,'pgwt_a_mutant_reached();file_unlink(call->files);int released = 0;')
        life_source=work/'skip-release.c';life_source.write_text(changed)
        (work/'mutation.diff').write_text(''.join(difflib.unified_diff(original.splitlines(keepends=True),changed.splitlines(keepends=True),fromfile='clean',tofile='skip-release')))
    # adapter.c itself uses/undefines main; rename only the final entry symbol.
    body = driver.read_text()
    require(body.count('int main(int argc, char **argv)') == 1, 'T.CONFIG driver entry')
    generated = driver.parent / 'observed-driver.c'
    # adapter.c already wraps rebuild in p6_cost_rebuild; preserve that guard.
    # The resume scope and process totals distinguish setup without replacing it.
    redirects = ''.join('#define '+name+' t_call_'+name.removeprefix('pgwt_life_')+'\n' for name in ('pgwt_life_open','pgwt_life_resume'))
    generated.write_text(redirects+body.replace('int main(int argc, char **argv)',
        'int t_reused_main(int argc, char **argv)') +
        '\nvoid t_reach_start(void);\nint main(int n,char **v) { t_reach_start();return t_reused_main(n,v); }\n')
    real_run = subprocess.run
    substitutions = 0

    def intercept(command, **kw):
        nonlocal substitutions
        original = str(HERE / 'driver.c')
        require(command.count(original) == 1, 'T.CONFIG compile driver count')
        command = [str(generated) if x == original else x for x in command]
        substitutions += 1
        # Preserve existing hooks and source text. Only generated observation
        # wrappers redirect lifetime stage calls and sorter call boundaries.
        for idx, token in enumerate(command):
            if token.endswith('.c') and Path(token).name in ('life_remove.c', 'pure_waits.c', 'pure_accounting.c', 'pure_life_build.c'):
                wrapped = work / ('observe-'+Path(token).name)
                prefix = ''
                if Path(token).name == 'life_remove.c':
                    prefix += ''.join('#define '+a+' '+b+'\n' for a,b in ENTRIES.items())
                    prefix += ''.join('#define '+name+' t_helper_'+name+'\n' for name in HELPERS)
                else:
                    prefix += '#define pgwt_sort_open t_entry_sort\n'
                wrapped.write_text(prefix+'#include '+json.dumps(token)+'\n')
                command[idx] = str(wrapped)
        command += [str(HERE / 'external_rollback.c'), '-O1']
        run.track([Path(x) for x in command if x.endswith(('.c','.h'))])
        # Ask the compiler for actual non-system transitive dependencies.
        sources = [x for x in command if x.endswith('.c')]
        common = command[:command.index(sources[0])]
        # Includes / flags after sources are only link output and final O1.
        for source in sources:
            dep = run.invoke(common+['-MM', source], text=True)
            require(dep.returncode == 0, 'T.QUALIFICATION dependencies '+dep.stdout)
            tokens = shlex.split(dep.stdout.replace('\\\n',' ').split(':',1)[1])
            run.track(tokens)
        return run.invoke(command, **kw)

    try:
        p6.subprocess.run = intercept
        binary = p6.build(work, os.environ.get('CC','/usr/bin/clang'),
                          extra='-DPGWT_P6_EXTERNAL_BUILD=1',
                          life_source=life_source,
                          objects=[CORE/'pure_life_build.c', CORE/'pure_sort.c'])
    finally:
        p6.subprocess.run = real_run
    require(substitutions == 1, 'T.CONFIG expected one driver replacement')
    run.track([binary])
    return binary


def reuse(run):
    binary = reuse_build(run)
    directory = run.out / 'trial'
    directory.mkdir()
    require(not list(directory.iterdir()), 'T.RESOURCES trial not empty at entry')
    sidecar = run.out / 'reach.txt'
    env = dict(os.environ, T_REACH_FILE=str(sidecar))
    selection = run.args.reuse_selection
    argv = [str(binary), '--p6-'+selection]
    if selection == 'concurrency':
        require(run.args.machines == 256, 'T.CONCURRENCY only 256 authorised')
        argv += [str(run.args.machines)]
    result = run.invoke(argv, cwd=directory, env=env, text=True)
    print(result.stdout, end='', flush=True)
    require(result.returncode == 0, 'T.REUSE selection failed '+selection)
    require(not list(directory.iterdir()), 'T.RESOURCES residual '+repr(list(directory.iterdir())))
    reach = sidecar.read_text().strip()
    print(reach, flush=True)
    fields = dict(x.split('=') for x in reach.splitlines()[0].split()[1:])
    resume_line=next(line for line in reach.splitlines() if line.startswith('T_REACH_SCOPE operation=resume '))
    resume=dict(word.split('=',1) for word in resume_line.split()[1:] if '=' in word)
    setup={key:int(value)-int(resume[key]) for key,value in fields.items()}
    require(all(value>=0 for value in setup.values()),'T.EXTERNAL_REACH scope accounting')
    print('T_REACH_SETUP selection='+selection+' '+ ' '.join(key+'='+str(value) for key,value in setup.items())+
          ' scope=all_external_calls_outside_observed_resume rebuild_cost_guard=preserved',flush=True)
    for key in ('waits','accounting','ordinals','indexes','cow','sorter'):
        require(int(fields[key]) > 0, 'T.EXTERNAL_REACH missing '+key)
    assertion('T.EXTERNAL_REACH', sum(map(int,fields.values())))
    lines=result.stdout.splitlines()
    if selection=='remove-cleanup':
        rows=[dict(word.split('=',1) for word in line.split() if '=' in word)
              for line in lines if line.startswith('REMOVE_CLEANUP PASS ')]
        require(rows and all(row['rc']==row['wanted'] and row['used']=='0' for row in rows),'T.ERROR reused remove receipts')
        assertion('T.ERROR',len(rows))
        first=[row for row in rows if row['prior']!='none']
        candidate=[row for row in rows if row['prior']=='write']
        assertion('T.FIRST_ERROR',len(first))
        assertion('T.CANDIDATE_NULL',len(candidate))
    elif selection=='io-retry':
        rows=[dict(word.split('=',1) for word in line.split() if '=' in word)
              for line in lines if line.startswith('PERSISTENT_RETRY PASS ')]
        require(len(rows)==1 and rows[0]['used']=='0','T.ERROR reused retry receipt')
        failures=int(rows[0]['failures'])
        # io_retry.c:118-119,136-138,142 checks publication/first return and
        # increments failed only for a nonzero public resume result.
        assertion('T.CANDIDATE_NULL',failures)
        assertion('T.ERROR',failures)
    elif selection=='io-resources':
        rows=[dict(word.split('=',1) for word in line.split() if '=' in word)
              for line in lines if line.startswith('IO_RESOURCE ')]
        require(len(rows)==1 and rows[0]['cleanup']=='PASS' and
                rows[0]['candidate_publication']=='none_on_failure','T.ERROR reused resource receipt')
        assertion('T.ERROR',int(rows[0]['injections']))
    assertion('T.RESOURCES', 1)
    assertion('T.QUALIFICATION', 1)
    if selection == 'concurrency':
        concurrency = load(HERE/'concurrency.py','t_concurrency')
        # Reuse its unchanged checker against the very same completed process.
        old = subprocess.run
        try:
            subprocess.run = lambda *a, **k: result
            concurrency.cell(binary,directory,run.args.machines,'released')
        finally:
            subprocess.run = old
        run.track([HERE/'concurrency.py'])
        measured=dict(word.split('=',1) for word in result.stdout.split() if '=' in word)
        assertion('T.CONCURRENCY',int(measured['checked']))
    print(f'T_REUSE PASS selection={selection} macro=1 external_reached=1 scratch=empty', flush=True)


# Signatures for the intercepted libc families. Product-object references
# must satisfy the explicit symbol allow-list below; the forbidden-family
# guard is also retained for the independent wrapper implementation.
LIBC = {
    'malloc': ('void *', 'size_t'), 'calloc': ('void *', 'size_t,size_t'),
    'realloc': ('void *', 'void *,size_t'), 'free': ('void', 'void *'),
    'mkstemp': ('int', 'char *'), 'fdopen': ('FILE *', 'int,const char *'),
    'fopen': ('FILE *', 'const char *,const char *'),
    'setvbuf': ('int', 'FILE *,char *,int,size_t'),
    'fseeko': ('int', 'FILE *,off_t,int'),
    'fread': ('size_t', 'void *,size_t,size_t,FILE *'),
    'fwrite': ('size_t', 'const void *,size_t,size_t,FILE *'),
    'fflush': ('int', 'FILE *'), 'close': ('int', 'int'),
    'fclose': ('int', 'FILE *'), 'remove': ('int', 'const char *'),
    'read': ('ssize_t', 'int,void *,size_t'),
    'write': ('ssize_t', 'int,const void *,size_t'),
    'lseek': ('off_t', 'int,off_t,int'), 'unlink': ('int', 'const char *'),
}
FORBIDDEN = set(('malloc calloc realloc reallocarray aligned_alloc posix_memalign memalign valloc free mkstemp mkostemp open openat fopen fdopen '
                 'setvbuf read pread readv fread write pwrite writev fwrite lseek fseek fseeko '
                 'fflush fsync fdatasync close fclose remove unlink unlinkat ftruncate truncate').split())


def libc_family(symbol):
    value = symbol.split('@')[0].split('$')[0].lstrip('_')
    for prefix in ('GI_','libc_','IO_','isoc99_','isoc23_'):
        if value.startswith(prefix):
            value=value[len(prefix):]
    for suffix in ('_2','_chk','_nocancel','_unlocked'):
        if value.endswith(suffix):
            value=value[:-len(suffix)]
    if value.endswith('64'):
        value=value[:-2]
    return value


def raw_libc(symbol):
    return libc_family(symbol) in FORBIDDEN


WRAPPER_RAW_ALLOW = set(LIBC) | {'open'}

# Product objects fail closed. These exact names are grouped only to share
# their rationale; the receipt expands every observed symbol and its reason.
SYMBOL_ALLOW = {}
def allow_symbols(names, reason):
    for name in names.split():
        SYMBOL_ALLOW[name] = reason

allow_symbols('fcntl', 'pure_sort.c:204 uses the optional F_NOCACHE hint for large spills; ignored failure changes cache policy only, with no allocation or data transfer')
allow_symbols('ferror', 'pure_waits.c:1329 reads the stream error indicator after wrapped fread; no allocation or I/O')
allow_symbols('memcpy memmove memset memcmp memchr memrchr memccpy bzero explicit_bzero bcmp bcopy',
              'C runtime byte operations; no allocation or external I/O')
allow_symbols('strlen strnlen strcmp strncmp strcasecmp strncasecmp strchr strrchr strstr strspn strcspn strpbrk strcpy strncpy strcat strncat stpcpy stpncpy',
              'C runtime string operations on caller-owned storage; no allocation or external I/O')
allow_symbols('snprintf vsnprintf sprintf vsprintf', 'format into caller-owned memory; no stream or file operation')
allow_symbols('qsort qsort_r bsearch abs labs llabs div ldiv lldiv', 'C runtime ordering or arithmetic support; no product allocation or I/O seam')
allow_symbols('strtol strtoll strtoul strtoull strtod strtof strtold atoi atol atoll isspace isdigit isalpha isalnum tolower toupper',
              'C runtime scalar parsing and character classification; no allocation or external I/O')
allow_symbols('error errno_location errno __error __errno_location ctype_b_loc ctype_tolower_loc ctype_toupper_loc',
              'thread-local errno or character tables; no allocation or external I/O')
allow_symbols('stack_chk_fail stack_chk_fail_local stack_chk_guard chkstk chkstk_darwin security_check_cookie security_cookie fortify_fail chk_fail abort assert_fail assert_rtn',
              'compiler stack protection, fortify or assertion termination support; no injectable product operation')
allow_symbols('tlv_bootstrap tls_get_addr emutls_get_address emutls_v.pgwt_life_disk_owner emutls_v.pgwt_life_disk_reporter GLOBAL_OFFSET_TABLE_',
              'platform TLS or relocation support for scoped reporters; no product allocation or I/O seam')
allow_symbols('udivti3 divti3 umodti3 modti3 udivmodti4 divmodti4 multi3 ashlti3 ashrti3 lshrti3 clzti2 clzdi2 ctzdi2 popcountdi2 fixdfti fixunsdfti floattidf floatuntidf',
              'compiler integer arithmetic helpers; no allocation or external I/O')
allow_symbols('pgwt_accounting_prepare pgwt_waits_evaluate_retained', 'explicit ordinary-route API for its negative control, defined in the same linked product closure')
allow_symbols('pgwt_accounting_live_family pgwt_accounting_query pgwt_sort_build_disk_scope pgwt_sort_close pgwt_sort_finish pgwt_sort_next pgwt_sort_push pgwt_sort_rewind pgwt_stream_reason_name',
              'explicit cross-object product API, implemented in the linked product closure')
allow_symbols(' '.join('t_'+name for name in LIBC), 'enumerated harness interception wrapper; reaches the injection observer')
allow_symbols(' '.join(ENTRIES.values())+' t_entry_sort', 'enumerated external-stage reach wrapper')
allow_symbols(' '.join('t_helper_'+name for name in HELPERS), 'enumerated retained/live helper reach wrapper')
allow_symbols('t_mutant_reached t_mutant_corrupt_trusted t_mutant_append', 'explicit negative-control observation/mutation hook, supplied by the independent driver')
allow_symbols('t_life_io t_order_arm t_order_disarm t_order_hook t_order_residue t_order_seen t_phase_event t_route_event',
              'enumerated harness observation boundary; never a raw allocation or I/O operation')


def symbol_reason(symbol):
    exact=symbol.split('@')[0].split('$')[0].lstrip('_')
    if exact.startswith(('t_','pgwt_')):
        return SYMBOL_ALLOW.get(exact)  # Harness/product APIs have no libc aliases.
    name=libc_family(symbol)
    if name=='error' and symbol.split('@')[0].split('$')[0] not in ('___error','__error'):
        return None  # GNU error() prints to a stream; Darwin __error() returns errno.
    if name in SYMBOL_ALLOW:
        return SYMBOL_ALLOW[name]
    if re.fullmatch(r'(?:asan|ubsan|lsan|tsan|msan|hwasan|sanitizer|sancov)_[A-Za-z0-9_]+|(?:start|stop)_asan_globals',name):
        return 'compiler sanitizer instrumentation runtime; excluded from product fault scheduling'
    # GCC may lower a TLS variable to an emutls descriptor rather than a
    # native TLS relocation. Only the two actual reporter scopes qualify.
    if re.fullmatch(r'emutls_[vt]\.(?:disk_owner|disk_reporter|life_disk_owner|life_disk_reporter)',name):
        return 'compiler TLS descriptor for the product reporter scope'
    return None





def residue_source(path,source):
    """Record evaluation of guarded assignments without changing the branch.

    Preserve line counts and original __FILE__/__LINE__ locations. The marker
    executes even when the primary error causes the assignment to be skipped.
    """
    source=re.sub(r'if\s*\(!rc\)(\s*rc\s*=)',r'if ((t_order_residue(__FILE__,__LINE__),!rc))\1',source)
    source=re.sub(r'return\s+(rc\s*\?\s*rc\s*:[^;]+);',r'return (t_order_residue(__FILE__,__LINE__),\1);',source)
    return 'extern void t_order_residue(const char *,unsigned);\n#line 1 '+json.dumps(str(path))+'\n'+source


def paging_receipts(run,outputs):
    coverage={generation:{} for generation in ('page-initial','page-cow')}
    for output in outputs:
        for line in output.splitlines():
            if not line.startswith('T_PAGE_FAILURE '): continue
            row=fields(line);generation=row['generation']
            require(row['last_present']=='0' and row['last']=='0' and row['more']=='0','T.PAGING failure metadata receipt')
            if generation not in coverage: continue
            op=row['operation'];case=None
            if op=='page.emit': case='before-first' if row['emitted']=='0' else 'after-earlier-emission'
            elif op=='page.provenance': case='during-provenance'
            elif op in ('hook.close','fclose') and row['emitted']==row['population']: case='final-close-after-implementation-success'
            if case: coverage[generation][case]=coverage[generation].get(case,0)+1
    expected={'before-first','after-earlier-emission','during-provenance','final-close-after-implementation-success'}
    for generation,cases in coverage.items():
        require(expected<=cases.keys(),'T.PAGING missing failure positions '+generation+' '+repr(sorted(expected-cases.keys())))
    (run.out/'paging-failure-positions.json').write_text(json.dumps(coverage,indent=2)+'\n')
    print('T_PAGING_POSITIONS '+json.dumps(coverage),flush=True)


def ordering_source(source):
    """Transparent boundary hooks around the specified cleanup operands.

    All real cleanup executes first. Distinct test hook codes can then expose
    assignment ordering, including a COW close whose retained origin does not
    ordinarily perform fallible I/O. The original guarded assignments remain.
    """
    rules = [
        ('rc = file_flush(f);', 'rc = t_order_hook(237,0,file_flush(f));'),
        ('int injected = PGWT_LIFE_IO(I_CLOSE);', 'int injected = t_order_hook(237,1,PGWT_LIFE_IO(I_CLOSE));'),
        ('if (!rc) rc = injected ? injected : closed ? -3 : 0;',
         'int t_primary=rc;int t_later=injected ? injected : closed ? -3 : 0; if (!rc) rc = injected ? injected : closed ? -3 : 0;t_order_seen(237,t_primary,t_later,rc);'),
        ('int rc = file_release(f);', 'int rc = t_order_hook(269,0,file_release(f));'),
        ('int injected = PGWT_LIFE_IO(I_REMOVE);', 'int injected = t_order_hook(269,1,PGWT_LIFE_IO(I_REMOVE));'),
        ('if (!rc) rc = injected ? injected : removed ? -3 : 0;',
         'int t_primary=rc;int t_later=injected ? injected : removed ? -3 : 0; if (!rc) rc = injected ? injected : removed ? -3 : 0;t_order_seen(269,t_primary,t_later,rc);'),
        ('int released = file_release(call->files);', 'int released = t_order_hook(295,1,file_release(call->files));'),
        ('if (!rc) rc = released;', 'int t_primary=rc; if (!rc) rc = released;t_order_seen(295,t_primary,released,rc);'),
        ('int rc = file_close(&life->numerical);\n        int second = pgwt_waits_machine_close(life->waits);\n        if (!rc) rc = second;',
         'int rc = t_order_hook(2334,0,file_close(&life->numerical));\n        int second = t_order_hook(2334,1,pgwt_waits_machine_close(life->waits));\n        int t_primary_2334=rc; if (!rc) rc = second;t_order_seen(2334,t_primary_2334,second,rc);'),
        ('int rc = file_close(&life->numerical);\n    int second = tape_close(&life->accounting);\n    if (!rc) rc = second;\n    second = pgwt_waits_machine_close(life->waits);\n    if (!rc) rc = second;',
         'int rc = t_order_hook(2344,0,t_order_hook(2346,0,file_close(&life->numerical)));\n    int second = t_order_hook(2344,1,tape_close(&life->accounting));\n    int t_primary_2344=rc; if (!rc) rc = second;t_order_seen(2344,t_primary_2344,second,rc);\n    second = t_order_hook(2346,1,pgwt_waits_machine_close(life->waits));\n    int t_primary_2346=rc; if (!rc) rc = second;t_order_seen(2346,t_primary_2346,second,rc);'),
    ]
    for old, new in rules:
        require(source.count(old) == 1, 'T.FIRST_ERROR source anchor ' + old)
        source = source.replace(old, new, 1)
    return 'extern int t_order_hook(unsigned,unsigned,int);\nextern void t_order_seen(unsigned,int,int,int);\n#line 1 '+json.dumps(str(CORE/'pure_life.c'))+'\n'+source


def ordering_rows(run,binary):
    records=[];outputs=[]
    for site in (237,269,295,2334,2344,2346):
        for inject in (0,1):
            directory=run.out/f'ordering-{site}-{inject}';directory.mkdir()
            require(not list(directory.iterdir()),'T.RESOURCES ordering entry')
            result=run.invoke([str(binary),'ordering',str(site),str(inject)],cwd=directory,text=True)
            outputs.append(result.stdout)
            for line in result.stdout.splitlines():
                if line.startswith(('T_ORDER','T_ASSERT')): print(line,flush=True)
            require(result.returncode==0 and f'T_ORDERING PASS site={site} ' in result.stdout,'T.FIRST_ERROR matrix '+result.stdout[-3000:])
            require(not list(directory.iterdir()),'T.RESOURCES ordering residue')
            records.append(dict(site=site,injected=inject,command=run.commands[-1],
                results=[fields(line) for line in result.stdout.splitlines() if line.startswith('T_ORDER_RESULT ')]))

    def removal(label,first=0,second=0):
        directory=run.out/label;directory.mkdir()
        require(not list(directory.iterdir()),'T.RESOURCES removal entry')
        result=run.invoke([str(binary),'ordering-remove',str(first),str(second)],cwd=directory,text=True,
                          env=dict(os.environ,T_EVENTS_FILE=str(run.out/(label+'.bin'))))
        outputs.append(result.stdout)
        for line in result.stdout.splitlines():
            if line.startswith(('T_REMOVE','T_RESIDUAL','T_ASSERT')): print(line,flush=True)
        require(result.returncode==0 and 'T_REMOVAL PASS ' in result.stdout,'T.RESOURCES removal trial '+result.stdout[-3000:])
        require(not list(directory.iterdir()),'T.RESOURCES removal final residue')
        records.append(dict(removal=label,command=run.commands[-1],receipt=[line for line in result.stdout.splitlines() if line.startswith(('T_REMOVE','T_RESIDUAL'))]))
        return result.stdout
    output=removal('removal-clean');sites,events,_=census(output)
    first=next(at for at,index in events if sites[index]['operation']=='remove')
    output=removal('removal-transient',first);sites,events,_=census(output)
    second=next(at for at,index in events if at>first and sites[index]['operation']=='remove')
    removal('removal-persistent',first,second)
    (run.out/'ordering-matrix.json').write_text(json.dumps(records,indent=2)+'\n')
    return outputs

class WitnessBuild:
    def __init__(self, run):
        self.run = run
        self.cc = shlex.split(os.environ.get('CC','/usr/bin/clang'))
        self.flags = ['-std=c11','-O1','-g','-Wall','-Wextra','-Werror','-pedantic',
                      '-DPGWT_P6_EXTERNAL_BUILD=1','-I'+str(CORE)]
        if run.args.sanitize:
            self.flags += ['-fsanitize=address,undefined','-fno-sanitize-recover=all','-fno-omit-frame-pointer']
        print('T_BUILD_FLAGS '+json.dumps(dict(compiler=self.cc,compile=self.flags,link=self.flags)),flush=True)
        self.work = run.out/'build'
        self.work.mkdir()
        self.header = self.work/'intercept.h'
        header = ('#ifdef __APPLE__\n#define _DARWIN_C_SOURCE\n#endif\n'
                  '#define _POSIX_C_SOURCE 200809L\n'
                  '#include <stdio.h>\n#include <stdlib.h>\n#include <unistd.h>\n'
                  '#include <sys/types.h>\n#include <fcntl.h>\n')
        for name, (ret, args) in LIBC.items():
            header += f'{ret} t_{name}(const char *,unsigned,{args});\n'
        header += ('void t_phase_event(const char *,unsigned,int);\n'
                   'int t_life_io(unsigned,const char *,unsigned,const void *);\n'
                   '#define PGWT_REBUILD_PHASE(n,d,b) t_phase_event(n,d,b)\n')
        for name in LIBC:
            if name in ('read','write'):
                continue  # These names also denote callback members in W/A/U2.
            header += f'#define {name}(...) t_{name}(__FILE__,__LINE__,__VA_ARGS__)\n'
        self.header.write_text(header)
        self.life_source=self.work/'observed-life.c'
        run.track([CORE/(stem+'.c') for stem in ('pure_stream','pure_waits','pure_accounting','pure_life_build','pure_sort','pure_life')])
        self.life_source.write_text(ordering_source((CORE/'pure_life.c').read_text()))
        self.sources={}
        for stem in ('pure_stream','pure_waits','pure_accounting','pure_life_build','pure_sort','pure_life'):
            original=self.life_source.read_text() if stem=='pure_life' else (CORE/(stem+'.c')).read_text()
            path=self.work/(stem+'-observed.c');path.write_text(residue_source(CORE/(stem+'.c'),original));self.sources[stem]=path
        self.objects = []
        self.product_objects = []
        self.static = []
        self.nm_receipts = []
        aliases=('_malloc','___libc_malloc','___open64_2','___fread_unlocked_chk',
                 '_fopen$DARWIN_EXTSN','_pread64@GLIBC_2.2.5','___close_nocancel')
        require(all(raw_libc(name) for name in aliases),'T.INVENTORY alias normalizer')
        require(not raw_libc('_t_malloc'),'T.INVENTORY wrapper symbol misclassified')
        symbol_aliases={
            'memcpy':True,'___memcpy_chk':True,'__memmove_chk':True,
            '___error':True,'__errno_location':True,'__stack_chk_fail':True,
            '__asan_report_load8':True,'__ubsan_handle_type_mismatch_v1':True,
            '_t_malloc':True,'fcntl64':True,'ferror_unlocked':True,
            'strdup':False,'_strndup':False,'__isoc99_strdup':False,
            '__isoc99_fputs':False,'__fread_chk':False,'rename':False,
            't_unknown':False,'pgwt_unknown':False,'error':False,
            't_malloc64':False,'pgwt_sort_close_chk':False,
        }
        require(all((symbol_reason(name) is not None)==expected for name,expected in symbol_aliases.items()),
                'T.INVENTORY allow-list alias controls')
        (run.out/'symbol-alias-controls.json').write_text(json.dumps({name:dict(allowed=expected,normalized=libc_family(name),reason=symbol_reason(name))
            for name,expected in symbol_aliases.items()},indent=2)+'\n')
        (run.out/'alias-inventory.json').write_text(json.dumps({name:libc_family(name) for name in aliases},indent=2)+'\n')

    def compile(self, source, obj, extra=()):
        command = self.cc+self.flags+list(extra)+['-c',str(source),'-o',str(obj)]
        result = self.run.invoke(command,text=True)
        require(result.returncode == 0,'T.QUALIFICATION compile '+result.stdout)
        dep = self.run.invoke(self.cc+self.flags+list(extra)+['-MM',str(source)],text=True)
        require(dep.returncode == 0,'T.QUALIFICATION dependency extraction')
        self.run.track(shlex.split(dep.stdout.replace('\\\n',' ').split(':',1)[1]))
        self.run.track([obj,source])

    def inventory_object(self, obj, *, reject=True, wrapper=False):
        result = self.run.invoke(['nm','-u',str(obj)],text=True)
        require(result.returncode == 0,'T.INVENTORY nm failed')
        symbols = [line.split()[-1] for line in result.stdout.splitlines() if line.split()]
        raw = [symbol for symbol in symbols if raw_libc(symbol)]
        allowed=[dict(symbol=name,normalized=libc_family(name),reason=symbol_reason(name))
                 for name in symbols if symbol_reason(name) is not None] if not wrapper else []
        unknown=[name for name in symbols if symbol_reason(name) is None] if not wrapper else []
        self.nm_receipts.append(dict(object=str(obj),sha256=sha(obj),symbols=symbols,raw=raw,
                                     wrapper_implementation=wrapper,allowed_and_seen=allowed,unknown=unknown,
                                     allowlist=sorted(WRAPPER_RAW_ALLOW) if wrapper else SYMBOL_ALLOW))
        if wrapper:
            require(all(libc_family(name) in WRAPPER_RAW_ALLOW for name in raw),'T.INVENTORY wrapper outside enumerated allowlist')
        elif reject:
            require(not unknown,'T.INVENTORY unapproved symbol object='+str(obj)+' symbols='+repr(unknown))
        return raw if wrapper else unknown

    def markers(self, source, tu, extra=()):
        import re
        result = self.run.invoke(self.cc+self.flags+list(extra)+['-E',str(source)],text=True)
        require(result.returncode == 0,'T.INVENTORY preprocess')
        # These are compiler-expanded file/line arguments emitted by the
        # interception macros, independent of the runtime trial schedule.
        found = set()
        for match in re.finditer(r'\bt_('+ '|'.join(LIBC) +r')\s*\(\s*"([^"\n]+)"\s*,\s*(\d+)',result.stdout):
            found.add((match[2],int(match[3]),match[1]))
        for file,line,op in sorted(found):
            self.static.append(dict(tu=tu,file=file,line=line,operation=op,kind='libc'))
        for match in re.finditer(r'\bt_event\s*\(\s*"([^"\n]+)"\s*,\s*(\d+)\s*,\s*"([^"\n]+)"',result.stdout):
            self.static.append(dict(tu=tu,file=match[1],line=int(match[2]),operation=match[3],kind='callback-target'))
        hooks={'I_CREATE':'create','I_OPEN':'open','I_SEEK':'seek','I_READ':'read','I_WRITE':'write','I_FLUSH':'flush','I_CLOSE':'close','I_REMOVE':'remove'}
        for match in re.finditer(r'\bt_life_io\s*\(\s*(I_\w+)\s*,\s*"([^"\n]+)"\s*,\s*(\d+)',result.stdout):
            self.static.append(dict(tu=tu,file=match[2],line=int(match[3]),operation='hook.'+hooks[match[1]],kind='hook'))
        # Invocation/construction callback seams are inventoried separately.
        original_file, number = '', 0
        for line in result.stdout.splitlines():
            directive = re.match(r'#\s+(\d+)\s+"([^"\n]+)"',line)
            if directive:
                number,original_file=int(directive[1]),directive[2]
                continue
            if original_file.startswith(str(CORE)):
                for match in re.finditer(r'(?:->|\.)\s*(alloc|release|rewind|next|replay|read|word_code|cow_key|raw|index|node|emit|write)\s*\(',line):
                    self.static.append(dict(tu=tu,file=original_file,line=number,
                                            operation=match[1],kind='callback-invocation'))
                if re.search(r'pgwt_(?:waits_cursor|waits_sink|waits_sources|a_cursor|a_sink|a_waits|a_json|lb_items|lb_sink)\b.*=',line):
                    self.static.append(dict(tu=tu,file=original_file,line=number,operation='callback.construct',kind='callback-construction',source=line.strip()))
                for match in re.finditer(r'(?:->|\.)\s*(alloc|release|rewind|next|replay|read|word_code|cow_key|raw|index|node|emit|write)\s*=\s*(\w+)',line):
                    self.static.append(dict(tu=tu,file=original_file,line=number,operation=match[1],kind='callback-construction',target=match[2]))
            number += 1

    def build(self):
        for stem in ('pure_stream','pure_waits','pure_accounting','pure_life_build','pure_sort','pure_life'):
            source = self.work/(stem+'-wrapper.c')
            text = '#include '+json.dumps(str(self.header))+'\n'
            if stem == 'pure_life':
                text += ''.join('#define '+a+' '+b+'\n' for a,b in ENTRIES.items())
                text += ''.join('#define '+name+' t_helper_'+name+'\n' for name in HELPERS)
                text += '#define PGWT_LIFE_IO(k) t_life_io(k,__FILE__,__LINE__,f)\n'
                text += 'void t_route_event(const char *);\n#define PGWT_LIFE_ROUTE(reason) t_route_event(reason)\n'
                text += '#define T_LIFE_SOURCE '+json.dumps(str(self.sources[stem]))+'\n'
                text += '#include '+json.dumps(str(HERE/'external_rollback.c'))+'\n'
            else:
                if stem == 'pure_sort':
                    text += ''.join(f'#define {name}(...) t_{name}(__FILE__,__LINE__,__VA_ARGS__)\n' for name in ('read','write'))
                if stem in ('pure_waits','pure_accounting','pure_life_build'):
                    text += '#define pgwt_sort_open t_entry_sort\n'
                text += '#include '+json.dumps(str(self.sources[stem]))+'\n'
            source.write_text(text)
            obj=self.work/(stem+'.o')
            self.compile(source,obj)
            self.inventory_object(obj)
            self.markers(source,stem)
            self.objects.append(obj);self.product_objects.append(obj)
        observer = self.work/'observer.o'
        self.compile(HERE/'external_rollback.c',observer,['-DT_DRIVER'])
        self.objects.append(observer)
        self.inventory_object(observer,wrapper=True)
        self.markers(HERE/'external_rollback.c','observer',['-DT_DRIVER'])
        self.binary = self.work/'driver'
        result=self.run.invoke(self.cc+self.flags+list(map(str,self.objects))+['-o',str(self.binary)],text=True)
        require(result.returncode == 0,'T.QUALIFICATION link '+result.stdout)
        self.run.track([self.binary,self.header])
        self.callback_inventory(self.static)
        self.save_inventory()
        assertion('T.INVENTORY',len(self.product_objects))
        return self.binary

    def save_inventory(self):
        (self.run.out/'static-inventory.json').write_text(json.dumps(self.static,indent=2)+'\n')
        (self.run.out/'nm-inventory.json').write_text(json.dumps(self.nm_receipts,indent=2)+'\n')
        allowed=[dict(object=row['object'],**symbol) for row in self.nm_receipts
                 if not row['wrapper_implementation'] for symbol in row['allowed_and_seen']]
        (self.run.out/'allowed-seen-symbols.json').write_text(json.dumps(allowed,indent=2)+'\n')
        print('T_SYMBOL_ALLOW '+json.dumps(allowed),flush=True)


    def callback_inventory(self, entries):
        expected=set(re.findall(r't_event\(__FILE__,__LINE__,"([^"]+)"',(HERE/'external_rollback.c').read_text()))
        actual={entry['operation'] for entry in entries if entry['kind']=='callback-target' and Path(entry['file']).name=='external_rollback.c'}
        require(expected<=actual,'T.INVENTORY callback marker reconciliation missing '+repr(sorted(expected-actual)))
        return actual

    def variant(self,label,*,old=None,new=None,driver=False,ordinary=False,stem='pure_life',inventory_reject=True):
        directory=self.work/label;directory.mkdir()
        original=(HERE/'external_rollback.c').read_text() if driver else self.life_source.read_text() if stem=='pure_life' else (CORE/(stem+'.c')).read_text()
        if ordinary:
            old='if (!rc) rc = pgwt_waits_evaluate_retained('
            new='if (!rc) t_mutant_reached(); if (!rc) rc = pgwt_waits_evaluate_retained('
        require(original.count(old)==1,'T.CONTROLS mutation anchor '+label+' count='+str(original.count(old)))
        changed=original.replace(old,new)
        patch=directory/'mutation.diff'
        patch.write_text(''.join(difflib.unified_diff(original.splitlines(keepends=True),changed.splitlines(keepends=True),fromfile='clean',tofile=label)))
        prototypes='extern void t_mutant_reached(void);\nextern void t_mutant_corrupt_trusted(void);\nextern void t_mutant_append(void);\n'
        objects=[];before_static=len(self.static);saved_flags=self.flags
        if ordinary:
            self.flags=[flag.replace('PGWT_P6_EXTERNAL_BUILD=1','PGWT_P6_EXTERNAL_BUILD=0') for flag in self.flags]
        try:
            changed_path=directory/('external_rollback.c' if driver else stem+'.c')
            if driver:
                changed_path.write_text('#line 1 '+json.dumps(str(HERE/'external_rollback.c'))+'\n'+changed)
            else:
                changed_path.write_text(prototypes+residue_source(CORE/(stem+'.c'),changed))
            for obj in self.objects:
                if obj.name=='observer.o' and driver:
                    variant_obj=directory/obj.name;self.compile(changed_path,variant_obj,['-DT_DRIVER'])
                    self.inventory_object(variant_obj,wrapper=True)
                    self.markers(changed_path,'observer',['-DT_DRIVER']);objects.append(variant_obj)
                elif obj.name==stem+'.o' and not driver:
                    source=directory/'life-wrapper.c'
                    source_path=self.sources[stem]
                    body=(self.work/(stem+'-wrapper.c')).read_text().replace(str(source_path),str(changed_path))
                    source.write_text(body);variant_obj=directory/obj.name
                    self.compile(source,variant_obj);self.inventory_object(variant_obj,reject=inventory_reject);objects.append(variant_obj)
                else:
                    objects.append(obj)
            binary=directory/'driver'
            result=self.run.invoke(self.cc+self.flags+list(map(str,objects))+['-o',str(binary)],text=True)
            require(result.returncode==0,'T.CONTROLS variant link '+label+' '+result.stdout)
        finally:
            self.flags=saved_flags
        markers=self.static[before_static:];del self.static[before_static:]
        return binary,patch,markers

    def wrapper_control(self):
        config_literal_control()
        # Remove a wrapper on a live public reader, retaining the static
        # inventory and unchanged per-object raw-symbol checker.
        directory=self.work/'wrapper-removal';directory.mkdir()
        anchor='#define fread(...) t_fread(__FILE__,__LINE__,__VA_ARGS__)\n'
        header=self.header.read_text();require(header.count(anchor)==1,'T.INVENTORY control anchor')
        removed=directory/'intercept.h';removed.write_text(header.replace(anchor,''))
        patch=directory/'mutation.diff'
        patch.write_text(''.join(difflib.unified_diff(header.splitlines(keepends=True),removed.read_text().splitlines(keepends=True),fromfile='clean-header',tofile='removed-fread-wrapper')))
        life=directory/'pure_life.c';body=self.life_source.read_text()
        target='size_t got = fread(f->buffer, 1, n, f->handle);'
        require(body.count(target)==1,'T.INVENTORY live reader control anchor')
        life.write_text('extern void t_mutant_reached(void);\n'+residue_source(CORE/'pure_life.c',body.replace(target,'t_mutant_reached();'+target)))
        source=directory/'life-wrapper.c'
        source.write_text((self.work/'pure_life-wrapper.c').read_text().replace(str(self.header),str(removed)).replace(str(self.sources['pure_life']),str(life)))
        obj=directory/'pure_life.o';self.compile(source,obj)
        raw=self.inventory_object(obj,reject=False)
        require(any(libc_family(symbol)=='fread' for symbol in raw),'T.INVENTORY removed wrapper raw precondition')
        binary=directory/'driver'
        command=self.cc+self.flags+[str(obj) if item.name=='pure_life.o' else str(item) for item in self.objects]+['-o',str(binary)]
        linked=self.run.invoke(command,text=True);require(linked.returncode==0,'T.INVENTORY control must link '+linked.stdout)
        for label,driver in (('clean',self.binary),('mutant',binary)):
            trial=directory/label;trial.mkdir();require(not list(trial.iterdir()),'T.RESOURCES wrapper control entry')
            result=self.run.invoke([str(driver),'populated','3','0','-5','65536','rebuild'],cwd=trial,text=True)
            require(result.returncode==0 and 'T_DRIVER PASS witness=populated' in result.stdout,'T.INVENTORY wrapper live witness '+result.stdout[-3000:])
            require(not list(trial.iterdir()),'T.RESOURCES wrapper control residue')
            if label=='mutant': require('T_MUTATED_OPERATION reached=1' in result.stdout,'T.INVENTORY wrapper operation missing')
        rejection=''
        try: self.inventory_object(obj)
        except AssertionError as exc: rejection=str(exc)
        require(rejection.startswith('T.INVENTORY unapproved symbol'),'T.INVENTORY control survived')
        record=dict(name='libc-wrapper',patch=str(patch),raw=raw,rejection=rejection,compile=0,link=0,
                    clean_witness='populated',operation_reached=True,mutant_command=self.run.commands[-2],inventory_command=self.run.commands[-1])
        (self.run.out/'wrapper-control.json').write_text(json.dumps(record,indent=2)+'\n')
        print('T_CONTROL '+json.dumps(record),flush=True)
        print('T_CONTROL wrapper-removal build=0 link=0 raw='+','.join(raw)+' rejected=T.INVENTORY PASS',flush=True)
        assertion('T.INVENTORY',1)
        self.symbol_control()



    def symbol_control(self):
        anchor='int pgwt_life_open(const pgwt_life_config *c, const pgwt_waits_input *in, pgwt_life **out)\n{'
        changed=anchor+'\n    t_mutant_reached();char *t_raw_copy=strdup("inventory-control");\n    if (!t_raw_copy) return -2;\n    free(t_raw_copy);'
        binary,patch,_=self.variant('unknown-symbol',old=anchor,new=changed,inventory_reject=False)
        obj=binary.parent/'pure_life.o'
        commands=[]
        for label,driver in (('clean',self.binary),('mutant',binary)):
            trial=binary.parent/label;trial.mkdir()
            require(not list(trial.iterdir()),'T.RESOURCES symbol control entry')
            result=self.run.invoke([str(driver),'populated','3','0','-5','65536','rebuild'],cwd=trial,text=True)
            require(result.returncode==0 and 'T_DRIVER PASS witness=populated' in result.stdout,'T.INVENTORY symbol control live witness')
            require(not list(trial.iterdir()),'T.RESOURCES symbol control residue')
            if label=='mutant':
                require('T_MUTATED_OPERATION reached=1' in result.stdout,'T.INVENTORY unknown symbol operation missing')
            commands.append(self.run.commands[-1])
        rejection=''
        try: self.inventory_object(obj)
        except AssertionError as exc: rejection=str(exc)
        require(rejection.startswith('T.INVENTORY unapproved symbol') and 'strdup' in rejection,
                'T.INVENTORY unknown-symbol control survived '+rejection)
        record=dict(name='unknown-symbol',patch=str(patch),compile=0,link=0,operation_reached=True,
                    commands=commands,rejection=rejection)
        (self.run.out/'symbol-control.json').write_text(json.dumps(record,indent=2)+'\n')
        print('T_CONTROL '+json.dumps(record),flush=True)
        assertion('T.INVENTORY',1)


def reference_build(run):
    """Separate link of the pinned, complete S closure; shared history only."""
    route=load(HERE/'external_route.py','t_frozen_pins')
    result=run.invoke(['git','cat-file','-t',route.S],text=True)
    require(result.returncode==0 and result.stdout.strip()=='commit','T.CONTINUATION frozen commit missing')
    directory=run.out/'frozen';directory.mkdir()
    for name,pin in sorted(route.PINS.items()):
        data=run.invoke(['git','show',route.S+':src/core/'+name]).stdout
        require(hashlib.sha256(data).hexdigest()==pin,'T.CONTINUATION frozen pin '+name)
        (directory/name).write_bytes(data)
    source=(HERE/'external_rollback.c').read_text()
    transcript=source[source.index('static const void *t_token;'):source.index('static void t_assert(const char *,uint64_t);')]
    history=source.split('/* T_HISTORY_BEGIN: shared verbatim by the candidate and frozen drivers. */',1)[1].split('/* T_HISTORY_END */',1)[0]
    preamble='#define _DARWIN_C_SOURCE\n#define _POSIX_C_SOURCE 200809L\n#define T_HISTORY_REFERENCE 1\nstatic const char *t_route_reason;\nstatic void t_route_event(const char *r) { t_route_reason=r; }\n#define PGWT_LIFE_ROUTE(r) t_route_event(r)\n#include "pure_life.c"\n#include <fcntl.h>\n#include <inttypes.h>\nstatic void t_check(bool ok,const char *id) { if (!ok) { fprintf(stderr,"T_ORACLE FAIL id=%s\\n",id);exit(1); } }\nstatic int t_event(const char *f,unsigned l,const char *op,const void *role,bool inject) { (void)f;(void)l;(void)op;(void)role;(void)inject;return 0; }\nstatic int t_alloc(void *ctx,size_t n,void **out) { (void)ctx;*out=malloc(n);return *out ? 0:-2; }\nstatic void t_release(void *ctx,void *p,size_t n) { (void)ctx;(void)n;free(p); }\n#define t_call_open pgwt_life_open\n#define t_call_rebuild pgwt_life_rebuild\n#define t_call_resume pgwt_life_resume\nint t_waits_project(const pgwt_life *life,const pgwt_waits_sink *sink,pgwt_waits_result *result) { return pgwt_waits_machine_project(life->waits,sink,result); }\n'
    ending='\nint main(int argc,char **argv) {\n if (argc!=3) return 2;\n int token=0;t_token=&token;\n pgwt_waits_memory memory={NULL,t_alloc,t_release};pgwt_life_config config={memory,".",65536,8};\n pgwt_waits_input input={PGWT_STREAM_VALID,t_token,true,7,0,20,{false,0}};\n t_history h;t_history_start(&h,argv[1],&config,&input);\n t_cursor delta;t_delta(&delta,&h,h.cut.W+2);h.data.records[h.data.n++]=delta.records[0];\n h.cut=(pgwt_life_cut){h.cut.W+10,h.cut.W+10,{true,h.cut.W+3},{true,h.cut.W+10},{false,0},false};\n if (!strcmp(argv[2],"resume")) t_history_resume(&h,&delta,&h.cut,"target-resume");\n else t_history_rebuild(&h,"target-rebuild");\n t_check(t_same_file("../history-open.transcript","../history-open.transcript"),"T.CONTINUATION reference transcript read");\n t_history_close(&h);puts("T_REFERENCE PASS");return 0;\n}\n'
    driver=directory/'reference.c';driver.write_text(preamble+transcript+history+ending)
    flags=['-std=c11','-O1','-g','-Wall','-Wextra','-Werror','-pedantic','-I'+str(directory)]
    command=shlex.split(os.environ.get('CC','/usr/bin/clang'))+flags+[str(directory/(name+'.c')) for name in route.PRODUCT]+[str(driver),'-o',str(directory/'driver')]
    result=run.invoke(command,text=True)
    require(result.returncode==0,'T.CONTINUATION reference build '+result.stdout)
    run.track(directory.glob('*'))
    for operation in ('rebuild','resume'):
        history_dir=directory/operation;history_dir.mkdir()
        work=history_dir/'trial';work.mkdir()
        require(not list(work.iterdir()),'T.RESOURCES frozen entry')
        result=run.invoke([str(directory/'driver'),run.args.witness,operation],cwd=work,text=True,
                          env=dict(os.environ,T_HISTORY_DIR=str(history_dir),T_HISTORY_AUX='1',T_COMPOSITION='1'))
        require(result.returncode==0,'T.CONTINUATION reference history '+result.stdout)
        require(not list(work.iterdir()),'T.RESOURCES frozen residue')
    return directory


def composition_receipts(run,reference,label,candidate_directory):
    transitions=[]
    for path in sorted(reference.glob('history-*.transcript')):
        candidate=candidate_directory/path.name
        require(candidate.exists() and candidate.read_bytes()==path.read_bytes(),
                ('T.REPLACEMENT' if run.args.witness=='replace' else 'T.CONTINUATION')+' frozen transcript difference '+path.name)
        transitions.append(dict(transition=path.stem,reference_sha256=sha(path),candidate_sha256=sha(candidate)))
    require(transitions,'T.CONTINUATION no transitions compared')
    (run.out/('composition-'+label+'.json')).write_text(json.dumps(transitions,indent=2)+'\n')
    assertion('T.CONTINUATION',len(transitions))
    if run.args.witness=='replace': assertion('T.REPLACEMENT',len(transitions))


def driver_config_checks(output):
    records=[]
    for line in output.splitlines():
        if line.startswith('T_ASSERT id=T.CONFIG ') or line.startswith('T_CONFIG_CHECKS '):
            record=fields(line)
            require(int(record.get('reached',0))>0 and int(record.get('checked',0))>0,
                    'T.CONFIG driver record has no positive checks')
            require(record['reached']==record['checked'],'T.CONFIG driver count mismatch')
            records.append(int(record['checked']))
    require(len(records)==1,'T.CONFIG missing/ambiguous positive driver record')
    return records[0]


def witness_trial(run,binary,witness,count,fault=0,error=-5,buffer=65536,label='clean',second=0,record=False,mode='normal',operation='rebuild',faults=None,repeat=1,composition=False,perturb=0):
    work=run.out/('trial-'+label)
    work.mkdir()
    require(not list(work.iterdir()),'T.RESOURCES trial entry')
    env=dict(os.environ,T_REACH_FILE=str(run.out/('reach-'+label+'.txt')))
    env.pop('T_HISTORY_AUX',None);env.pop('T_COMPOSITION',None)
    history_directory=run.out/('history-'+label);history_directory.mkdir()
    env['T_HISTORY_DIR']=str(history_directory)
    if composition:
        env['T_HISTORY_AUX']='1'
        env['T_COMPOSITION']='1'
    env['T_HEAP_PERTURB']=str(perturb)
    env['T_MKSTEMP_MODE']=mode
    if repeat>1:
        env['T_REPEAT_FAILURES']=str(repeat)
    if faults is not None:
        env['T_FAILPOINTS']=','.join(map(str,faults))
    elif second:
        env['T_SECOND_FAULT']=str(second)
    if record:
        env['T_RECORD_EVENTS']='1'
        env['T_EVENTS_FILE']=str(run.out/('events-'+label+'.bin'))
    result=run.invoke([str(binary),witness,str(count),str(fault),str(error),str(buffer),operation],cwd=work,env=env,text=True)
    if record and result.returncode==0:
        event_file=Path(env['T_EVENTS_FILE'])
        if event_file.exists():
            with gzip.open(str(event_file)+'.gz','wb') as compressed:
                compressed.write(event_file.read_bytes())
            event_file.unlink()
    # The complete transcript/entry-prefix observers execute in the child.
    # Keep site lines in bounded command logs, print only actual assertions.
    for line in result.stdout.splitlines():
        if line.startswith(('T_ASSERT','T_CALL','T_RETRY','T_CENSUS','T_DRIVER','T_ORACLE','T_APPEND_TOTAL','T_APPEND_RESULT','T_APPEND_REPEAT','T_APPEND_ATTEMPT','T_APPEND_GROWTH','T_APPEND_EQUIVALENCE')):
            print(line,flush=True)
    check_append_outputs([result.stdout])
    require(result.returncode==0,'T.WITNESS trial failed '+label+' '+result.stdout[-3000:])
    if witness=='refused-config' and not (fault or second or faults):
        driver_config_checks(result.stdout)
    require(not list(work.iterdir()),'T.RESOURCES trial residue '+str(work))
    observed=dict(witness=witness,operation=operation,count=count,buffer=buffer,fault=fault,error=error,
                  second=second,mode=mode,faults=faults,command=run.commands[-1],
                  assertions=[line for line in result.stdout.splitlines() if line.startswith('T_ASSERT')],
                  calls=[line for line in result.stdout.splitlines() if line.startswith(('T_CALL','T_CONFIG_RESULT','T_CONFIG_ROLLBACK'))],
                  prefixes=[fields(line) for line in result.stdout.splitlines() if line.startswith('T_PREFIX ')],
                  append=[fields(line) for line in result.stdout.splitlines() if line.startswith(('T_APPEND_BYTES ','T_APPEND_BOUND ','T_APPEND_TOTAL '))],
                  append_failed='T_APPEND_RESULT FAIL' in result.stdout)
    for name in ('before','after'):
        path=run.out/(name+'.transcript')
        if path.exists():
            observed['transcript_'+name+'_sha256']=sha(path)
    (run.out/('receipt-'+label+'.json')).write_text(json.dumps(observed,indent=2)+'\n')
    reach=run.out/('reach-'+label+'.txt')
    if reach.exists():
        print(reach.read_text().splitlines()[0],flush=True)
    result.history_directory=history_directory
    return result


def fields(line):
    return dict(word.split('=',1) for word in line.split()[1:] if '=' in word)


def census(output):
    sites={}
    events=[]
    totals=None
    for line in output.splitlines():
        if line.startswith('T_SITE '):
            value=fields(line)
            sites[int(value['id'])]=value
        elif line.startswith('T_OCC '):
            value=fields(line)
            events.append((int(value['at']),int(value['site'])))
        elif line.startswith('T_CENSUS '):
            totals=fields(line)
        elif line.startswith('T_EVENT_FILE '):
            value=fields(line);path=Path(value['path'])
            data=path.read_bytes() if path.exists() else gzip.open(str(path)+'.gz','rb').read()
            require(len(data)==4*int(value['records']),'T.INVENTORY event file length')
            events=[(at+1,item[0]) for at,item in enumerate(struct.iter_unpack('<I',data))]
    require(totals is not None,'T.INVENTORY missing runtime census')
    return sites,events,totals


def recipe_points(recipe):
    if recipe.get('chain'):
        return list(recipe['chain'])+[(recipe['second'],recipe['key'])]
    if recipe['second']:
        return [(recipe['fault'],recipe['primary_key']),(recipe['second'],recipe['key'])]
    return [(recipe['fault'],recipe['key'])]


def recipe_identity(recipe):
    return (recipe['operation'],recipe['count'],recipe['buffer'],
            tuple(point[0] for point in recipe_points(recipe)),recipe['error'],recipe['mode'])


def extend_recipe(parent,ordinal,key):
    points=recipe_points(parent)
    return dict(parent,second=ordinal,key=key,chain=points,primary_key=points[0][1])


def site_key(site):
    return tuple(site[key] for key in ('file','line','operation','call','phase','role'))


def variants(operation):
    # Callback contracts propagate cancellation and normal IO failures;
    # accountant admission additionally exercises LIMIT and OOM. Libc
    # wrappers expose their real failure sentinel/errno, mapped by product.
    if operation=='alloc':
        return (-1,-2,-5)
    if operation.startswith('hook.') or '.' in operation or operation in ('next','rewind'):
        return (-3,-5)
    return (-3,)


def observer_controls(run,binary):
    controls=(('observer-clean',0,'T_OBSERVERS PASS'),
              ('observer-prefix-bad',1,'T.TRUSTED_BYTES entry prefix'),
              ('observer-transcript-bad',1,'T.TRUSTED_BYTES transcript'),
              ('observer-fd-bad',1,'T.RESOURCES failed call restored'),
              ('observer-charge-bad',1,'T.RESOURCES failed call restored'),
              ('observer-directory-bad',1,'T.RESOURCES final ownership'))
    if run.args.witness in ('resumed','chain','replace'):
        controls+=(('observer-append-clean',0,'T_OBSERVERS PASS append=1'),
                   ('observer-append-bad',1,'T.APPEND successful twin bound'))
    for name,code,message in controls:
        work=run.out/name;work.mkdir()
        require(not list(work.iterdir()),'T.RESOURCES observer control entry')
        result=run.invoke([str(binary),name],cwd=work,text=True)
        require(result.returncode==code and message in result.stdout,'T.OBSERVERS control '+name+' '+result.stdout)
        # These files were deliberately created by this observer unit control.
        expected={'sentinel','twin'} if name=='observer-transcript-bad' else {'sentinel'}
        residual=set(p.name for p in work.iterdir())
        require(residual<=expected,'T.RESOURCES unexplained control residual')
        for path in work.iterdir():
            require(path.is_file(),'T.RESOURCES control residual type')
            path.unlink()
        require(not list(work.iterdir()),'T.RESOURCES observer control cleanup')
        print(f'T_OBSERVER_CONTROL name={name} exit={code} intended={message!r} PASS',flush=True)
    (run.out/'observer-controls.json').write_text(json.dumps(controls,indent=2)+'\n')



def check_external_reach(path):
    value=fields(path.read_text().splitlines()[0])
    require(all(int(value[name])>0 for name in ('waits','accounting','ordinals','indexes','cow','sorter')),
            'T.EXTERNAL_REACH missing clean external stage '+str(path))
    return sum(map(int,value.values()))


def check_append_outputs(outputs):
    failures=sum('T_APPEND_RESULT FAIL' in output or 'T_ORACLE FAIL id=T.APPEND' in output for output in outputs)
    require(not failures,'T.APPEND bounds exceeded in '+str(failures)+' trials; all other witness oracles completed')


def check_assertion_mapping(required,lines):
    observed=set()
    for line in lines:
        if not line.startswith('T_ASSERT ') or not line.endswith(' PASS'): continue
        row=fields(line)
        if int(row.get('reached',0))>0 and int(row.get('checked',0))>0:
            observed.add(row['id'])
    require(set(required)<=observed,'T.INVENTORY missing assertion mapping '+repr(sorted(set(required)-observed)))


def sizing_choice(run,current):
    names={'empty','populated','refused-config','resumed','chain','replace','page','ordering'}
    paths=[Path(__file__),HERE/'external_rollback.c']
    paths += [CORE/(stem+'.c') for stem in ('pure_stream','pure_waits','pure_accounting','pure_life_build','pure_sort','pure_life')]
    paths += sorted(CORE.glob('*.h'))
    sources={str(path):sha(path) for path in paths}
    measured={current['witness']:current}
    for path in sorted(run.out.parent.glob('*/pilot.json'),key=lambda p:p.stat().st_mtime):
        value=json.loads(path.read_text())
        if (value.get('qualified') and value.get('sources')==sources and
                value.get('compiler')==current['compiler'] and value['witness']!=current['witness']):
            measured[value['witness']]=value
    complete=names<=measured.keys()
    budget=run.args.witness_budget_seconds
    default=budget==600
    forecast=sum(value['all_seconds'] if value['all_seconds']<=budget else value['first_seconds'] for value in measured.values()) if complete and default else None
    selected='all' if (not default or complete and forecast<=40*60) and current['all_seconds']<=budget else 'first' if current['first_seconds']<=budget else 'incomplete'
    return dict(selected=selected,complete_mac_forecast_seconds=forecast,
                witness_budget_seconds=budget,
                complete_mac_forecast='not applicable: non-default witness budget' if not default else 'measured pilots' if complete else 'pending '+','.join(sorted(names-measured.keys())),
                sources=sources,qualified=False)


CONTROL_OWNERS={
    'populated':('late-drain','candidate-close','persisted-byte','sink-error','remove','phase-end','scope-restore','callback-wrapper','ordinary-route'),
    'replace':('replacement-provenance',),
    'chain':('refresh',),
    'resumed':('tail-byte','tail-repeat'),
    'page':('page-inclusive','page-loop','page-reset'),
    'refused-config':('config-zero','config-small'),
    'ordering':tuple('cleanup-assignment-'+str(site) for site in (237,269,295,2334,2344,2346)),
}
CONTROL_TARGETS={
    'config-zero':'T.CONFIG','config-small':'T.CONFIG',
    'late-drain':'T.COMMIT','candidate-close':'T.CANDIDATE_NULL','persisted-byte':'T.TRUSTED_BYTES',
    'sink-error':'T.ERROR','remove':'T.RESOURCES','phase-end':'T.PHASES','scope-restore':'T.PHASES',
    'callback-wrapper':'T.INVENTORY','ordinary-route':'T.EXTERNAL_REACH',
    'replacement-provenance':'T.REPLACEMENT','refresh':'T.CONTINUATION','tail-byte':'T.APPEND','tail-repeat':'T.APPEND',
    'page-inclusive':'T.PAGING','page-loop':'T.PAGING','page-reset':'T.PAGING',
}



def concurrency_controls(run):
    require(run.args.machines==256,'T.CONCURRENCY only 256 authorised')
    print('T_REQUIRED witness=concurrency ids=T.CONFIG_LITERALS,T.EXTERNAL_REACH,T.RESOURCES,T.CONCURRENCY,T.CONTROLS,T.QUALIFICATION',flush=True)
    concurrency=load(HERE/'concurrency.py','t_control_concurrency');run.track([HERE/'concurrency.py'])
    records=[]
    for variant in ('released','skip-release'):
        child_args=argparse.Namespace(**vars(run.args));child_args.out=run.out/variant
        child=Run(child_args)
        try:
            binary=reuse_build(child,skip_release=variant=='skip-release')
            labels=('released','inflated-charge') if variant=='released' else ('skip-release',)
            for label in labels:
                directory=child.out/('trial-'+label);directory.mkdir()
                require(not list(directory.iterdir()),'T.RESOURCES concurrency entry')
                reach=child.out/('reach-'+label+'.txt')
                real_run=subprocess.run
                def invoke(command,**kw):
                    return child.invoke(command,env=dict(os.environ,T_REACH_FILE=str(reach)),**kw)
                try:
                    subprocess.run=invoke
                    concurrency.cell(binary,directory,run.args.machines,label,red=label!='released',inflate=label=='inflated-charge')
                finally:
                    subprocess.run=real_run
                require(not list(directory.iterdir()),'T.RESOURCES concurrency residual')
                assertion('T.EXTERNAL_REACH',check_external_reach(reach))
                assertion('T.RESOURCES',1)
                if label=='inflated-charge':
                    patch=child.out/'inflate-command.diff'
                    patch.write_text('- --p6-concurrency\n+ --p6-concurrency-inflate\n')
                else:
                    patch=child.out/'build/mutation.diff' if label=='skip-release' else None
                record=dict(name=label,command=child.commands[-1],patch=str(patch) if patch else None,
                            rejected='T.CONCURRENCY' if label!='released' else None,
                            precondition='unchanged concurrency.cell requires successful serial work, intended resource assertion and reach')
                records.append(record)
                print('T_CONTROL '+json.dumps(record),flush=True)
                assertion('T.CONCURRENCY',1)
                if label!='released': assertion('T.CONTROLS',1)
        finally:
            child.finish()
    (run.out/'controls.json').write_text(json.dumps(records,indent=2)+'\n')
    assertion('T.QUALIFICATION',len(records))
    print('T_CONTROLS PASS witness=concurrency survivors=0 missing=0',flush=True)


def semantic_controls(run):
    args=run.args;names=CONTROL_OWNERS.get(args.witness)
    require(names,'T.CONTROLS witness owns no implemented controls '+str(args.witness))
    required={'T.CONFIG','T.INVENTORY','T.EXTERNAL_REACH','T.CONTROLS','T.QUALIFICATION'}
    required|={'T.FIRST_ERROR' if name.startswith('cleanup-assignment-') else CONTROL_TARGETS[name] for name in names}
    print('T_REQUIRED witness='+args.witness+' mode=controls ids='+','.join(sorted(required)),flush=True)
    builder=WitnessBuild(run);binary=builder.build();records=[]
    reference=reference_build(run) if args.witness in ('resumed','chain','replace') else None
    operation='page-cow' if args.witness=='page' else 'resume' if reference else 'replay' if args.witness=='populated' else 'rebuild'
    clean=witness_trial(run,binary,args.witness,3,label='control-clean',operation=operation,record=True,composition=reference is not None,
        buffer=0 if args.witness=='refused-config' else 65536)
    assertion('T.CONFIG',driver_config_checks(clean.stdout) if args.witness=='refused-config' else 1)
    assertion('T.EXTERNAL_REACH',check_external_reach(run.out/'reach-control-clean.txt'))
    if reference: composition_receipts(run,reference/operation,'control-clean',clean.history_directory)
    sites,events,_=census(clean.stdout)
    def last(op):
        selected=[at for at,index in events if sites[index]['operation']==op]
        require(selected,'T.CONTROLS missing clean precondition '+op)
        return selected[-1]
    def first(op):
        selected=[at for at,index in events if sites[index]['operation']==op]
        require(selected,'T.CONTROLS missing clean precondition '+op)
        return selected[0]
    # Candidate controls need a successful implementation followed by drain.
    rebuild=None
    if args.witness=='populated':
        rebuild=witness_trial(run,binary,args.witness,3,label='control-rebuild',operation='rebuild',record=True)
    for name in names:
        target_operation=operation;fault=0;error=-5;driver=False;ordinary=False;intended=None;stem='pure_life'
        if name == 'config-zero':
            old='if (!normalized->buffer_bytes) normalized->buffer_bytes = 65536;'
            new='if (!normalized->buffer_bytes) { t_mutant_reached();normalized->buffer_bytes = 0; }'
            intended='T.CONFIG'
        elif name == 'config-small':
            old='if (sorts && normalized->buffer_bytes < PGWT_LB_MIN_BUFFER) return -4;'
            new='if (sorts && normalized->buffer_bytes < PGWT_LB_MIN_BUFFER) { t_mutant_reached(); }'
            intended='T.CONFIG'
        elif name in ('late-drain','candidate-close','persisted-byte'):
            rs,rebuild_events,_=census(rebuild.stdout);target_operation='rebuild'
            close=[at for at,index in rebuild_events if rs[index]['operation']=='hook.close']
            require(close,'T.CONTROLS late-close precondition');fault=close[-1]
            if name=='late-drain':
                old='    return released; \\\n'
                new='    if (!rc && released) { t_mutant_reached();return 0; } return released; \\\n'
                intended='T.COMMIT'
            elif name=='candidate-close':
                old='        (void)close_output(*out);*out = NULL;reset_step; \\\n'
                new='        t_mutant_reached(); \\\n'
                intended='T.CANDIDATE_NULL'
            else:
                old='    int released = life_call_end(&call, rc); \\\n'
                new='    int released = life_call_end(&call, rc); if (released) t_mutant_corrupt_trusted(); \\\n'
                intended='T.TRUSTED_BYTES'
        elif name=='sink-error':
            old='        LTRY(sink->emit(sink->ctx, &item));'
            new='        int t_sink_error=sink->emit(sink->ctx,&item);if (t_sink_error) t_mutant_reached();'
            fault=first('read.emit');intended='T.ERROR'
        elif name=='remove':
            old='            int removed = remove(f->path);'
            new='            t_mutant_reached();int removed = 0;'
            intended='T.RESOURCES'
        elif name=='phase-end':
            old='    PGWT_REBUILD_PHASE("raw_ordinal_index", 0, 0);'
            new='    t_mutant_reached();'
            stem='pure_life_build'
            target_operation='rebuild';intended='T.PHASES'
        elif name=='scope-restore':
            old='        pgwt_sort_build_disk_scope(call->previous, call->reporter, &owner, &report);'
            new='        pgwt_sort_build_disk_scope(NULL, NULL, &owner, &report);t_mutant_reached();'
            stem='pure_life_build';target_operation='rebuild';intended='T.PHASES'
        elif name=='callback-wrapper':
            old='int rc=t_event(__FILE__,__LINE__,"cursor.next",NULL,true);'
            new='int rc=(t_mutant_reached(),0);'
            driver=True;target_operation='rebuild';intended='T.INVENTORY'
        elif name=='ordinary-route':
            old=new='';ordinary=True;target_operation='rebuild';intended='T.EXTERNAL_REACH'
        elif name=='replacement-provenance':
            old='        if (!rc) rc = file_write(&m->raw, &r, sizeof(r));'
            new='        if (r.record.val==UINT32_C(0x05000002)) { t_mutant_reached();r.record.val=UINT32_C(0x05000001); } if (!rc) rc = file_write(&m->raw, &r, sizeof(r));'
            intended='T.REPLACEMENT'
        elif name=='refresh':
            old='        LTRY(pgwt_accounting_live_adjust_pair(life->cumulative, life->trailing, &cursor, cumulative, trailing, insert != 0));'
            new='        (void)cursor;(void)cumulative;t_mutant_reached();'
            intended='T.CONTINUATION'
        elif name=='tail-byte':
            old='    int released = life_call_end(&call, rc); \\\n'
            new='    int released = life_call_end(&call, rc); if (released) t_mutant_append(); \\\n'
            fault=last('hook.flush');intended='T.APPEND'
        elif name=='tail-repeat':
            old='                t_sizes_measure(&failed,"repeated-total");t_sizes increment=failed;increment.total=0;'
            new='                t_mutant_append_repeat(&failed);'+old.strip()
            driver=True;fault=last('hook.flush');intended='T.APPEND'
        elif name=='page-inclusive':
            old='index_lower(t, PGWT_A_OBSERVATION, after_id, false, true, &position)'
            new='(t_mutant_reached(),index_lower(t, PGWT_A_OBSERVATION, after_id, false, false, &position))'
            intended='T.PAGING'
        elif name=='page-loop':
            old='        last = (pgwt_waits_optional){true, item.value.observation.id};'
            new=old+'t_mutant_reached();*last_id=last;'
            intended='T.PAGING'
        elif name=='page-reset':
            old='    if (last_id) *last_id = ((pgwt_waits_optional){false, 0}); if (more) *more = false)'
            new='    t_mutant_reached())'
            fault=last('hook.close');intended='T.PAGING'
        elif name.startswith('cleanup-assignment-'):
            ordering_site=int(name.rsplit('-',1)[1])
            expression='injected ? injected : closed ? -3 : 0' if ordering_site==237 else 'injected ? injected : removed ? -3 : 0' if ordering_site==269 else 'released' if ordering_site==295 else 'second'
            old=f'if (!rc) rc = {expression};t_order_seen({ordering_site},'
            new=f't_mutant_reached();rc = {expression};t_order_seen({ordering_site},'
            intended='T.FIRST_ERROR'
        else: raise AssertionError('T.CONTROLS unknown '+name)
        if name.startswith('cleanup-assignment-'):
            directory=run.out/('clean-'+name);directory.mkdir()
            baseline=run.invoke([str(binary),'ordering',str(ordering_site),'1'],cwd=directory,text=True)
            require(baseline.returncode==0,'T.CONTROLS clean ordering '+baseline.stdout)
            require(not list(directory.iterdir()),'T.RESOURCES clean ordering residue')
        else:
            baseline=witness_trial(run,binary,args.witness,3,fault,error,label='baseline-'+name,operation=target_operation,buffer=256 if name=='config-small' else 0 if name=='config-zero' else 65536,composition=reference is not None,repeat=3 if name in ('tail-byte','tail-repeat') else 1)
            if reference: composition_receipts(run,reference/target_operation,'baseline-'+name,baseline.history_directory)
        baseline_record=run.commands[-1]
        mutant,patch,markers=builder.variant(name,old=old,new=new,driver=driver,ordinary=ordinary,stem=stem)
        directory=run.out/('mutant-'+name);directory.mkdir()
        require(not list(directory.iterdir()),'T.RESOURCES mutant entry')
        reach=run.out/('mutant-reach-'+name+'.txt');history=run.out/('mutant-history-'+name);history.mkdir()
        environment=dict(os.environ,T_REACH_FILE=str(reach),T_HISTORY_DIR=str(history))
        environment.pop('T_COMPOSITION',None);environment.pop('T_HISTORY_AUX',None)
        if reference: environment['T_COMPOSITION']='1'
        if name in ('tail-byte','tail-repeat'): environment['T_REPEAT_FAILURES']='3'
        argv=[str(mutant),'ordering',str(ordering_site),'1'] if name.startswith('cleanup-assignment-') else [str(mutant),args.witness,'3',str(fault),str(error),'256' if name=='config-small' else '0' if name=='config-zero' else '65536',target_operation]
        result=run.invoke(argv,cwd=directory,env=environment,text=True)
        reached='T_MUTATED_OPERATION reached=1' in result.stdout
        rejection='';rejection_receipt=''
        try:
            if result.returncode:
                require(result.returncode==1,'T.CONTROLS crash is not a kill '+name)
                oracle=re.findall(r'T_ORACLE FAIL id=(T\.[A-Z_]+)',result.stdout)
                require(oracle and oracle[-1]==intended,'T.CONTROLS unrelated rejection '+name+' '+result.stdout[-3000:])
                rejection=oracle[-1]
                rejection_receipt=next(line for line in result.stdout.splitlines() if 'T_ORACLE FAIL id='+intended in line)
            elif name=='callback-wrapper': builder.callback_inventory(markers)
            elif name=='ordinary-route': check_external_reach(reach)
            elif name in ('tail-byte','tail-repeat'): check_append_outputs([result.stdout])
            elif reference: composition_receipts(run,reference/target_operation,'mutant-'+name,history)
        except AssertionError as exc:
            require(str(exc).startswith(intended+' '),'T.CONTROLS unrelated checker rejection '+name+' '+str(exc))
            rejection=intended;rejection_receipt=str(exc)
        require(reached,'T.CONTROLS missing mutated operation '+name)
        require(rejection==intended,'T.CONTROLS survivor '+name)
        record=dict(name=name,witness=args.witness,patch=str(patch),clean_command=baseline_record,
                    clean_exit=baseline.returncode,mutant_command=run.commands[-1],reached=reached,
                    reach_receipts=[line for line in result.stdout.splitlines() if line.startswith('T_MUTAT')],
                    rejected=intended,rejection_receipt=rejection_receipt,residual_paths=[str(path) for path in directory.iterdir()],
                    residual_reason='retained failed-oracle reproducer; never reported as a clean trial')
        records.append(record)
        (run.out/'controls.json').write_text(json.dumps(records,indent=2)+'\n')
        print('T_CONTROL '+json.dumps(record),flush=True);assertion(intended,1);assertion('T.CONTROLS',1)
    if args.witness=='populated':
        builder.wrapper_control();assertion('T.CONTROLS',1)
    assertion('T.QUALIFICATION',len(run.commands))
    print(f'T_CONTROLS PASS witness={args.witness} survivors=0 missing=0',flush=True)


def runtime_inventory(run,builder,outputs):
    reached=set()
    helpers={}
    helper_witnesses={}
    for output in outputs:
        sites,_,_=census(output)
        reached.update((s['file'],int(s['line']),s['operation']) for s in sites.values())
    for path in run.out.glob('reach-*.txt'):
        for line in path.read_text().splitlines():
            if line.startswith('T_HELPER '):
                value=fields(line);name=value['name'];count=int(value['count'])
                if name not in helpers or count>helpers[name]:
                    helpers[name]=count
                    helper_witnesses[name]=dict(calls=count,witness=run.args.witness,receipt=str(path),scope='whole successful trial process')
    operations={operation for _,_,operation in reached}
    common={'alloc','release','cursor.rewind','cursor.next','accounting.cursor.rewind',
            'accounting.cursor.next','feed.replay','accounting.emit','adapter.read',
            'adapter.cow_key','adapter.node'}
    if run.args.witness=='page':
        common={'page.emit','page.provenance','hook.read','hook.close'}
    elif run.args.witness=='refused-config':
        common={'alloc','release'}  # Refusal can precede cursor/COW/live construction.
    else:
        common|={'adapter.word_code','adapter.raw','adapter.index','waits.emit','provenance.read','json.write'}
    require(common<=operations,'T.INVENTORY missing required callback classes '+repr(sorted(common-operations)))
    if run.args.witness=='populated':
        require({'read','write','lseek','unlink','close'}<=operations,'T.INVENTORY sorter spill classes not reached')
    static={(s['file'],s['line'],s['operation']) for s in builder.static if s['kind'] in ('libc','hook','callback-target')}
    unmatched=reached-static
    # Void release targets are present in markers even though never injected.
    require(not unmatched,'T.INVENTORY runtime site without static marker '+repr(sorted(unmatched)))
    residue=[]
    for site in builder.static:
        key=(site['file'],site['line'],site['operation'])
        if key not in reached:
            residue.append(dict(site,reason='not reached by this witness; callback construction/invocation seams are separate from wrapped targets'))
    (run.out/'unreached-sites.json').write_text(json.dumps(residue,indent=2)+'\n')

    order_reached={}
    for output in outputs:
        for line in output.splitlines():
            if line.startswith('T_ORDER_RESIDUE '):
                row=fields(line);key=(row['file'],int(row['line']))
                order_reached[key]=max(order_reached.get(key,0),int(row['reached']))
    ordering=[]
    original=(CORE/'pure_life.c').read_text()
    observed=ordering_source(original).split('\n',3)[3]
    require(len(original.splitlines())==len(observed.splitlines()),'T.FIRST_ERROR line-preserving instrumentation')
    mandatory_lines={number for number,line in enumerate(observed.splitlines(),1) if 't_order_seen(' in line}
    require(len(mandatory_lines)==6,'T.FIRST_ERROR mandatory statement inventory')
    for path in sorted(CORE.glob('*.c')):
        if path.stem not in builder.sources: continue
        for number,line in enumerate(path.read_text().splitlines(),1):
            guarded=re.search(r'if\s*\(!rc\)\s*rc\s*=',line)
            returned=re.search(r'return\s+rc\s*\?\s*rc\s*:',line)
            if guarded or returned:
                ordering.append(dict(file=str(path),line=number,operation='guarded-rc-assignment' if guarded else 'first-rc-return',source=line.strip(),
                                     reached=order_reached.get((str(path),number),0),mandatory_site=path.name=='pure_life.c' and number in mandatory_lines))
    (run.out/'ordering-residue.json').write_text(json.dumps(ordering,indent=2)+'\n')
    (run.out/'helper-reach.json').write_text(json.dumps(helpers,indent=2)+'\n')
    (run.out/'helper-reach-details.json').write_text(json.dumps(helper_witnesses,indent=2)+'\n')
    if run.args.witness=='chain':
        require(all(helpers.get(name,0)>0 for name in HELPERS),'T.CONTINUATION required chain helper missing '+repr([name for name in HELPERS if not helpers.get(name,0)]))
    assertion('T.INVENTORY',len(reached))
    external=0
    for path in run.out.glob('reach-clean-*.txt'):
        value=fields(path.read_text().splitlines()[0])
        external+=check_external_reach(path)
    require(external>0,'T.EXTERNAL_REACH no same-process receipt')
    assertion('T.EXTERNAL_REACH',external)


def fault_rows(run):
    args=run.args
    require(args.witness in ('empty','populated','refused-config','resumed','chain','replace','page','ordering'),
            'INCOMPLETE: '+str(args.witness)+' public composition remains incomplete')
    require(not args.controls,'INCOMPLETE: controls remain unimplemented')
    required=('T.CONFIG','T.INVENTORY','T.EXTERNAL_REACH','T.CANDIDATE_NULL','T.COMMIT','T.TRUSTED_BYTES','T.ERROR','T.RESOURCES','T.APPEND','T.PHASES','T.QUALIFICATION')
    if args.witness in ('resumed','chain','replace'):
        required+=('T.CONTINUATION',)
    if args.witness=='replace':
        required+=('T.REPLACEMENT',)
    if args.witness=='ordering':
        required+=('T.FIRST_ERROR',)
    if args.witness=='page':
        required=('T.CONFIG','T.INVENTORY','T.EXTERNAL_REACH','T.PAGING','T.ERROR','T.TRUSTED_BYTES','T.RESOURCES','T.COMMIT','T.APPEND','T.QUALIFICATION')
    if args.witness=='refused-config':
        required=tuple(value for value in required if value!='T.ERROR')
    print('T_REQUIRED witness='+args.witness+' ids='+','.join(required),flush=True)
    definition=dict(witness=args.witness,required_assertions=required,
                    transcript=['waits-project','full-accounting-replay','project/range per fixed window',
                                'catalog','live-project summary+segments','observations after 0 limit 1 until exhausted'],
                    failure_scope=('public observations on empty, initial and COW generations' if args.witness=='page' else 'named cleanup boundaries with distinct -5/-6 hooks; public rebuild/replay faults and close/removal rows' if args.witness=='ordering' else 'public rebuild from a genuine READY child and public nonempty resume' if args.witness in ('resumed','chain','replace') else 'public rebuild' if args.witness!='refused-config' else 'public open, then rebuild if open succeeds'),
                    buffers=[0,256] if args.witness=='refused-config' else [65536],fan_in=8,
                    public_sequence=('open(empty) -> rebuild(gapped observation IDs) -> nonempty READY resume -> full replay ID oracle -> observations matrix/failure/retries on each generation -> close all' if args.witness=='page' else 'open -> rebuild -> public replay/rebuild faults and retries; real static release/close/call-end probes; COW/origin public closes; transient/persistent libc removal; close all' if args.witness=='ordering' else 'open -> witness history -> target public call -> rollback/retry -> close all'))
    (run.out/'witness-definition.json').write_text(json.dumps(definition,indent=2)+'\n')
    builder=WitnessBuild(run);binary=builder.build()
    reference=reference_build(run) if args.witness in ('resumed','chain','replace') else None
    observer_controls(run,binary)
    for name in ('anchor-nonexistent','anchor-permission','anchor-descriptors'):
        directory=run.out/name;directory.mkdir()
        require(not list(directory.iterdir()),'T.RESOURCES anchor entry')
        result=run.invoke([str(binary),name],cwd=directory,text=True)
        skipped=(name=='anchor-permission' and os.geteuid()==0 and
                 'T_ANCHOR SKIP name=anchor-permission reason=effective-root scratch=empty' in result.stdout)
        require(result.returncode==0 and ('T_ANCHOR PASS scratch=empty' in result.stdout or skipped),'T.ANCHOR '+result.stdout)
        require(not list(directory.iterdir()),'T.RESOURCES anchor residue')
        for line in result.stdout.splitlines():
            if line.startswith(('T_REAL_','T_ANCHOR','T_ASSERT')):
                print(line,flush=True)
    ordering_outputs=ordering_rows(run,binary) if args.witness=='ordering' else []
    clean=[]
    repeated_outputs=[]
    targets=(('rebuild',3),('replay',3)) if args.witness=='ordering' else (('page-initial',3),('page-cow',3),('page-empty',0)) if args.witness=='page' else (('rebuild',3),('resume',1)) if reference else (('rebuild',0),('rebuild',3)) if args.witness=='empty' else (('rebuild',512),('replay',3)) if args.witness=='populated' else (('rebuild',3),)
    buffers=(0,256) if args.witness=='refused-config' else (65536,)
    for operation,count in targets:
        for buffer in buffers:
            result=witness_trial(run,binary,args.witness,count,buffer=buffer,label=f'clean-{operation}-{count}-{buffer}',record=True,operation=operation,composition=reference is not None)
            clean.append((count,buffer,operation,result.stdout))
            baseline_sites,baseline_events,_=census(result.stdout)
            baseline=[site_key(baseline_sites[index]) for _,index in baseline_events]
            print(f'T_HEAP_KEYS witness={args.witness} operation={operation} count={count} buffer={buffer} setting=0 opportunities={len(baseline)} keys={len(baseline_sites)} identical=1',flush=True)
            for setting in (1,2):
                perturbed=witness_trial(run,binary,args.witness,count,buffer=buffer,
                    label=f'heap-{setting}-{operation}-{count}-{buffer}',record=True,
                    operation=operation,composition=reference is not None,perturb=setting)
                ps,pe,_=census(perturbed.stdout)
                keys=[site_key(ps[index]) for _,index in pe]
                require(keys==baseline,'T.INVENTORY heap perturbation changed census keys witness='+args.witness+' setting='+str(setting))
                require(sorted(site_key(value) for value in ps.values())==sorted(site_key(value) for value in baseline_sites.values()),
                    'T.INVENTORY heap perturbation changed site set')
                print(f'T_HEAP_KEYS witness={args.witness} operation={operation} count={count} buffer={buffer} setting={setting} opportunities={len(keys)} keys={len(ps)} identical=1',flush=True)
            if reference:
                composition_receipts(run,reference/operation,f'{operation}-{count}-{buffer}',result.history_directory)
    if reference:
        resume_output=next(out for _,_,operation,out in clean if operation=='resume')
        sites,events,_=census(resume_output)
        late=[ordinal for ordinal,index in events if sites[index]['operation']=='hook.flush']
        require(late,'T.APPEND no observed late flush for repeated failures')
        repeated=witness_trial(run,binary,args.witness,1,late[-1],-5,label='append-repeated',operation='resume',repeat=3,composition=True)
        repeated_outputs.append(repeated.stdout)
        check_append_outputs(repeated_outputs)
        composition_receipts(run,reference/'resume','append-repeated',repeated.history_directory)
        # Prove the same full-transcript comparator rejects an altered field.
        changed=repeated.history_directory/'history-target-resume.transcript';original=changed.read_bytes()
        require(original,'T.CONTINUATION mutation precondition')
        try:
            changed.write_bytes(original+b'BROKEN_TRANSITION\n')
            rejected=False
            try:
                composition_receipts(run,reference/'resume','composition-control',repeated.history_directory)
            except AssertionError as exc:
                rejected=str(exc).startswith(('T.CONTINUATION frozen transcript difference','T.REPLACEMENT frozen transcript difference'))
            require(rejected,'T.CONTINUATION composition observer survived')
        finally:
            changed.write_bytes(original)
        print('T_COMPOSITION_CONTROL clean=PASS changed_transcript=rejected oracle=T.CONTINUATION',flush=True)
        (run.out/'append-repeated-command.json').write_text(json.dumps(run.commands[-1],indent=2)+'\n')
        samples={}
        totals={}
        growth=None
        attempts=[]
        for line in repeated.stdout.splitlines():
            value=fields(line)
            if line.startswith('T_APPEND_BYTES '):
                samples.setdefault(value['sample'],{})[value['logical']]={key:int(value[key]) for key in ('entry','after','added')}
            elif line.startswith('T_APPEND_TOTAL '):
                totals[value['sample']]=int(value['added'])
            elif line.startswith('T_APPEND_ATTEMPT '):
                attempts.append({key:int(item) for key,item in value.items()})
            elif line.startswith('T_APPEND_GROWTH '):
                growth={key:int(item) for key,item in value.items()}
        require(growth and growth['N']>1,'T.APPEND repeated-growth receipt missing')
        (run.out/'append-summary.json').write_text(json.dumps(dict(witness=args.witness,samples=samples,totals=totals,growth=growth,attempts=attempts,
            command=run.commands[-1],same_delta=True,entry_equivalence='canonical transcript and independent per-logical-file OS sizes',
            successful_retry_transcript='byte equal to successful twin',directory_after_all_handles='empty'),indent=2)+'\n')
    fixed=time.monotonic()-run.start
    primary=[]
    samples=[]
    initial_keys=set()
    outputs=ordering_outputs+repeated_outputs+[out for _,_,_,out in clean]
    for count,buffer,public_operation,output in clean:
        sites,events,total=census(output)
        require(len(events)==int(total['opportunities']),'T.INVENTORY event inventory differs from census')
        initial_keys.update(site_key(s) for s in sites.values())
        by_operation={}
        for ordinal,index in events:
            site=sites[index]
            for error in variants(site['operation']):
                for mode in (('unchanged','altered') if site['operation']=='mkstemp' else ('normal',)):
                    primary.append(dict(operation=public_operation,count=count,buffer=buffer,fault=ordinal,error=error,mode=mode,second=0,key=site_key(site)))
            by_operation.setdefault(site['operation'],[]).append((ordinal,index))
        for operation_class,entries in by_operation.items():
            selected=sorted(set((0,len(entries)//2,len(entries)-1)))
            for at in selected:
                ordinal,index=entries[at]
                for error in variants(operation_class):
                    for mode in (('unchanged','altered') if operation_class=='mkstemp' else ('normal',)):
                        samples.append(dict(operation=public_operation,count=count,buffer=buffer,fault=ordinal,error=error,mode=mode,second=0,key=site_key(sites[index])))
    samples=list({recipe_identity(r):r for r in samples}.values())
    measured=[]
    cleanup={}
    completed=set()

    def execute(recipe,label):
        before=time.monotonic()
        result=witness_trial(run,binary,args.witness,recipe['count'],recipe['fault'],recipe['error'],
                             label=label,second=recipe['second'],record=True,buffer=recipe['buffer'],mode=recipe['mode'],operation=recipe['operation'],faults=[point[0] for point in recipe_points(recipe)])
        duration=time.monotonic()-before
        measured.append(duration);outputs.append(result.stdout)
        completed.add(recipe_identity(recipe))
        sites,events,_=census(result.stdout)
        target=recipe['second'] or recipe['fault']
        require(target<=len(events),'T.INVENTORY intended target missing from event stream')
        actual_key=site_key(sites[events[target-1][1]])
        require(actual_key==tuple(recipe['key']),'T.INVENTORY intended site differs from injected site '+repr((recipe['key'],actual_key)))
        for ordinal,key in recipe_points(recipe)[:-1]:
            actual_precondition=site_key(sites[events[ordinal-1][1]])
            require(actual_precondition==tuple(key),'T.INVENTORY cleanup precondition differs')
        receipt_path=run.out/('receipt-'+label+'.json')
        receipt=json.loads(receipt_path.read_text())
        receipt['intended_site']=recipe['key'];receipt['actual_site']=actual_key;receipt['target_match']=True;receipt['preconditions']=recipe_points(recipe)[:-1]
        receipt_path.write_text(json.dumps(receipt,indent=2)+'\n')
        for ordinal,index in events:
            site=sites[index];key=site_key(site)
            if key not in initial_keys and ordinal>target:
                if key not in cleanup:
                    cleanup[key]=dict(parent=recipe,events=[],site=site)
                if cleanup[key]['parent']==recipe:
                    cleanup[key]['events'].append(ordinal)
        return result

    for index,recipe in enumerate(samples):
        execute(recipe,'pilot-'+str(index))
    # Secondary cleanup keys discovered after sampled primary failures get
    # their own deliberately later failure, preserving the primary code.
    secondary=[]
    secondary_ids=set()
    secondary_index=0
    while True:
        for key,value in list(cleanup.items()):
            for ordinal in value['events']:
                extra=extend_recipe(value['parent'],ordinal,key)
                identity=recipe_identity(extra)
                if identity not in secondary_ids:
                    secondary.append(extra);secondary_ids.add(identity)
        if secondary_index>=len(secondary):
            break
        execute(secondary[secondary_index],'cleanup-pilot-'+str(secondary_index))
        secondary_index+=1
    all_recipes=primary+secondary
    first={}
    for recipe in all_recipes:
        # Different error variants remain distinct selected trials.
        first.setdefault((recipe['operation'],recipe['count'],recipe['buffer'],tuple(recipe['key']),recipe['error'],recipe['mode'],bool(recipe['second'])),recipe)
    O=len(all_recipes);K=len(first);t=max(measured)
    b=fixed
    all_seconds=b+2*O*t;first_seconds=b+2*K*t
    # Other not-yet-measured witnesses retain their separate required rows;
    # this rule never treats an unknown complete forecast as zero.
    pilot=dict(witness=args.witness,O_w=O,K_w=K,t_w=t,b_w=b,
               all_seconds=all_seconds,first_seconds=first_seconds,compiler=builder.cc,
               scratch_high=run.high,log_high=run.log_high,
               first_recipe_count=len(first),cleanup_keys=len(cleanup))
    pilot.update(sizing_choice(run,pilot));selected=pilot['selected']
    (run.out/'recipes-all.json').write_text(json.dumps(all_recipes,indent=2)+'\n')
    (run.out/'recipes-first.json').write_text(json.dumps(list(first.values()),indent=2)+'\n')
    runtime_inventory(run,builder,outputs)
    if args.witness=='page': paging_receipts(run,outputs)
    pilot['qualified']=True
    (run.out/'pilot.json').write_text(json.dumps(pilot,indent=2)+'\n')
    print('T_PILOT_MEASURE '+json.dumps(pilot),flush=True)
    assertion('T.CONFIG',sum(driver_config_checks(output) for _,_,_,output in clean)
              if args.witness=='refused-config' else len(targets)*len(buffers))
    assertion('T.QUALIFICATION',len(run.commands))
    require(selected!='incomplete','INCOMPLETE: neither sites mode fits the measured witness budget')
    if args.pilot:
        if args.sanitize:
            print('T_SANITIZER PASS asan=clean ubsan=clean reports=0',flush=True)
        print(f'T_PILOT PASS witness={args.witness} measured=1',flush=True)
        return
    require(args.failures and args.sites,'F row requires --failures and --sites')
    # Until every P row supplies the complete 40-minute forecast, use first;
    # never silently choose all from an incomplete full-row forecast.
    require(args.sites=='first' or selected=='all','T.SIZING requested mode exceeds pilot budget')
    schedule=all_recipes if args.sites=='all' else list(first.values())
    index=0
    scheduled=set(recipe_identity(r) for r in schedule)
    while index<len(schedule):
        recipe=schedule[index]
        identity=recipe_identity(recipe)
        if identity not in completed:
            execute(recipe,'fault-'+str(index))
        for key,value in cleanup.items():
            parent=value['parent']
            ordinals=value['events'] if args.sites=='all' else value['events'][:1]
            for ordinal in ordinals:
                extra=extend_recipe(parent,ordinal,key)
                identity=recipe_identity(extra)
                if identity not in scheduled:
                    schedule.append(extra);scheduled.add(identity)
        index+=1
    final_recipes=primary+[extend_recipe(value['parent'],ordinal,key)
                           for key,value in cleanup.items() for ordinal in value['events']]
    with gzip.open(run.out/'recipes-observed-all.json.gz','wt') as stream:
        json.dump(final_recipes,stream,indent=2)
    omitted={}
    for recipe in final_recipes:
        identity=recipe_identity(recipe)
        if identity not in completed:
            key=json.dumps([recipe['operation'],recipe['buffer'],recipe['key'],recipe['error'],recipe['mode'],bool(recipe['second'])])
            omitted[key]=omitted.get(key,0)+1
    (run.out/'omitted-occurrences.json').write_text(json.dumps(omitted,indent=2)+'\n')
    final_cost=dict(initial_pilot=pilot,executed_trials=len(completed),scheduled_trials=len(schedule),
                    cleanup_keys=len(cleanup),maximum_trial_seconds=max(measured),
                    omitted_observed_occurrences=sum(omitted.values()),
                    observed_final_opportunities=len(final_recipes),
                    maximum_fault_chain=max(len(recipe_points(r)) for r in schedule),
                    first_site_scope='all observed primary and discovered cleanup keys; bounded conditional chains, not arbitrary combinations')
    (run.out/'fault-cost.json').write_text(json.dumps(final_cost,indent=2)+'\n')
    print(f'T_FAULT_COST witness={args.witness} sites={args.sites} executed={final_cost["executed_trials"]} scheduled={final_cost["scheduled_trials"]} omitted={final_cost["omitted_observed_occurrences"]}',flush=True)
    (run.out/'recipes-executed.json').write_text(json.dumps(schedule,indent=2)+'\n')
    runtime_inventory(run,builder,outputs)
    if args.witness=='page': paging_receipts(run,outputs)
    printed=PRINTED_ASSERTIONS+[line for command in run.commands for line in command.get('assertions',[])]
    check_assertion_mapping(required,printed)
    mapping_controls=[]
    for removed in ('T.CONFIG','T.INVENTORY','T.EXTERNAL_REACH','T.QUALIFICATION'):
        remaining=[line for line in printed if fields(line)['id']!=removed]
        rejection=''
        try: check_assertion_mapping(required,remaining)
        except AssertionError as exc: rejection=str(exc)
        require(rejection=='T.INVENTORY missing assertion mapping '+repr([removed]),
                'T.INVENTORY mapping control survived '+removed)
        mapping_controls.append(dict(removed=removed,rejection=rejection))
        print('T_MAPPING_CONTROL removed='+removed+' rejected='+rejection,flush=True)
    (run.out/'assertion-mapping.json').write_text(json.dumps(dict(printed=printed,controls=mapping_controls),indent=2)+'\n')
    check_append_outputs(outputs)
    if args.sanitize:
        print('T_SANITIZER PASS asan=clean ubsan=clean reports=0',flush=True)
    print(f'T_WITNESS PASS witness={args.witness} sites={args.sites} missing=0 differences=0',flush=True)


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    for key in ('scratch-bytes','keep-bytes','log-bytes','seconds'):
        p.add_argument('--'+key, type=int, required=True)
    p.add_argument('--reuse-selection', choices=('remove-cleanup','io-resources','io-retry','concurrency'))
    p.add_argument('--machines',type=int,default=256)
    p.add_argument('--witness',choices=('empty','populated','refused-config','resumed','chain','replace','page','ordering','concurrency'))
    p.add_argument('--sites',choices=('all','first'))
    p.add_argument('--witness-budget-seconds',type=int,default=600)
    for key in ('pilot','failures','cancel-minus-five','replacement','continuation','paging','controls','sanitize','inventory','wrapper-control'):
        p.add_argument('--'+key, action='store_true')
    return p


def main():
    args = parser().parse_args()
    require(all(getattr(args,x)>0 for x in ('scratch_bytes','keep_bytes','log_bytes','seconds')), 'TQ positive ceilings')
    require(0<args.witness_budget_seconds<=args.seconds,'T.CONFIG witness budget must be positive and no greater than --seconds')
    run = Run(args)
    try:
        if args.reuse_selection:
            reuse(run)
        elif args.inventory or args.wrapper_control:
            builder = WitnessBuild(run)
            builder.build()
            if args.wrapper_control:
                builder.wrapper_control()
            print('T_INVENTORY PASS',flush=True)
        elif args.controls:
            if args.witness=='concurrency': concurrency_controls(run)
            else: semantic_controls(run)
        elif args.witness:
            fault_rows(run)
        else:
            raise AssertionError('select a reuse row, inventory, or witness')
    finally:
        run.finish()


if __name__ == '__main__':
    try:
        main()
    except (AssertionError, OSError, subprocess.SubprocessError, TimeoutError) as exc:
        print('T_FAIL '+str(exc), file=sys.stderr, flush=True)
        sys.exit(1)
