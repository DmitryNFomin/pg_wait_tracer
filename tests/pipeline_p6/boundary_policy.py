"""Frozen owner-stage predicates. Candidate translations have no authority here.

The only stage input is the landing gate's --through argument. These functions
are also used directly by the G1 RED controls, so pending receipts cannot become
permanent exceptions to the predicates used when their owners land.
"""
import copy

from boundary_source import LANDING, RETIRED, SHARED, definitions

PENDING = {'A:P3.contract:M42.terminal-pre1': 'A2a',
           'A:P3.contract:M71.thread-hits-as-waits': 'A1c'}


def require(ok, label):
    if not ok:
        raise AssertionError(label)


def stage(value):
    require(value is not None, 'STAGE_REQUIRED')
    require(value in LANDING, 'STAGE_UNKNOWN ' + str(value))
    return LANDING.index(value)


def due(owner, through):
    return stage(owner) <= stage(through)


def structure(sources, through, schedule=RETIRED):
    """Both directions matter: a stale stage must reject an advanced tree."""
    stage(through)
    for owner, names in schedule.items():
        present = definitions(sources[owner[0]])
        for name in names.split():
            expected = 0 if due(owner, through) else 1
            require(len(present.get(name, [])) == expected,
                    'STAGE_STRUCTURE ' + owner + '/' + name)


def kill(cell, key, *, external=False):
    require(cell.get('built') is True, 'OWNER_BUILD ' + key)
    label = 'OWNER_EXTERNAL_KILL' if external else 'OWNER_BATCH_KILL'
    require(cell.get('execution_ok', cell.get('successful_execution')) is True and
            cell.get('reached') is True and cell.get('killed') is True and
            cell.get('original_named_difference') is True,
            label + '(' + key + ',' + str(cell.get('original_named_assertion')) + ')')


def payload(cell):
    """Canonical evidence only; compiler paths and coverage counters may vary."""
    keys = ('built', 'execution_ok', 'successful_execution', 'reached', 'killed',
            'original_named_assertion', 'original_named_difference', 'schema',
            'witness', 'witness_sha256', 'new_sha256', 'source_token_equal',
            'input_unchanged', 'applicable', 'invocations')
    value = {k: cell[k] for k in keys if k in cell}
    if 'per_witness' in cell:
        witnesses = []
        for witness in cell['per_witness']:
            comparisons = []
            for row in witness['comparisons']:
                comparisons.append({k: row[k] for k in (
                    'new_sha256', 'new_execution', 'new_items', 'input_unchanged',
                    'source_token_new', 'token_differences') if k in row})
            witnesses.append({**{k: witness[k] for k in
                ('identity', 'schema', 'input_sha256', 'accounting') if k in witness},
                'comparisons': comparisons})
        value['per_witness'] = witnesses
    return value


def preowner(old, new, key):
    # Give missing assertions/populations their own diagnostic before parity.
    for field in ('input_unchanged', 'source_token_equal'):
        if field in old:
            require(field in new, 'INPUT_IMMUTABILITY_ASSERTION ' + key)
    witness_population(old, new, key)
    require(payload(old) == payload(new), 'PREOWNER_RECEIPT ' + key)


def witness_population(old, new, key):
    if 'per_witness' in old:
        require('per_witness' in new and
                [(w['identity'], w['schema'], w.get('input_sha256')) for w in old['per_witness']] ==
                [(w['identity'], w['schema'], w.get('input_sha256')) for w in new['per_witness']],
                'WITNESS_POPULATION ' + key)
        for a, b in zip(old['per_witness'], new['per_witness']):
            require(len(a['comparisons']) == len(b['comparisons']), 'COMPARISON_POPULATION ' + key)
    if 'witness_sha256' in old:
        require(new.get('witness_sha256') == old['witness_sha256'], 'WITNESS_POPULATION ' + key)


def w_observations(cell, *, old=False):
    """The common W schema; batch has no verdict/store_zero output."""
    prefix = 'old_' if old else 'new_'
    fields = (prefix + 'observation_sha256', prefix + 'execution', prefix + 'items',
              'source_token_old' if old else 'source_token_new')
    if not old:
        fields += ('input_unchanged', 'token_differences')
    def values(row):
        return {field: row[field] for field in fields if field in row}
    if 'schema' in cell:
        return {**{k: cell[k] for k in
                ('identity', 'schema', 'witness_sha256', 'input_sha256', 'accounting') if k in cell},
                'comparison': values(cell)}
    return [{**{k: w[k] for k in ('identity', 'schema', 'input_sha256') if k in w},
             'accounting': ([a['answers'][0] for a in w.get('accounting', [])] if old
                            else w.get('accounting', [])),
             'comparisons': [values(row) for row in w['comparisons']]}
            for w in cell.get('per_witness', [])]


def w_full_output(cell):
    if 'schema' in cell:
        return cell['new_sha256']
    return [[row['new_sha256'] for row in w['comparisons']]
            for w in cell.get('per_witness', [])]


def full_equivalence(batch, external, key, *, retained=None):
    if key.startswith('W:'):
        # E1 compares everything produced by both entry points. E2 binds the
        # complete retained/external result, including verdict and store_zero.
        require(w_observations(batch) == w_observations(external), 'OWNER_MUTATED_OUTPUT ' + key)
        if retained is None:
            require(False, 'OWNER_RETAINED_REQUIRED ' + key)
            return
        witness_population(external, retained, key)
        require(w_full_output(external) == w_full_output(retained), 'OWNER_RETAINED_OUTPUT ' + key)
        return
    if 'schema' in batch:
        for field in ('schema', 'witness_sha256', 'input_unchanged', 'source_token_equal'):
            require(batch.get(field) == external.get(field), 'FULL_ROUTE_SCHEMA ' + key)
        require(batch['new_sha256'] == external['new_sha256'], 'OWNER_MUTATED_OUTPUT ' + key)
    else:
        def witnesses(cell):
            return [{k: w[k] for k in ('identity', 'input_sha256', 'comparisons', 'accounting') if k in w}
                    for w in payload(cell).get('per_witness', [])]
        require(witnesses(batch) == witnesses(external), 'OWNER_MUTATED_OUTPUT ' + key)


def hosts_shared(frozen, through):
    hosts = [node.get('function') for node in frozen.get('applied_receipts', [])]
    shared = {name for owner, names in SHARED.items() if due(owner, through) for name in names.split()}
    return bool(hosts) and all(host and host in shared for host in hosts)


def original_external(batch, external, key):
    fields = ('built', 'successful_execution', 'execution_ok', 'reached', 'killed',
              'original_named_difference')
    require({k: batch[k] for k in fields if k in batch} ==
            {k: external[k] for k in fields if k in external} and
            w_observations(batch) == w_observations(external), 'ORIGINAL_CONTROL_EXTERNAL ' + key)


def descriptor(cell, predicate, original, key):
    """The adopted raw-free/cardinality distinctions survive consolidation."""
    require(cell.get('built') is True, 'OWNER_BUILD ' + key)
    witness_population(original, cell, key)
    refused = False
    for witness in cell['per_witness']:
        for value in witness['comparisons']:
            require(value['old_execution'] == '0' and value['input_unchanged'] == '1' and
                    value['source_token_new'] == value['source_token_old'] == '1',
                    'DESCRIPTOR_INPUT_TOKEN ' + key)
            if predicate == 'cardinality-refusal' and value['new_execution'] == '-4':
                refused = True
            else:
                require(value['new_execution'] == '0' and value['new_sha256'] == value['old_sha256'],
                        'DESCRIPTOR_RAW_FREE ' + key)
    if predicate == 'cardinality-refusal':
        require(refused and cell.get('reached'), 'DESCRIPTOR_CARDINALITY_REFUSAL ' + key)


def consumer_gate(key, owner, frozen, measured, through):
    """All 42 keep their batch kills, including the two pre-owner gaps."""
    require(set(measured) == {'batch', 'external'}, 'CONSUMER_ROUTE_POPULATION ' + key)
    for route in ('batch', 'external'):
        cell = measured[route]
        require(cell.get('invocations', 0) > 0, 'CONSUMER_INVOCATION ' + key)
        require(cell.get('original_named_assertion') == frozen[route].get('original_named_assertion'),
                'ORIGINAL_ASSERTION_IDENTITY ' + key)
        require('input_unchanged' in cell and 'source_token_equal' in cell,
                'INPUT_IMMUTABILITY_ASSERTION ' + key)
        if route == 'external' and key in PENDING and not due(owner, through):
            preowner(frozen[route], cell, key + '/' + route)
        elif due(owner, through) and owner != 'G1':
            kill(cell, key, external=route == 'external')
        else:
            require(cell.get('built') and cell.get('execution_ok') and cell.get('reached') and
                    cell.get('killed') and cell.get('original_named_difference'),
                    'G1_CONSUMER_KILL ' + key + '/' + route)
    if key not in PENDING or due(owner, through):
        full_equivalence(measured['batch'], measured['external'], key)


def pending_set(policy, g1):
    actual = {key: value['owner'] for key, value in policy.items()
              if value.get('consumer_required') and not g1[key]['consumers']['external'].get('killed')}
    require(actual == PENDING, 'PENDING_SET')
    for key in PENDING:
        cell = g1[key]['consumers']['external']
        require(cell.get('built') is True and cell.get('execution_ok') is True and
                cell.get('reached') is key.endswith('M71.thread-hits-as-waits') and
                cell.get('original_named_difference') is False and cell.get('input_unchanged') is True and
                cell.get('source_token_equal') is True,
                'G1_PENDING_RECEIPT ' + key)


def build_gaps(g1):
    for suffix in ('first', 'last'):
        key = 'A:P3.contract:M48.' + suffix
        require(set(g1[key]['routes']) == {'batch', 'external', 'retained_region', 'retained_observation'} and
                all(cell.get('built') is False and cell.get('reached') is False and cell.get('killed') is False
                    for cell in g1[key]['routes'].values()), 'G1_BUILD_GAP ' + key)


def owner_row(key, obligation, frozen, original, measured, through, equivalent):
    """One rule, including successful kills, pending failures and build gaps."""
    owner = obligation['owner']
    ready = due(owner, through)
    if ready and obligation.get('semantic'):
        # A recorded failed build is an OWNER_BUILD failure even when it
        # prevented the downstream consumer receipt from being produced.
        for group in ('routes', 'consumers'):
            for cell in measured.get(group, {}).values():
                require(cell.get('built') is True, 'OWNER_BUILD ' + key)
    for group in ('routes', 'consumers'):
        old_cells, cells = frozen.get(group, {}), measured.get(group, {})
        expected = set(old_cells)
        if ready and obligation.get('semantic') and group == obligation['full_group']:
            expected.update(('batch', 'external'))
        require(set(cells) == expected, 'ROUTE_POPULATION ' + key + '/' + group)
        for route in expected:
            cell = cells[route]
            mode = obligation.get('descriptor_predicates', {}).get(route) if ready and group == 'routes' else None
            if mode:
                descriptor(cell, mode, original[group][route], key + '/' + route)
                continue
            # Never keep historical build/reach parity after an owner repair.
            # Successful S outputs remain binding in their original schema.
            s = original.get(group, {}).get(route)
            if s and s.get('built') and s.get('execution_ok', s.get('successful_execution')):
                if ready:
                    require(cell.get('built'), 'OWNER_BUILD ' + key)
                # M48's macro-1 G1 build gap coexists with an available S
                # macro-0 output. Keep both; the S digest becomes binding as
                # soon as the owner repairs the candidate build.
                if cell.get('built'):
                    equivalent(s, cell, key + '/' + group + '/' + route, statuses=not ready)
            if obligation['predicate'] == 'original-control' and group == 'routes' and \
                    route == 'external' and hosts_shared(frozen, through):
                original_external(cells['batch'], cell, key)
            elif not ready or obligation['predicate'] == 'original-control':
                preowner(old_cells[route], cell, key + '/' + group + '/' + route)
    if obligation.get('consumer_required'):
        consumer_gate(key, owner, frozen['consumers'], measured['consumers'], through)
    if ready and obligation.get('semantic'):
        cells = measured[obligation['full_group']]
        for route in ('batch', 'external'):
            kill(cells[route], key, external=route == 'external')
        full_equivalence(cells['batch'], cells['external'], key,
                         retained=measured['routes'].get('retained_evaluate'))
        if obligation['full_group'] == 'consumers':
            full_equivalence(measured['routes']['batch'], measured['routes']['external'], key + '/preparation')
    if 'native' in frozen:
        require(measured.get('native') == frozen['native'] and
                all(measured['native'][k] for k in ('built', 'reached', 'killed')),
                'NATIVE_ORIGINAL_PREDICATE ' + key)
    if 'work' in frozen:
        require(measured.get('work') == frozen['work'] and measured['work']['killed'],
                'WORK_ORIGINAL_PREDICATE ' + key)


def retained_export(receipt, through):
    if due('A1c', through):
        require(all(receipt.get(k) is True for k in
                    ('zero_unchanged', 'one_unchanged', 'multi_refused', 'error_propagated', 'released', 'input_unchanged')),
                'A1C_RETAINED_EXPORT')


def bind(rows, owners):
    """Resolve matrix aliases into H's frozen keys; no candidate identities."""
    from anchor_inventory import reconcile_u4
    result = {}
    for family, row in rows:
        key = family + ':' + row['id']
        name = row.get('recipe', row.get('name'))
        if row['source'] in ('P2', 'P3') or row['source'].startswith(('P2.', 'P3.')):
            population = row['source'].split('.')[0] + '.manifest'
            matches = [k for k, v in owners.items() if v['population'] == population and
                       v['suite'] == population + '/' + name]
        elif row['source'] == 'G1.supplementary':
            matches = [k for k, v in owners.items() if v['suite'] == row['source'] + '/' + name]
        elif row['source'] == 'P6.local':
            suite = 'P6.catalog_scale/suite' if name == 'catalog-linear-lookup' else 'P6.migration/native_control'
            matches = [k for k, v in owners.items() if v['suite'] == suite]
        elif row['source'] == 'runner-local':
            # These aliases name existing H suites, rather than new recipes.
            if name in ('quadratic', 'interval-pruning', 'failure-lower-bound'):
                matches = [k for k, v in owners.items() if v['population'] == 'P2.runner-local' and
                           '/scale_test:' in v['suite'] and
                           (('"quadratic": true' in v['suite']) if name == 'quadratic' else name in v['suite'])]
            else:
                matches = [k for k, v in owners.items() if v['population'] == 'P2.runner-controls' and
                           v['suite'] == 'P2.runner-controls/' + name]
        elif row['source'] == 'U4.external':
            # U4 has no S counterpart. Its original executed edit is frozen
            # alongside, and inherits the adopted explicit U4 owner table.
            matches = [k for k, v in owners.items() if v['population'] == 'U4.external' and
                       v['suite'] == 'U4.external/' + name]
        else:
            raise AssertionError('IDENTITY_MAPPING_UNKNOWN ' + key)
        if row['source'] == 'U4.external':
            require(len(matches) == 1, 'U4_LEDGER_POLICY')
            owner = owners[matches[0]]['owner']
        else:
            # Refused-anchor controls have no applied-patch H key. Freeze
            # their explicit refusal predicate rather than inventing a patch.
            refused = row.get('capture_error') and name in ('bad-anchor', 'duplicate-anchor')
            require(len(matches) == 1 or refused and not matches, 'IDENTITY_MAPPING_AMBIGUOUS ' + key + repr(matches))
            owner = owners[matches[0]]['owner'] if matches else 'G1'
        semantic = row['source'] in ('P2', 'P3', 'G1.supplementary', 'U4.external') or row['source'].startswith('P3.')
        result[key] = dict(owner=owner, inventory_keys=matches,
                           consumer_required=bool(row.get('consumer_required')),
                           semantic=semantic, full_group='consumers' if family == 'A' and
                           row['source'] not in ('U4.external', 'P6.local') else 'routes',
                           original_assertion=row.get('original_assertion', row.get('field')),
                           predicate='semantic' if semantic else 'native' if row['source'] == 'P6.local' else 'original-control')
        # These distinctions are explicit in the adopted function/recipe
        # ledger. Historical descriptor output must not forbid A1c's required
        # overflow refusal, or invent raw evidence for a raw-free API.
        if key == 'A:P3.contract:M12.double-disposition':
            result[key]['descriptor_predicates'] = {'retained_observation': 'cardinality-refusal'}
        if key in ('A:P3.contract:M24.substitute-latch-word', 'A:P3.contract:M90.loss-is-end-bound'):
            result[key]['descriptor_predicates'] = {'retained_observation': 'raw-free-clean'}
    require(len(result) == len(rows), 'IDENTITY_MAPPING_DUPLICATE')
    reconcile_u4(owners, result)
    return result


def controls(policy, g1, sources):
    """R1–R8 use the exact landing predicates, independent of other failures."""
    def red(name, assertion, action):
        try:
            action()
        except AssertionError as error:
            require(str(error).startswith(assertion), 'CONTROL_UNRELATED ' + name + ': ' + str(error))
            print('BOUNDARY_CONTROL RED name=' + name + ' assertion=' + str(error), flush=True)
        else:
            raise AssertionError('BOUNDARY_CONTROL_SURVIVED ' + name)

    def positive(name, action):
        action()
        print('BOUNDARY_CONTROL PASS name=' + name + '-positive', flush=True)

    failure = g1['A:P3.contract:M90.loss-is-end-bound']['consumers']['external']
    require(failure['built'] and not failure['execution_ok'] and not failure['killed'] and
            failure['invocations'] == 0, 'PREPARATION_ERROR_RECEIPT')
    promoted = copy.deepcopy(failure);promoted['killed'] = True
    red('preparation-error-promoted-to-kill', 'PREOWNER_RECEIPT',
        lambda: preowner(failure, promoted, 'M90/external'))
    positive('preparation-error-receipt', lambda: preowner(failure, failure, 'M90/external'))

    for number, (key, owner) in enumerate(PENDING.items(), 1):
        old = g1[key]['consumers']
        # Compiled renamed-duplicate fixtures live in runtime_controls;
        # this receipt control exercises the owner predicate directly.
        red('R' + str(number) + '-owner-external-kill', 'OWNER_EXTERNAL_KILL',
            lambda key=key, owner=owner, old=old: consumer_gate(key, owner, old, old, owner))
        fixed = copy.deepcopy(old)
        fixed['external'] = copy.deepcopy(fixed['batch'])
        positive('R' + str(number), lambda key=key, owner=owner, old=old, fixed=fixed:
                 consumer_gate(key, owner, old, fixed, owner))
    altered = dict(sources)
    altered['A'] = altered['A'].replace('ae_observation', 'advanced_observation')
    red('R3-stale-stage', 'STAGE_STRUCTURE', lambda: structure(altered, 'G1'))
    red('R3-missing-stage', 'STAGE_REQUIRED', lambda: stage(None))
    red('R3-unknown-stage', 'STAGE_UNKNOWN', lambda: stage('unknown-stage'))
    positive('R3', lambda: structure(sources, 'G1'))
    changed = copy.deepcopy(g1)
    key = next(iter(PENDING))
    changed[key]['consumers']['external'] = copy.deepcopy(changed[key]['consumers']['batch'])
    red('R4-false-pin', 'PENDING_SET', lambda: pending_set(policy, changed))
    red('R4-premature-kill', 'PREOWNER_RECEIPT', lambda:
        consumer_gate(key, policy[key]['owner'], g1[key]['consumers'], changed[key]['consumers'], 'G1'))
    positive('R4', lambda: pending_set(policy, g1))
    false_pin = copy.deepcopy(g1)
    killed_key = next(k for k, v in policy.items() if v.get('consumer_required') and v['owner'] == 'G1')
    false_pin[killed_key]['consumers']['external']['killed'] = False
    red('R4-pin-already-killed-G1-key', 'PENDING_SET', lambda: pending_set(policy, false_pin))
    cells = dict(g1[key]['consumers']);del cells['external']
    red('R5-missing-external-receipt', 'CONSUMER_ROUTE_POPULATION', lambda:
        consumer_gate(key, policy[key]['owner'], g1[key]['consumers'], cells, 'G1'))
    positive('R5', lambda: consumer_gate(key, policy[key]['owner'], g1[key]['consumers'], g1[key]['consumers'], 'G1'))
    key59 = 'A:P3.contract:M59.equal-edges'
    cells = copy.deepcopy(g1[key59]['consumers']);cells['external']['killed'] = False
    # This additional non-kill is rejected by G1's mandatory consumer check,
    # before unrelated S-equivalence or source-structure checks can run.
    red('R6-extra-consumer-nonkill-M59', 'G1_CONSUMER_KILL', lambda:
        consumer_gate(key59, 'G1', g1[key59]['consumers'], cells, 'G1'))
    positive('R6', lambda: consumer_gate(key59, 'G1', g1[key59]['consumers'], g1[key59]['consumers'], 'G1'))
    for suffix in ('first', 'last'):
        key48 = 'A:P3.contract:M48.' + suffix
        cell = g1[key48]['routes']['batch']
        require(cell['built'] is False, 'CONTROL_M48_FRESH_BUILD_FAILURE')
        red('R8-M48-' + suffix + '-build-gap-expiry', 'OWNER_BUILD', lambda: kill(cell, key48))
        positive('R8-M48-' + suffix + '-preowner', lambda: preowner(cell, cell, key48))
        repaired = dict(built=True, execution_ok=True, reached=True, killed=True,
                        original_named_difference=True, original_named_assertion='scheduler')
        positive('R8-M48-' + suffix + '-owner', lambda: kill(repaired, key48))
    guard = dict(zero_unchanged=True, one_unchanged=True, multi_refused=False,
                 error_propagated=True, released=True, input_unchanged=True)
    red('A1c-retained-multi-count', 'A1C_RETAINED_EXPORT', lambda: retained_export(guard, 'A1c'))
    guard['multi_refused'] = True
    positive('A1c-retained-multi-count', lambda: retained_export(guard, 'A1c'))
    value = dict(old_execution='0', new_execution='0', old_sha256='original', new_sha256='original',
                 input_unchanged='1', source_token_old='1', source_token_new='1')
    cell = dict(built=True, reached=True, per_witness=[dict(identity='descriptor-control',
                schema='A.retained_observation.v1', comparisons=[value])])
    red('retained-cardinality-refusal', 'DESCRIPTOR_CARDINALITY_REFUSAL',
        lambda: descriptor(cell, 'cardinality-refusal', cell, 'M12'))
    refused = copy.deepcopy(cell)
    refused['per_witness'][0]['comparisons'][0].update(new_execution='-4', new_sha256='refused')
    positive('retained-cardinality-refusal', lambda: descriptor(refused, 'cardinality-refusal', cell, 'M12'))
    changed = copy.deepcopy(cell)
    changed['per_witness'][0]['comparisons'][0]['new_sha256'] = 'changed'
    red('retained-raw-free-schema', 'DESCRIPTOR_RAW_FREE',
        lambda: descriptor(changed, 'raw-free-clean', cell, 'M24/M90'))
    positive('retained-raw-free-schema', lambda: descriptor(cell, 'raw-free-clean', cell, 'M24/M90'))
