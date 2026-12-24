#!/usr/bin/env python3
"""Measure W recipe reach, retaining build/unreached/surviving cells as gaps.

Patch receipts come from executing the existing patch applicators on temporary
copies, including their generated strings, ordered edits and extra patches.
The JSON table goes to stdout, or --out outside the repository. No retargeting.
"""
import argparse
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
import difflib
import hashlib
import inspect
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ordinary_waits as W
from boundary_source import function_coverage

LOCAL = ('quadratic', 'interval-pruning', 'failure-lower-bound', 'source-token',
         'unrelated', 'bad-anchor', 'duplicate-anchor', 'build', 'crash', 'unreachable', 'noop')
SUBROUTES = W.ROUTES + ('external',)
PREFIXES = ('void pgwt_p2_mutant_reached(void);\n', 'extern void pgwt_a_mutant_reached(void);\n')


class Captured(Exception):
    pass


class ReceiptText(str):
    """Record replacements at application time, including constructed strings."""
    def __new__(cls, value, path, recorder):
        obj = super().__new__(cls, value)
        obj.path, obj.recorder = path, recorder
        return obj

    def replace(self, before, after, count=-1):
        value = super().replace(before, after, count)
        frame = inspect.currentframe().f_back
        self.recorder['pending'].append(dict(target=self.path.name, anchor=before,
            replacement=after, occurrences=str(self).count(before), limit=count,
            applied_by=dict(file=Path(frame.f_code.co_filename).name, function=frame.f_code.co_name,
                            line=frame.f_lineno),
            line_before=str(self).count('\n', 0, str(self).find(before)) + 1,
            before_sha256=hashlib.sha256(self.encode()).hexdigest(),
            after_sha256=hashlib.sha256(value.encode()).hexdigest(),
            _before=str(self), _after=value))
        return ReceiptText(value, self.path, self.recorder)

    def __add__(self, value):
        return ReceiptText(str(self) + str(value), self.path, self.recorder)

    def __radd__(self, value):
        return ReceiptText(str(value) + str(self), self.path, self.recorder)


def normalized_equal(expected, actual, normalizer):
    choices = [expected] + [prefix + expected for prefix in PREFIXES]
    return any(actual == text or (normalizer is not None and actual == normalizer(text)) for text in choices)


@contextmanager
def recording(directory, normalizer=None):
    """Reject every computational write not explained by a replacement receipt.

Only the existing declaration injection and P3's lexical statement splitting
are allowed without a recipe replacement; their bytes are checked exactly.
"""
    state = dict(pending=[], edits=[], writes=[], originals={})
    read, write = Path.read_text, Path.write_text

    def read_text(path, *args, **kw):
        value = read(path, *args, **kw)
        if path.is_relative_to(directory) and path.suffix in ('.c', '.h'):
            state['originals'].setdefault(path.name, value)
            return ReceiptText(value, path, state)
        return value

    def write_text(path, value, *args, **kw):
        if path.is_relative_to(directory) and path.suffix in ('.c', '.h'):
            before = read(path) if path.exists() else ''
            pending = [p for p in state['pending'] if p['target'] == path.name]
            expected = before
            for edit in pending:
                W.require(normalized_equal(expected, edit['_before'], None),
                          'unrecorded pre-replacement mutation ' + path.name)
                W.require(edit['occurrences'] == 1, 'nonunique applied anchor ' + path.name)
                expected = edit['_after']
                receipt = {k: v for k, v in edit.items() if not k.startswith('_')}
                receipt['order'] = len(state['edits'])
                receipt['original_occurrences'] = state['originals'][path.name].count(edit['anchor'])
                receipt['derived_from'] = [r['order'] for r in state['edits'] if r['target'] == path.name] if receipt['original_occurrences'] != 1 else []
                state['edits'].append(receipt)
            W.require(normalized_equal(expected, str(value), normalizer),
                      'unrecorded computational write ' + path.name)
            state['pending'] = [p for p in state['pending'] if p['target'] != path.name]
            state['writes'].append(dict(target=path.name, replacements=len(pending),
                sha256=hashlib.sha256(str(value).encode()).hexdigest()))
        return write(path, str(value), *args, **kw)

    Path.read_text, Path.write_text = read_text, write_text
    try:
        yield state
        W.require(not state['pending'], 'unwritten replacement receipt')
    finally:
        Path.read_text, Path.write_text = read, write


def capture_one(directory, p2, p3, source, definition=None, local=None):
    target = directory / 'copy'
    name = local if source == 'runner-local' else definition['name']
    row = dict(id=source + ':' + name, source=source, name=name,
               field=definition.get('field') if definition else 'control',
               witness=definition.get('witness') if definition else None)
    normalizer = p3.statement_lines if source == 'P3' else None
    error = None
    resolved = {}
    original_mutate = p2.mutate

    def observe_mutate(path, actual):
        resolved.update(actual)
        return original_mutate(path, actual)
    if local:
        p2.mutate = observe_mutate
    try:
        with recording(directory, normalizer) as receipts:
            try:
                if source == 'P2':
                    p2.mutate(target, definition)
                elif source == 'P3':
                    p3.mutate(target, definition, None)
                else:
                    p2.control(directory, local, {}, {}, {}, None, None, None)
            except Captured:
                pass
            except p2.Infrastructure as exc:
                # Missing/duplicate anchors are explicit runner controls. They
                # remain in the population and cannot kill.
                W.require(local in ('bad-anchor', 'duplicate-anchor') and 'BAD_ANCHOR' in str(exc),
                          'unexpected capture failure ' + str(exc))
                error = str(exc)
    finally:
        p2.mutate = original_mutate
    if resolved:
        row['field'], row['witness'] = resolved['field'], resolved.get('witness')
        if local == 'source-token':
            row['field'] = 'source_identity_preserved'
    elif local:
        row['field'] = 'work'
    row['edits'], row['writes'] = receipts['edits'], receipts['writes']
    w_paths = [p for p in directory.rglob('pure_waits.c')]
    W.require(len(w_paths) == 1, 'one computational W copy per recipe')
    row['_path'] = w_paths[0]
    row['capture_error'] = error
    if error:
        before, after = resolved['before'], resolved['after']
        pairs = zip(before, after) if isinstance(before, list) else [(before, after)]
        text = w_paths[0].read_text()
        row['refused_edits'] = [dict(target=resolved['filename'], anchor=a, replacement=b,
                                      occurrences=text.count(a)) for a, b in pairs]
    W.require(error or any(e['target'] == 'pure_waits.c' for e in row['edits']),
              'W recipe without a runtime patch receipt ' + row['id'])
    row['patched_sha256'] = hashlib.sha256(w_paths[0].read_bytes()).hexdigest()
    row['application'] = 'test_pipeline_p3.mutate' if source == 'P3' else 'test_pipeline_p2.' + ('control' if local else 'mutate')
    return row


def inventory(work):
    p2 = W.module(W.ROOT / 'tests/test_pipeline_p2.py', 'w0_inventory_p2')
    p3 = W.module(W.ROOT / 'tests/test_pipeline_p3.py', 'w0_inventory_p3')
    m2 = W.module(W.ROOT / 'tests/pipeline_p2/mutants.py', 'w0_m2')
    m3 = W.module(W.ROOT / 'tests/pipeline_p3/mutants.py', 'w0_m3')
    # Execute the existing applicator right up to its compiler boundary. The
    # captured files are then compiled by the common in-process differential.
    def captured_build(directory, *args, **kw):
        raise Captured()

    original_builds = p2.build, p3.build
    p2.build = p3.build = captured_build

    def local_mutant_run(directory, definitions, *args, **kw):
        W.require(len(definitions) == 1, 'one runner-local recipe')
        # Preserve its resolved dynamic assertion and exact generated edits.
        p2.mutate(directory / 'local', definitions[0])
    p2.mutant_run = local_mutant_run
    rows = []
    for source, definitions in (('P2', m2.MUTANTS + m2.EXTRA_MUTANTS),
                                ('P3', m3.MUTANTS + m3.PRODUCT)):
        for definition in definitions:
            edits = [definition] + definition.get('extra', [])
            targets = [e.get('filename', 'pure_accounting.c' if source == 'P3' else 'pure_waits.c') for e in edits]
            targets += [p[0] for p in definition.get('patches', [])]
            if 'pure_waits.c' not in targets:
                continue
            directory = work / (source + '-' + definition['name'])
            directory.mkdir()
            rows.append(capture_one(directory, p2, p3, source, definition))
    for local in LOCAL:
        directory = work / ('runner-local-' + local)
        directory.mkdir()
        rows.append(capture_one(directory, p2, p3, 'runner-local', local=local))
    W.require(len({r['id'] for r in rows}) == len(rows), 'stable recipe keys unique')
    oracle = subprocess.check_output(['git', 'show', W.PIN + ':src/core/pure_waits.c'], cwd=W.ROOT)
    W.require(hashlib.sha256(oracle).hexdigest() == W.U3.HASHES['pure_waits.c'], 'inventory S W source pin')
    old, candidate = oracle.decode(), (W.CORE / 'pure_waits.c').read_text()
    for row in rows:
        for edit in row['edits']:
            if edit['target'] != 'pure_waits.c':
                continue
            anchor = edit['anchor']
            edit['oracle_occurrences'], edit['candidate_occurrences'] = old.count(anchor), candidate.count(anchor)
            if edit['oracle_occurrences'] == 1:
                W.require(edit['candidate_occurrences'] == 1, 'baseline-unique candidate anchor ' + row['id'])
    p2.build, p3.build = original_builds
    return rows, p2, p3


def coverage_lines(binary, raw_profile, source, directory):
    profile = directory / 'coverage.profdata'
    profiles = raw_profile if isinstance(raw_profile, list) else [raw_profile]
    # Keep argv below macOS's limit even for the complete generated corpus.
    merged = []
    for start in range(0, len(profiles), 256):
        part = directory / ('coverage-' + str(start) + '.profdata')
        W.command(['xcrun', 'llvm-profdata', 'merge', '-sparse', *profiles[start:start+256], '-o', part])
        merged.append(part)
    W.command(['xcrun', 'llvm-profdata', 'merge', '-sparse', *merged, '-o', profile])
    data = json.loads(W.command(['xcrun', 'llvm-cov', 'export', binary,
                                '-instr-profile=' + str(profile), str(source)]).stdout)
    counts = {}
    for unit in data['data']:
        for file in unit['files']:
            if Path(file['filename']).resolve() != source.resolve():
                continue
            # Segments change the current execution count. Only statement
            # regions with a count are evidence; gap regions are not reach.
            segments = file['segments']
            for index, segment in enumerate(segments):
                line, _, count, has_count, _, gap = segment
                if has_count and not gap:
                    # A segment's counter applies up to the next location,
                    # including statement lines without a new counter entry.
                    end = segments[index+1] if index+1 < len(segments) else segment
                    last = end[0] - (end[1] == 1 and end[0] > line)
                    for covered in range(line, last+1):
                        counts[covered] = max(counts.get(covered, 0), count)
    return counts


def changed_lines(source, clean):
    before, after = clean.splitlines(), source.splitlines()
    result = set()
    for tag, _, _, lo, hi in difflib.SequenceMatcher(a=before, b=after, autojunk=False).get_opcodes():
        if tag != 'equal':
            for i in range(lo, max(lo + 1, hi)):
                if i < len(after) and after[i].strip() not in PREFIXES and 'mutant_reached(void);' not in after[i]:
                    result.add(i + 1)
    return sorted(result)


def fixture_for(row, fixtures, p2):
    witness = row['witness']
    if witness is None:
        # Extras are corpus-union recipes, not assigned a new frozen witness.
        return None
    if isinstance(witness, str):
        if witness == 'exit-stamp':
            return p2.CASES.exit_stamp_witness()
        if witness == 'barrier-tie':
            return p2.CASES.barrier_tie_witness()
        W.require(witness in fixtures, 'unknown named witness ' + witness)
        return fixtures[witness]
    found = [f for name, f in fixtures.items() if name.split('-')[0].isdigit() and int(name.split('-')[0]) == witness]
    W.require(len(found) == 1, 'missing/duplicate frozen witness ' + str(witness))
    return found[0]


def fixture_map(contract):
    result = {}
    for path in sorted((W.ROOT / 'contracts' / contract / 'scenarios').glob('*.json')):
        value = json.loads(path.read_text())
        result[path.stem] = value
    return result


def make_payloads(rows, p2, p3):
    stream, _ = p2.oracle_modules()
    frozen2, frozen3 = fixture_map('pure-waits-v1'), fixture_map('pure-accounting-v1')
    accounting_expected = json.loads((W.ROOT / 'contracts/pure-accounting-v1/expected.json').read_text())
    generated, _ = p2.CASES.generated(202612026, 4608)
    extras = list(frozen2.values()) + [p2.CASES.exit_stamp_witness(), p2.CASES.barrier_tie_witness()] + [f for _, f in generated]
    extra_witnesses = [(f.get('id', 'corpus-' + str(i)), W.fixture_payload(f, stream)[0])
                       for i, f in enumerate(extras)]
    extra_payload = b''.join(p for _, p in extra_witnesses)
    for row in rows:
        fixtures = frozen3 if row['source'] == 'P3' else frozen2
        fixture = fixture_for(row, fixtures, p2)
        if fixture is None:
            row['_payload'] = extra_payload
            row['_witnesses'] = extra_witnesses
            row['corpus'] = 'frozen95+separating2+generated4096(seed=202612026)'
        else:
            row['_payload'], _ = W.fixture_payload(fixture, stream)
            row['_witnesses'] = [(fixture.get('id', str(row['witness'])), row['_payload'])]
            row['corpus'] = fixture['id']
        if row['source'] == 'P3':
            row['_fixture'] = fixture
            scenario = next(name for name, value in frozen3.items() if value is fixture)
            row['expected_keys'] = [f'{scenario}/{i}' for i in range(len(fixture['windows']))]
            row['_frozen_counts'] = [p3.projection(accounting_expected[key], 'counts') for key in row['expected_keys']]


def extra_witnesses(work, rows, p2, pin):
    """Use X01-X05's unchanged randomized corpus and named field assertions.

    The existing P2 adapter locates each first separating witness; the matrix
    then runs that exact immutable fixture through all five in-process routes.
    This avoids mistaking the old generated corpus's missing relations for an
    external implementation gap. No expected output or recipe is changed.
    """
    pending = {r['name']: r for r in rows if r['source'] == 'P2' and r['name'].startswith('X')}
    baseline_dir = work / 'X-baseline'
    p2.sources(baseline_dir)
    (baseline_dir / 'pure_waits.c').write_bytes((pin / 'pure_waits.c').read_bytes())
    baseline = p2.build(baseline_dir, plain=True)
    binaries = {name: p2.build(row['_path'].parent, plain=True) for name, row in pending.items()}
    stream, waits = p2.oracle_modules()
    generator = p2.CASES.RandomizedLifetimes()
    for start in range(0, 8192, 32):
        fixtures = [generator.stream(i) for i in range(start, start+32)]
        clean = p2.run(baseline, fixtures)
        for name, row in list(pending.items()):
            changed = p2.run(binaries[name], fixtures)
            for index, (fixture, a, b) in enumerate(zip(fixtures, clean, changed)):
                if b['exec'] != 'OK' or not b['mutant_reached']:
                    continue
                if p2.field_projection(a['result'], row['field']) == p2.field_projection(b['result'], row['field']):
                    continue
                _, truth = p2.reference(fixture, stream, waits)
                W.require(a['exec'] == 'OK' and a['result'] == truth, 'X S baseline/independent disagreement ' + name)
                row['_payload'], _ = W.fixture_payload(fixture, stream)
                row['_witnesses'] = [(fixture['id'], row['_payload'])]
                row['corpus'] = fixture['id']
                row['witness_search'] = dict(source='P2.RandomizedLifetimes', seed=p2.CASES.RANDOM_SEED,
                    serial=start+index, assertion=row['field'], independent_baseline_equal=True)
                del pending[name]
                print(f'W_REACH_WITNESS recipe={row["id"]} seed={p2.CASES.RANDOM_SEED} serial={start+index} assertion={row["field"]}', flush=True)
                break
        if not pending:
            break
    for row in pending.values():
        row['witness_search'] = dict(source='P2.RandomizedLifetimes', seed=p2.CASES.RANDOM_SEED,
                                    searched=8192, result='no named separation; matrix retains original corpus gap')


def cell(*, built=False, reached=False, killed=False, reason, **kw):
    return dict(built=built, reached=reached, killed=killed, reason=reason, **kw)


def measure(row, shared, p3, refs, out, *, clean_source=None):
    directory = row['_path'].parent
    if row['capture_error']:
        return {route: cell(reason='anchor application refused: ' + row['capture_error']) for route in SUBROUTES}
    source = row['_path']
    try:
        binary = W.link_head(directory, shared, source, ('-fprofile-instr-generate', '-fcoverage-mapping'))
    except RuntimeError as error:
        return {route: cell(reason='build failure', diagnostic=str(error)) for route in SUBROUTES}
    row['compiled_files'] = W.dependency_inventory(directory / 'head.d')
    result = {}
    text = source.read_text()
    hit_probe = bool(re.search(r'pgwt_(?:p2|a)_mutant_reached\(\);?', text.replace(PREFIXES[0], '').replace(PREFIXES[1], '')))
    clean = (W.CORE / 'pure_waits.c').read_text() if clean_source is None else clean_source
    lines = changed_lines(text, clean)
    row['changed_lines'] = lines
    for route in SUBROUTES:
        if row['source'] == 'P3' and route in ('retained_candidate', 'retained_call'):
            result[route] = cell(built=True, reason='not applicable: descriptor API does not emit a complete W feed for S accounting counts')
            continue
        profiles = []
        compared, accounting, witnesses = [], [], []
        try:
            def isolated_witness(task):
                index, (identity, payload) = task
                profile = directory / (route + '-' + str(index) + '.profraw')
                env = dict(os.environ, LLVM_PROFILE_FILE=str(profile))
                values, downstream = W.run(binary, payload, route=route,
                                           accounting=row['source'] == 'P3', env=env)
                return values, downstream, dict(identity=identity, input_sha256=hashlib.sha256(payload).hexdigest(),
                    schema='W.descriptor.v1' if route in ('retained_candidate', 'retained_call') else 'W.full-stream.v1',
                    comparisons=values, accounting=downstream)
            profiles = [directory / (route + '-' + str(i) + '.profraw') for i in range(len(row['_witnesses']))]
            # Threads only launch separate witness processes. Preserve input
            # order in the receipts and all cross-lifetime state in a packet.
            with ThreadPoolExecutor(max_workers=4) as pool:
                for values, downstream, witness in pool.map(isolated_witness, enumerate(row['_witnesses'])):
                    compared.extend(values)
                    accounting.extend(downstream)
                    witnesses.append(witness)
        except W.ExecutionError as error:
            partial = [json.loads(line.partition(' ')[2]) for line in error.result.stdout.decode(errors='replace').splitlines()
                       if line.startswith('W_COMPARE ')]
            hits = sum(r['hits'] for r in partial)
            available = [p for p in profiles if p.exists()]
            count_map = coverage_lines(binary, available, source, directory) if available else {}
            counts = {line: count_map.get(line, 0) for line in lines}
            reached = bool(hits) if hit_probe else any(counts.values())
            result[route] = cell(built=True, reached=reached, reason='execution failure (not a kill)',
                                 hit_calls=hits, coverage=counts, diagnostic=str(error))
            continue
        W.require(all(r['old_execution'] == 0 for r in compared), 'S baseline execution failure ' + row['id'])
        count_map = coverage_lines(binary, profiles, source, directory)
        counts = {line: count_map.get(line, 0) for line in lines}
        hits = sum(r['hits'] for r in compared)
        reached = bool(hits) if hit_probe else any(counts.values())
        differences = sum(r['differences'] + r['token_differences'] for r in compared)
        success = all(r['new_execution'] == 0 for r in compared)
        named = None
        changed_fields = sorted({field for r in compared for field in r['changed_fields']})
        assertion = row['field']
        if row['source'] != 'P3' and route != 'retained_candidate':
            named = bool(sum(r['token_differences'] for r in compared)) if assertion == 'source_identity_preserved' else assertion in changed_fields
        if row['source'] == 'P3':
            W.require(len(accounting) == len(row['_fixture']['windows']), 'accounting window inventory')
            named = any(p3.projection(a['answers'][0], 'counts') != p3.projection(a['answers'][1], 'counts') for a in accounting)
            # All frozen named counts are also checked independently. Wake
            # fields are deliberately irrelevant to the counts projection.
            expected = p3.reference(row['_fixture'], refs)[2]
            for a, truth, frozen in zip(accounting, expected, row['_frozen_counts']):
                W.require(p3.projection(a['answers'][0], 'counts') == p3.projection(truth, 'counts') == frozen,
                          'S counts differ from frozen independent assertion ' + row['id'])
        # W0's kill assertion is the complete ordered differential. Preserve
        # the original P2 field result separately; runner-local "unrelated"
        # deliberately changes duration while its original assertion is kind.
        # The brief explicitly requires the P3 counts assertion as well.
        killed = reached and bool(differences) and success and (row['source'] != 'P3' or named is True)
        original_named_killed = reached and bool(differences) and success and named is True
        reason = 'killed' if killed else 'unreached mutation' if not reached else 'execution refused' if not success else 'unrelated complete-output difference' if differences else 'complete output survived'
        result[route] = cell(built=True, reached=reached, killed=killed, reason=reason,
            differences=differences, named_assertion='counts' if row['source'] == 'P3' else 'retained_candidate' if route == 'retained_candidate' else 'complete_ordered_W',
            original_named_assertion=assertion, original_named_difference=named,
            original_named_killed=original_named_killed, hit_calls=hits, coverage=counts,
            changed_fields=changed_fields,
            compared_lifetimes=len(compared), successful_execution=success,
            per_witness=witnesses,
            function_coverage=function_coverage(text, count_map),
            external_function_coverage=function_coverage(text, count_map) if route == 'external' else {},
            old_sha256=hashlib.sha256(''.join(r['old_sha256'] for r in compared).encode()).hexdigest(),
            new_sha256=hashlib.sha256(''.join(r['new_sha256'] for r in compared).encode()).hexdigest())
    return result


def controls(work, rows):
    # A missing receipt must fail before compiling or crediting any cell.
    directory = work / 'receipt-control'
    directory.mkdir()
    source = directory / 'pure_waits.c'
    source.write_text('int recorded_anchor;\n')
    for name, transform in (
            ('unrecorded-write', lambda s: 'int silently_changed;\n'),
            ('missing-anchor', lambda s: s.replace('missing_anchor', 'bad')),
            ('duplicate-anchor', lambda s: s.replace('int', 'long'))):
        source.write_text('int int;\n' if name == 'duplicate-anchor' else 'int recorded_anchor;\n')
        failed = False
        try:
            with recording(directory):
                source.write_text(transform(source.read_text()))
        except AssertionError:
            failed = True
        W.require(failed, 'inventory control escaped ' + name)
        print(f'W_REACH_CONTROL RED name={name} assertion=patch_receipt built=NA killed=0', flush=True)
    source.write_text('int recorded_anchor;\n')
    failed = False
    try:
        with recording(directory) as receipts:
            text = source.read_text().replace('recorded_anchor', f'generated_{202612026}')
            receipts['pending'].clear()
            source.write_text(text)
    except AssertionError:
        failed = True
    W.require(failed, 'dropped dynamically generated receipt escaped')
    print('W_REACH_CONTROL RED name=dropped-dynamic-receipt assertion=patch_receipt built=NA killed=0', flush=True)
    W.require(any(r['source'] == 'P2' and r['name'] == 'M89.4' and
                  any(e['target'] == 'adapter.c' for e in r['edits']) for r in rows), 'extra adapter patch not captured')
    W.require(any(r['source'] == 'P2' and r['name'] == 'M81' and
                  sum(e['target'] == 'pure_waits.c' for e in r['edits']) == 5 for r in rows), 'generated multi-edit receipt missing')
    print('W_REACH_CONTROL PASS dynamic_strings=recorded extra_edits=recorded multi_edits=ordered', flush=True)


def decision_controls(rows):
    recipes = {row['id']: row for row in rows}
    for name in ('bad-anchor', 'duplicate-anchor', 'build', 'crash', 'unreachable', 'noop'):
        W.require(not any(c['killed'] for c in recipes['runner-local:' + name]['cells'].values()),
                  'false kill from ' + name)
    W.require(all(recipes['P2:M02']['cells']['batch'][field] for field in ('built', 'reached', 'killed')),
              'M02 complete-output RED not measured')
    unrelated = recipes['runner-local:unrelated']['cells']['batch']
    W.require(unrelated['killed'] and not unrelated['original_named_killed'], 'complete-object versus original-field control')
    print('W_REACH_CONTROL PASS failed_builds_crashes_noops_unreached=not_kills M02_batch=RED original_unrelated_kind=unchanged complete_output=RED', flush=True)


def w1a_controls(rows):
    recipes = {row['id']: row for row in rows}
    for name, key, assertion in (
            ('matching-ambiguity', 'P2:M33.1', 'syscall'),
            ('barrier-order', 'P2:M88.2', 'source_seqs')):
        for route in ('batch', 'external'):
            cell = recipes[key]['cells'][route]
            W.require(cell['built'] and cell.get('successful_execution') and
                      cell['reached'] and cell['original_named_killed'] and
                      cell['original_named_assertion'] == assertion,
                      'W1A_' + name.upper().replace('-', '_') + '_' + route)
            print(f'W_REACH_CONTROL RED name={name} route={route} '
                  f'built=1 reached=1 assertion={assertion}', flush=True)
    # This fault changes indexed work, not observations. Exercise its existing
    # scale assertion rather than crediting a complete-output difference.
    result = subprocess.run([sys.executable, '-B', str(W.ROOT / 'tests/test_pipeline_p2.py'),
                             '--control', 'failure-lower-bound'],
                            capture_output=True, text=True, cwd=W.ROOT, timeout=1800)
    W.require(result.returncode == 1 and 'FAIL WORK constant indexed_conflicts' in result.stdout,
              'W1A_FAILURE_LOWER_BOUND ' + result.stdout + result.stderr)
    print('W_REACH_CONTROL RED name=failure-lower-bound built=1 reached=1 '
          'assertion=WORK_constant_indexed_conflicts', flush=True)


def w1b_controls():
    # Remove the live subtree guard and require the original scale assertion.
    result = subprocess.run([sys.executable, '-B', str(W.ROOT / 'tests/test_pipeline_p2.py'),
                             '--control', 'interval-pruning'],
                            capture_output=True, text=True, cwd=W.ROOT, timeout=1800)
    W.require(result.returncode == 1 and 'FAIL WORK constant indexed_conflicts' in result.stdout,
              'W1B_INTERVAL_PRUNING ' + result.stdout + result.stderr)
    failure = next(line for line in result.stdout.splitlines()
                   if line.startswith('FAIL WORK constant indexed_conflicts'))
    print('W_REACH_CONTROL RED name=interval-pruning built=1 reached=1 '
          'assertion=WORK_constant_indexed_conflicts ' + failure, flush=True)


def w2a_controls(work, rows, shared, p2):
    recipes = {row['id']: row for row in rows}
    for name, key, assertion in (
            ('same-word-continuation', 'P2:M43', 'id'),
            ('reconstruct-in-loss-counts', 'P3:M36.reconstruct-in-loss', 'counts'),
            ('carry-zero-store-counts', 'P3:M62.carry-zero-store', 'counts')):
        for route in ('batch', 'external'):
            cell = recipes[key]['cells'][route]
            W.require(cell['built'] and cell.get('successful_execution') and
                      cell['reached'] and cell['original_named_killed'] and
                      cell['original_named_assertion'] == assertion,
                      'W2A_' + name.upper().replace('-', '_') + '_' + route)
            print(f'W_REACH_CONTROL RED name={name} route={route} '
                  f'built=1 reached=1 assertion={assertion}', flush=True)

    # A lost first store must still occupy the first-store slot. A later
    # successful read cannot turn the next eligible store into the first.
    first = dict(id='W2a-first-ineligible-store',
        description='A lost first store precedes a successful read and an eligible store.',
        inputs=dict(writer_close_status='OK', writer_write_errors=0), records=[
            dict(kind=1, pid=7, seq=1, ts=5, end=4096, val=50331649, flags=24),
            dict(kind=61, pid=7, seq=2, ts=4, end=8, pre0=1, slp0=1, val=1, flags=16),
            dict(kind=32, pid=7, seq=3, ts=10, end=10, flags=16),
            dict(kind=1, pid=7, seq=4, ts=20, end=4096, val=50331649, flags=16),
            dict(kind=1, pid=7, seq=5, ts=30, end=4096, flags=16),
            dict(kind=78, ts=100, end=100, pre1=110, flags=16)])
    fixtures = fixture_map('pure-waits-v1')
    source = (W.CORE / 'pure_waits.c').read_text()
    stream, _ = p2.oracle_modules()
    first_anchor = ('        if (first==NONE) first=i; /* First kind 1 BEFORE eligibility filtering. */\n'
                    '        if (!eligible(access,r)) continue;')
    faults = (
        ('first-ineligible-store', first, 'start', first_anchor,
         '        if (!eligible(access,r)) continue;\n'
         '        if (first==NONE) { pgwt_p2_mutant_reached();first=i; }'),
        ('store-loss', fixture_for(dict(witness=51), fixtures, p2), 'end',
         'a->fragment=FR_LOSS;a->boundary=r->ts;a->closing=i;',
         'pgwt_p2_mutant_reached();a->fragment=FR_CLOSED;a->boundary=r->ts;a->closing=i;'),
        ('store-exit', fixture_for(dict(witness=47), fixtures, p2), 'end_upper',
         'a->fragment=FR_EXIT;a->boundary=in->exit_stamp.value;',
         'pgwt_p2_mutant_reached();a->fragment=FR_EXIT;a->boundary=in->exit_stamp.value+1;'),
        ('store-stop', fixture_for(dict(witness=48), fixtures, p2), 'kind',
         'a->fragment=in->stop>=a->r.ts ? FR_STOP : FR_BEFORE;',
         'pgwt_p2_mutant_reached();a->fragment=FR_BEFORE;'))
    directory = work / 'W2a-controls';directory.mkdir()
    clean_dir = directory / 'clean';clean_dir.mkdir()
    clean = W.link_head(clean_dir, shared)
    for name, fixture, assertion, before, after in faults:
        payload, upstream = W.fixture_payload(fixture, stream)
        W.require(upstream['status'] == 'VALID', 'W2A_CONTROL_ADMISSION ' + name)
        W.require(source.count(before) == 1, 'W2A_CONTROL_ANCHOR ' + name)
        path = directory / (name + '.c')
        path.write_text(PREFIXES[0] + source.replace(before, after, 1))
        binary = W.link_head(directory, shared, path)
        for route in ('batch', 'external'):
            values, _ = W.run(clean, payload, route=route)
            W.check_rows(values, 'W2A_CONTROL_CLEAN ' + name)
            values, _ = W.run(binary, payload, route=route)
            W.require(any(v['hits'] and v['old_execution'] == v['new_execution'] == 0 and
                          v['token_differences'] == 0 and assertion in v['changed_fields']
                          for v in values), 'W2A_CONTROL_SENSITIVITY ' + name + '/' + route)
            print(f'W_REACH_CONTROL RED name={name} route={route} '
                  f'built=1 reached=1 assertion={assertion}', flush=True)


def w2b_controls(work, rows, shared, p2):
    recipes = {row['id']: row for row in rows}
    for name, key, assertion in (
            ('non-adjacent-sequence', 'P2:M18', 'source_seqs'),
            ('triple-flags', 'P2:M21.1', 'source_seqs'),
            ('retry-arming', 'P2:M06', 'episode'),
            ('latch-owner', 'P2:M08', 'kind'),
            ('consumed-records', 'P2:M79.2', 'source_seqs')):
        for route in ('batch', 'external'):
            cell = recipes[key]['cells'][route]
            W.require(cell['built'] and cell.get('successful_execution') and
                      cell['reached'] and cell['original_named_killed'] and
                      cell['original_named_assertion'] == assertion,
                      'W2B_' + name.upper().replace('-', '_') + '_' + route)
            print(f'W_REACH_CONTROL RED name={name} route={route} '
                  f'built=1 reached=1 assertion={assertion}', flush=True)

    # Drop a real timeout's owner and require the existing provenance assertion.
    # The clean and faulty binaries use the same frozen retry/timeout witness.
    fixture = fixture_for(dict(witness=7), fixture_map('pure-waits-v1'), p2)
    stream, _ = p2.oracle_modules()
    payload, upstream = W.fixture_payload(fixture, stream)
    W.require(upstream['status'] == 'VALID', 'W2B_TIMEOUT_ADMISSION')
    source = (W.CORE / 'pure_waits.c').read_text()
    before = '            e->owner=pending;pending=NONE;armed=false;'
    after = '            pgwt_p2_mutant_reached();e->owner=NONE;pending=NONE;armed=false;'
    W.require(source.count(before) == 1, 'W2B_TIMEOUT_ANCHOR')
    directory = work / 'W2b-controls';directory.mkdir()
    clean_dir = directory / 'clean';clean_dir.mkdir()
    clean = W.link_head(clean_dir, shared)
    path = directory / 'timeout-owner.c'
    path.write_text(PREFIXES[0] + source.replace(before, after, 1))
    binary = W.link_head(directory, shared, path)
    for route in ('batch', 'external'):
        values, _ = W.run(clean, payload, route=route)
        W.check_rows(values, 'W2B_TIMEOUT_CLEAN')
        values, _ = W.run(binary, payload, route=route)
        W.require(any(v['hits'] and v['old_execution'] == v['new_execution'] == 0 and
                      v['token_differences'] == 0 and 'source_seqs' in v['changed_fields']
                      for v in values), 'W2B_TIMEOUT_SENSITIVITY ' + route)
        print(f'W_REACH_CONTROL RED name=timeout-owner route={route} '
              f'built=1 reached=1 assertion=source_seqs', flush=True)


def w3a_controls(work, rows, shared, p2):
    recipes = {row['id']: row for row in rows}
    for key, assertion in (('M81', 'ownership'), ('M22.2', 'source_seqs'),
                           ('M28', 'source_seqs'), ('M33.2', 'source_seqs')):
        for route in ('batch', 'external'):
            cell = recipes['P2:' + key]['cells'][route]
            W.require(cell['built'] and cell.get('successful_execution') and
                      cell['reached'] and cell['original_named_killed'] and
                      cell['original_named_assertion'] == assertion,
                      'W3A_' + key + '/' + route)
            print(f'W_REACH_CONTROL RED name={key} route={route} '
                  f'built=1 reached=1 killed=1 assertion={assertion}', flush=True)

    # The existing ownership comparison must detect losing both call/call and
    # call/raw-only overlaps. Raw outcomes never become call observations.
    fixtures = fixture_map('pure-waits-v1')
    raw = p2.CASES.fixture([p2.CASES.record(20, 10, 30, 0x05000001),
                           p2.CASES.record(62, 20, 40)])
    raw['records'][-1]['pre1'] = 1010
    raw['id'] = 'W3a-raw-only-support'
    cases = (('overlapping-supports', fixture_for(dict(witness=67), fixtures, p2)),
             ('raw-only-supports', raw))
    source = (W.CORE / 'pure_waits.c').read_text()
    before = '    support_conflicts(access);'
    W.require(source.count(before) == 1, 'W3A_SUPPORT_ANCHOR')
    directory = work / 'W3a-controls';directory.mkdir()
    clean_dir = directory / 'clean';clean_dir.mkdir()
    clean = W.link_head(clean_dir, shared)
    path = directory / 'missing-support-conflicts.c'
    path.write_text(PREFIXES[0] + source.replace(before,
        '    if ((pgwt_p2_mutant_reached(),false)) support_conflicts(access);', 1))
    binary = W.link_head(directory, shared, path)
    stream, _ = p2.oracle_modules()
    for name, fixture in cases:
        payload, upstream = W.fixture_payload(fixture, stream)
        W.require(upstream['status'] == 'VALID', 'W3A_SUPPORT_ADMISSION ' + name)
        for route in ('batch', 'external'):
            values, _ = W.run(clean, payload, route=route)
            W.check_rows(values, 'W3A_SUPPORT_CLEAN ' + name)
            values, _ = W.run(binary, payload, route=route)
            W.require(any(v['hits'] and v['old_execution'] == v['new_execution'] == 0 and
                          v['token_differences'] == 0 and 'ownership' in v['changed_fields']
                          for v in values), 'W3A_SUPPORT_SENSITIVITY ' + name + '/' + route)
            print(f'W_REACH_CONTROL RED name={name} route={route} '
                  'built=1 reached=1 assertion=ownership', flush=True)


def w3b_controls(work, rows, shared, p2):
    recipes = {row['id']: row for row in rows}
    for name, key, assertion in (
            ('emission-omission', 'P2:M07.1', 'id'),
            ('emission-order', 'P2:M05', 'id'),
            ('emission-notes', 'P2:M32.2', 'notes'),
            ('zero-source', 'P2:M89.4', 'source_seqs')):
        for route in ('batch', 'external'):
            cell = recipes[key]['cells'][route]
            W.require(cell['built'] and cell.get('successful_execution') and
                      cell['reached'] and cell['original_named_killed'] and
                      cell['original_named_assertion'] == assertion,
                      'W3B_' + name + '/' + route)
            print(f'W_REACH_CONTROL RED name={name} route={route} '
                  f'built=1 reached=1 killed=1 assertion={assertion}', flush=True)
    # The historical control remains in its frozen resident host. Shared
    # publication has a separate fault so external token sensitivity is mandatory.
    historical = recipes['runner-local:source-token']['cells']
    for route in ('batch', 'retained_evaluate'):
        cell = historical[route]
        W.require(cell['built'] and cell.get('successful_execution') and
                  cell['reached'] and cell['original_named_killed'] and
                  cell['original_named_assertion'] == 'source_identity_preserved',
                  'W3B_HISTORICAL_TOKEN ' + route)
        print(f'W_REACH_CONTROL RED name=source-token route={route} '
              'built=1 reached=1 killed=1 assertion=source_identity_preserved', flush=True)
    for route in ('external', 'retained_candidate', 'retained_call'):
        cell = historical[route]
        W.require(cell['built'] and not cell['reached'] and not cell['killed'],
                  'W3B_HISTORICAL_TOKEN_UNREACHED ' + route)
    for row in rows:
        if row['source'] == 'runner-local' and row['name'] != 'source-token':
            W.require(all(row['cells']['external'][key] == row['cells']['batch'][key]
                          for key in ('built', 'reached', 'killed')),
                      'W3B_RUNNER_LOCAL_EXTERNAL ' + row['id'])

    fixture = fixture_for(dict(witness=2), fixture_map('pure-waits-v1'), p2)
    stream, _ = p2.oracle_modules()
    payload, upstream = W.fixture_payload(fixture, stream)
    W.require(upstream['status'] == 'VALID', 'W3B_PUBLICATION_ADMISSION')
    source = (W.CORE / 'pure_waits.c').read_text()
    before = '    if (!rc) *out=(pgwt_waits_result){PGWT_STREAM_VALID,in->source_token};'
    after = '    (void)in; if (!rc) { pgwt_p2_mutant_reached();*out=(pgwt_waits_result){PGWT_STREAM_VALID,out}; }'
    W.require(source.count(before) == 1, 'W3B_PUBLICATION_ANCHOR')
    directory = work / 'W3b-publication';directory.mkdir()
    clean_dir = directory / 'clean';clean_dir.mkdir()
    clean = W.link_head(clean_dir, shared)
    path = directory / 'source-token.c'
    path.write_text(PREFIXES[0] + source.replace(before, after, 1))
    binary = W.link_head(directory, shared, path)
    for route in ('batch', 'external'):
        values, _ = W.run(clean, payload, route=route)
        W.check_rows(values, 'W3B_PUBLICATION_CLEAN ' + route)
        values, _ = W.run(binary, payload, route=route)
        W.require(any(v['hits'] and v['old_execution'] == v['new_execution'] == 0 and
                      v['token_differences'] == 1 and v['differences'] == 0 and
                      not v['changed_fields'] for v in values),
                  'W3B_PUBLICATION_SENSITIVITY ' + route)
        print(f'W_REACH_CONTROL RED name=publication-source-token route={route} '
              'built=1 reached=1 killed=1 assertion=source_identity_preserved '
              'token_differences=1 observations=equal verdict=equal', flush=True)
    for name, assertion in (('quadratic', 'WORK growth'),
                            ('partial-output', 'partial output on failure')):
        result = subprocess.run([sys.executable, '-B', str(W.ROOT / 'tests/test_pipeline_p2.py'),
                                 '--control', name], capture_output=True, text=True,
                                cwd=W.ROOT, timeout=1800)
        W.require(result.returncode == 1 and 'FAIL ' + assertion in result.stdout,
                  'W3B_' + name + ' ' + result.stdout + result.stderr)
        failure = next(line for line in result.stdout.splitlines()
                       if line.startswith('FAIL ' + assertion))
        print(f'W_REACH_CONTROL RED name={name} built=1 reached=1 '
              f'assertion={assertion.replace(" ", "_")} {failure}', flush=True)
    # W3b is the W endpoint. Every original manifest assertion is mandatory.
    for row in rows:
        if row['source'] not in ('P2', 'P3'):
            continue
        cell = row['cells']['external']
        W.require(cell['built'] and cell.get('successful_execution') and
                  cell['reached'] and cell['original_named_killed'],
                  'W3B_MANIFEST_EXTERNAL ' + row['id'] + ': ' + cell['reason'])
    print('W_REACH_CONTROL PASS W_manifest_external=132/132 built_reached_original_named_killed=1', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', required=True)
    parser.add_argument('--matrix', action='store_true')
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--accounting-oracle', required=True)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--build-only', action='store_true')
    args = parser.parse_args()
    W.require(args.baseline in ('S', W.PIN) and args.accounting_oracle in ('S', W.PIN), 'only pinned S supported')
    W.require(args.matrix or args.build_only, 'select --matrix or --build-only')
    if args.out:
        W.require(not args.out.resolve().is_relative_to(W.ROOT), '--out must be outside repository')
    with tempfile.TemporaryDirectory(prefix='pgwt-w-reach-') as name:
        work = Path(name)
        shared_dir = work / 'shared'
        shared_dir.mkdir()
        shared = W.build_shared(shared_dir, '1', 'w_reach.c')
        if args.build_only:
            W.link_head(shared_dir, shared)
            print('W_REACH_BUILD PASS macro=1 strict_C11=1', flush=True)
            return 0
        rows, p2, p3 = inventory(work)
        make_payloads(rows, p2, p3)
        extra_witnesses(work, rows, p2, shared[3])
        refs = p3.references()
        if args.controls:
            controls(work, rows)
        for row in rows:
            row['input_sha256'] = hashlib.sha256(row['_payload']).hexdigest()
            row['cells'] = measure(row, shared, p3, refs, args.out)
            print('W_REACH_ROW ' + row['id'] + ' ' + ' '.join(
                f'{route}={int(c["built"])}/{int(c["reached"])}/{int(c["killed"])}' for route, c in row['cells'].items()), flush=True)
        if args.controls:
            decision_controls(rows)
            w1a_controls(rows)
            w1b_controls()
            w2a_controls(work, rows, shared, p2)
            w2b_controls(work, rows, shared, p2)
            w3a_controls(work, rows, shared, p2)
            w3b_controls(work, rows, shared, p2)
        counts = {source: sum(r['source'] == source for r in rows) for source in ('P2', 'P3', 'runner-local')}
        reconciliation = dict(P2_expected=127, P3_expected=5,
            P2_named=[r['id'] for r in rows if r['source'] == 'P2' and not r['name'].startswith('X')],
            P2_extras=[r['id'] for r in rows if r['source'] == 'P2' and r['name'].startswith('X')],
            P3=[r['id'] for r in rows if r['source'] == 'P3'],
            P2_delta=counts['P2']-127, P3_delta=counts['P3']-5)
        clean_rows = [{k: v for k, v in row.items() if not k.startswith('_')} for row in rows]
        table = dict(baseline=W.PIN, accounting_oracle=W.PIN,
                     population_by_source=counts, reconciliation=reconciliation,
                     python_inputs={str(path.relative_to(W.ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                    for path in (W.ROOT / 'tests/test_pipeline_p2.py', W.ROOT / 'tests/test_pipeline_p3.py',
                                                 W.ROOT / 'tests/pipeline_p2/cases.py', W.ROOT / 'tests/pipeline_p2/mutants.py',
                                                 W.ROOT / 'tests/pipeline_p3/mutants.py', HERE / 'ordinary_waits.py', HERE / 'w_reach.py')},
                     recipes={r['id']: r for r in clean_rows})
        encoded = json.dumps(table, sort_keys=True, indent=2) + '\n'
        if args.out:
            args.out.write_text(encoded)
            print(f'W_REACH_TABLE path={args.out} sha256={hashlib.sha256(encoded.encode()).hexdigest()}', flush=True)
        else:
            print('W_REACH_TABLE ' + json.dumps(table, sort_keys=True), flush=True)
        print('W_REACH_POPULATION ' + ' '.join(f'{k}={v}' for k, v in counts.items()) +
              f' reconciliation=P2:{len(reconciliation["P2_named"])}_named+{len(reconciliation["P2_extras"])}_X'
              f' P2_delta={reconciliation["P2_delta"]} P3_delta={reconciliation["P3_delta"]} expected=127+5', flush=True)
        for route in SUBROUTES:
            cells = [r['cells'][route] for r in rows]
            print(f'W_REACH_SUMMARY route={route} population={len(rows)} built={sum(c["built"] for c in cells)} '
                  f'reached={sum(c["reached"] for c in cells)} killed={sum(c["killed"] for c in cells)}', flush=True)
        # Retained is the union, with its constituent entry points retained in
        # the machine-readable table. A row is never counted more than once.
        for route in ('retained',):
            cells = [[r['cells'][k] for k in W.ROUTES[1:]] for r in rows]
            print(f'W_REACH_SUMMARY route={route} population={len(rows)} '
                  f'built={sum(any(c["built"] for c in group) for group in cells)} '
                  f'reached={sum(any(c["reached"] for c in group) for group in cells)} '
                  f'killed={sum(any(c["killed"] for c in group) for group in cells)}', flush=True)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (AssertionError, OSError, RuntimeError, subprocess.SubprocessError) as error:
        print('W_REACH_ERROR ' + str(error), file=sys.stderr, flush=True)
        sys.exit(1)
