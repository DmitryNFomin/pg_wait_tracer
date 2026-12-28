#!/usr/bin/env python3
"""A4b equality checker for retained-AM overrides (measurement tool).

check.py --rev REV [--translations FILE] [--only SUBSTR] [--label L]

For each P6.retained-AM key, on REV, two legs, each a fresh applicator run:
 F: frozen manifest + frozen applicator (ROOT bundle) with __inventory__
    overrides, the per-key copy of boundary_retained.build_pass.
 K: REV's own accounting_suite.mutate (ast-extracted from REV's
    contract_mutants.py), REV's mutants.py manifest, no overrides, REV's own
    accounting_build.
Before each mutant directory is removed, every file in it is hashed (the
compile command reads the C units, the forced-include header and local
includes; the python adapters are hashed too) and the compile command line is
recorded with scratch paths normalised. Git is only read.
"""
import argparse, ast, base64, copy, hashlib, json, os, shutil, subprocess, sys, time, types
from pathlib import Path

ROOT = Path('/Users/dmitryfomin/pgwt-cache/p6-r2-g1b-root')
GIT_DIR = '/Users/dmitryfomin/work/git/pg_wait_tracer/.git'
SCRATCH = Path('/private/tmp/pgwt-a4b-prep/checker')

ap = argparse.ArgumentParser()
ap.add_argument('--rev', required=True)
ap.add_argument('--translations')
ap.add_argument('--only')
ap.add_argument('--label', default='')
args = ap.parse_args()

os.environ['GIT_DIR'] = GIT_DIR
os.environ.pop('GIT_WORK_TREE', None)
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'tree/tests/pipeline_p6'))
import boundary_policy as POLICY          # frozen
import ordinary_accounting as OA          # frozen
from ordinary_product import extract      # frozen

candidate = OA.revision(args.rev)
c8 = candidate[:8]
bundle = ROOT
spec = json.loads((bundle / 'spec.json').read_text())
owners = spec['owners']
nodes = {n['id']: n for n in json.loads((bundle / 'inventory/patch-receipts.json').read_text())}
if args.translations:
    translations = json.loads(Path(args.translations).read_text())
else:
    translations = json.loads(subprocess.check_output(
        ['git', 'show', candidate + ':tests/pipeline_p6/boundary_translations.json']).decode())


def rmtree(path):
    subprocess.run(['chmod', '-R', 'u+w', str(path)], check=False)
    shutil.rmtree(path, ignore_errors=True)


tag = c8 + ('-' + args.label if args.label else '')
work = SCRATCH / ('work-' + tag)
if work.exists():
    rmtree(work)
work.mkdir(parents=True)
tsv = SCRATCH / ('check-%s.tsv' % tag)

# ---- leg F tree: candidate src/core + frozen tests/contracts (as frozen build_pass)
treeF = work / 'treeF'
extract(candidate, treeF, prefixes=('src/core/',))
shutil.copytree(bundle / 'tree/tests', treeF / 'tests')
shutil.copytree(bundle / 'tree/contracts', treeF / 'contracts')
p2F = OA.module(treeF / 'tests/test_pipeline_p2.py', 'chk_F_p2')
p3F = OA.module(treeF / 'tests/test_pipeline_p3.py', 'chk_F_p3')
contractF = OA.module(bundle / 'tree/tests/pipeline_p6/contract_mutants.py', 'chk_F_contract')
contractF.ROOT = treeF
# ---- leg K tree: everything from REV
treeK = work / 'treeK'
extract(candidate, treeK)       # src/core, tests/, contracts/ of REV
p3K = OA.module(treeK / 'tests/test_pipeline_p3.py', 'chk_K_p3')
contractK = OA.module(treeK / 'tests/pipeline_p6/contract_mutants.py', 'chk_K_contract')
contractK.ROOT = treeK

population = 'P6.retained-AM'
keys = {k: v for k, v in owners.items() if v['population'] == population}
POLICY.require(len(keys) == 169, 'RETAINED_BUILD_POPULATION ' + population)
manifestF = OA.module(treeF / 'tests/pipeline_p3/mutants.py', 'chk_F_manifest')
manifestK = OA.module(treeK / 'tests/pipeline_p3/mutants.py', 'chk_K_manifest')
defsF = {d['name']: d for d in manifestF.MUTANTS}
defsK = {d['name']: d for d in manifestK.MUTANTS}


def extract_mutate(path):
    program = ast.parse(Path(path).read_text())
    outer = next(n for n in program.body if isinstance(n, ast.FunctionDef) and n.name == 'accounting_suite')
    function = copy.deepcopy(next(n for n in ast.walk(outer) if isinstance(n, ast.FunctionDef) and n.name == 'mutate'))
    return ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[]))


CC = os.environ.get('CC') or 'clang'
nsF = dict(vars(contractF), p2=p2F, p3=p3F, compiler=CC)
exec(compile(extract_mutate(bundle / 'tree/tests/pipeline_p6/contract_mutants.py'),
             str(bundle / 'tree/tests/pipeline_p6/contract_mutants.py'), 'exec'), nsF)
nsK = dict(vars(contractK), p3=p3K, compiler=CC)
exec(compile(extract_mutate(treeK / 'tests/pipeline_p6/contract_mutants.py'),
             str(treeK / 'tests/pipeline_p6/contract_mutants.py'), 'exec'), nsK)

# record compile commands (the build helper calls subprocess.run once per build)
recorded = []
real_run = subprocess.run
shim = types.SimpleNamespace(**{k: getattr(subprocess, k) for k in dir(subprocess) if not k.startswith('__')})
def rec_run(command, *a, **kw):
    recorded.append(list(command))
    return real_run(command, *a, **kw)
shim.run = rec_run
contractF.subprocess = shim
contractK.subprocess = shim


def classify(exc):
    msg = str(exc)
    first = msg.strip().splitlines()[0] if msg.strip() else type(exc).__name__
    if 'BUILD_ERROR' in msg:
        return 'COMPILE_ERROR', first
    if 'unique anchor' in msg or 'BAD_ANCHOR' in msg:
        return 'ANCHOR_MISSING', first
    if (msg.startswith('RETAINED_') or 'fabricated raw-count' in msg or 'remainder classification port' in msg
            or isinstance(exc, SyntaxError) or msg.startswith('INVENTORY_ORDERED')):
        return 'REPLACEMENT_REJECTED', first
    return 'OTHER', type(exc).__name__ + ': ' + first


def snapshot(directory):
    files = {}
    for p in sorted(directory.rglob('*')):
        if p.is_file() and p.name != 'driver' and 'driver.dSYM' not in p.parts:
            files[str(p.relative_to(directory))] = p.read_bytes()
    return files


def norm_bytes(data):
    for t in (str(treeF), str(treeK)):
        data = data.replace(t.encode(), b'<TREE>')
    return data


def norm_cmd(command, directory):
    out = []
    for c in command:
        c = c.replace(str(directory), '<MUT>')
        out.append(c)
    return out


def run_leg_F(key, owner, directory):
    name = owner['suite'].split('/', 1)[1]
    POLICY.require(name in defsF, 'RETAINED_BUILD_IDENTITY ' + key)
    edits = translations.get('__inventory__', {}).get(key)
    changed, used = {}, set()
    if edits is not None:
        POLICY.require(len(edits) == len(owner['ordered_nodes']), 'INVENTORY_ORDERED_RECEIPT_COMPLETE ' + key)
        for identifier, edit in zip(owner['ordered_nodes'], edits):
            node = nodes[identifier]
            POLICY.require(edit['original_node'] == identifier and edit['target'] == node['target'],
                           'INVENTORY_ORDERED_RECEIPT_IDENTITY ' + key)
            old = tuple(base64.b64decode(node[field]).decode() for field in ('before', 'after'))
            if (edit['anchor'], edit['replacement']) != old:
                identity = (Path(node['target']).name, *old, node.get('limit', -1))
                POLICY.require(identity not in changed, 'RETAINED_TRANSLATION_AMBIGUOUS ' + key)
                changed[identity] = (identifier, edit)

    class Source(str):
        def __new__(cls, text, target):
            value = super().__new__(cls, text); value.target = target; return value
        def __add__(self, value):
            return Source(str(self) + str(value), self.target)
        def __radd__(self, value):
            return Source(str(value) + str(self), self.target)
        def count(self, before, *a):
            anchors = {edit['anchor'] for identity, (_, edit) in changed.items()
                       if identity[0] == self.target and identity[1] == before}
            POLICY.require(len(anchors) <= 1, 'RETAINED_TRANSLATION_AMBIGUOUS ' + key)
            effective = next(iter(anchors)) if anchors else before
            return str(self).count(effective, *a)
        def replace(self, before, after, count=-1):
            match = changed.get((self.target, before, after, count))
            if match:
                identifier, edit = match
                POLICY.require(identifier not in used, 'RETAINED_DUPLICATE_EDIT ' + key)
                used.add(identifier)
                before, after = edit['anchor'], edit['replacement']
            return Source(str(self).replace(before, after, count), self.target)

    original_read = Path.read_text
    def read(path, *a, **kw):
        text = original_read(path, *a, **kw)
        return Source(text, path.name) if path.is_relative_to(directory) else text
    try:
        Path.read_text = read
        binary = nsF['mutate'](directory, defsF[name], None)
    finally:
        Path.read_text = original_read
    POLICY.require(used == {identifier for identifier, _ in changed.values()}, 'RETAINED_MISSING_EDIT ' + key)
    POLICY.require(Path(binary).is_file(), 'RETAINED_BUILD ' + key)


def run_leg_K(key, owner, directory):
    name = owner['suite'].split('/', 1)[1]
    POLICY.require(name in defsK, 'RETAINED_BUILD_IDENTITY_K ' + key)
    binary = nsK['mutate'](directory, defsK[name], None)
    POLICY.require(Path(binary).is_file(), 'RETAINED_BUILD_K ' + key)


def leg(fn, key, owner, directory):
    del recorded[:]
    result, error, snap, cmd = 'BUILT', '', None, None
    try:
        fn(key, owner, directory)
        snap = snapshot(directory)
        cmd = norm_cmd(recorded[-1], directory) if recorded else None
    except BaseException as exc:
        if isinstance(exc, KeyboardInterrupt):
            raise
        result, error = classify(exc)
    rmtree(directory)
    return result, error, snap, cmd


def first_diff(a, b):
    la, lb = norm_bytes(a).decode('utf-8', 'replace').split('\n'), norm_bytes(b).decode('utf-8', 'replace').split('\n')
    for i in range(max(len(la), len(lb))):
        x = la[i] if i < len(la) else '<EOF>'
        y = lb[i] if i < len(lb) else '<EOF>'
        if x != y:
            return i + 1, x, y
    return 0, '', ''


def compare(sf, sk, cf, ck):
    """returns (status, details list of 'file:L<n> F=... | K=...')"""
    details, root_only = [], []
    for name in sorted(set(sf) | set(sk)):
        if name not in sf:
            details.append('%s: only in K' % name); continue
        if name not in sk:
            details.append('%s: only in F' % name); continue
        if norm_bytes(sf[name]) == norm_bytes(sk[name]):
            continue
        n, x, y = first_diff(sf[name], sk[name])
        # ROOT-line-only difference in request_adapter.py
        if name == 'request_adapter.py':
            la = norm_bytes(sf[name]).split(b'\n'); lb = norm_bytes(sk[name]).split(b'\n')
            dif = [i for i in range(max(len(la), len(lb))) if (la[i] if i < len(la) else None) != (lb[i] if i < len(lb) else None)]
            if len(la) == len(lb) and all((la[i].lstrip().startswith(b'ROOT = Path(') and lb[i].lstrip().startswith(b'ROOT = Path(')) for i in dif):
                root_only.append(name); continue
        details.append('%s:L%d F=%s | K=%s' % (name, n, x[:70], y[:70]))
    if cf != ck:
        details.append('compile-command: F=%s | K=%s' % (' '.join(cf or [])[:60], ' '.join(ck or [])[:60]))
    return details, root_only


rows = []
hashsets = {}
t_all = time.monotonic()
for number, (key, owner) in enumerate(sorted(keys.items())):
    if args.only and args.only not in key:
        continue
    t0 = time.monotonic()
    rF, eF, sF, cF = leg(run_leg_F, key, owner, work / ('F-%d' % number))
    rK, eK, sK, cK = leg(run_leg_K, key, owner, work / ('K-%d' % number))
    status, diff, label = 'NOT COMPARED', [], ''
    if rF == 'BUILT' and rK == 'BUILT':
        diff, root_only = compare(sF, sK, cF, cK)
        status = 'UNEQUAL' if diff else 'EQUAL'
        if root_only:
            label = 'ROOT-LINE-ONLY(request_adapter.py)'
        hashsets['F'] = sorted(sF)
        hashsets['K'] = sorted(sK)
        hashsets['cmdF'] = cF; hashsets['cmdK'] = cK
    secs = time.monotonic() - t0
    name = key
    rows.append((key, rF, rK, status + ((' ' + label) if label else ''), ' ;; '.join(diff)[:1500], secs, eF[:100], eK[:100]))
    print('%s\tF=%s\tK=%s\t%s\t%.1fs' % (key, rF, rK, status + (' ' + label if label else ''), secs), flush=True)
    if diff:
        for d in diff:
            print('    ' + d[:160], flush=True)
    with open(tsv, 'w') as f:
        f.write('key\tF\tK\tcomparison\tdiffering_files\tseconds\tF_error\tK_error\n')
        for r in rows:
            f.write('%s\t%s\t%s\t%s\t%s\t%.2f\t%s\t%s\n' % r)

total = time.monotonic() - t_all
cnt = lambda idx: {v: sum(1 for r in rows if r[idx] == v) for v in sorted({r[idx] for r in rows})}
cmp_counts = {}
for r in rows:
    k = r[3].split(' ')[0]
    cmp_counts[k] = cmp_counts.get(k, 0) + 1
rootkeys = [r[0] for r in rows if 'ROOT-LINE-ONLY' in r[3]]
with open(tsv, 'a') as f:
    f.write('# commit=%s rev=%s keys=%d translations=%s\n' % (candidate, args.rev, len(rows), args.translations or 'REV'))
    f.write('# total F %s\n' % cnt(1))
    f.write('# total K %s\n' % cnt(2))
    f.write('# total comparison %s\n' % cmp_counts)
    f.write('# root_line_only_keys=%d %s\n' % (len(rootkeys), rootkeys))
    f.write('# hashset F files: %s\n' % hashsets.get('F'))
    f.write('# hashset K files: %s\n' % hashsets.get('K'))
    f.write('# compile command F (normalised): %s\n' % ' '.join(hashsets.get('cmdF') or []))
    f.write('# compile command K (normalised): %s\n' % ' '.join(hashsets.get('cmdK') or []))
    f.write('# total_wall_seconds=%.1f\n' % total)
print('DONE F', cnt(1), 'K', cnt(2), cmp_counts, 'root-line', len(rootkeys), '%.1fs' % total, flush=True)
