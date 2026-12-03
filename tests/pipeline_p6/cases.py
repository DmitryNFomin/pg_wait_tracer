"""Independent fixed-window cardinalities and specified work bounds."""


def logarithm(n):
    return (n - 1).bit_length()


def window_shape(n):
    # Calls [3i+2,3i+3), one word, window [3n-20,3n-10).
    # Three calls and four gaps; each of eight endpoints has one snapshot and
    # one boundary. Every selected call has its own support and observation.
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
                     slp0=232 << 8 if hook == 1 else 0)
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
