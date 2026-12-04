"""Independent fixed-window cardinalities and specified work bounds."""


def logarithm(n):
    return (n - 1).bit_length()


def window_shape(n):
    # Calls [3i+2,3i+3), one word, window [3n-20,3n-10).
    # Three calls and four gaps; each of eight endpoints has one snapshot and
    # one boundary. Every selected call has its own support and observation.
    # These are also upper cardinalities for touching calls, and for alternating
    # calls/masks at offsets 2/4 in six-unit blocks: that window selects six
    # segments, one count, two masks, one support and at most 22 dependencies.
    if n < 100:
        raise ValueError('window shape requires at least 100 calls')
    return dict(segments=7, counts=3, catalogs=5, dependencies=22, provenance=6)


def range_bound(n, numerical=False):
    shape = window_shape(n)
    z = shape['segments'] + shape['counts']
    u = 0 if numerical else shape['dependencies']
    p = 0 if numerical else shape['provenance']
    return 128 * (z + shape['catalogs'] + u + 1) * logarithm(shape['catalogs'] + 2) + 8*p + 64*logarithm(n + 2)


def window_visits_assertion(samples):
    for key in ('project', 'range'):
        small, large = (s[key] for s in samples)
        if small[1] != large[1]:
            raise AssertionError('WINDOW_VISITS ' + key + ' data-item visits grow with history')
        # All owned work is counted, including index probes, rejected items,
        # source traversal and library I/O. Only the specified seek term may
        # grow at these fixed-evidence scales.
        if sum(large) > sum(small) + 64*logarithm(samples[1]['N'] + 2):
            raise AssertionError('WINDOW_VISITS ' + key + ' exceeds additional seek term')
        for sample in samples:
            if sum(sample[key]) > range_bound(sample['N'], key == 'project'):
                raise AssertionError('WINDOW_VISITS ' + key + ' exceeds production range bound')
            if key == 'project' and sample[key][3]:
                raise AssertionError('WINDOW_VISITS null waits sink traverses observations')


def live_scale_answer(n, trailing=False, advance=0):
    # Independent geometry: n unit calls, n-1 two-unit gaps, then an open
    # tail of 60 s + 10 ns. The last call ends exactly at h, so its count
    # and scheduler triple are not final/publishable, respectively.
    duration = 60000000000
    W = duration + 3*n + 10 + advance
    def scheduler(length=0, split=0, reasons=()):
        measured = dict(on_cpu_ns=split, run_queue_ns=0, asleep_ns=0)
        missing = dict.fromkeys(measured)
        return dict(split_ns=split, not_split_ns=length-split,
                    measured=measured if split or not length else missing,
                    total=measured if length == split else missing, reasons=list(reasons))
    def pair(completed=0):
        return dict(completed_waits=completed, point_events=0)
    def six(completed=0):
        return dict(pair(completed), unclassified_calls=0, ends_not_observed=0,
                    open_at_stop=0, unattributed_completions=0)
    pending = duration if trailing else duration + 10 + advance
    rows = [dict(**{'class': 'named_wait'}, word=0x05000001,
                 ns=0 if trailing else n, final_ns=0 if trailing else n,
                 scheduler=scheduler() if trailing else scheduler(n, n-1, ('ASOF_HORIZON',)),
                 counts=dict(observed=pair(0 if trailing else n), final=pair(0 if trailing else n-1)))]
    for category in ('unclassified_kernel_call', 'ownership_not_established', 'outside_wait', 'uncovered', 'pending'):
        length = 2*(n-1) if category == 'outside_wait' and not trailing else 0
        stats = scheduler(length, length)
        final = length
        if category == 'pending':
            length = pending
            final = 0
            reasons = ['ASOF_HORIZON', 'ASOF_PENDING', 'ASOF_SPLIT_NOT_CHECKED', 'MISSING_SNAPSHOT']
            if trailing:
                reasons.append('WINDOW_CUT')
            stats = scheduler(length, 0, reasons)
        rows.append(dict(**{'class': category}, word=None, ns=length, final_ns=final,
                         scheduler=stats, counts=None))
    return dict(pid=7, lifetime_index=0,
                coverage=dict(start_ns=2, end_ns=W, end_kind='checkpoint',
                              window_ns=duration if trailing else W-2,
                              outside_envelope_ns=0 if trailing else 2, reason=None),
                labels=['NO_RECORD_SINCE_H'], rows=rows,
                counts=dict(observed=six(0 if trailing else n), final=six(0 if trailing else n-1)))


def live_summary_assertion(samples):
    for sample in samples:
        bound = 128 * (window_shape(sample['N'])['catalogs'] + 1) * logarithm(sample['N'] + 2)
        for key in ('cumulative_work', 'trailing_work'):
            if sample[key][1:] != [0]*6:
                raise AssertionError('LIVE_SUMMARY ' + key + ' traverses historical evidence')
            if not 0 < sum(sample[key]) <= bound:
                raise AssertionError('LIVE_SUMMARY ' + key + ' exceeds summary bound')
        advance_bound = 128 * (window_shape(sample['N'])['catalogs'] + 4 + 1 + 1) * logarithm(sample['N'] + 2)
        if not 0 < sum(sample['advance']) <= advance_bound:
            raise AssertionError('LIVE_SUMMARY W advance exceeds changed-tail bound')
    for key in ('retained', 'resume_retained', 'resume_peak', 'advance_retained', 'advance_peak'):
        if samples[0][key] != samples[1][key]:
            raise AssertionError('RESIDENT_FLAT ' + key + ' grows with history')


def waits_scale_assertion(samples):
    for sample in samples:
        n = sample['N']
        bound = 128 * (1 + 1 + 1) * logarithm(n + 2)
        audit_bound = 3 + 8 * (n + 4) + 64
        if not 0 < sum(sample['work']) <= bound:
            raise AssertionError('W_APPEND bound exceeded')
        if not 0 < sum(sample['replay']) <= audit_bound:
            raise AssertionError('W_REPLAY bound exceeded')
    for field in ('before', 'retained', 'peak'):
        if samples[0][field] != samples[1][field]:
            raise AssertionError('W_RESIDENT memory grows: ' + field)


def null_waits_sink_assertion(samples):
    for sample in samples:
        if any(any(work) for work in sample['null_waits']):
            raise AssertionError('NULL_WAITS_SINK traverses retained observations')


APPEND_CLASSES = ('calls', 'points', 'retries', 'continuation_triples', 'failure_multiplicities',
                  'latest_read_ties', 'same_word_provenance', 'store_closure_at_h', 'hook4_closures',
                  'non_hook4_horizons', 'raw_anchors', 'overlaps', 'masks_67', 'snapshot_ambiguity',
                  'silent_context_changes', 'exit_reuse_extreme_stamps')


def append_inputs(wait_fixtures, accounting_fixtures, seed, total):
    import copy
    import random
    if total < 16 or total % 16:
        raise ValueError('append corpus requires a positive multiple of sixteen')
    rng = random.Random(seed)
    def frozen(fixtures, number):
        return copy.deepcopy(next(f['records'] for f in fixtures if int(f['id'].split('-')[0]) == number))
    word = 0x05000001
    def point(kind, ts, seq=0, val=0, end=None, **extra):
        record = dict(kind=kind, pid=7, ts=ts, seq=seq,
                      flags=(24 if seq == 1 else 16) if seq else 0,
                      end=ts if end is None else end, val=val)
        record.update(extra)
        return record
    def store(ts, seq, value):
        return point(1, ts, seq, value, end=4096)
    def failure(hook, ts, seq):
        stage = 2 if hook < 4 else 6 if hook == 6 else 4
        return point(60, ts, seq, hook | stage << 8, end=4096,
                     pre0=2**64-14, pre1=1, slp1=4096,
                     slp0=(232 if hook == 1 else 17 if hook == 2 else 0) << 8)
    for family_index, family in enumerate(APPEND_CLASSES):
        for variant in range(total // 16):
            target = None
            if family_index in (2, 3, 4, 11, 12):
                number = {2: 7, 3: 18, 4: 33, 11: 67, 12: 81}[family_index]
                records = frozen(accounting_fixtures if family_index == 12 else wait_fixtures, number)
            elif family_index == 0:
                records = [point(20, 2, 1, word, end=4), point(20, 6, 2, word, end=8),
                           point(20, 10, 3, word+1, end=12)]
            elif family_index == 1:
                records = [point(32, 2, 1, word), point(32, 4, 2, word+1), point(32, 8, 3, word)]
            elif family_index == 5:
                records = [point(20, 5, 1, word, end=10), point(20, 10, 2, word+(variant & 1), end=10),
                           store(20, 3, word+2), store(25, 4, 0)]
            elif family_index == 6:
                records = [store(2, 1, 0), store(5, 2, word), store(7, 3, word), store(9, 4, word), store(12, 5, 0)]
            elif family_index == 7:
                records = [store(2, 1, 0), store(5, 2, word), store(10, 3, 0), point(61, 10, 4, 1, end=15)]
            elif family_index in (8, 9):
                hook = 4 if family_index == 8 else 1
                records = [store(2, 1, 0), store(5, 2, word), failure(hook, 10, 3), store(15, 4, 0),
                           point(20, 18, 5, word, end=20)]
            elif family_index == 10:
                records = [point(62, 5, 1, end=10), store(20, 2, word), store(25, 3, 0),
                           point(20, 30, 4, word, end=35)]
            elif family_index == 14:
                records = frozen(wait_fixtures, 54)
            elif family_index == 13:
                records = [point(20, 2, 1, word, end=5, pre1=1),
                           point(20, 5, 2, word, end=8, pre0=2, pre1=3),
                           point(20, 10, 3, word, end=13, pre0=4, pre1=5)]
            else:
                records = [store(2, 1, 0), point(20, 5, 2, word, end=8), point(50, 10, 3, 1),
                           point(32, 12, 1, word), point(20, 15, 2, word, end=18), point(50, 20, 3, 1)]
                target = (7, 1) if variant % 3 == 1 else (7, 0)
            if family_index == 0 and variant:
                mode = variant % 5
                kind = 22 if mode == 1 else 66 if mode == 3 else 20
                callword = 0x0A000001 if mode == 1 else 0 if mode == 4 else word
                extra = 512 if mode == 2 else 32 | 512 if mode == 3 else 256 if mode == 4 else 0
                records = [point(kind, 2, 1, callword, end=4, flags=24 | extra),
                           point(kind, 6, 2, callword, end=8, flags=16 | extra),
                           point(kind, 10, 3, callword, end=12, flags=16 | extra)]
            if family_index == 2 and variant % 3:
                records = [point(20, 2, 1, 0, end=5, flags=280), point(30, 5, 2),
                           point(20, 10, 3, 0, end=13, flags=272), point(30, 13, 4),
                           point(20, 20, 5, 0, end=25, flags=272)]
            if family_index == 5 and variant % 3:
                records = [point(20, 5, 1, word, end=10), store(20, 2, word+1), failure(1, 20, 3), store(25, 4, 0)]
            if family_index == 8 and variant % 3:
                records = [store(2, 1, 0), store(5, 2, word), store(10, 3, word+1),
                           failure(4, 10, 4), store(15, 5, 0)]
            if family_index == 11 and variant % 2:
                records = [r for r in records if r.get('pid')]
                stamp = max(r['end'] for r in records)+5
                seq = max(r['seq'] for r in records)+1
                records += [point(20, stamp, seq, word, end=stamp+2), point(30, stamp+2, seq+1),
                            point(20, stamp+5, seq+2, word, end=stamp+7)]
            if family_index == 4 and variant:
                # Genuine zero call at the group stamp lets a later outcome
                # append while the old h remains an actual boundary. Cover
                # both degrees, raw-only users and cross-hook bounded calls.
                hook = 1 + (variant % 2)
                kind = 20 if hook == 1 else 22
                flags = 144 if variant % 3 else 272
                callword = (word if hook == 1 else 0x0A000001) if flags == 144 else 0
                records = [failure(hook, 10, 1), point(kind, 10, 2, callword, flags=flags)]
                mode = variant % 8
                if mode == 1:
                    records += [point(62 if hook == 1 else 63, 10, 3, end=20)]
                elif mode == 2:
                    records += [failure(hook, 10, 3), point(kind, 10, 4, callword, end=20, flags=flags)]
                elif mode == 3:
                    records += [failure(3-hook, 10, 3), point(66, 10, 4, 0, end=20, flags=304)]
                else:
                    records += [point(kind, 10, 3, callword, end=20, flags=flags)]
                records += [point(20, 25, len(records)+1, word, end=30)]
            if family_index == 10 and variant % 3:
                rawkind = 62 if variant % 2 else 63
                records = [point(20, 2, 1, word, end=5), point(rawkind, 10, 2, end=15),
                           store(20, 3, word), store(25, 4, 0)]
            if family_index == 3 and variant % 3:
                records = [point(20, 2, 1, word, end=5),
                           point(66, 10, 2, word, end=15, flags=48),
                           point(30, 15, 3), point(32, 20, 4, word)]
            records = [r for r in records if r.get('pid', 0)]
            shift = rng.randrange(1000, 100000) + (2**63 if family_index == 15 and variant % 3 == 2 else 0)
            words = {}
            for record in records:
                if record['kind'] in (1, 30, 31, 32, 50, 67):
                    record['pre1'] = record.get('pre0', 0)
                    record['slp1'] = record.get('slp0', 0)
                record['ts'] += shift
                if record['kind'] in (20, 22, 30, 31, 32, 40, 41, 42, 50, 53, 54, 61, 62, 63, 66, 67, 68):
                    record['end'] += shift
                if record['kind'] in (1, 20, 22, 32, 63, 66) and record.get('val', 0):
                    old = record['val']
                    words.setdefault(old, (old & 0xFFFF0000) | rng.randrange(1, 65536))
                    record['val'] = words[old]
            yield family, variant, records, target


def store_bases():
    """Independent first-store histories; no expected value comes from C."""
    word = 0x05000001
    def r(kind, ts, seq=0, end=None, val=0, flags=None, **extra):
        value = dict(kind=kind, pid=7, ts=ts, seq=seq,
                     flags=(16 | (8 if seq == 1 else 0)) if flags is None and seq else flags or 0,
                     end=ts if end is None else end, val=val)
        value.update(extra)
        return value
    def failure(hook, ts, seq):
        stage = 2 if hook < 4 else 6 if hook == 6 else 4
        return r(60, ts, seq, end=4096, val=hook | stage << 8, pre0=2**64 - 14,
                 pre1=1, slp1=4096, slp0=232 << 8 if hook == 1 else 17 << 8 if hook in (2, 6) else 0)
    bases = [
        ('call-read', [r(20, 5, 1, end=10, val=word)], word + 1),
        ('latest-same-word', [r(20, 5, 1, end=10, val=word)], word),
        ('raw62', [r(62, 5, 1, end=10)], word + 1),
        ('raw63', [r(63, 5, 1, end=10, val=word)], word + 1),
        ('agreeing-tie', [r(20, 10, 1, end=10, val=word), r(20, 10, 2, end=10, val=word)], word + 1),
        ('conflicting-tie', [r(20, 10, 1, end=10, val=word), r(20, 10, 2, end=10, val=word + 1)], word + 2),
        ('exit-read', [failure(1, 5, 1), r(20, 5, 2, end=10, val=word, flags=144)], word + 1),
        ('read-barrier', [r(20, 10, 1, end=10, val=word), failure(3, 10, 2)], word + 1),
        ('loss-touch', [r(61, 5, 1, end=10, val=1), r(62, 10, 2, end=10)], word + 1),
        ('read-after-loss', [r(61, 5, 1, end=10, val=1), r(62, 10, 2, end=11)], word + 1),
        ('unsequenced-read', [r(2, 10, end=4096), failure(6, 15, 1)], word + 1),
        ('raw-first-store', [r(1, 7, 1, end=4096, val=word), r(61, 5, 2, end=10, val=1),
                             r(2, 12, end=4096)], word + 1),
        ('on-store-zero', [r(1, 10, 1, end=4096, flags=88), r(1, 12, 2, end=4096, val=word),
                           r(68, 5, 3, end=15, val=1)], word + 1),
    ]
    for name, records, target in bases:
        yield dict(id='w-store-' + name, description='Independent store continuation input',
                   records=records + [dict(kind=73, flags=16), dict(kind=78, flags=16, ts=20, end=20, pre1=20)],
                   inputs=dict(writer_close_status='OK', writer_write_errors=0), windows=[[0, 40]]), target


FRONTIER_ROWS = tuple('W R%02d' % n for n in range(6, 23)) + tuple('A R%02d' % n for n in range(5, 23))


def evidence_boundaries(base, records):
    if base['start'] is None:
        return set()
    stamps = {base['start'], base['boundary'], *base['pairs']}
    for support in base['supports']:
        stamps.update(support['interval'])
    for mask in base['masks']:
        stamps.update(mask)
    stamps.update(r['ts'] for r in records if r['kind'] in (61, 68) or
                  r['kind'] == 60 and r['val'] & 255 == 4)
    return {t for t in stamps if base['start'] <= t <= base['boundary']}


def append_departures(before, after, key):
    """Mandatory departures derived from input/oracle evidence, never C routing."""
    if after['checkpoint'] is None:
        return {'actual_finish'}
    old = before['prepared'][key]
    new = after['prepared'][key]
    old_raw, new_raw = old['raw'], new['raw']
    reasons = set()
    if old['h'] != new['h']:
        if old['h'] is None:
            reasons.add('null_h_initialization')
        elif old['h'] not in evidence_boundaries(old['base'], old_raw['observations']):
            reasons.add('O1_only_old_h')
    selected = [after['records'][ordinal]['fields'] for ordinal in sorted(after['process'] - before['process'])
                if after['assignments'][ordinal] == key]
    # P6 receives S's canonical lifetime cursor, not physical delivery order.
    # Preserve multiplicity while placing new records in that independent
    # reference order, including unsequenced records with shuffled ordinals.
    from collections import Counter
    from pipeline_p0 import derived
    def record_key(record):
        return tuple(record[field] for field in derived.FIELDS)
    remaining = Counter(record_key(record) for record in selected)
    selected = []
    for record in new_raw['observations']:
        identity = record_key(record)
        if remaining[identity]:
            selected.append(record)
            remaining[identity] -= 1
    if any(remaining.values()):
        raise AssertionError('APPEND_ROUTE selected record absent from canonical lifetime')
    maximum = max((r['ts'] for r in old_raw['observations']), default=0)
    for r in selected:
        if r['ts'] < maximum:
            reasons.add('raw_start_disorder')
        maximum = max(maximum, r['ts'])
        if r['kind'] == 61:
            reasons.add('kind61')
    # W's independent result, including original support/anchor conflicts,
    # establishes overlap. A changed class or refusal is never used as a proxy.
    observations = new['waits']['observations'] if 'waits' in new else new.get('observations', [])
    prior_observations = old['waits']['observations'] if 'waits' in old else old.get('observations', [])
    prior = {o['id']: o for o in prior_observations}
    support_sequences = {r['seq'] for r in selected if r.get('seq') and
                         r['kind'] in (1, 20, 22, 53, 54, 61, 62, 63, 66, 68)}
    for observation in observations:
        if not (set(observation.get('notes', ())) & {'call_overlap', 'store_call_overlap'}):
            continue
        previous = prior.get(observation['id'])
        changed_extent = previous is None or any(previous.get(k) != observation.get(k)
            for k in ('start', 'end', 'end_upper', 'end_status', 'ownership', 'kind'))
        added_support = previous is not None and bool(
            (set(observation['source_seqs']) - set(previous['source_seqs'])) & support_sequences)
        if changed_extent or added_support:
            reasons.update(('strict_support_overlap', 'strict_call_loss_overlap', 'active_store_conflict', 'store_barrier_dependency'))
    return reasons


def append_changed_pending(before, after, old_cut, new_cut):
    """Count changed OLD objects by semantic identity; dense rank shifts do not count.

    This is deliberately independent of the C work counters/index operations.
    New objects belong to d. Unchanged old evidence never contributes to t.
    O1/O2/O4 changes are tested on the original whole segment/count predicates.
    """
    def key(item):
        tag, value = item['tag'], item['value']
        if tag in (1, 2, 3, 7):
            # Observation IDs and physical raw ordinals are separate name
            # spaces. Equal integers must not make unchanged supports collide.
            return (tag, 'observation', item['observation_id']) if item['observation_id'] is not None else (
                tag, 'raw', item['raw_ordinal'])
        if tag == 4:
            return tag, value[0]
        if tag == 6:
            return tag, value['interval'][0]
        if tag == 8:
            return tag, value['class'], value['cause'], value['word']
        if tag == 9:
            return tag, value
        return None
    indexed = {key(i): i['value'] for i in after if key(i) is not None}
    changed = 0
    for item in before:
        identity = key(item)
        if identity is None:
            continue
        value = item['value']
        differs = indexed.get(identity) != value
        if item['tag'] == 6:
            end = value['interval'][1]
            if 'W' in old_cut and 'W' in new_cut:
                left, right = value['interval']
                def clipped(cut):
                    lo, hi = max(left, max(0, cut['W']-60000000000)), min(right, cut['W'])
                    return (lo, hi) if lo < hi else None
                differs |= clipped(old_cut) != clipped(new_cut)
            # Even with identical A evidence, a formerly withheld scheduler
            # segment can become eligible when h/Sc advances.
            differs |= (old_cut['h'] is None or end >= old_cut['h']) != (new_cut['h'] is None or end >= new_cut['h'])
            differs |= (old_cut['Sc'] is None or end >= old_cut['Sc']) != (new_cut['Sc'] is None or end >= new_cut['Sc'])
        if item['tag'] == 7:
            stamp = value['stamp'] if isinstance(value, dict) else value[0]
            if 'W' in old_cut and 'W' in new_cut:
                differs |= (max(0, old_cut['W']-60000000000) <= stamp < old_cut['W']) != (max(0, new_cut['W']-60000000000) <= stamp < new_cut['W'])
            differs |= (old_cut['h'] is not None and stamp < old_cut['h']) != (new_cut['h'] is not None and stamp < new_cut['h'])
        changed += bool(differs)
    for stamp in {i['value'][0] for i in before if i['tag'] == 5}:
        previous = {tuple(i['value']) for i in before if i['tag'] == 5 and i['value'][0] == stamp}
        following = {tuple(i['value']) for i in after if i['tag'] == 5 and i['value'][0] == stamp}
        changed += previous != following
    return changed


def append_route_assertion(measurements):
    if not measurements:
        raise AssertionError('APPEND_ROUTE empty corpus')
    ordinary = 0
    for m in measurements:
        if m['route'] == 'NEEDS_BATCH':
            if not m['departures']:
                raise AssertionError('APPEND_ROUTE ordinary append took B: ' + m['label'] + ' reason=' + m['reason'])
            if m['reason'] not in m['departures']:
                raise AssertionError('APPEND_ROUTE unexpected B reason: ' + m['label'] + ' reason=' + m['reason'])
        elif m['departures']:
            raise AssertionError('APPEND_ROUTE mandatory B was skipped: ' + m['label'])
        else:
            ordinary += 1
    if not ordinary:
        raise AssertionError('APPEND_ROUTE no incremental witness')


def append_work_assertion(measurements):
    for m in measurements:
        if m['route'] == 'READY' and sum(m['work']) > m['bound']:
            raise AssertionError('APPEND_WORK ' + m['label'] + ' work=' + str(sum(m['work'])) +
                                 ' bound=' + str(m['bound']) + ' d=' + str(m['d']) + ' t=' + str(m['t']) +
                                 ' n=' + str(m['n']))


def append_scale_answer(n, trailing=False, split_cursor=None, touching=False):
    # n unit calls [3i+2,3i+3), then one unit call at old W+2.
    # The original long gap is one whole segment; clipping it in the trailing
    # window loses its split rather than inventing proportional counters.
    duration = 60000000000
    W = duration + 3*n + 20
    def scheduler(length=0, split=0, reasons=()):
        measured = dict(on_cpu_ns=split, run_queue_ns=0, asleep_ns=0)
        missing = dict.fromkeys(measured)
        return dict(split_ns=split, not_split_ns=length-split,
                    measured=measured if split or not length else missing,
                    total=measured if length == split else missing, reasons=list(reasons))
    def counts(completed=0):
        return dict(completed_waits=completed, point_events=0)
    def six(completed=0):
        return dict(counts(completed), unclassified_calls=0, ends_not_observed=0,
                    open_at_stop=0, unattributed_completions=0)
    observed, final = (1, 0) if trailing else (n+1, n)
    call_ns = 3*n if touching else n
    named = 1 if trailing else call_ns+1
    outside = duration-8 if trailing else duration+3*n-call_ns+10
    rows = [dict(**{'class': 'named_wait'}, word=0x05000001, ns=named, final_ns=named,
                 scheduler=scheduler(named, 0 if trailing else call_ns, ('ASOF_HORIZON',)),
                 counts=dict(observed=counts(observed), final=counts(final)))]
    for category in ('unclassified_kernel_call', 'ownership_not_established', 'outside_wait', 'uncovered', 'pending'):
        length = outside if category == 'outside_wait' else 7 if category == 'pending' else 0
        reasons = ('WINDOW_CUT',) if category == 'outside_wait' and trailing else ()
        split = 0 if trailing else length
        if category == 'pending':
            reasons = ('ASOF_HORIZON', 'ASOF_PENDING', 'ASOF_SPLIT_NOT_CHECKED', 'MISSING_SNAPSHOT')
            split = 0
        rows.append(dict(**{'class': category}, word=None, ns=length, final_ns=0 if category == 'pending' else length,
                         scheduler=scheduler(length, split, reasons), counts=None))
    if split_cursor is not None:
        if split_cursor != 102 or n < 100:
            raise ValueError('Sc scale geometry requires cursor 102 and at least 100 calls')
        rows[0]['scheduler'] = scheduler(named, 0 if trailing else 33,
            ('ASOF_HORIZON', 'ASOF_SPLIT_NOT_CHECKED'))
        rows[3]['scheduler'] = scheduler(outside, 0 if trailing else 66,
            ('ASOF_SPLIT_NOT_CHECKED', 'WINDOW_CUT') if trailing else ('ASOF_SPLIT_NOT_CHECKED',))
    return dict(pid=7, lifetime_index=0,
                coverage=dict(start_ns=2, end_ns=W, end_kind='checkpoint',
                              window_ns=duration if trailing else W-2,
                              outside_envelope_ns=0 if trailing else 2, reason=None),
                labels=['NO_RECORD_SINCE_H'], rows=rows,
                counts=dict(observed=six(observed), final=six(final)))


def mask_scale_answer(n, trailing=False):
    # Each six-unit block has one call [6j+2,6j+3) and one address-loss
    # mask [6j+4,6j+5). The mask end has a snapshot, its start does not.
    # Thus each mask and its preceding one-unit outside segment cannot split;
    # every other old segment has agreeing endpoint pairs. All masks precede
    # the trailing window. The appended unit call is the ordinary scale tail.
    if n%2:
        raise ValueError('mask shape requires complete call/mask blocks')
    answer = append_scale_answer(n, trailing)
    if trailing:
        return answer
    half = n//2
    named, outside, uncovered = (answer['rows'][i] for i in (0, 3, 4))
    named['ns'] = named['final_ns'] = half+1
    named['scheduler']['split_ns'] = half
    named['scheduler']['measured']['on_cpu_ns'] = half
    for location in (answer['counts'], named['counts']):
        location['observed']['completed_waits'] = half+1
        location['final']['completed_waits'] = half
    outside['scheduler']['split_ns'] -= half
    outside['scheduler']['not_split_ns'] = half
    outside['scheduler']['measured']['on_cpu_ns'] -= half
    outside['scheduler']['total'] = dict.fromkeys(outside['scheduler']['total'])
    outside['scheduler']['reasons'] = ['MISSING_SNAPSHOT']
    uncovered['ns'] = uncovered['final_ns'] = half
    uncovered['scheduler'] = dict(split_ns=0, not_split_ns=half,
        measured=dict.fromkeys(uncovered['scheduler']['measured']),
        total=dict.fromkeys(uncovered['scheduler']['total']),
        reasons=['MISSING_SNAPSHOT', 'UNCOVERED'])
    return answer


def horizon_scale_answer(n, trailing=False):
    # One zero store at 1 supplies the only A snapshot; n-1 hook-3 failures
    # end at old h=2n-1 without adding an A boundary or a W observation. The
    # next hook-3 failure raises h to 2n+1 and requires B. The transient h split
    # stays absent from A evidence.
    answer = append_scale_answer(n, trailing)
    answer['rows'].pop(0)
    W = 60000000000+3*n+20
    answer['coverage'].update(start_ns=1, outside_envelope_ns=0 if trailing else 1,
        window_ns=60000000000 if trailing else W-1)
    for fields in answer['counts'].values():
        fields['completed_waits'] = 0
    outside = answer['rows'][2]
    outside['ns'] = outside['final_ns'] = 0 if trailing else 2*n
    pending = answer['rows'][4]
    pending['ns'] = 60000000000 if trailing else W-(2*n+1)
    for row, reasons in ((outside, [] if trailing else ['ASOF_HORIZON','MISSING_SNAPSHOT']),
            (pending, ['ASOF_HORIZON','ASOF_PENDING','ASOF_SPLIT_NOT_CHECKED','MISSING_SNAPSHOT']+
                (['WINDOW_CUT'] if trailing else []))):
        length = row['ns']
        missing = dict.fromkeys(row['scheduler']['measured'])
        row['scheduler'] = dict(split_ns=0, not_split_ns=length,
            measured=missing if length else dict.fromkeys(missing,0),
            total=dict(missing) if length else dict.fromkeys(missing,0), reasons=reasons)
    return answer


def loss_scale_answer(n, trailing=False):
    # Each twelve-unit block is zero-store, known-word store, one-unit loss,
    # zero-store at offsets 2,5,8,11. It contributes three uncertain ownership
    # units, one uncovered unit and one unobserved end. The only split outside
    # pieces are zero->known and zero->next-zero: 6q-3 units. Three additional
    # losses after the long gap force three successive complete replacements.
    if n%4:
        raise ValueError('loss scale requires complete store/loss blocks')
    answer = append_scale_answer(n,trailing)
    q, duration = n//4, 60000000000
    W = duration+3*n+40
    answer['coverage'].update(end_ns=W, window_ns=duration if trailing else W-2)
    named, ownership, outside, uncovered = (answer['rows'][i] for i in (0,2,3,4))
    named['ns'] = named['final_ns'] = 0
    for location in (answer['counts'],named['counts']):
        for fields in location.values():
            fields['completed_waits'] = 0
    for fields in answer['counts'].values():
        fields['ends_not_observed'] = 0 if trailing else q
    named['scheduler'] = dict(split_ns=0,not_split_ns=0,
        measured=dict.fromkeys(named['scheduler']['measured'],0),
        total=dict.fromkeys(named['scheduler']['total'],0),reasons=[])
    ownership['ns'] = ownership['final_ns'] = 0 if trailing else 3*q
    outside['ns'] = outside['final_ns'] = duration-10 if trailing else duration+8*q+28
    uncovered['ns'] = uncovered['final_ns'] = 3 if trailing else q+3
    for row, split, reasons in (
            (ownership,0,[] if trailing else ['MISSING_SNAPSHOT','OWNERSHIP_NOT_ESTABLISHED']),
            (outside,0 if trailing else 6*q-3,['MISSING_SNAPSHOT']+(['WINDOW_CUT'] if trailing else [])),
            (uncovered,0,['ASOF_HORIZON','MISSING_SNAPSHOT','UNCOVERED'])):
        length = row['ns']
        measured = dict(on_cpu_ns=split,run_queue_ns=0,asleep_ns=0)
        missing = dict.fromkeys(measured)
        row['scheduler'] = dict(split_ns=split,not_split_ns=length-split,
            measured=measured if split or not length else missing,
            total=measured if length==split else dict(missing),reasons=reasons)
    return answer


def catalog_scale_parts(n, trailing=False):
    # Unit calls with distinct consecutive words, then one new word at old W+2.
    # Return one independent row at a time; large expected objects stay out of RAM.
    whole = append_scale_answer(n,trailing)
    head = {k:v for k,v in whole.items() if k!='rows'}
    def rows():
        for i in range(n+1):
            last = i==n
            length = int(last or not trailing)
            split = int(not last and not trailing)
            stats = dict(on_cpu_ns=split,run_queue_ns=0,asleep_ns=0)
            missing = dict.fromkeys(stats)
            yield dict(**{'class':'named_wait'},word=0x05000001+i,ns=length,final_ns=length,
                scheduler=dict(split_ns=split,not_split_ns=length-split,
                    measured=stats if split or not length else missing,
                    total=stats if length==split else dict(missing),
                    reasons=['ASOF_HORIZON'] if last else []),
                counts=dict(observed=dict(completed_waits=length,point_events=0),
                    final=dict(completed_waits=split,point_events=0)))
        yield from whole['rows'][1:]
    return head,rows()


def a_append_scale_assertion(samples):
    for sample in samples:
        bound = 128*(1+4+1)*logarithm(sample['N']+3) + 8*sample['work'][2]
        if not 0 < sum(sample['work']) <= bound:
            raise AssertionError('A_APPEND bound exceeded')
        if sample['warm'][1:] != [0]*6:
            raise AssertionError('A_APPEND cached summaries traversed evidence')
        if sample['used']:
            raise AssertionError('A_APPEND leaked charge')
    for field in ('before', 'retained', 'peak'):
        if samples[0][field] != samples[1][field]:
            raise AssertionError('A_RESIDENT memory grows: ' + field)
    window_visits_assertion(samples)


def append_refresh_assertion(work, n):
    if work[1] or work[2] or work[3] or work[6]:
        raise AssertionError('APPEND_REFRESH traversed unchanged historical evidence')
    if sum(work) > 128*logarithm(n+2):
        raise AssertionError('APPEND_REFRESH exceeded empty-delta bound')


def comparison_scale_assertion(samples):
    for sample in samples:
        bound = 128*(1+4+1)*logarithm(sample['N']+3)+8*sample['comparison'][2]
        if sum(sample['comparison']) > bound:
            raise AssertionError('CHANGED_BLOCKS work=' + str(sum(sample['comparison'])) + ' bound=' + str(bound))


def batch_descriptor_bound(sample):
    metrics = sample['replacement_metrics']
    if len(metrics) != sample['batch_rounds'] or sample['batch_rounds'] not in (1, 3):
        raise AssertionError('B_DESCRIPTORS missing per-replacement metrics')
    if sum(m['calls'] for m in metrics) != sample['replacement'][5]:
        raise AssertionError('B_DESCRIPTORS descriptor charge mismatch')
    if sum(m['io_calls'] for m in metrics) != sample['replacement'][4]:
        raise AssertionError('B_DESCRIPTORS physical descriptor charge mismatch')
    return sum((m['N']+m['P']+m['Z'])//10+512 for m in metrics)


def batch_descriptor_assertion(samples):
    for sample in samples:
        batch_descriptor_bound(sample)
        for index, m in enumerate(sample['replacement_metrics']):
            bound = (m['N']+m['P']+m['Z'])//10+512
            if max(m['calls'], m['io_calls']) > bound:
                raise AssertionError('B_DESCRIPTORS N='+str(sample['N'])+
                    ' replacement='+str(index+1)+' calls='+str(m['calls'])+
                    ' io_calls='+str(m['io_calls'])+
                    ' bound='+str(bound)+' rule=0.1(N+P+Z)+512')


def batch_work_assertion(samples):
    for sample in samples:
        metrics = sample['replacement_metrics']
        if [sum(m['work'][k] for m in metrics) for k in range(7)] != sample['replacement']:
            raise AssertionError('B_WORK per-replacement charge mismatch')
        for m in metrics:
            M = m['N']+m['O']+m['P']+1
            # R is nonnegative. These shapes meet even the stricter R=0 bound;
            # no measured relation/work counter is used to enlarge it.
            bound = 256*M*logarithm(M+1)+16*m['Z']
            if sum(m['work']) > bound:
                raise AssertionError('B_WORK work='+str(sum(m['work']))+' bound='+str(bound))


def batch_cost_assertion(metrics):
    if not metrics:
        raise AssertionError('B_COST empty inventory')
    for m in metrics:
        if m['exec'] != 0 or len(m['work']) != 7 or not m['N'] or not m['Z']:
            raise AssertionError('B_COST execution/inventory')
        if not m['work'][4] or m['work'][6]<m['N']:
            raise AssertionError('B_COST missing descriptor/raw instrumentation')
        descriptor_bound=(m['N']+m['P']+m['Z'])//10+512
        if m['work'][4]>descriptor_bound:
            raise AssertionError('B_DESCRIPTORS physical_calls='+str(m['work'][4])+' bound='+str(descriptor_bound))
        M=m['N']+m['O']+m['P']+1
        bound=256*M*logarithm(M+1)+16*m['Z']
        if sum(m['work'])>bound:
            raise AssertionError('B_WORK work='+str(sum(m['work']))+' bound='+str(bound))


def full_replay_assertion(samples):
    for sample in samples:
        for index, work in enumerate(sample['replay']):
            if sample['output'][index] != sample['Z'][index]:
                raise AssertionError('FULL_REPLAY mandatory output count differs from Z')
            bound = 3*sample['Z'][index]+8*sample['P'][index]+64
            if not 0 < sum(work) <= bound:
                raise AssertionError('FULL_REPLAY N=' + str(sample['N']) + ' generation=' + str(index) +
                                     ' work=' + str(sum(work)) + ' bound=' + str(bound))


def audit_direct_sizes(refs, before, after, key, cow=False):
    """Lookup inputs, from immutable S/A models rather than observed counters."""
    old = before['prepared'][key]
    h = old['h']
    prior = old['raw']['observations']
    snapshots = refs.A.snapshots(prior,old['base']['start'],old['base']['boundary'])
    H = len(snapshots.get(h,())) if h is not None else 0
    old_ids = {i for i in before['process'] if before['assignments'][i]==key}
    new = [after['records'][i]['fields'] for i in after['process']-old_ids
           if after['assignments'][i]==key]
    D = E = 0
    for r in new:
        if h is None:
            break
        E += r['kind']==61 and r['ts']<h
        if not H:
            continue
        if r['kind'] in refs.A.SNAPSHOT_SPANS:
            D += (r['ts']==h)+(r['end']==h)
        elif r['kind'] in refs.A.SNAPSHOT_POINTS:
            D += r['ts']==h
        elif r['kind']==68 and r['val'] in (1,2):
            D += r['end']==h
    return dict(D=D,H=H,S=sum(map(len,snapshots.values())),E=E,
                T=sum(r['kind']==60 and r['val']&255==4 for r in prior),C=bool(cow))


def direct_lookup_bound(sample):
    direct = sample.get('direct',{})
    D,H,S,E,T,C = (direct.get(k,0) for k in ('D','H','S','E','T','C'))
    if not 0<=H<=S or min(D,E,T)<0:
        raise AssertionError('FULL_AUDIT invalid lookup input cardinalities')
    B = sample.get('buffer_bytes',65536)
    # Disk items fit in 512 bytes (checked by the adapter); COW nodes are 120
    # bytes and raw index nodes 72. At most one seek, F copies and 2F descriptor
    # calls per read. An AVL with n logical snapshot keys has height <=2L(n+2).
    Fd,Fn,Fr,Fh = (1+(width-1+B-1)//B for width in (512,120,72,8))
    item = 2+3*Fd                       # DATA + logical seek + copies/I/O
    snapshot = 1+item+int(bool(C))*2*logarithm(S+2)*(3+3*Fn)
    pairs = D*logarithm(H+1)*(1+snapshot) if H else 0
    hooks = E*(2*logarithm(T+2)*(3+3*Fr)+logarithm(T+1)*(3+3*Fh)) if T else 0
    return pairs+hooks


def full_audit_bound(sample):
    # R counts both raw selections, I their append-index entries, and Q the
    # sequential base pages. Count raw reads, merge advances and logical seeks
    # (3R). Each indexed record additionally costs one iterator push, one node
    # visit, one node seek, and <=F copies + 2F descriptor calls for each of the
    # raw/node reads ((3+6F)I). Sequential base reads pay <=4Q copies/I/O.
    # Record/node width is 72; at the default B=65536, F=2 and the I term is 15I.
    B = sample.get('buffer_bytes', 65536)
    if B <= 0 or len(sample['R']) != 2 or len(sample['I']) != 2:
        raise AssertionError('FULL_AUDIT missing input sizes')
    bases = [r-i for r, i in zip(sample['R'], sample['I'])]
    if any(n < 0 for n in bases):
        raise AssertionError('FULL_AUDIT raw base size is negative')
    Q = sum((72*n+B-1)//B for n in bases)
    F = 1+(71+B-1)//B
    return 3*sum(sample['Z'])+8*sum(sample['P'])+3*sum(sample['R'])+(3+6*F)*sum(sample['I'])+4*Q+64+direct_lookup_bound(sample)


def full_audit_assertion(samples):
    for sample in samples:
        bound = full_audit_bound(sample)
        if not 0 < sum(sample['audit']) <= bound:
            raise AssertionError('FULL_AUDIT N=' + str(sample['N']) + ' work=' + str(sum(sample['audit'])) +
                                 ' bound=' + str(bound))


def sc_scale_assertion(samples):
    for sample in samples:
        bound = 128*(0+1+1)*logarithm(sample['N']+3)+8*sample['sc_work'][2]
        if not 0 < sum(sample['sc_work']) <= bound:
            raise AssertionError('SC_CONTEXT work=' + str(sum(sample['sc_work'])) + ' bound=' + str(bound))


def closure_scale_answer(n, trailing=False):
    duration=60000000000
    W=duration+3*n+20
    def scheduler(length=0,reasons=()):
        zero=dict(on_cpu_ns=0,run_queue_ns=0,asleep_ns=0)
        values=dict.fromkeys(zero) if length else zero
        return dict(split_ns=0,not_split_ns=length,measured=values,total=dict(values),reasons=list(reasons))
    zeros=dict(completed_waits=0,point_events=0)
    rows=[dict(**{'class':'named_wait'},word=0x05000001,ns=0,final_ns=0,scheduler=scheduler(),
               counts=dict(observed=dict(zeros),final=dict(zeros)))]
    occupation=duration-8 if trailing else duration+3*n+10
    for category in ('unclassified_kernel_call','ownership_not_established','outside_wait','uncovered','pending'):
        length=occupation if category=='ownership_not_established' else 8 if category=='uncovered' else 0
        reasons=()
        if category=='ownership_not_established':
            reasons=('ASOF_HORIZON','MISSING_SNAPSHOT','OWNERSHIP_NOT_ESTABLISHED')+ (('WINDOW_CUT',) if trailing else ())
        if category=='uncovered':
            reasons=('ASOF_HORIZON','ASOF_SPLIT_NOT_CHECKED','MISSING_SNAPSHOT','UNCOVERED')
        rows.append(dict(**{'class':category},word=None,ns=length,final_ns=length if category=='ownership_not_established' else 0,
                         scheduler=scheduler(length,reasons),counts=None))
    final=dict(completed_waits=0,point_events=0,unclassified_calls=0,ends_not_observed=0,open_at_stop=0,unattributed_completions=0)
    observed=dict(final,ends_not_observed=1)
    return dict(pid=7,lifetime_index=0,
                coverage=dict(start_ns=2,end_ns=W,end_kind='checkpoint',window_ns=duration if trailing else W-2,
                              outside_envelope_ns=0 if trailing else 2,reason=None),
                labels=[],rows=rows,counts=dict(observed=observed,final=final))


def closure_scale_assertion(samples):
    for sample in samples:
        bound=128*(1+sample['t']+1)*logarithm(sample['N']+3)+8*sample['work'][2]
        if not 0 < sum(sample['work']) <= bound:
            raise AssertionError('CLOSURE_APPEND work=' + str(sum(sample['work'])) + ' bound=' + str(bound))
    for field in ('before','retained','peak'):
        if samples[0][field] != samples[1][field]:
            raise AssertionError('CLOSURE_RESIDENT grows with history: '+field)


def failure_scale_answer(n,trailing=False):
    # Distinct six-ns failure/call groups. The last old call is a zero call;
    # one new long outcome at that raw start invalidates its unique match.
    m=n//2
    result=append_scale_answer(n,trailing)
    W=60000000000+3*n+20
    def scheduler(length,split,reasons=()):
        measured=dict(on_cpu_ns=split,run_queue_ns=0,asleep_ns=0)
        missing=dict.fromkeys(measured)
        return dict(split_ns=split,not_split_ns=length-split,
                    measured=measured if split or not length else missing,
                    total=measured if length==split else missing,reasons=list(reasons))
    named=60000000000-7 if trailing else 60000000000+m+16
    outside=0 if trailing else 5*(m-1)
    result['rows'][0].update(ns=named,final_ns=named,
        scheduler=scheduler(named,0 if trailing else m-1,('ASOF_HORIZON','WINDOW_CUT') if trailing else ('ASOF_HORIZON',)))
    result['rows'][0]['counts']['observed']['completed_waits']=1 if trailing else m+1
    result['rows'][0]['counts']['final']['completed_waits']=0 if trailing else m
    result['rows'][3].update(ns=outside,final_ns=outside,scheduler=scheduler(outside,outside))
    result['counts']['observed']['completed_waits']=1 if trailing else m+1
    result['counts']['final']['completed_waits']=0 if trailing else m
    return result


def failure_scale_assertion(samples):
    for sample in samples:
        # Exactly five old pending objects change: old W association, finality
        # of its zero-call count, old synthetic b, old-h-ending gap eligibility,
        # and the old pending tail. All earlier groups are unchanged.
        bound=128*(1+5+1)*logarithm(sample['N']+3)+8*sample['work'][2]
        if not 0 < sum(sample['work']) <= bound:
            raise AssertionError('FAILURE_APPEND work='+str(sum(sample['work']))+' bound='+str(bound))
    for field in ('before','retained','peak'):
        if samples[0][field]!=samples[1][field]:
            raise AssertionError('FAILURE_RESIDENT grows with history: '+field)


def exit_scale_answer(n, trailing=False):
    """n disjoint unit calls, followed by an observed exit after a 60 s gap.

    Exit finalizes all n counts and the last call's scheduler split. The
    trailing window clips the long outside-wait segment; it invents no split.
    """
    import copy
    answer = copy.deepcopy(append_scale_answer(n, trailing))
    duration = 60000000000
    W = duration+3*n+20
    exit_stamp = W-8
    answer['coverage'] = dict(start_ns=2, end_ns=exit_stamp, end_kind='exit',
        window_ns=duration-8 if trailing else exit_stamp-2,
        outside_envelope_ns=8 if trailing else 10, reason=None)
    answer['labels'] = []
    def scheduler(length, split, reasons=()):
        measured = dict(on_cpu_ns=split, run_queue_ns=0, asleep_ns=0)
        missing = dict.fromkeys(measured)
        return dict(split_ns=split, not_split_ns=length-split,
            measured=measured if split or not length else missing,
            total=measured if split == length else missing, reasons=list(reasons))
    def pair(value):
        return dict(completed_waits=value, point_events=0)
    for row in answer['rows']:
        category = row['class']
        length = (0 if trailing else n) if category == 'named_wait' else (
            duration-8 if trailing else duration+2*n+10) if category == 'outside_wait' else 0
        row['ns'] = row['final_ns'] = length
        row['scheduler'] = scheduler(length, 0 if trailing else length,
            ('WINDOW_CUT',) if trailing and category == 'outside_wait' else ())
        if category == 'named_wait':
            row['counts'] = dict(observed=pair(0 if trailing else n), final=pair(0 if trailing else n))
    for field in ('observed', 'final'):
        answer['counts'][field] = dict(pair(0 if trailing else n), unclassified_calls=0,
            ends_not_observed=0, open_at_stop=0, unattributed_completions=0)
    return answer
