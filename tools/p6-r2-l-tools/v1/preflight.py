#!/usr/bin/env python3
"""Lead-side preflight for slice L: the L_BIND, L_PREPROCESS, L_PREFLIGHT,
L_ISOLATED, L_RETAINED and L_RUN records (specification sections C, G, H, K).

subcommands (every one exits nonzero with ONE `<RECORD> FAIL assertion=<NAME> ...` line on failure;
on success the last line is the specified record, computed from measurements):
  bind       --tree T --oracle S --qualification Q --am-baseline B --translations BT --commit AF40HEX [--controls]
  preprocess --tree T --candidate C --oracle S --frozen F --cc CC --contexts standalone,isolated-AM
             --formatters frozen,live --out DIR [--controls]
  syntax     --tree T --candidate C --cc CC [--require-version V] --modes unset,0,1 --out DIR [--controls]
  isolated   --tree T --candidate C --oracle S --frozen F --cc CC --families WM,AM
             --formatters raw,frozen,live --out DIR [--controls]
  retained   --log LOG --baseline B [--stale-log OLD_LOG; required with --controls]
  run        --id ID --expect N [--record FILE] -- COMMAND ARG...
  controls   (all of the above groups; needs every input) --tree --candidate --oracle --frozen --cc --out
             --am-baseline --log --stale-log
Python 3.11, standard library only. Compiles only with -E -P or -c -o /dev/null (gcc gives no unused-static diagnostic under -fsyntax-only); never links or executes project C.
"""
import argparse
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import importlib.util

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
STRICT = ['-std=c11', '-O2', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic']
MODE_FLAGS = {'unset': [], '0': ['-DPGWT_P6_EXTERNAL_BUILD=0'], '1': ['-DPGWT_P6_EXTERNAL_BUILD=1']}
HEADERS = ('pure_stream.h', 'pure_waits.h', 'pure_accounting.h')
DIAG = re.compile(r'(?m)^[^\n]*?:\d+:\d+: (?:warning|error|fatal error|note):')
RECORD = {'bind': 'L_BIND', 'preprocess': 'L_PREPROCESS', 'syntax': 'L_PREFLIGHT', 'isolated': 'L_ISOLATED',
          'retained': 'L_RETAINED', 'run': 'L_RUN', 'controls': 'L_PREFLIGHT_CONTROLS'}


class Fail(Exception):
    def __init__(self, assertion, detail):
        super().__init__(assertion)
        self.assertion = assertion
        self.detail = detail


def load_strip():
    spec = importlib.util.spec_from_file_location('l_strip', os.path.join(HERE, 'strip.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


STRIP = load_strip()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read_bytes(path, what):
    try:
        with open(path, 'rb') as fh:
            return fh.read()
    except OSError as e:
        raise Fail('INPUT', 'cannot read %s %s: %s' % (what, path, e))


def is_under(path, root):
    p, r = os.path.realpath(path), os.path.realpath(root)
    return p == r or p.startswith(r + os.sep)


def fresh_dir(path, frozen=None):
    if frozen and is_under(path, frozen):
        raise Fail('OUTPUT_IN_FROZEN', 'refusing to write inside the frozen bundle: %s' % path)
    os.makedirs(path, exist_ok=True)
    for stale in os.listdir(path):
        if stale.endswith('.record.json'):
            os.unlink(os.path.join(path, stale))
    return path


class Recorder:
    """Every command actually run: argv, exit, duration, diagnostics, stderr hash."""
    def __init__(self):
        self.items = []

    def run(self, argv, cwd=None, timeout=300):
        t0 = time.monotonic()
        try:
            p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        except FileNotFoundError as e:
            raise Fail('LAUNCH', 'cannot execute %s: %s' % (argv[0], e))
        except subprocess.TimeoutExpired:
            raise Fail('TIMEOUT', 'command exceeded %ds: %s' % (timeout, ' '.join(argv)))
        item = {'argv': argv, 'cwd': cwd, 'exit': p.returncode, 'duration_s': round(time.monotonic() - t0, 3),
                'diagnostics': len(DIAG.findall(p.stderr)), 'stderr_sha256': sha(p.stderr.encode()),
                'stderr': p.stderr[:4000]}
        self.items.append(item)
        p.item = item
        return p

    def dump(self, path):
        with open(path, 'w') as fh:
            json.dump(self.items, fh, indent=1)
        with open(path, 'rb') as fh:
            return sha(fh.read())


def compiler_token(cc, rec, require=None):
    p = rec.run([cc, '--version'])
    first = (p.stdout.strip().split('\n') or [''])[0]
    if p.returncode != 0 or not first:
        raise Fail('COMPILER', '%s --version failed (exit %d)' % (cc, p.returncode))
    m = re.search(r'Apple clang version (\d+\.\d+\.\d+)', first)
    if m:
        tok, ver = 'Apple-clang-' + m.group(1), m.group(1)
    elif re.search(r'clang version (\d+\.\d+\.\d+)', first):
        ver = re.search(r'clang version (\d+\.\d+\.\d+)', first).group(1)
        tok = 'clang-' + ver
    else:
        vs = re.findall(r'\d+\.\d+\.\d+', first)
        if not vs:
            raise Fail('COMPILER', 'cannot read a version from: %s' % first)
        ver = vs[-1]
        tok = ('gcc-' if 'gcc' in first.lower() or 'g++' in first.lower() else 'cc-') + ver
    if require is not None and ver != require:
        raise Fail('COMPILER_VERSION', 'compiler version %s (%s) != required %s' % (ver, first, require))
    return tok


# ------------------------------------------------------------- formatters
FORMAT_CODE = r'''
import sys, importlib, importlib.util
sys.dont_write_bytecode = True
tests, src, dst = sys.argv[1:4]
sys.path.insert(0, tests)
p3 = importlib.import_module('test_pipeline_p3')
spec = importlib.util.spec_from_file_location('l_contract_mutants', tests + '/pipeline_p6/contract_mutants.py')
cm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cm)
with open(src, encoding='utf-8', newline='') as fh:
    text = fh.read()
out = cm.generated_c(text, p3)
with open(dst, 'w', encoding='utf-8', newline='') as fh:
    fh.write(out)
'''


class Formatters:
    """raw = identity; frozen = FROZEN/tree modules; live = TREE modules. The actual
    test_pipeline_p3.statement_lines and contract_mutants.generated_c are executed."""
    def __init__(self, tree, frozen, work, rec, receipts=None):
        self.root = {'frozen': os.path.join(frozen, 'tree') if frozen else None, 'live': tree}
        self.work, self.rec, self.cache = work, rec, {}
        self.receipts = receipts

    def tests(self, kind):
        r = self.root[kind]
        if not r:
            raise Fail('FORMATTER', '%s formatter requested without its tree' % kind)
        for rel in ('tests/test_pipeline_p3.py', 'tests/pipeline_p6/contract_mutants.py'):
            if not os.path.isfile(os.path.join(r, rel)):
                raise Fail('FORMATTER', '%s formatter module missing: %s' % (kind, os.path.join(r, rel)))
        return os.path.join(r, 'tests')

    def hashes(self, kind):
        t = self.tests(kind)
        return {rel: sha(read_bytes(os.path.join(t, rel), 'formatter')) for rel in
                ('test_pipeline_p3.py', 'pipeline_p6/contract_mutants.py')}

    def format(self, kind, text):
        if kind == 'raw':
            return text
        key = (kind, sha(text.encode()))
        if key in self.cache:
            return self.cache[key]
        tests = self.tests(kind)
        d = tempfile.mkdtemp(prefix='fmt-', dir=self.work)
        src, dst = os.path.join(d, 'in.c'), os.path.join(d, 'out.c')
        with open(src, 'w', encoding='utf-8', newline='') as fh:
            fh.write(text)
        p = self.rec.run([sys.executable, '-B', '-c', FORMAT_CODE, tests, src, dst])
        if p.returncode != 0 or not os.path.isfile(dst):
            raise Fail('FORMATTER', '%s formatter failed (exit %d): %s' % (kind, p.returncode, p.stderr.strip()[-300:]))
        with open(dst, encoding='utf-8', newline='') as fh:
            out = fh.read()
        shutil.rmtree(d)
        if not out.strip():
            raise Fail('FORMATTER', '%s formatter produced no output' % kind)
        self.cache[key] = out
        return out

    def counter_header(self, kind):
        """Text of life_counter.h as written by that tree's contract_mutants.py (never copied)."""
        if kind == 'raw':
            kind = 'frozen'
        path = os.path.join(self.tests(kind), 'pipeline_p6/contract_mutants.py')
        src = read_bytes(path, 'contract_mutants.py').decode('utf-8')
        m = re.search(r"\(directory/'life_counter\.h'\)\.write_text\('''(.*?)'''\)", src, re.S)
        if not m or '\\' in m.group(1):
            raise Fail('COUNTER_HEADER', 'cannot extract the generated life_counter.h from %s' % path)
        text = m.group(1)
        if self.receipts is not None:
            known = {r.get('output_sha256') for r in self.receipts
                     if r.get('kind') == 'generated-source' and r.get('target') == 'life_counter.h'}
            if sha(text.encode()) not in known:
                raise Fail('COUNTER_HEADER', '%s life_counter.h sha256 %s is not a frozen receipt output'
                           % (kind, sha(text.encode())))
        return text


def load_receipts(frozen):
    if not frozen:
        return None
    p = os.path.join(frozen, 'inventory', 'patch-receipts.json')
    try:
        return json.loads(read_bytes(p, 'frozen receipts'))
    except ValueError as e:
        raise Fail('INPUT', 'frozen receipts are not JSON: %s' % e)


# ------------------------------------------------------------ preprocess
def nonblank(text):
    return [l for l in text.split('\n') if l.strip()]


def diff_lines(a, b, work):
    """Lines only in A and only in B between two line lists, using /usr/bin/diff."""
    pa, pb = os.path.join(work, 'da.txt'), os.path.join(work, 'db.txt')
    for p, ls in ((pa, a), (pb, b)):
        with open(p, 'w', encoding='utf-8', newline='') as fh:
            fh.write('\n'.join(ls) + '\n')
    r = subprocess.run(['/usr/bin/diff', pa, pb], capture_output=True, text=True)
    if r.returncode not in (0, 1):
        raise Fail('DIFF', '/usr/bin/diff failed: exit %d %s' % (r.returncode, r.stderr.strip()))
    only_a = [l[2:] for l in r.stdout.split('\n') if l.startswith('< ')]
    only_b = [l[2:] for l in r.stdout.split('\n') if l.startswith('> ')]
    return only_a, only_b


def multiset_minus(xs, ys):
    """xs minus ys (multiset); returns (remaining xs, ys not found)."""
    rest, missing = list(xs), []
    for y in ys:
        if y in rest:
            rest.remove(y)
        else:
            missing.append(y)
    return rest, missing


def with_pins(s_text, pin_order):
    lines = s_text.split('\n')
    res, k, ins = [], 0, sorted(pin_order, key=lambda t: t[0])
    for i in range(len(lines) + 1):
        while k < len(ins) and ins[k][0] == i:
            res.append(STRIP.PINS[ins[k][1]].decode())
            k += 1
        if i < len(lines):
            res.append(lines[i])
    return '\n'.join(res)


def pp_once(cc, rec, cwd_dir, srcname, text, flags, out_path):
    with open(os.path.join(cwd_dir, srcname), 'w', encoding='utf-8', newline='') as fh:
        fh.write(text)
    argv = [cc] + STRICT + flags + ['-E', '-P', os.path.join(cwd_dir, srcname), '-o', out_path]
    p = rec.run(argv)
    if p.returncode != 0:
        raise Fail('PP_COMPILE', '-E -P failed (exit %d): %s' % (p.returncode, p.stderr.strip()[-300:]))
    with open(out_path, encoding='utf-8', errors='surrogateescape', newline='') as fh:
        return fh.read()


def run_preprocess(tree, frozen, cc, s_text, c_text, sp_text, out, contexts, formatters, rec, receipts):
    """Return (cells, total nonassert differences). Raises Fail('PP_DIFFERENCE') on any difference."""
    work = fresh_dir(os.path.join(out, 'pp'), frozen)
    fm = Formatters(tree, frozen, work, rec, receipts)
    core = os.path.join(tree, 'src', 'core')
    cells, total = [], 0
    plan = []
    if 'standalone' in contexts:
        plan.append(('standalone', 'raw'))
    if 'isolated-AM' in contexts:
        plan += [('isolated-AM', f) for f in formatters]
    for ctx, fmt in plan:
        d = fresh_dir(os.path.join(work, '%s-%s' % (ctx, fmt)), frozen)
        for stale in os.listdir(d):
            os.unlink(os.path.join(d, stale))
        if ctx == 'standalone':
            flags = ['-I', core]
        else:
            for h in HEADERS:
                shutil.copyfile(os.path.join(core, h), os.path.join(d, h))
            hdr = os.path.join(d, 'life_counter.h')
            with open(hdr, 'w') as fh:
                fh.write(fm.counter_header(fmt))
            flags = ['-DPGWT_ACCOUNTING_TEST', '-include', hdr, '-I', d]
        outs = {}
        for mode in ('unset', '0'):
            for name, text in (('S', s_text), ('SP', sp_text), ('C', c_text)):
                outs[(name, mode)] = nonblank(pp_once(cc, rec, d, 'pure_life.c', fm.format(fmt, text),
                                                      flags + MODE_FLAGS[mode],
                                                      os.path.join(d, 'pp.%s.%s.i' % (name, mode))))
            # approved assertions: expansions measured from S-with-the-pins-inserted
            sa, sb = diff_lines(outs[('S', mode)], outs[('SP', mode)], d)
            if sa or len(sb) != len(STRIP.PINS):
                raise Fail('PP_APPROVED', '%s/%s/%s: S with the seven pins differs from S by %d removed and %d added lines (expected 0 and %d)'
                           % (ctx, fmt, mode, len(sa), len(sb), len(STRIP.PINS)))
            only_s, only_c = diff_lines(outs[('S', mode)], outs[('C', mode)], d)
            rest, missing = multiset_minus(only_c, sb)
            nonassert = len(only_s) + len(rest)
            approved_found = len(sb) - len(missing)
            if missing:
                nonassert += len(missing)
            total += nonassert
            cells.append({'context': ctx, 'formatter': fmt, 'mode': mode, 'approved_found': approved_found,
                          'nonassert_differences': nonassert, 's_lines': len(outs[('S', mode)]),
                          'c_lines': len(outs[('C', mode)]), 'first_difference': (only_s + rest + missing)[:1]})
            print('L_PP_CELL context=%s formatter=%s mode=%s approved=%d nonassert_differences=%d s_lines=%d c_lines=%d'
                  % (ctx, fmt, mode, approved_found, nonassert, len(outs[('S', mode)]), len(outs[('C', mode)])))
        if outs[('C', 'unset')] != outs[('C', '0')]:
            raise Fail('PP_UNSET_ZERO', '%s/%s: candidate preprocessed output differs between unset and 0' % (ctx, fmt))
    if total:
        bad = next(c for c in cells if c['nonassert_differences'])
        raise Fail('PP_DIFFERENCE', 'nonassert_differences=%d; first cell %s/%s/%s: %r' %
                   (total, bad['context'], bad['formatter'], bad['mode'], bad['first_difference']))
    return cells, total


def cmd_preprocess(a, rec):
    for need in ('tree', 'candidate', 'oracle', 'frozen', 'cc', 'contexts', 'formatters', 'out'):
        if getattr(a, need) is None:
            raise Fail('USAGE', 'preprocess needs --%s' % need)
    contexts = a.contexts.split(',')
    formatters = a.formatters.split(',')
    if not set(contexts) <= {'standalone', 'isolated-AM'} or not contexts:
        raise Fail('USAGE', 'contexts must be a subset of standalone,isolated-AM')
    if not set(formatters) <= {'frozen', 'live'} or not formatters:
        raise Fail('USAGE', 'formatters must be a subset of frozen,live')
    if 'isolated-AM' not in contexts:
        raise Fail('USAGE', 'formatters %s would not be exercised without the isolated-AM context' % a.formatters)
    fresh_dir(a.out, a.frozen)
    s_bytes, c_bytes = read_bytes(a.oracle, 'oracle'), read_bytes(a.candidate, 'candidate')
    try:
        info = STRIP.analyze(c_bytes, s_bytes)
    except STRIP.Fail as f:
        raise Fail('STRIP_PRECONDITION', 'candidate fails L_TEXT_IDENTITY: %s %s' % (f.assertion, f.detail))
    receipts = load_receipts(a.frozen)
    s_text, c_text = s_bytes.decode('utf-8'), c_bytes.decode('utf-8')
    sp_text = with_pins(s_text, info['pin_order'])
    if a.controls:
        for name, mutated in preprocess_mutations(c_text, info):
            try:
                run_preprocess(a.tree, a.frozen, a.cc, s_text, mutated, sp_text, os.path.join(a.out, 'ctl-' + name),
                               contexts, formatters, rec, receipts)
                print('L_CONTROL preprocess %s NOT_RED passed' % name)
                raise Fail('CONTROLS', 'control %s did not fail' % name)
            except Fail as f:
                if f.assertion == 'PP_DIFFERENCE':
                    print('L_CONTROL preprocess %s RED reason=PP_DIFFERENCE' % name)
                elif f.assertion == 'CONTROLS':
                    raise
                else:
                    print('L_CONTROL preprocess %s NOT_RED reason=%s' % (name, f.assertion))
                    raise Fail('CONTROLS', 'control %s failed for another reason: %s %s' % (name, f.assertion, f.detail))
    cells, total = run_preprocess(a.tree, a.frozen, a.cc, s_text, c_text, sp_text, a.out, contexts, formatters, rec, receipts)
    fmh = Formatters(a.tree, a.frozen, a.out, rec)
    print('L_PP_FORMATTER_HASHES ' + json.dumps({f: fmh.hashes(f) for f in formatters}, sort_keys=True))
    modes = sorted({c['mode'] for c in cells}, key=['unset', '0'].index)
    rec_sha = rec.dump(os.path.join(a.out, 'preprocess.record.json'))
    print('L_PP_RECORD sha256=%s' % rec_sha)
    print('L_PREPROCESS PASS contexts=%s formatters=%s modes=%s nonassert_differences=%d'
          % (','.join(contexts), ','.join(formatters), ','.join(modes), total))


def preprocess_mutations(c_text, info):
    lines = c_text.split('\n')
    out = []
    # 1. ordinary token changed in an unguarded declaration
    i = next(k for k in info['plain'] if lines[k].lstrip().startswith('static ') and '(' in lines[k])
    m = list(lines); m[i] = m[i].replace('static', 'statik', 1)
    out.append(('ORDINARY_TOKEN_UNGUARDED', '\n'.join(m)))
    # 2. ordinary token changed in a guard's #else arm (S bytes)
    j = next(k for k in info['else_arm'] if re.search(r'\b[A-Za-z_]\w{3,}\b', lines[k]) and not lines[k].lstrip().startswith(('#', '/', '*')))
    mm = re.search(r'\b[A-Za-z_]\w{3,}\b', lines[j])
    m = list(lines); m[j] = lines[j][:mm.start()] + 'X' + lines[j][mm.start() + 1:]
    out.append(('ORDINARY_TOKEN_ELSE_ARM', '\n'.join(m)))
    # 3. an eighth, unapproved _Static_assert
    m = list(lines); m.insert(i, '_Static_assert(sizeof(char) == 1u, "unapproved");')
    out.append(('UNAPPROVED_STATIC_ASSERT', '\n'.join(m)))
    # 4. one approved assertion removed (the comparison then sees a missing expansion)
    k0 = info['pin_idx'][0]
    m = list(lines); del m[k0]
    out.append(('APPROVED_ASSERTION_REMOVED', '\n'.join(m)))
    return out


# ---------------------------------------------------------------- syntax
def compile_syntax(cc, rec, candidate, mode, core):
    argv = [cc] + STRICT + MODE_FLAGS[mode] + ['-I', core, '-c', '-o', os.devnull, candidate]
    p = rec.run(argv)
    if p.returncode != 0:
        raise Fail('COMPILE', 'mode=%s exit=%d diagnostics=%d: %s' % (mode, p.returncode, p.item['diagnostics'],
                                                                      p.stderr.strip().split('\n')[0][:300]))
    if p.item['diagnostics'] or p.stderr.strip():
        raise Fail('DIAGNOSTICS', 'mode=%s exit 0 but stderr is not empty: %s' % (mode, p.stderr.strip().split('\n')[0][:300]))
    return p.item['diagnostics']


def parse_modes(s):
    modes = s.split(',') if s else []
    if not modes or any(m not in MODE_FLAGS for m in modes) or len(set(modes)) != len(modes):
        raise Fail('USAGE', 'modes must be distinct values of unset,0,1')
    return modes


def cmd_syntax(a, rec):
    for need in ('tree', 'candidate', 'cc', 'modes', 'out'):
        if getattr(a, need) is None:
            raise Fail('USAGE', 'syntax needs --%s' % need)
    modes = parse_modes(a.modes)
    fresh_dir(a.out)
    core = os.path.join(a.tree, 'src', 'core')
    tok = compiler_token(a.cc, rec, a.require_version)
    read_bytes(a.candidate, 'candidate')
    if a.controls:
        base = read_bytes(a.candidate, 'candidate')
        add = [('STRICT_SYNTAX_ERROR', b'\nstatic int pgwt_l_control_syntax = ;\n', None, 'pgwt_l_control_syntax'),
               ('WERROR_UNUSED_STATIC', b'\nstatic void pgwt_l_control_unused(void) {}\n', None, 'pgwt_l_control_unused'),
               ('ERROR_ONLY_AT_MACRO_1', b'\n' + STRIP.GUARD + b'\nstatic int pgwt_l_control_macro1 = ;\n#endif\n', '1', 'pgwt_l_control_macro1')]
        for name, extra, only_mode, marker in add:
            p = os.path.join(a.out, 'ctl-' + name + '.c')
            with open(p, 'wb') as fh:
                fh.write(base + extra)
            got = None
            for mode in modes:
                try:
                    compile_syntax(a.cc, rec, p, mode, core)
                except Fail as f:
                    got = (mode, f)
                    break
            # the diagnostic must name the injected line, not some unrelated failure
            last = rec.items[-1]
            if got and got[1].assertion == 'COMPILE' and marker in last['stderr'] and \
                    (only_mode is None or got[0] == only_mode):
                print('L_CONTROL syntax %s RED reason=COMPILE mode=%s' % (name, got[0]))
            else:
                print('L_CONTROL syntax %s NOT_RED got=%s' % (name, (got[0], got[1].assertion) if got else 'passed'))
                raise Fail('CONTROLS', 'syntax control %s was not RED for its intended reason' % name)
    total = 0
    for mode in modes:
        total += compile_syntax(a.cc, rec, a.candidate, mode, core)
    rec_sha = rec.dump(os.path.join(a.out, 'syntax.record.json'))
    print('L_PP_RECORD sha256=%s' % rec_sha)
    print('L_PREFLIGHT compiler=%s modes=%s diagnostics=%d PASS' % (tok, ','.join(modes), total))


# -------------------------------------------------------------- isolated
def isolated_dir(base, family, fmt, fm, core, text, frozen):
    d = fresh_dir(os.path.join(base, '%s-%s' % (family, fmt)), frozen)
    for stale in os.listdir(d):
        os.unlink(os.path.join(d, stale))
    for h in HEADERS:
        shutil.copyfile(os.path.join(core, h), os.path.join(d, h))
    names = {'pure_life.c'} | set(HEADERS)
    flags = []
    if family == 'AM':
        with open(os.path.join(d, 'life_counter.h'), 'w') as fh:
            fh.write(fm.counter_header(fmt))
        names.add('life_counter.h')
        flags = ['-DPGWT_ACCOUNTING_TEST', '-include', os.path.join(d, 'life_counter.h')]
    with open(os.path.join(d, 'pure_life.c'), 'w', encoding='utf-8', newline='') as fh:
        fh.write(fm.format(fmt, text))
    if set(os.listdir(d)) != names:
        raise Fail('ISOLATED_DIR', 'isolated directory holds %s, expected exactly %s' % (sorted(os.listdir(d)), sorted(names)))
    return d, flags


def classify(p, headers=('pure_life_build.h', 'pure_sort.h')):
    # the first error may name either guarded include (H or its sibling pure_sort.h), whatever their order
    if p.returncode == 0:
        return 'PASS' if not p.stderr.strip() else 'DIAGNOSTICS'
    first = next((l for l in p.stderr.split('\n') if re.search(r':\d+:\d+: (?:fatal )?error:', l)), '')
    for h in headers:
        if ("'%s' file not found" % h) in first or ('%s: No such file or directory' % h) in first:
            return 'MISSING_HEADER'
    return 'OTHER_ERROR'


def isolated_cell(cc, rec, base, family, fmt, fm, core, s_text, c_text, frozen):
    res = {}
    for who, text in (('s', s_text), ('c', c_text)):
        d, flags = isolated_dir(base, family, fmt, fm, core, text, frozen)
        src = os.path.join(d, 'pure_life.c')
        for mode, key in (('unset', 'unset'), ('0', 'zero'), ('1', 'one')):
            p = rec.run([cc] + STRICT + flags + MODE_FLAGS[mode] + ['-I', d, '-c', '-o', os.devnull, src])
            res['%s_%s' % (who, key)] = classify(p)
        # the separate core-include macro-1 syntax check
        p = rec.run([cc] + STRICT + flags + MODE_FLAGS['1'] + ['-I', d, '-I', core, '-c', '-o', os.devnull, src])
        res['%s_core_one' % who] = classify(p)
    return res


def judge_isolated(r, family, fmt):
    tag = '%s/%s' % (family, fmt)
    if r['s_unset'] != 'PASS' or r['s_zero'] != 'PASS' or r['s_one'] != 'PASS':
        raise Fail('ISOLATED_ORACLE', '%s: oracle S does not compile in isolation: %r' % (tag, r))
    if r['c_unset'] != 'PASS':
        raise Fail('ISOLATED_UNSET', '%s: candidate unset is %s (must PASS in isolation)' % (tag, r['c_unset']))
    if r['c_zero'] != 'PASS':
        raise Fail('ISOLATED_ZERO', '%s: candidate macro 0 is %s (must PASS in isolation)' % (tag, r['c_zero']))
    if r['c_one'] == 'PASS':
        raise Fail('ISOLATED_ONE_COMPILED', '%s: candidate macro 1 compiled in isolation (H not needed)' % tag)
    if r['c_one'] != 'MISSING_HEADER':
        raise Fail('ISOLATED_ONE_OTHER_ERROR', '%s: candidate macro 1 failed, but not for the missing pure_life_build.h (%s)' % (tag, r['c_one']))
    if r['c_core_one'] != 'PASS':
        raise Fail('ISOLATED_CORE_ONE', '%s: macro-1 syntax with core includes is %s (must PASS)' % (tag, r['c_core_one']))


def cmd_isolated(a, rec):
    for need in ('tree', 'candidate', 'oracle', 'frozen', 'cc', 'families', 'formatters', 'out'):
        if getattr(a, need) is None:
            raise Fail('USAGE', 'isolated needs --%s' % need)
    families, formatters = a.families.split(','), a.formatters.split(',')
    if not families or not set(families) <= {'WM', 'AM'} or not formatters or not set(formatters) <= {'raw', 'frozen', 'live'}:
        raise Fail('USAGE', 'families subset of WM,AM; formatters subset of raw,frozen,live')
    fresh_dir(a.out, a.frozen)
    core = os.path.join(a.tree, 'src', 'core')
    tok = compiler_token(a.cc, rec)
    s_text, c_text = read_bytes(a.oracle, 'oracle').decode('utf-8'), read_bytes(a.candidate, 'candidate').decode('utf-8')
    fm = Formatters(a.tree, a.frozen, a.out, rec, load_receipts(a.frozen))
    base = os.path.join(a.out, 'iso')

    def evaluate(text, fam, fmt):
        r = isolated_cell(a.cc, rec, base, fam, fmt, fm, core, s_text, text, a.frozen)
        judge_isolated(r, fam, fmt)
        return r
    if a.controls:
        fam, fmt = families[0], formatters[0]
        expose = c_text.replace('#include "pure_accounting.h"', '#include "pure_accounting.h"\n#include "pure_life_build.h"', 1)
        drop = re.sub(r'(?m)^#include "pure_life_build\.h"\n', '', c_text)
        if expose == c_text or drop == c_text:
            raise Fail('CONTROLS', 'candidate has no include of pure_life_build.h to expose/drop')
        for name, text, want in (('H_EXPOSED_UNCONDITIONALLY', expose, ('ISOLATED_UNSET',)),
                                 ('H_INCLUDE_DROPPED', drop, ('ISOLATED_ONE_COMPILED', 'ISOLATED_ONE_OTHER_ERROR', 'ISOLATED_CORE_ONE'))):
            try:
                evaluate(text, fam, fmt)
                print('L_CONTROL isolated %s NOT_RED passed' % name)
                raise Fail('CONTROLS', 'isolated control %s passed' % name)
            except Fail as f:
                if f.assertion in want:
                    print('L_CONTROL isolated %s RED reason=%s' % (name, f.assertion))
                elif f.assertion == 'CONTROLS':
                    raise
                else:
                    print('L_CONTROL isolated %s NOT_RED reason=%s' % (name, f.assertion))
                    raise Fail('CONTROLS', 'isolated control %s failed for another reason: %s' % (name, f.assertion))
    lines = []
    for fam in families:
        for fmt in formatters:
            r = evaluate(c_text, fam, fmt)
            lines.append('L_ISOLATED compiler=%s family=%s formatter=%s s_unset=%s s_zero=%s s_one=%s unset=%s zero=%s one=%s core_one=%s'
                         % (tok, fam, fmt, r['s_unset'], r['s_zero'], r['s_one'], r['c_unset'], r['c_zero'], r['c_one'], r['c_core_one']))
    rec_sha = rec.dump(os.path.join(a.out, 'isolated.record.json'))
    print('L_PP_RECORD sha256=%s' % rec_sha)
    print('\n'.join(lines))


# ------------------------------------------------------------------ bind
REQUIRED_KEYS = ('commit', 'verdict', 'oracle_sha256', 'am_baseline_sha256', 'am_verdicts', 'translations_sha256', 'dependencies')
REQUIRED_DEPS = ('tests/test_pipeline_p3.py', 'tests/pipeline_p6/contract_mutants.py',
                 'src/core/pure_stream.h', 'src/core/pure_waits.h', 'src/core/pure_accounting.h',
                 'src/core/pure_accounting_external.h', 'src/core/pure_waits_external.h',
                 'src/core/pure_life_build.h', 'src/core/pure_sort.h', 'src/core/pure_life_build.c',
                 'src/core/pure_sort.c', 'src/core/pure_stream.c', 'src/core/pure_waits.c',
                 'src/core/pure_accounting.c', 'src/core/pure_life.c')
HEX40 = re.compile(r'^[0-9a-f]{40}$')
BASELINE_LINE = re.compile(r'^M\d\d\.\S+ (?:KILLED|NOT_EXPRESSED)')


def read_baseline(path):
    text = read_bytes(path, 'AM baseline').decode('utf-8')
    lines = text.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    return text, lines


def do_bind(tree, oracle, qual, baseline, translations, commit):
    qbytes = read_bytes(qual, 'qualification receipt')
    try:
        q = json.loads(qbytes)
    except ValueError as e:
        raise Fail('BIND_INCOMPLETE', 'qualification receipt is not JSON: %s' % e)
    if not isinstance(q, dict) or any(k not in q for k in REQUIRED_KEYS) or not isinstance(q['dependencies'], dict):
        raise Fail('BIND_INCOMPLETE', 'qualification receipt lacks one of %s' % (REQUIRED_KEYS,))
    for rel in REQUIRED_DEPS + ('tests/pipeline_p6/boundary_translations.json',):
        if rel not in q['dependencies']:
            raise Fail('BIND_INCOMPLETE', 'receipt dependencies lack %s' % rel)
    if not isinstance(commit, str) or not HEX40.match(commit) or not isinstance(q['commit'], str) or q['commit'] != commit:
        raise Fail('BIND_COMMIT', '--commit %r != receipt commit %r (both must be 40 lowercase hex digits)' % (commit, q['commit']))
    if q['verdict'] != 'PASS':
        raise Fail('BIND_VERDICT', 'qualification verdict is %r' % (q['verdict'],))
    o = sha(read_bytes(oracle, 'oracle'))
    if o != STRIP.S_SHA256 or o != q['oracle_sha256']:
        raise Fail('BIND_ORACLE', 'oracle sha256 %s, pinned %s, receipt %s' % (o, STRIP.S_SHA256, q['oracle_sha256']))
    if sha(read_bytes(os.path.join(tree, 'src/core/pure_life.c'), 'tree pure_life.c')) != STRIP.S_SHA256:
        raise Fail('BIND_ORACLE', 'tree src/core/pure_life.c is not byte-identical to S')
    for rel, want in sorted(q['dependencies'].items()):
        got = sha(read_bytes(os.path.join(tree, rel), 'dependency'))
        if got != want:
            raise Fail('BIND_DEPENDENCY', '%s sha256 %s != receipt %s' % (rel, got, want))
    btext, blines = read_baseline(baseline)
    if len(blines) != q['am_verdicts'] or len(set(blines)) != len(blines) or \
            any(not BASELINE_LINE.match(l) for l in blines) or blines != sorted(blines, key=lambda s: s.encode()):
        raise Fail('BIND_BASELINE_COUNT', 'baseline has %d lines (receipt says %s), duplicates/format/order checked' %
                   (len(blines), q['am_verdicts']))
    if sha(btext.encode()) != q['am_baseline_sha256']:
        raise Fail('BIND_BASELINE_HASH', 'baseline sha256 %s != receipt %s' % (sha(btext.encode()), q['am_baseline_sha256']))
    t = sha(read_bytes(translations, 'translations'))
    if t != q['translations_sha256'] or t != q['dependencies']['tests/pipeline_p6/boundary_translations.json']:
        raise Fail('BIND_TRANSLATIONS', 'translations sha256 %s, receipt %s' % (t, q['translations_sha256']))
    tt = os.path.join(tree, 'tests/pipeline_p6/boundary_translations.json')
    if sha(read_bytes(tt, 'tree translations')) != t:
        raise Fail('BIND_TRANSLATIONS', 'tree translations differ from --translations')
    return len(blines), t


def cmd_bind(a, rec):
    for need in ('tree', 'oracle', 'qualification', 'am_baseline', 'translations', 'commit'):
        if getattr(a, need) is None:
            raise Fail('USAGE', 'bind needs --%s' % need.replace('_', '-'))
    if a.controls:
        bind_controls(a)
    n, t = do_bind(a.tree, a.oracle, a.qualification, a.am_baseline, a.translations, a.commit)
    print('L_BIND_DETAIL commit=%s receipt_sha256=%s' % (a.commit, sha(read_bytes(a.qualification, 'receipt'))))
    print('L_BIND PASS life=S am_verdicts=%d translations=%s' % (n, t))


def bind_controls(a):
    tmp = tempfile.mkdtemp(prefix='bind-controls-')
    try:
        q = json.loads(read_bytes(a.qualification, 'qualification'))
        btext, _ = read_baseline(a.am_baseline)
        tr = read_bytes(a.translations, 'translations')

        def trial(name, want, mutq=None, mutb=None, mutt=None, mutdep=None, commit=None):
            qq = json.loads(json.dumps(q))
            if mutq:
                mutq(qq)
            qp, bp, tp = (os.path.join(tmp, n) for n in ('q.json', 'b.txt', 't.json'))
            tree = a.tree
            if mutdep:
                tree = os.path.join(tmp, 'tree')
                if os.path.exists(tree):
                    shutil.rmtree(tree)
                for rel in set(REQUIRED_DEPS) | {'tests/pipeline_p6/boundary_translations.json'}:
                    os.makedirs(os.path.dirname(os.path.join(tree, rel)), exist_ok=True)
                    shutil.copyfile(os.path.join(a.tree, rel), os.path.join(tree, rel))
                mutdep(tree, qq)
            with open(qp, 'w') as fh:
                json.dump(qq, fh)
            with open(bp, 'w') as fh:
                fh.write(mutb(btext) if mutb else btext)
            with open(tp, 'wb') as fh:
                fh.write(mutt(tr) if mutt else tr)
            try:
                do_bind(tree, a.oracle, qp, bp, tp, commit or a.commit)
                print('L_CONTROL bind %s NOT_RED passed' % name)
                raise Fail('CONTROLS', 'bind control %s passed' % name)
            except Fail as f:
                if f.assertion == want:
                    print('L_CONTROL bind %s RED reason=%s' % (name, want))
                elif f.assertion == 'CONTROLS':
                    raise
                else:
                    print('L_CONTROL bind %s NOT_RED reason=%s' % (name, f.assertion))
                    raise Fail('CONTROLS', 'bind control %s failed for %s, intended %s' % (name, f.assertion, want))

        def flip(h):
            return ('0' if h[0] != '0' else '1') + h[1:]
        def alter(rel, rehash=False):
            def f(tree, qq):
                with open(os.path.join(tree, rel), 'ab') as fh:
                    fh.write(b'\n/* altered */\n')
                if rehash:
                    qq['dependencies'][rel] = sha(read_bytes(os.path.join(tree, rel), 'x'))
            return f
        trial('COMMIT_ARGUMENT_WRONG', 'BIND_COMMIT', commit='1' * 40)
        trial('COMMIT_ARGUMENT_MALFORMED', 'BIND_COMMIT', commit='HEAD')
        trial('RECEIPT_COMMIT_ALTERED', 'BIND_COMMIT', mutq=lambda x: x.__setitem__('commit', 'not-a-commit-at-all'))
        trial('LIFE_BUILD_H_ALTERED', 'BIND_DEPENDENCY', mutdep=alter('src/core/pure_life_build.h'))
        trial('SORT_H_ALTERED', 'BIND_DEPENDENCY', mutdep=alter('src/core/pure_sort.h'))
        trial('LIFE_BUILD_C_ALTERED', 'BIND_DEPENDENCY', mutdep=alter('src/core/pure_life_build.c'))
        trial('LIFE_BUILD_H_DEPENDENCY_REMOVED', 'BIND_INCOMPLETE',
              mutq=lambda x: x['dependencies'].pop('src/core/pure_life_build.h'))
        trial('TREE_PURE_LIFE_NOT_S', 'BIND_ORACLE', mutdep=alter('src/core/pure_life.c', rehash=True))
        trial('VERDICT_NOT_PASS', 'BIND_VERDICT', mutq=lambda x: x.__setitem__('verdict', 'FAIL'))
        trial('RECEIPT_KEY_REMOVED', 'BIND_INCOMPLETE', mutq=lambda x: x.pop('am_baseline_sha256'))
        trial('FORMATTER_DEPENDENCY_REMOVED', 'BIND_INCOMPLETE',
              mutq=lambda x: x['dependencies'].pop('tests/pipeline_p6/contract_mutants.py'))
        trial('FORMATTER_HASH_ALTERED', 'BIND_DEPENDENCY',
              mutq=lambda x: x['dependencies'].__setitem__('tests/test_pipeline_p3.py', flip(x['dependencies']['tests/test_pipeline_p3.py'])))
        trial('ORACLE_HASH_ALTERED', 'BIND_ORACLE', mutq=lambda x: x.__setitem__('oracle_sha256', flip(x['oracle_sha256'])))
        trial('BASELINE_HASH_ALTERED', 'BIND_BASELINE_HASH',
              mutq=lambda x: x.__setitem__('am_baseline_sha256', flip(x['am_baseline_sha256'])))
        trial('BASELINE_VERDICT_CHANGED', 'BIND_BASELINE_HASH', mutb=lambda t: t.replace('witness=1 ', 'witness=9 ', 1))
        trial('BASELINE_LINE_REMOVED', 'BIND_BASELINE_COUNT', mutb=lambda t: t.split('\n', 1)[1])
        trial('TRANSLATIONS_ALTERED', 'BIND_TRANSLATIONS', mutt=lambda b: b + b' ')
        trial('TRANSLATIONS_HASH_IN_RECEIPT_ALTERED', 'BIND_TRANSLATIONS',
              mutq=lambda x: x.__setitem__('translations_sha256', flip(x['translations_sha256'])))
    finally:
        shutil.rmtree(tmp)


# -------------------------------------------------------------- retained
EXPECT_VERDICTS = 170
CONTROL_LINE = 'AM_RETAINED_CONTROL RED name=port-text-absent mutant=M62.allocate-reuse-gap assertion=PORT_TEXT_MISSING verdict=none'
SUMMARY = re.compile(r'^AM_RETAINED ids=(\d+) alternatives=(\d+) semantic_kills=(\d+) not_expressed=(\d+) survived=(\d+) '
                     r'invalid=(\d+) stored_rebuild_resume_replay_query=(\w+)(?: |$)')
VERDICT = re.compile(r'^M')


def do_retained(log_bytes, base_bytes):
    text = log_bytes.decode('utf-8', errors='surrogateescape')
    lines = text.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    base = base_bytes.decode('utf-8').split('\n')
    if base and base[-1] == '':
        base.pop()
    if len(base) != EXPECT_VERDICTS or len(set(base)) != len(base) or any(not BASELINE_LINE.match(l) for l in base):
        raise Fail('RETAINED_BASELINE', 'baseline has %d lines (need exactly %d distinct well-formed verdict lines)' % (len(base), EXPECT_VERDICTS))
    for l in lines:
        if l.startswith('INFRASTRUCTURE') or l.startswith('FAIL') or l.startswith('AM_RETAINED_PARTIAL'):
            raise Fail('RETAINED_INFRASTRUCTURE', 'log line not permitted: %s' % l[:160])
    if sum(1 for l in lines if l == CONTROL_LINE) != 1:
        raise Fail('RETAINED_CONTROL', 'log lacks exactly one `%s` (a log from before the port-text control, i.e. another commit)' % CONTROL_LINE)
    summaries = [l for l in lines if l.startswith('AM_RETAINED ')]
    if len(summaries) != 1:
        raise Fail('RETAINED_SUMMARY', 'log has %d AM_RETAINED summary lines (need exactly 1)' % len(summaries))
    m = SUMMARY.match(summaries[0])
    if not m:
        raise Fail('RETAINED_SUMMARY', 'malformed summary line: %s' % summaries[0][:200])
    ids, alts, kills, nexp, surv, inval, query = m.groups()
    verdicts = [l for l in lines if VERDICT.match(l)]
    if len(set(verdicts)) != len(verdicts):
        raise Fail('RETAINED_DUPLICATE', 'a verdict line occurs more than once in the log')
    nk = sum(1 for l in verdicts if re.match(r'^M\d\d\.\S+ KILLED ', l))
    ne = sum(1 for l in verdicts if re.match(r'^M\d\d\.\S+ NOT_EXPRESSED', l))
    if nk + ne != len(verdicts):
        odd = next(l for l in verdicts if not re.match(r'^M\d\d\.\S+ (?:KILLED |NOT_EXPRESSED)', l))
        raise Fail('RETAINED_VERDICT', 'verdict line is neither KILLED nor NOT_EXPRESSED: %s' % odd[:160])
    if (int(alts), int(kills), int(nexp)) != (len(verdicts), nk, ne) or ids != '91' or surv != '0' or inval != '0' or query != 'PASS':
        raise Fail('RETAINED_SUMMARY', 'summary %s disagrees with the log: verdicts=%d killed=%d not_expressed=%d'
                   % (summaries[0][:160], len(verdicts), nk, ne))
    if len(verdicts) != EXPECT_VERDICTS:
        raise Fail('RETAINED_COUNT', 'log has %d verdict lines, need exactly %d' % (len(verdicts), EXPECT_VERDICTS))
    nonempty = [l for l in lines if l.strip()]
    if not nonempty or not nonempty[-1].startswith('TIMING '):
        raise Fail('RETAINED_TIMING', 'the last non-empty log line is not the native TIMING line')
    sv, sb = sorted(verdicts, key=lambda s: s.encode()), sorted(base, key=lambda s: s.encode())
    only_log = [l for l in sv if l not in set(sb)]
    only_base = [l for l in sb if l not in set(sv)]
    if len(sv) != len(sb) or only_log or only_base:
        raise Fail('RETAINED_DIFFERENCE', 'differences=%d (log %d verdicts, baseline %d); first: %s'
                   % (len(only_log) + len(only_base), len(sv), len(sb),
                      (only_log + only_base + ['<length>'])[0][:160]))
    return len(sv), 0


def cmd_retained(a, rec):
    for need in ('log', 'baseline'):
        if getattr(a, need) is None:
            raise Fail('USAGE', 'retained needs --%s' % need)
    log, base = read_bytes(a.log, 'AM log'), read_bytes(a.baseline, 'AM baseline')
    if a.controls:
        if not a.stale_log:
            raise Fail('USAGE', 'retained --controls needs --stale-log (a real log from another commit)')
        retained_controls(log, base, read_bytes(a.stale_log, 'stale AM log'))
    n, d = do_retained(log, base)
    print('L_RETAINED PASS verdicts=%d differences=%d' % (n, d))


def retained_controls(log, base, stale):
    text = log.decode('utf-8', errors='surrogateescape')
    lines = text.split('\n')
    vi = [i for i, l in enumerate(lines) if VERDICT.match(l)]
    si = next(i for i, l in enumerate(lines) if l.startswith('AM_RETAINED '))

    def trial(name, want, mut):
        m = list(lines)
        mut(m)
        try:
            do_retained('\n'.join(m).encode('utf-8', errors='surrogateescape'), base)
            print('L_CONTROL retained %s NOT_RED passed' % name)
            raise Fail('CONTROLS', 'retained control %s passed' % name)
        except Fail as f:
            if f.assertion == want:
                print('L_CONTROL retained %s RED reason=%s' % (name, want))
            elif f.assertion == 'CONTROLS':
                raise
            else:
                print('L_CONTROL retained %s NOT_RED reason=%s' % (name, f.assertion))
                raise Fail('CONTROLS', 'retained control %s failed for %s, intended %s' % (name, f.assertion, want))
    def stale_trial():
        try:
            do_retained(stale, base)
            print('L_CONTROL retained STALE_LOG_FROM_OTHER_COMMIT NOT_RED passed')
            raise Fail('CONTROLS', 'the stale log passed')
        except Fail as f:
            if f.assertion == 'RETAINED_CONTROL':
                print('L_CONTROL retained STALE_LOG_FROM_OTHER_COMMIT RED reason=RETAINED_CONTROL')
            elif f.assertion == 'CONTROLS':
                raise
            else:
                print('L_CONTROL retained STALE_LOG_FROM_OTHER_COMMIT NOT_RED reason=' + f.assertion)
                raise Fail('CONTROLS', 'stale log failed for %s' % f.assertion)
    stale_trial()
    ci = lines.index(CONTROL_LINE)
    trial('PORT_TEXT_CONTROL_LINE_REMOVED', 'RETAINED_CONTROL', lambda m: m.pop(ci))
    trial('PORT_TEXT_CONTROL_LINE_DUPLICATED', 'RETAINED_CONTROL', lambda m: m.insert(ci, m[ci]))
    trial('PORT_TEXT_CONTROL_LINE_ALTERED', 'RETAINED_CONTROL', lambda m: m.__setitem__(ci, m[ci].replace('RED', 'GREEN')))
    trial('STRAY_M_LINE', 'RETAINED_VERDICT', lambda m: m.insert(si, 'MISMATCH injected'))
    try:
        do_retained(log, b'\n'.join(base.split(b'\n')[:3]) + b'\n')
        print('L_CONTROL retained SHORT_BASELINE NOT_RED passed')
        raise Fail('CONTROLS', 'a 3-line baseline passed')
    except Fail as f:
        if f.assertion == 'RETAINED_BASELINE':
            print('L_CONTROL retained SHORT_BASELINE RED reason=RETAINED_BASELINE')
        elif f.assertion == 'CONTROLS':
            raise
        else:
            print('L_CONTROL retained SHORT_BASELINE NOT_RED reason=' + f.assertion)
            raise Fail('CONTROLS', 'short baseline failed for %s' % f.assertion)
    k = next(i for i in vi if ' KILLED ' in lines[i])
    trial('VERDICT_TEXT_CHANGED', 'RETAINED_DIFFERENCE', lambda m: m.__setitem__(k, m[k].replace('assertion=', 'assertion=x', 1)))
    trial('VERDICT_LINE_REMOVED', 'RETAINED_SUMMARY', lambda m: m.pop(k))
    trial('VERDICT_LINE_DUPLICATED', 'RETAINED_DUPLICATE', lambda m: m.insert(k, m[k]))

    def swap_verdict(m):
        m[k] = m[k].replace(' KILLED ', ' SURVIVED ', 1)
    trial('VERDICT_KILLED_TO_SURVIVED', 'RETAINED_VERDICT', swap_verdict)

    def swap_and_fix(m):
        m[k] = m[k].replace(' KILLED ', ' SURVIVED ', 1)
        m[si] = re.sub(r'semantic_kills=\d+', lambda g: 'semantic_kills=%d' % (int(re.search(r'semantic_kills=(\d+)', m[si]).group(1)) - 1), m[si])
        m[si] = m[si].replace('survived=0', 'survived=0')
    trial('VERDICT_CHANGED_SUMMARY_ADJUSTED', 'RETAINED_VERDICT', swap_and_fix)
    def drop_adjusted(m):
        kills = int(re.search(r'semantic_kills=(\d+)', m[si]).group(1)) - 1
        alts = int(re.search(r'alternatives=(\d+)', m[si]).group(1)) - 1
        m[si] = re.sub(r'alternatives=\d+', 'alternatives=%d' % alts, re.sub(r'semantic_kills=\d+', 'semantic_kills=%d' % kills, m[si]))
        m.pop(k)
    trial('VERDICT_LINE_REMOVED_SUMMARY_ADJUSTED', 'RETAINED_COUNT', drop_adjusted)
    trial('SUMMARY_SURVIVED', 'RETAINED_SUMMARY', lambda m: m.__setitem__(si, m[si].replace('survived=0', 'survived=1', 1)))
    trial('SUMMARY_REMOVED', 'RETAINED_SUMMARY', lambda m: m.pop(si))
    tail = max(i for i, l in enumerate(lines) if l.startswith('TIMING '))
    trial('TIMING_REMOVED', 'RETAINED_TIMING', lambda m: m.pop(tail))
    trial('INFRASTRUCTURE_LINE', 'RETAINED_INFRASTRUCTURE', lambda m: m.insert(si, 'INFRASTRUCTURE: injected'))
    trial('PARTIAL_RUN_MARKER', 'RETAINED_INFRASTRUCTURE', lambda m: m.insert(si, 'AM_RETAINED_PARTIAL selected=M01 full_inventory=NOT_RUN'))
    # a log that agrees with itself but not with the baseline
    def other_assertion(m):
        m[k] = m[k].replace('assertion=', 'assertion=zz', 1) if 'assertion=' in m[k] else m[k] + ' x'
    trial('VERDICT_MUTATED_BASELINE_UNCHANGED', 'RETAINED_DIFFERENCE', other_assertion)


# ------------------------------------------------------------------- run
def cmd_run(argv):
    if '--' not in argv:
        raise Fail('USAGE', 'run needs `-- COMMAND ARG...`')
    k = argv.index('--')
    head, cmd = argv[:k], argv[k + 1:]
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument('--id')
    ap.add_argument('--expect', type=int)
    ap.add_argument('--record')
    ns, extra = ap.parse_known_args(head)
    if extra or ns.id is None or ns.expect is None or not cmd or not re.match(r'^[A-Za-z0-9_.:-]+$', ns.id):
        raise Fail('USAGE', 'usage: run --id ID --expect N [--record FILE] -- COMMAND ARG...')
    sys.stdout.flush()
    t0 = time.monotonic()
    try:
        code = subprocess.run(cmd).returncode
    except OSError as e:
        raise Fail('RUN_LAUNCH', 'id=%s cannot execute %s: %s' % (ns.id, cmd[0], e))
    dur = round(time.monotonic() - t0, 3)
    detail = {'id': ns.id, 'argv': cmd, 'expect': ns.expect, 'exit': code, 'duration_s': dur}
    if ns.record:
        with open(ns.record, 'w') as fh:
            json.dump(detail, fh)
    sys.stdout.flush()
    print('L_RUN_DETAIL ' + json.dumps(detail))
    if code != ns.expect:
        raise Fail('EXIT_MISMATCH', 'id=%s expected exit %d, child exited %d' % (ns.id, ns.expect, code))
    print('L_RUN id=%s exit=%d' % (ns.id, code))


def run_controls(self_path):
    ok = True
    py = sys.executable
    cases = (
        ('CHILD_EXIT_7_EXPECT_0', ['--id', 'c7', '--expect', '0', '--', py, '-c', 'import sys; sys.exit(7)'], 1, 'EXIT_MISMATCH', 'L_RUN id=c7 exit=7'),
        ('CHILD_EXIT_0_EXPECT_7', ['--id', 'c0', '--expect', '7', '--', py, '-c', 'import sys; sys.exit(0)'], 1, 'EXIT_MISMATCH', 'L_RUN id=c0 exit=0'),
        ('CHILD_KILLED_EXPECT_0', ['--id', 'ck', '--expect', '0', '--', py, '-c', 'import os,signal; os.kill(os.getpid(), signal.SIGKILL)'], 1, 'EXIT_MISMATCH', 'L_RUN id=ck'),
        ('CHILD_ABSENT', ['--id', 'ca', '--expect', '0', '--', '/nonexistent/pgwt-l-control'], 1, 'RUN_LAUNCH', 'L_RUN id=ca'),
    )
    for name, args, want_exit, want, forbidden in cases:
        r = subprocess.run([py, '-B', self_path, 'run'] + args, capture_output=True, text=True)
        last = (r.stdout.strip().split('\n') or [''])[-1]
        if r.returncode == want_exit and ('assertion=%s' % want) in last and forbidden not in r.stdout:
            print('L_CONTROL run %s RED reason=%s' % (name, want))
        else:
            print('L_CONTROL run %s NOT_RED exit=%d last=%s' % (name, r.returncode, last))
            ok = False
    r = subprocess.run([py, '-B', self_path, 'run', '--id', 'c7ok', '--expect', '7', '--', py, '-c', 'import sys; sys.exit(7)'],
                       capture_output=True, text=True)
    last = (r.stdout.strip().split('\n') or [''])[-1]
    if r.returncode == 0 and last == 'L_RUN id=c7ok exit=7':
        print('L_CONTROL run CHILD_EXIT_7_EXPECT_7 GREEN reason=matching exit is accepted and printed after the child exit')
    else:
        print('L_CONTROL run CHILD_EXIT_7_EXPECT_7 NOT_GREEN exit=%d last=%s' % (r.returncode, last))
        ok = False
    return ok


# --------------------------------------------------------------- driver
class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Fail('USAGE', message.replace('\n', ' '))


def build_parser():
    ap = Parser(add_help=False, prog='preflight.py')
    sub = ap.add_subparsers(dest='cmd')
    for name in ('bind', 'preprocess', 'syntax', 'isolated', 'retained', 'controls'):
        sp = sub.add_parser(name, add_help=False)
        for opt in ('tree', 'candidate', 'oracle', 'frozen', 'cc', 'contexts', 'formatters', 'out', 'families', 'modes',
                    'qualification', 'am-baseline', 'translations', 'log', 'baseline', 'require-version', 'commit', 'stale-log'):
            sp.add_argument('--' + opt, dest=opt.replace('-', '_'))
        sp.add_argument('--controls', action='store_true')
    sub.add_parser('run', add_help=False)
    return ap


def main(argv):
    rec = Recorder()
    name = argv[0] if argv else 'preflight'
    try:
        if argv and argv[0] == 'run':
            cmd_run(argv[1:])
            return 0
        a = build_parser().parse_args(argv)
        if not a.cmd:
            raise Fail('USAGE', 'subcommand required: bind|preprocess|syntax|isolated|retained|run|controls')
        name = a.cmd
        if a.cmd == 'controls':
            return cmd_controls(a, rec)
        {'bind': cmd_bind, 'preprocess': cmd_preprocess, 'syntax': cmd_syntax, 'isolated': cmd_isolated,
         'retained': cmd_retained}[a.cmd](a, rec)
        return 0
    except Fail as f:
        print('%s FAIL assertion=%s detail=%s' % (RECORD.get(name, 'L_PREFLIGHT'), f.assertion, f.detail.replace('\n', ' ')))
        return 2 if f.assertion in ('USAGE', 'INPUT') else 1


def cmd_controls(a, rec):
    for need in ('tree', 'candidate', 'oracle', 'frozen', 'cc', 'out', 'am_baseline', 'log', 'stale_log'):
        if getattr(a, need) is None:
            raise Fail('USAGE', 'controls needs --%s' % need.replace('_', '-'))
    me = os.path.abspath(__file__)
    base = ['-B', me]
    out = fresh_dir(a.out, a.frozen)
    groups = []
    # bind: a qualification receipt is derived from the tree itself for this self-test only
    q = {'commit': '0' * 40, 'verdict': 'PASS', 'oracle_sha256': sha(read_bytes(a.oracle, 'oracle')),
         'am_baseline_sha256': sha(read_bytes(a.am_baseline, 'baseline')), 'am_verdicts': len(read_baseline(a.am_baseline)[1]),
         'translations_sha256': sha(read_bytes(os.path.join(a.tree, 'tests/pipeline_p6/boundary_translations.json'), 'translations')),
         'dependencies': {rel: sha(read_bytes(os.path.join(a.tree, rel), 'dependency')) for rel in
                          REQUIRED_DEPS + ('tests/pipeline_p6/boundary_translations.json',)}}
    qp = os.path.join(out, 'selftest-qualification.json')
    with open(qp, 'w') as fh:
        json.dump(q, fh)
    groups.append(('bind', ['bind', '--tree', a.tree, '--oracle', a.oracle, '--qualification', qp, '--am-baseline', a.am_baseline,
                            '--translations', os.path.join(a.tree, 'tests/pipeline_p6/boundary_translations.json'),
                            '--commit', q['commit'], '--controls']))
    groups.append(('preprocess', ['preprocess', '--tree', a.tree, '--candidate', a.candidate, '--oracle', a.oracle, '--frozen', a.frozen,
                                  '--cc', a.cc, '--contexts', 'standalone,isolated-AM', '--formatters', 'frozen,live',
                                  '--out', os.path.join(out, 'pp'), '--controls']))
    groups.append(('syntax', ['syntax', '--tree', a.tree, '--candidate', a.candidate, '--cc', a.cc, '--modes', 'unset,0,1',
                              '--out', os.path.join(out, 'syn'), '--controls']))
    groups.append(('isolated', ['isolated', '--tree', a.tree, '--candidate', a.candidate, '--oracle', a.oracle, '--frozen', a.frozen,
                                '--cc', a.cc, '--families', 'WM,AM', '--formatters', 'raw,frozen,live', '--out', os.path.join(out, 'iso'),
                                '--controls']))
    groups.append(('retained', ['retained', '--log', a.log, '--baseline', a.am_baseline, '--stale-log', a.stale_log, '--controls']))
    red = 0
    for gname, args in groups:
        r = subprocess.run([sys.executable] + base + args, capture_output=True, text=True)
        ctl = [l for l in r.stdout.split('\n') if l.startswith('L_CONTROL ')]
        bad = [l for l in ctl if ' RED ' not in l]
        last = (r.stdout.strip().split('\n') or [''])[-1]
        for l in ctl:
            print(l)
        if r.returncode != 0 or bad or not ctl:
            print('L_PREFLIGHT_CONTROLS FAIL assertion=GROUP_%s detail=exit=%d controls=%d not_red=%d last=%s'
                  % (gname.upper(), r.returncode, len(ctl), len(bad), last))
            return 1
        red += len(ctl)
    if not run_controls(me):
        print('L_PREFLIGHT_CONTROLS FAIL assertion=GROUP_RUN detail=a run control was not RED')
        return 1
    print('L_PREFLIGHT_CONTROLS PASS groups=%d red=%d' % (len(groups) + 1, red))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
