#!/usr/bin/env python3
"""A4b scratch measurement: oracle-side trace of the stateful faults M61 / M62.

trace.py --source <pure_accounting.c> --fault M61|M62|none
         --witness 61-pid-reuse-delivery|62-pid-reuse-state
         --harness a_reach|consumer --route batch|external --out <file>
         [--candidate <rev, default the oracle S>] [--work <dir>] [--keep-source <file>]

Applies the frozen recipe (tests/pipeline_p3/mutants.py of the frozen ROOT) to a scratch
copy of --source; every anchor must occur exactly once. Adds instrumentation that changes
no behaviour: the public entry functions are renamed to static functions and wrapped by
new public entry functions that print one trace line per call (appended to the file in
PGWT_TRACE_FILE). Nothing is printed from prepare_inner. Builds through the frozen harness
builders (ordinary_accounting.build with a_reach.c, or consumer_accounting.build) and runs the
witness in one fresh process.  No git writes; reads git objects only (git show).
"""
import argparse, hashlib, json, os, re, subprocess, sys, tempfile, shutil
from pathlib import Path
sys.dont_write_bytecode = True

ROOT = Path('/Users/dmitryfomin/pgwt-cache/p6-r2-g1b-root')
os.environ['GIT_DIR'] = '/Users/dmitryfomin/work/git/pgwt-wt/p6-r2-g1b-root/.git' \
    if Path('/Users/dmitryfomin/work/git/pgwt-wt/p6-r2-g1b-root/.git').exists() else '/Users/dmitryfomin/work/git/pg_wait_tracer/.git'
os.environ.pop('GIT_WORK_TREE', None)
sys.path.insert(0, str(ROOT / 'tree/tests/pipeline_p6'))
S = 'ecdcb1546e0d12ee3e1993dde15e38b14a32f5b0'
FAULTS = {'M61': 'M61.combine-cumulative-lifetimes', 'M62': 'M62.allocate-reuse-gap'}
STATICS = {  # (printed names, C expressions)
    'M61': ('known,p,s', 'wrong_previous_known,wrong_previous_p,wrong_previous_s', '%d,%llu,%llu',
            '(int)wrong_previous_known,(unsigned long long)wrong_previous_p,(unsigned long long)wrong_previous_s'),
    'M62': ('b', 'wrong_previous_b', '%llu', '(unsigned long long)wrong_previous_b'),
    'none': ('-', '-', '-', None),
}
BATCH_HEAD = 'int pgwt_accounting_prepare(const pgwt_waits_input *in'
EXT_HEAD = 'int pgwt_accounting_prepare_external(const pgwt_b_env *env'
TOP = ('static unsigned long long pgwt_trace_hits;\n'
       '#define pgwt_a_mutant_reached() (void)(++pgwt_trace_hits,(pgwt_a_mutant_reached)())\n')


def die(code, msg):
    print(msg, file=sys.stderr)
    sys.exit(code)


def apply_recipe(text, definition):
    before, after = definition['before'], definition['after']
    pairs = list(zip(before, after)) if isinstance(before, list) else [(before, after)]
    for anchor, replacement in pairs:
        n = text.count(anchor)
        if n != 1:
            die(2, 'RECIPE_INAPPLICABLE %s anchor count=%d anchor=%r' % (definition['name'], n, anchor[:100]))
        text = text.replace(anchor, replacement, 1)
    return text


def wrapper(route, fault):
    names, _, fmt, args = STATICS[fault]
    st_fmt = '' if args is None else fmt
    def snap(tag):
        return ('%s' % ('' if args is None else '"%s",' % tag)) if False else None
    sh = 'int pgwt_trace_%s(' % route
    if route == 'batch':
        sig = ('(const pgwt_waits_input *in,pgwt_waits_cursor *cursor,const pgwt_a_waits *feed,\n'
               ' const pgwt_accounting_memory *memory,const pgwt_a_sink *sink,pgwt_waits_result *out)')
        entry, real, call = 'pgwt_accounting_prepare', 'pgwt_trace_real_prepare', '(in,cursor,feed,memory,sink,out)'
    else:
        sig = ('(const pgwt_b_env *env,const pgwt_waits_input *in,\n'
               ' pgwt_waits_cursor *cursor,const pgwt_a_waits *feed,const pgwt_a_sink *sink,pgwt_waits_result *out)')
        entry, real, call = 'pgwt_accounting_prepare_external', 'pgwt_trace_real_prepare_external', '(env,in,cursor,feed,sink,out)'
    stat_fmt = '-' if args is None else fmt
    stat_args = '' if args is None else ',' + args
    pair_fmt = '%s>%s' % (stat_fmt, stat_fmt)
    body = (
        'int %s%s\n{\n'
        '    static unsigned long long call_no;\n'
        '    unsigned long long hits0=pgwt_trace_hits;\n'
        '    unsigned long long lifetime=in?(unsigned long long)in->lifetime_index:~0ull;\n'
        '    char before[160];\n'
        '    snprintf(before,sizeof before,"%s"%s);\n'
        '    int rc=%s%s;\n'
        '    FILE *f=getenv("PGWT_TRACE_FILE")?fopen(getenv("PGWT_TRACE_FILE"),"a"):NULL;\n'
        '    if (f) { fprintf(f,"route=%s call=%%llu cmp=- lifetime_index=%%llu marker_hits=%%llu statics(%s)=",++call_no,lifetime,pgwt_trace_hits-hits0);\n'
        '      fprintf(f,"%%s>",before);\n'
        '      fprintf(f,"%s\\n"%s);\n'
        '      fclose(f); }\n'
        '    return rc;\n}\n'
    ) % (entry, sig, stat_fmt, stat_args, real, call, route, names, stat_fmt, stat_args)
    return entry, real, body


def instrument(text, fault, route_set):
    if text.count(BATCH_HEAD) != 1:
        die(2, 'ENTRY_NOT_UNIQUE pgwt_accounting_prepare count=%d' % text.count(BATCH_HEAD))
    has_ext = text.count(EXT_HEAD)
    if has_ext > 1:
        die(2, 'ENTRY_NOT_UNIQUE pgwt_accounting_prepare_external count=%d' % has_ext)
    text = text.replace(BATCH_HEAD, 'static ' + BATCH_HEAD.replace('pgwt_accounting_prepare', 'pgwt_trace_real_prepare'), 1)
    tail = '\n#include <stdio.h>\n#include <stdlib.h>\n' + wrapper('batch', fault)[2]
    if has_ext:
        text = text.replace(EXT_HEAD, 'static ' + EXT_HEAD.replace('pgwt_accounting_prepare_external', 'pgwt_trace_real_prepare_external'), 1)
        tail += '#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD\n' + wrapper('external', fault)[2] + '#endif\n'
    return TOP + text + tail, bool(has_ext)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--source', required=True)
    ap.add_argument('--fault', required=True, choices=['M61', 'M62', 'none'])
    ap.add_argument('--witness', required=True, choices=['61-pid-reuse-delivery', '62-pid-reuse-state'])
    ap.add_argument('--harness', required=True, choices=['a_reach', 'consumer'])
    ap.add_argument('--route', required=True, choices=['batch', 'external'])
    ap.add_argument('--out', required=True)
    ap.add_argument('--candidate', default=S)
    ap.add_argument('--recipes', default=str(ROOT / 'tree/tests/pipeline_p3/mutants.py'))
    ap.add_argument('--work', default=None)
    ap.add_argument('--keep-source', default=None)
    a = ap.parse_args()

    import ordinary_accounting as OA
    import consumer_accounting as CA
    text = Path(a.source).read_text()
    definition = None
    if 'pgwt_trace_hits' in text or 'wrong_previous' in text:
        die(2, 'SOURCE_ALREADY_INSTRUMENTED_OR_MUTATED')
    if a.fault != 'none':
        M = OA.module(Path(a.recipes), 'trace_mutants')
        defs = {d['name']: d for d in M.MUTANTS}
        definition = defs[FAULTS[a.fault]]
        text = apply_recipe(text, definition)
    text, has_ext = instrument(text, a.fault, a.route)
    if a.route == 'external' and not has_ext:
        die(3, 'NOT_APPLICABLE route=external: source has no pgwt_accounting_prepare_external')
    if a.keep_source:
        Path(a.keep_source).write_text(text)
    work = Path(a.work) if a.work else Path(tempfile.mkdtemp(prefix='pgwt-trace-'))
    if work.exists():
        shutil.rmtree(work)
    p3 = OA.module(ROOT / 'tree/tests/test_pipeline_p3.py', 'trace_p3')
    refs = p3.references()
    fx, _ = p3.load(refs)
    fixture = fx[a.witness]
    trace = Path(a.out)
    trace.unlink(missing_ok=True)
    os.environ['PGWT_TRACE_FILE'] = str(trace) + '.raw'
    Path(os.environ['PGWT_TRACE_FILE']).unlink(missing_ok=True)
    ext_macro = a.route == 'external'
    final = None
    if a.harness == 'a_reach':
        binary = OA.build(work, candidate=a.candidate, accounting=text, reach=True,
                          macro='1' if ext_macro else 'unset')
        with tempfile.TemporaryDirectory(prefix='pgwt-trace-run-') as d:
            r = subprocess.run([str(binary), '--batch', a.route, d], input=OA.packet(fixture),
                               capture_output=True, timeout=600)
        out, err = r.stdout.decode(), r.stderr.decode()
        lines = [l for l in out.splitlines() if l.startswith('O_A route=')]
        vals = [OA.fields(l) for l in lines]
        hits = sum(int(v['hits']) for v in vals)
        diff = sum(int(v['differences']) for v in vals)
        token = all(v['source_token_old'] == v['source_token_new'] == '1' for v in vals)
        unch = all(v['input_unchanged'] == '1' for v in vals)
        exec_ok = r.returncode != 3 and all(v['old_execution'] == v['new_execution'] == '0' for v in vals)
        reached = hits > 0
        killed = reached and exec_ok and (diff > 0 or not token or not unch)
        final = 'final harness=a_reach exit_code=%d comparisons=%d reached=%s killed=%s differences=%d stderr_bytes=%d' % (
            r.returncode, len(vals), reached, killed, diff, len(err))
    else:
        binary = CA.build(work, a.candidate, source=text, external=ext_macro)
        field = definition['field'] if definition else 'scheduler'
        env = dict(os.environ, PGWT_G1_CONSUMER_ROUTE=a.route)
        with tempfile.TemporaryDirectory(prefix='pgwt-trace-run-') as d:
            env.update(PGWT_G1_SCRATCH=d, PGWT_G1_INVOCATIONS=str(Path(d) / 'inv'),
                       LLVM_PROFILE_FILE=str(Path(d) / 'x.profraw'))
            payload = p3.request_bytes(fixture, 1073741824, {}, False)
            r = subprocess.run([str(binary)], input=payload, capture_output=True, timeout=600, env=env)
            inv = (Path(d) / 'inv').read_text().split() if (Path(d) / 'inv').exists() else []
        out = r.stdout.decode()
        val = json.loads(out.splitlines()[0]) if out.strip() else {}
        reached = bool(val.get('stats', {}).get('mutant_reached') is True)
        wanted = p3.reference(fixture, refs)[2]
        diffn = val.get('exec') == 'OK' and p3.projection(val['result'], field) != p3.projection(wanted, field)
        killed = val.get('exec') == 'OK' and reached and bool(diffn)
        final = 'final harness=consumer exit_code=%d exec=%s reached=%s killed=%s(field=%s) invocations(prep query wake transport_err)=%s stderr_bytes=%d' % (
            r.returncode, val.get('exec'), reached, killed, field, ' '.join(inv), len(r.stderr))
    raw = Path(os.environ['PGWT_TRACE_FILE'])
    body = raw.read_text() if raw.exists() else ''
    raw.unlink(missing_ok=True)
    if not body:
        die(4, 'EMPTY_TRACE (no preparation call was traced)')
    head = 'tool=trace.py source_sha256=%s fault=%s witness=%s harness=%s route=%s\n' % (
        hashlib.sha256(Path(a.source).read_bytes()).hexdigest(), a.fault, a.witness, a.harness, a.route)
    trace.write_text(head + body + final + '\n')
    print(trace.read_text(), end='')


main()
