"""Deterministic hostile histories and explicit byte-boundary query witnesses."""

import copy
from dataclasses import dataclass
import hashlib
import random
import struct

from .protocol import Difference, InfrastructureError


U64 = (1 << 64) - 1
CLASSES = (
    'conformant_calls_points', 'overlapping_calls_stores',
    'permutations_pid_reuse_late_exits', 'equal_stamp_multiplicity_ambiguity',
    'combined_sequence_faults_priority', 'interleaved_long_text',
    'duplicated_failure_candidates', 'same_word_stores_retry_provenance',
    'old_hook4_kind61_closures', 'kind68_address_gaps',
    'raw_only_62_63_conflicts', 'zero_length_touching_supports',
    'absent_agreeing_conflicting_snapshots', 'maximum_width_arithmetic',
    'first_store_latest_read_raw_only', 'silent_lifetimes_latches_warned_finishes',
)


@dataclass
class History:
    name: str
    family: str
    raw_relation: int
    stamp_relation: int
    variant: int
    fixture: dict
    text_length: int = 0
    sources: int = 0
    tie_records: int = 0


def point(kind, ts, seq, pid=7, val=0, **extra):
    result = dict(kind=kind, ts=ts, pid=pid, seq=seq,
                  flags=24 if seq == 1 else 16, val=val)
    if kind != 1:
        result['end'] = ts
    result.update(extra)
    return result


def failure(hook, ts, seq, pid=7):
    return point(60, ts, seq, pid, val=hook | ((2 if hook < 4 else 4) << 8),
                 end=4096, slp1=4096, pre0=U64 - 13, pre1=1,
                 slp0=232 << 8 if hook == 1 else 17 << 8 if hook == 2 else 0)


def text_records(length, marker):
    """Two interleaved text keys; exact multiples have their own NUL chunk."""
    payloads = [bytes([65 + marker % 26]) * length, b'other-key-' + str(marker).encode()]
    messages = []
    for data in payloads:
        raw = data + b'\0'
        messages.append([dict(kind=71, flags=17, val=2, end=i,
                              **dict(zip(('pre0', 'pre1', 'slp0', 'slp1'),
                                         struct.unpack('<4Q', raw[i:i + 32].ljust(32, b'\0')))))
                         for i in range(0, len(raw), 32)])
    # Distinct phases permit independent interleaving within the same category.
    for r in messages[1]:
        r['flags'] = 18
    out = []
    while any(messages):
        for records in messages:
            if records:
                out.append(records.pop(0))
    return out


def permute(records, rng):
    # Text chunks carry physical order within each key. The second delivery
    # order interleaves them with permuted process records without corrupting
    # a conformant multi-chunk message.
    text = [r for r in records if r['kind'] in (71, 72)]
    other = [r for r in records if r['kind'] not in (71, 72)]
    rng.shuffle(other)
    out = []
    for r in text:
        if other:
            out.append(other.pop())
        out.append(r)
    return out + other


def find(fixtures, stage, prefix):
    matches = [f for f in fixtures[stage] if f['id'].split('-')[0] == prefix
               or f['id'] == prefix]
    if len(matches) != 1:
        raise InfrastructureError(f'missing/duplicate generator anchor {stage}/{prefix}')
    return copy.deepcopy(matches[0])


def evidence_windows(records, stop, extra_boundaries=()):
    """All evidence edges +/-1, plus large, exterior and pending windows."""
    boundaries = {0, 150, 200, 400, 600, stop}
    boundaries.update(extra_boundaries)
    spans = {20, 22, 53, 54, 61, 62, 63, 66, 68}
    for r in records:
        if r['kind'] in {1, 20, 22, 30, 31, 32, 50, 53, 54, 61, 62, 63, 66, 67, 68}:
            boundaries.add(r.get('ts', 0))
            if r['kind'] in spans:
                boundaries.add(r.get('end', 0))
    endpoints = {t + delta for t in boundaries for delta in (-1, 0, 1)
                 if 0 <= t + delta <= U64}
    windows = {(0, U64), (149, 399), (650, 700)}
    for t in endpoints:
        if t < U64:
            windows.add((t, t + 1))
    # Neighboring evidence edges exercise whole segments and multi-segment rows.
    ordered = sorted(boundaries)
    windows.update((a, b) for a, b in zip(ordered, ordered[1:]) if a < b)
    return [list(w) for w in sorted(windows)] + [[0, 0], [True, 100], None, [-1, 10], [0, U64 + 1]]


def generate(fixtures, seed=202612020, count=1152):
    if count != 16 * 3 * 3 * 8:
        raise Difference('generated corpus must contain exactly 1152 histories (empty corpus is invalid)')
    rng = random.Random(seed)
    histories = []
    for class_index, family in enumerate(CLASSES):
        for raw_relation in (-1, 0, 1):
            for stamp_relation in (-1, 0, 1):
                for variant in range(8):
                    delivery, conflict, unavailable = variant & 1, (variant >> 1) & 1, (variant >> 2) & 1
                    name = f'g{class_index + 1:02}-r{raw_relation:+}-s{stamp_relation:+}-v{variant}'
                    text_length = source_count = tie_records = 0
                    prefix = {
                        0: ('W', '08'), 1: ('W', '49'), 2: ('W', '58'),
                        3: ('S', '132'), 4: ('S', '163') if delivery else ('W', '08'),
                        6: ('W', '33' if delivery else '95'),
                        9: ('W', '80'),
                        11: ('W', '81'), 12: ('A', '48' if conflict else '49'),
                        13: ('A', '64'), 14: ('W', '90' if delivery else '91'),
                    }.get(class_index)
                    if prefix:
                        selected = find(fixtures, *prefix)
                        main = selected['records']
                    elif class_index == 5:
                        text_length = (31, 32, 33, 4096)[variant % 4]
                        main = text_records(text_length, rng.randrange(26))
                        main += [point(32, 100, 1, val=83886081)]
                    elif class_index == 7:
                        # Exactly 1/2/4096 source sequences for the open fragment;
                        # a preceding zero store is not inherited provenance.
                        source_count = 4096 if (raw_relation, stamp_relation, variant) == (0, 0, 3) else 1 + variant % 2
                        main = [point(1, 100, 1)]
                        main += [point(1, 120, i + 2, val=83886081) for i in range(source_count)]
                        # Repeated retries annotate a separate pid's call.
                        main += [dict(kind=20, pid=19, seq=1, flags=24, ts=90, end=100, val=83886081)]
                        main += [point(30, 110, i + 2, pid=19) for i in range(source_count - 1)]
                    elif class_index == 8:
                        main = [point(1, 90, 1), failure(4, 110, 2),
                                point(1, 120, 3, val=83886081), point(1, 140, 4)]
                    elif class_index == 10:
                        main = [dict(kind=62, pid=7, seq=1, flags=24, ts=90, end=130),
                                dict(kind=63, pid=7, seq=2, flags=16, ts=100, end=140, val=1)]
                    else:
                        main = [point(1, 100 + i * 10, 1, pid=7 + i) for i in range(3)]
                    if class_index == 0:
                        main.append(point(32, 130, 1, pid=17, val=83886081))
                    if class_index == 3 and conflict:
                        # Ambiguity outranks duplicated sequence numbers.
                        main.append(copy.deepcopy(next(r for r in main if r['kind'] == 50)))
                    if class_index == 11:
                        main.append(dict(kind=20, pid=17, seq=1, flags=24,
                                         ts=100, end=100, val=83886081))
                    if class_index == 13:
                        span = next(r for r in main if r['kind'] == 20)
                        span['pre1'] = span['slp1'] = U64
                    if class_index == 14 and unavailable:
                        main = [point(32, 90, 1), point(1, 110, 2),
                                point(68, 100, 3, end=120, val=1),
                                dict(kind=2, pid=7, ts=125, val=0),
                                point(1, 130, 4, val=83886081), point(1, 140, 5)]
                    # Preserve fixture stop-dependent relationships in the actual
                    # finish while keeping the checkpoint substitutions honest.
                    actual_stop = max([800] + [r.get('ts', 0) for r in main
                                               if r['kind'] == 78])
                    main = [copy.deepcopy(r) for r in main if r['kind'] not in (73, 78)]
                    for r in main:
                        if r['kind'] in (53, 54) or r['kind'] in (61, 68) and r.get('val') == 3:
                            r['end'] = actual_stop
                        if r['kind'] in (77, 79):
                            r['ts'] = actual_stop
                            if r['kind'] == 79:
                                r['end'] = actual_stop
                    if class_index == 3 and (raw_relation, stamp_relation, variant) == (0, 0, 0):
                        tie_records = 4096
                        main.extend(dict(kind=2, pid=777, ts=100, end=4096, val=1)
                                    for _ in range(tie_records))
                    # Probe span has independently variable raw-start and closing
                    # stamps. A point cannot implement this Cartesian product.
                    probe_pid = 4000 + class_index
                    main.append(point(1, 150, 1, pid=probe_pid))
                    # Unique raw bytes identify histories without fixture labels.
                    main.append(dict(kind=2, pid=probe_pid + 100, ts=90,
                                     end=rng.randrange(1, 1 << 63), val=variant))
                    if delivery:
                        main = permute(main, rng)
                    first = dict(type='DATA', records=main)
                    pair = dict(kind=20, pid=probe_pid, seq=2, flags=16,
                                ts=150, end=395, val=83886081,
                                pre0=conflict, pre1=conflict)
                    span = dict(kind=20, pid=probe_pid, seq=3, flags=16,
                                ts=150 + raw_relation, end=400 + stamp_relation,
                                val=83886082)
                    new_records = [pair, span]
                    if class_index == 8:
                        # Old hook-4 exception and unanchored form; observations
                        # before h remain protected by the preservation backstop.
                        new_records += [point(61, 110 if delivery else 109, 5,
                                              end=300, val=1, pre0=1, slp0=1)]
                    if class_index == 15 and conflict:
                        # A trusted point below the first W arrives afterward:
                        # retract the first live certificate, then accept the
                        # actual finish with its historical warning.
                        new_records.append(dict(kind=2, pid=7, ts=199, end=4096, val=0))
                    if delivery:
                        new_records.reverse()
                    checkpoints = [dict(type='CLEAN', W=t) for t in (200, 400, 600)]
                    if class_index == 15:
                        checkpoints[1]['set'] = {'/missing_wake/0': 1}
                        # Third attempt returns to baseline; it cannot reopen.
                    wake = [dict(kind=73, flags=16, end=1 if variant == 3 else 0)]
                    if variant == 5:
                        wake.append(dict(kind=73, flags=16, end=2))
                    terminal = dict(kind=78, flags=48 if variant == 6 else 16,
                                    ts=actual_stop, end=actual_stop, pre1=actual_stop,
                                    val=1 if variant == 6 else 0)
                    tail = wake + [terminal]
                    container = dict(id=name, description='Generated hostile byte history', blocks=[
                        first, checkpoints[0], dict(type='DATA', records=new_records),
                        checkpoints[1], checkpoints[2], dict(type='DATA', records=tail),
                        dict(type='FINAL', close_status='ERROR' if variant == 7 else 'OK', write_errors=0)])
                    if unavailable:
                        container['descriptor'] = {'set': {'/cpus/0/counters/2': None}}
                    # Every original block boundary, including the header. Actual
                    # terminal without FINAL and actual accepted finish are distinct.
                    fixture = dict(id=name, description='P0 generated input', container=container,
                                   snapshots=list(range(len(container['blocks']) + 1)),
                                   windows=evidence_windows(main + new_records, actual_stop),
                                   source_disposition=('live', 'closed', 'unknown')[variant % 3])
                    histories.append(History(name, family, raw_relation, stamp_relation, variant,
                                             fixture, text_length, source_count, tie_records))
    if len(histories) != count:
        raise Difference('generator Cartesian product is incomplete')
    return histories


def equality_witnesses():
    """Points at W are possible only with ts=end=W; exit equality uses raw ts."""
    return [dict(id='point-equality-' + str(kind), description='Exact point equality',
                 blocks=[dict(type='DATA', records=[point(kind, 200, 1,
                         val=83886081 if kind == 32 else 0)]),
                         dict(type='CLEAN', W=200)]) for kind in (30, 32, 50)]


def encoded_histories(histories, encoder):
    seen = set()
    for history in histories:
        data = encoder(history.fixture['container'])
        digest = hashlib.sha256(data).digest()
        if digest in seen:
            raise Difference('duplicate generated history: ' + history.name)
        seen.add(digest)
        yield history, data
