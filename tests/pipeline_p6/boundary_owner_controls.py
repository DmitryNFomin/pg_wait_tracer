"""Real owner-stage controls and a satisfiability audit of the frozen rules.

This is verifier input, never a candidate or an independent expected answer.
The W1a fixture contains measured cells, with coverage-only fields omitted.
"""
import ast
import copy
import json
import lzma
from pathlib import Path
import tempfile

FIXTURE = 'boundary_owner_w1a.json.xz'
OWNER_SHA = '6cdf5cf9201bd3def9ac7e3dd3424b68e7af157082f5f49de23dad8ece138dbf'
SOURCE_SHA = '75483e6e609d6707c11013e997758de745eb00cfae872a7097669411f7d59876'
OWNER_CANDIDATE = 'd74387592ea45ac85e6d3357a50dc09309c8d248'
DIAGNOSIS = {
    'A:P3.contract:M06.drop-subrow-word': 'diagnosis.md: windows 0,1 batch adds zero-valued named_wait word 83886081',
    'A:P3.contract:M21.point-at-exit': 'diagnosis.md: point_events batch/external 0/1 at window 0, 1/0 at window 3',
    'A:P3.contract:M89.erase-unanimous-word': 'diagnosis.md: windows 0,1,2 batch adds zero-valued named_wait word 83886081',
    'A:P3.contract:M47.clamp-CPU': 'diagnosis.md: window 0 on_cpu_ns batch=0 external=18446744073709551615',
}


def owner_fixture(B, directory):
    raw = lzma.decompress((directory / FIXTURE).read_bytes())
    B.require(B.sha(raw) == OWNER_SHA, 'OWNER_FIXTURE_DIGEST')
    value = json.loads(raw)
    p = value['provenance']
    B.require(p['source_sha256'] == SOURCE_SHA and p['candidate'] == OWNER_CANDIDATE and
              p['through'] == 'W1a', 'OWNER_FIXTURE_PROVENANCE')
    return value


def clean_consumers(B, spec):
    """Measure clean query/segment products, which old receipts did not hash."""
    import consumer_accounting as C
    p3 = B.OA.module(B.ROOT / 'tests/test_pipeline_p3.py', 'g1b_clean_p3')
    fixtures = {p.stem: B.read(p) for p in
                (B.ROOT / 'contracts/pure-accounting-v1/scenarios').glob('*.json')}
    result = {}
    with tempfile.TemporaryDirectory(prefix='pgwt-g1b-clean-') as name:
        for heap in (False, True):
            binary = C.build(Path(name) / str(heap), spec['original_candidate'], heap_fixture=heap)
            for row in spec['A']:
                if bool(row.get('heap_fixture')) != heap:
                    continue
                key = 'A:' + row['id']
                if spec['obligations'][key]['full_group'] != 'consumers':
                    continue
                fixture = p3.witness(dict(name=row['recipe'], witness=row['witness']), fixtures)
                digests = {}
                for route in ('batch', 'external'):
                    value, _ = C.run(binary, route, fixture, p3, inspect=heap)
                    B.require(value['exec'] == 'OK' and all(value['checks'].values()),
                              'CLEAN_CONSUMER_EXECUTION ' + key + '/' + route)
                    output = ([v for v in value['prepared'] if v['tag'] == 6] if heap else value['result'])
                    digests[route] = B.sha(B.canonical(output))
                B.require(digests['batch'] == digests['external'], 'CLEAN_PRODUCT_DISAGREEMENT ' + key)
                result[key] = digests
    return dict(candidate=spec['original_candidate'], keys=result)


def compared(B, key, obligation, row, *, old=False):
    """Every cross-route quantity used by this key's owner-stage rule."""
    result = {}
    group = obligation['full_group']
    for quantity, cells in [(group, row.get(group, {}))] + (
            [('preparation', row.get('routes', {}))] if group == 'consumers' else []):
        if not all(cells.get(r, {}).get('built') for r in ('batch', 'external')):
            return None
        if key.startswith('W:'):
            if old and not all(cells[r].get('per_witness') or 'schema' in cells[r]
                               for r in ('batch', 'external')):
                # The deliberate crash has no batch comparison receipt.
                return None
            values = {r: B.POLICY.w_observations(cells[r], old=old) for r in ('batch', 'external')}
        elif quantity == 'consumers' and old:
            # Measured separately by clean_consumers, not inferred from truth.
            continue
        else:
            field = 'old_sha256' if old else 'new_sha256'
            values = {r: cells[r][field] for r in ('batch', 'external')}
            if not old and quantity == 'preparation':
                # The actual preparation guard also binds row metadata,
                # execution, item, token and input-immutability fields.
                values = {r: [{k: w[k] for k in
                          ('identity', 'input_sha256', 'comparisons', 'accounting') if k in w}
                          for w in B.POLICY.payload(cells[r]).get('per_witness', [])]
                          for r in ('batch', 'external')}
        result[quantity] = values
    return result


def differences(left, right, path=''):
    """Small field-level evidence; avoid dumping large accounting vectors."""
    if left == right:
        return []
    if isinstance(left, dict) and isinstance(right, dict):
        fields = sorted(set(left) | set(right), key=lambda k: (k.endswith('sha256'), k))
        result = []
        for field in fields:
            result += differences(left.get(field), right.get(field), path + '/' + field)
            if len(result) >= 4:
                break
        return result[:4]
    if isinstance(left, list) and isinstance(right, list) and len(left) == len(right):
        result = []
        for index, (a, b) in enumerate(zip(left, right)):
            result += differences(a, b, path + '/' + str(index))
            if len(result) >= 4:
                break
        return result[:4]
    def compact(value):
        return value if not isinstance(value, (dict, list)) else dict(type=type(value).__name__, length=len(value))
    return [dict(field=path, batch=compact(left), external=compact(right))]


def satisfiability(B, spec, original, g1, owner, clean, *, measured=None):
    policy, frozen = spec['obligations'], g1['recipes']
    B.require(clean['candidate'] == spec['original_candidate'], 'CLEAN_CANDIDATE_BINDING')
    expected_clean = {k for k, o in policy.items() if o['full_group'] == 'consumers'}
    B.require(set(clean['keys']) == expected_clean, 'CLEAN_CONSUMER_POPULATION')
    report = dict(covered=[], preowner=[], unavailable=[], owner=[])
    # Check every available clean route pair, even for excluded controls and
    # keys whose mutation is not yet comparable. Never hide a clean difference.
    for label, rows in (('G1', frozen), ('W1a', owner)):
        for key, row in rows.items():
            obligation = policy[key]
            values = compared(B, key, obligation, row, old=True)
            if values is None:
                print('CLEAN_PARITY NOT_COMPARABLE stage=' + label + ' key=' + key, flush=True)
                continue
            for quantity, pair in values.items():
                B.require(pair['batch'] == pair['external'],
                          'CLEAN_PRODUCT_DISAGREEMENT ' + key + '/' + quantity)
            print('CLEAN_PARITY PASS stage=' + label + ' key=' + key, flush=True)
    for key, pair in clean['keys'].items():
        B.require(pair['batch'] == pair['external'], 'CLEAN_PRODUCT_DISAGREEMENT ' + key + '/consumers')
    for key, obligation in policy.items():
        if not obligation['semantic']:
            continue
        row = frozen[key]
        values = compared(B, key, obligation, row)
        if values is None:
            report['unavailable'].append(key)
            print('SATISFIABILITY NOT_COMPARABLE key=' + key, flush=True)
            continue
        differing = [q for q, pair in values.items() if pair['batch'] != pair['external']]
        if differing:
            evidence = dict(key=key, owner=obligation['owner'], quantities=differing,
                            diagnosis=DIAGNOSIS.get(key, 'frozen pre-owner route receipts'),
                            digests={}, differences={})
            for q in differing:
                group = 'routes' if q == 'preparation' else q
                cells = row[group]
                evidence['digests'][q] = {
                    r: dict(old_sha256=clean['keys'][key][r] if q == 'consumers' else
                            cells[r].get('old_sha256', B.sha(B.canonical(
                                B.POLICY.w_observations(cells[r], old=True)))),
                            clean_compared_sha256=(B.sha(B.canonical(B.POLICY.w_observations(cells[r], old=True)))
                                if key.startswith('W:') else clean['keys'][key][r] if q == 'consumers'
                                else cells[r]['old_sha256']),
                            new_sha256=cells[r].get('new_sha256'),
                            compared_sha256=B.sha(B.canonical(values[q][r])))
                    for r in ('batch', 'external')}
                evidence['differences'][q] = differences(values[q]['batch'], values[q]['external'])
            report['preowner'].append(evidence)
            print('PREOWNER_FAULT_PLACEMENT ' + B.canonical(evidence).decode(), flush=True)
            continue
        candidate = row if measured is None else measured['recipes'][key]
        B.POLICY.owner_row(key, obligation, row, original['recipes'][key], candidate,
                           obligation['owner'], B.equivalent)
        report['covered'].append(key)
        print('SATISFIABILITY PASS key=' + key + ' owner=' + obligation['owner'], flush=True)
    for key in owner:
        obligation = policy[key]
        B.POLICY.owner_row(key, obligation, frozen[key], original['recipes'][key], owner[key],
                           'W1a', B.equivalent)
        report['owner'].append(key)
        print('W1A_RECEIPT PASS key=' + key, flush=True)
    B.require(sum(k.startswith('W:') for k in report['covered']) == 10,
              'SATISFIABILITY_W_POPULATION')
    B.require(len(report['owner']) == 25 and sum(policy[k]['semantic'] for k in owner) == 14,
              'OWNER_FIXTURE_POPULATION')
    legacy_examples(B, frozen)
    print('SATISFIABILITY SUMMARY covered=' + str(len(report['covered'])) +
          ' preowner=' + str(len(report['preowner'])) + ' owner=' + str(len(report['owner'])), flush=True)
    return report


def legacy_examples(B, frozen):
    """Use the actual former verifier, not a reconstruction of its predicate."""
    source = B.OA.show('783006c1cf3ac5e16b81a762e0a78021d546ed35',
                       'tests/pipeline_p6/boundary_policy.py')
    with tempfile.TemporaryDirectory(prefix='pgwt-g1b-old-rule-') as name:
        path = Path(name) / 'boundary_policy.py'
        path.write_bytes(source)
        previous = B.OA.module(path, 'g1b_previous_policy')
        for key in ('W:P3:M37.discard-empty-before-W', 'W:P3:M82.discard-empty-hook4', 'W:P2:M89.3'):
            routes = frozen[key]['routes']
            red(B, 'old-rule-' + key, 'OWNER_MUTATED_OUTPUT', lambda:
                previous.full_equivalence(routes['batch'], routes['external'], key))
            B.POLICY.full_equivalence(routes['batch'], routes['external'], key,
                                      retained=routes['retained_evaluate'])
            print('SATISFIABILITY NEW_RULE PASS key=' + key, flush=True)


def red(B, name, assertion, action):
    try:
        action()
    except (AssertionError, RuntimeError) as error:
        B.require(str(error).startswith(assertion), 'CONTROL_UNRELATED ' + name + ': ' + str(error))
        print('BOUNDARY_CONTROL RED name=' + name + ' assertion=' + str(error), flush=True)
    else:
        raise AssertionError('BOUNDARY_CONTROL_SURVIVED ' + name)


def controls(B, spec, original, g1, owner, clean, report):
    P = B.POLICY
    frozen, policy = g1['recipes'], spec['obligations']
    key = 'W:P2:M88.2'
    def full(module, cell, key=key):
        module.full_equivalence(cell['routes']['batch'], cell['routes']['external'], key,
                                retained=cell['routes']['retained_evaluate'])
    good = owner[key]
    full(P, good)
    bad1 = copy.deepcopy(good)
    bad1['routes']['external']['per_witness'] = copy.deepcopy(frozen[key]['routes']['external']['per_witness'])
    bad2 = copy.deepcopy(good)
    for batch, external in zip(bad2['routes']['batch']['per_witness'], bad2['routes']['external']['per_witness']):
        for b, e in zip(batch['comparisons'], external['comparisons']):
            e['new_sha256'] = b['new_sha256']
    cases = [('a1', 'OWNER_MUTATED_OUTPUT', lambda m: full(m, bad1)),
             ('a2', 'OWNER_RETAINED_OUTPUT', lambda m: full(m, bad2))]
    e1_only = copy.deepcopy(good)
    e1_only['routes']['external']['per_witness'][0]['comparisons'][0]['new_observation_sha256'] = \
        frozen[key]['routes']['external']['per_witness'][0]['comparisons'][0]['new_observation_sha256']
    cases.append(('e1-independent', 'OWNER_MUTATED_OUTPUT', lambda m: full(m, e1_only)))
    missing = copy.deepcopy(good)
    missing['routes']['retained_evaluate'] = None
    cases.append(('e2-retained-required', 'OWNER_RETAINED_REQUIRED', lambda m: full(m, missing)))
    flat = {}
    for route in ('batch', 'external', 'retained_evaluate'):
        witness = good['routes'][route]['per_witness'][0]
        flat[route] = {**{k: witness[k] for k in ('identity', 'schema', 'input_sha256', 'accounting')},
                       **witness['comparisons'][0]}
    P.full_equivalence(flat['batch'], flat['external'], key, retained=flat['retained_evaluate'])
    altered_flat = dict(flat['external'], identity='altered')
    cases.append(('e1-single-cell', 'OWNER_MUTATED_OUTPUT', lambda m, key=key:
        m.full_equivalence(flat['batch'], altered_flat, key, retained=flat['retained_evaluate'])))
    def rule(module, key, cell):
        module.owner_row(key, policy[key], frozen[key], original['recipes'][key], cell, 'W1a', B.equivalent)
    failure = 'W:runner-local:failure-lower-bound'
    cases.append(('b0', 'ORIGINAL_CONTROL_EXTERNAL', lambda m: rule(m, failure, frozen[failure])))
    for name, key, route, field, assertion in (
        ('b1', failure, 'work', 'killed', 'WORK_ORIGINAL_PREDICATE'),
        ('b2', failure, 'external', 'killed', 'ORIGINAL_CONTROL_EXTERNAL'),
        ('b3', 'W:runner-local:noop', 'external', 'reached', 'PREOWNER_RECEIPT'),
        ('b4', failure, 'retained_call', 'reached', 'PREOWNER_RECEIPT')):
        changed = copy.deepcopy(owner[key])
        cell = changed['work'] if route == 'work' else changed['routes'][route]
        cell[field] = not cell[field]
        cases.append((name, assertion, lambda m, k=key, c=changed: rule(m, k, c)))
    for name, assertion, action in cases:
        red(B, name, assertion, lambda action=action: action(P))
        if name.startswith('b'):
            positive_key = 'W:runner-local:noop' if name == 'b3' else failure
            rule(P, positive_key, owner[positive_key])
        elif name == 'e1-single-cell':
            P.full_equivalence(flat['batch'], flat['external'], 'W:P2:M88.2', retained=flat['retained_evaluate'])
        else:
            full(P, good)
        print('BOUNDARY_CONTROL PASS name=' + name + '-positive real-W1a', flush=True)
    # The audit itself must reject an altered real, covered cell.
    changed = copy.deepcopy(g1)
    target = next(k for k in report['covered'] if k.startswith('W:'))
    changed['recipes'][target]['routes']['external']['per_witness'][0]['comparisons'][0]['new_execution'] = 'altered'
    # Classification always comes from the frozen receipts, so corrupting a
    # measured cell cannot quietly reclassify it as a pre-owner placement.
    red(B, 'satisfiability-covered-altered', 'OWNER_MUTATED_OUTPUT',
        lambda: satisfiability(B, spec, original, g1, owner, clean, measured=changed))
    print('BOUNDARY_CONTROL PASS name=satisfiability-covered-altered-positive', flush=True)
    guard_removals(B, cases)


def guard_removals(B, cases):
    """Remove one guard in a temporary single-file copy; prove control sensitivity."""
    import boundary_policy
    source = Path(boundary_policy.__file__).read_text()
    for label, names in (
        ('OWNER_MUTATED_OUTPUT', ('a1', 'e1-independent', 'e1-single-cell')), ('OWNER_RETAINED_OUTPUT', ('a2',)),
        ('OWNER_RETAINED_REQUIRED', ('e2-retained-required',)),
        ('ORIGINAL_CONTROL_EXTERNAL', ('b0', 'b2')),
        ('WORK_ORIGINAL_PREDICATE', ('b1',)), ('PREOWNER_RECEIPT', ('b3', 'b4'))):
        class Remove(ast.NodeTransformer):
            count = 0
            def visit_Expr(self, node):
                if isinstance(node.value, ast.Call) and getattr(node.value.func, 'id', '') == 'require' and \
                        any(isinstance(n, ast.Constant) and isinstance(n.value, str) and
                            n.value.startswith(label) for n in ast.walk(node.value)):
                    self.count += 1
                    return ast.copy_location(ast.Pass(), node)
                return self.generic_visit(node)
        remove = Remove()
        tree = remove.visit(ast.parse(source))
        B.require(remove.count > 0, 'GUARD_REMOVAL_TARGET ' + label)
        with tempfile.TemporaryDirectory(prefix='pgwt-g1b-guard-') as name:
            path = Path(name) / 'boundary_policy.py'
            path.write_text(ast.unparse(tree))
            module = B.OA.module(path, 'g1b_removed_' + label)
            for control, assertion, action in cases:
                if control not in names:
                    continue
                try:
                    red(B, control, assertion, lambda: action(module))
                except AssertionError as error:
                    expected = 'BOUNDARY_CONTROL_SURVIVED ' + control
                    if control == 'a1' and label == 'OWNER_MUTATED_OUTPUT':
                        expected = 'CONTROL_UNRELATED a1: OWNER_RETAINED_OUTPUT W:P2:M88.2'
                    B.require(str(error) == expected, 'GUARD_REMOVAL_UNRELATED ' + str(error))
                    print('GUARD_REMOVAL RED name=' + control + ' removed=' + label +
                          ' assertion=' + type(error).__name__ + ':' + str(error), flush=True)
                else:
                    raise AssertionError('GUARD_REMOVAL_SURVIVED ' + control)
    # These are the two directions of the host-stage decision. An owner name
    # cannot authorize a change in a host which has not become shared.
    for shared, control in ((False, 'b0'), (True, 'b3')):
        tree = ast.parse(source)
        function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'hosts_shared')
        function.body = [ast.Return(value=ast.Constant(value=shared))]
        with tempfile.TemporaryDirectory(prefix='pgwt-g1b-host-stage-') as name:
            path = Path(name) / 'boundary_policy.py'
            path.write_text(ast.unparse(ast.fix_missing_locations(tree)))
            module = B.OA.module(path, 'g1b_host_stage_' + str(shared))
            _, assertion, action = next(c for c in cases if c[0] == control)
            red(B, 'guard-removal-host-stage-' + control, 'BOUNDARY_CONTROL_SURVIVED',
                lambda: red(B, control, assertion, lambda: action(module)))


def executed_work(B, args, spec, directory):
    import boundary_work
    translations = B.read(args.translations) if args.translations else {}
    rows = [r for r in spec['W'] if r['source'] == 'runner-local' and
            r['name'] in ('quadratic', 'interval-pruning', 'failure-lower-bound')]
    positive = directory / 'work-positive';positive.mkdir()
    boundary_work.measure(positive, args.candidate, rows, translations)
    print('BOUNDARY_CONTROL PASS name=lost-work-kill-positive executed=1', flush=True)
    row = next(r for r in rows if r['name'] == 'failure-lower-bound')
    key = 'W:' + row['id']
    edits = copy.deepcopy(translations.get(key, {}).get('edits', row['edits']))
    if any(old['anchor'] != new['anchor'] for old, new in zip(row['edits'], edits)):
        stale = directory / 'work-untranslated';stale.mkdir()
        red(B, 'lost-work-untranslated-anchor', 'WORK_TRANSLATED_ANCHOR ' + key, lambda:
            boundary_work.measure(stale, args.candidate, [row]))
        # Removing this diagnostic must expose exactly the original missing
        # anchor error. An arbitrary exception cannot qualify the proof.
        source = Path(boundary_work.__file__).read_text()
        guard = "OA.require(source.count(edit['anchor']) == 1, 'WORK_TRANSLATED_ANCHOR ' + key)"
        B.require(source.count(guard) == 1, 'GUARD_REMOVAL_TARGET WORK_TRANSLATED_ANCHOR')
        with tempfile.TemporaryDirectory(prefix='pgwt-g1b-work-guard-') as name:
            path = Path(name) / 'boundary_work.py'
            path.write_text(source.replace(guard, 'pass', 1))
            module = B.OA.module(path, 'g1b_removed_work_anchor')
            removed = directory / 'work-untranslated-removed';removed.mkdir()
            red(B, 'guard-removal-work-translated-anchor',
                'CONTROL_UNRELATED lost-work-untranslated-anchor: BAD_ANCHOR failure-lower-bound', lambda:
                red(B, 'lost-work-untranslated-anchor', 'WORK_TRANSLATED_ANCHOR ' + key, lambda:
                    module.measure(removed, args.candidate, [row])))
    for edit in edits:
        if edit['target'] == 'pure_waits.c':
            edit['replacement'] = edit['anchor']
    neutral = directory / 'work-neutral';neutral.mkdir()
    red(B, 'lost-work-kill-executed', 'WORK_CONTROL_SURVIVED', lambda:
        boundary_work.measure(neutral, args.candidate, [row], {key: dict(edits=edits)}))
