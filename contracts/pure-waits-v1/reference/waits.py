#!/usr/bin/env python3
"""Naive, lifetime-local reference evaluator for pure-waits-v1 revision r2."""

import argparse
import collections
import json
import pathlib
import re
import sys

import stream_validate


# R03, R19, R21: raw call supports include the non-wait outcomes.
CALL_KINDS = {20, 22, 53, 54, 66}
SUPPORT_KINDS = CALL_KINDS | {62, 63}


class Ambiguous(Exception):
    """Stop rather than select between undecided contract readings."""


def hook(record):
    # R07: the low byte, independently of other diagnostic payload bits.
    return record['val'] & 255


def overlaps(left, right):
    # R19-R20: strict intersection; touching and empty supports do not overlap.
    return max(left[0], right[0]) < min(left[1], right[1])


def support(record):
    # R19: even an unobserved endpoint supplies this uncertainty support.
    return record['ts'], record['end']


def exceptional(record):
    # R07-R08: only exceptional outcomes participate in entry-failure matching.
    kind, flags = record['kind'], record['flags']
    return ((kind in (20, 22) and bool(flags & (128 | 256)))
            or (kind in (53, 54, 66) and bool(flags & 256))
            or kind in (62, 63))


def failure_candidates(records):
    # R07, R23: construct the complete bipartite candidate relation first.
    failures = [r for r in records if r['kind'] == 60
                and (r['val'] >> 8) & 255 == 2 and hook(r) in (1, 2)]
    outcomes = [r for r in records if exceptional(r)]
    candidates = {r['seq']: [] for r in outcomes}
    users = collections.defaultdict(list)
    for outcome in outcomes:
        for failure in failures:
            if failure['ts'] != outcome['ts'] or failure['seq'] >= outcome['seq']:
                continue
            kind, h = outcome['kind'], hook(failure)
            if kind in (20, 53, 62) and h != 1:
                continue
            if kind in (22, 54, 63) and h != 2:
                continue
            if kind == 66 and outcome['flags'] & 4 and h != 2:
                continue
            candidates[outcome['seq']].append(failure)
            users[failure['seq']].append(outcome)
    matches = {}
    for sequence, possible in candidates.items():
        if len(possible) == 1 and len(users[possible[0]['seq']]) == 1:
            matches[sequence] = possible[0]
    return candidates, matches


def observation(record):
    # R02, R05, R11: all twenty fields, including explicit nulls and booleans.
    sequence = record['seq']
    return {
        'id': sequence,
        'kind': None,
        'word': record['val'],
        'word_status': None,
        'timing_source': None,
        'call_family': 'none',
        'syscall': None,
        'observed_at': record['ts'],
        'start': record['ts'],
        'start_status': 'observed',
        'end': None,
        'end_status': None,
        'end_upper': None,
        'duration_ns': None,
        'ownership': 'none',
        'episode': sequence,
        'call_seq': None,
        'no_kernel_wait': False,
        'source_seqs': {sequence},
        'notes': set(),
    }


def construct_calls(records, candidates, matches):
    # R03, R06-R10: each delivered call remains an individual observation.
    calls = {}
    for record in records:
        kind, flags, sequence = record['kind'], record['flags'], record['seq']
        if kind not in CALL_KINDS:
            continue
        result = observation(record)
        result.update(timing_source='kernel_call', call_seq=sequence,
                      ownership='kernel')
        result['word'] = 'unknown' if flags & 256 else record['val']
        result['word_status'] = ('unknown' if flags & 256 else
                                 'exit' if flags & 128 else 'entry')
        if flags & 256:
            result['notes'].add('word_unknown')
        if flags & 128:
            result['notes'].add('word_read_at_exit')

        # R03, R05-R06, R09-R10: endpoint kind precedes word uncertainty.
        if kind in (53, 54):
            result.update(kind='open_at_stop', end_status='unknown_at_stop')
            result['notes'].add('may_still_be_open')
        elif kind == 66:
            result.update(kind='end_not_observed', end_status='unobserved_bounded',
                          end_upper=record['end'])
            if flags & 1024:
                result['notes'].add('terminated')
        else:
            result.update(kind=('unclassified_call' if flags & 256
                                else 'completed_kernel_call'),
                          end=record['end'], end_status='observed',
                          duration_ns=record['end'] - record['ts'])

        # R07: a match identifies the syscall; fallback identity is independent.
        failure = matches.get(sequence)
        if failure is not None:
            result['call_family'] = 'epoll' if hook(failure) == 1 else 'file'
            result['syscall'] = (failure['slp0'] >> 8) & 4095
            result['source_seqs'].add(failure['seq'])
        else:
            if exceptional(record):
                result['notes'].add('ambiguous_entry_failure' if candidates[sequence]
                                    else 'missing_entry_failure')
            if kind in (20, 53):
                result.update(call_family='epoll', syscall=232)
            elif kind in (22, 54) or flags & 4:
                result.update(call_family='file', syscall=None)
            elif not flags & 256 and record['val'] >> 24 != 10:
                result.update(call_family='epoll', syscall=232)
            else:
                result.update(call_family='unknown', syscall=None)
        calls[sequence] = result
    return calls


def losses(records):
    # R18: coalesce only equal-stamp barriers, preserving every sequence/label.
    barriers = {}
    extents = []
    for record in records:
        kind = record['kind']
        if kind not in (61, 68) and not (kind == 60 and hook(record) == 4):
            continue
        label = 'address_coverage_lost' if kind == 68 else 'store_coverage_lost'
        entry = barriers.setdefault(record['ts'], {'sources': set(), 'labels': set()})
        entry['sources'].add(record['seq'])
        entry['labels'].add(label)
        if kind in (61, 68):
            extents.append((record, label))
    return barriers, extents


def word_reads(records):
    # R08, R15, R21: use actual successful read stamps, including exit reads.
    reads = []
    for record in records:
        kind, flags = record['kind'], record['flags']
        stamp = None
        if kind in (2, 32):
            stamp = record['ts']
        elif kind in (20, 22) and not flags & 256:
            stamp = record['end'] if flags & 128 else record['ts']
        elif kind in (53, 54, 66) and not flags & 256:
            stamp = record['ts']
        elif kind in (62, 63):
            stamp = record['end']
        elif kind == 1 and not flags & 64:
            stamp = record['ts']
        if stamp is not None:
            reads.append((stamp, record))
    return reads


def first_store_anchor(store, records, reads, extents):
    # R15: only latest, strictly earlier, agreeing reads prove a transition.
    eligible = [(stamp, r) for stamp, r in reads
                if stamp < store['ts'] and (r['seq'] == 0 or r['seq'] < store['seq'])]
    if not eligible or store['val'] == 0:
        return None
    latest = max(stamp for stamp, _ in eligible)
    anchors = [r for stamp, r in eligible if stamp == latest]
    words = {r['val'] for r in anchors}
    if len(words) != 1 or store['val'] in words:
        return None

    # R15: inclusive disqualification span, unlike half-open ownership support.
    for record in records:
        if not latest <= record['ts'] <= store['ts']:
            continue
        kind, flags = record['kind'], record['flags']
        if ((kind == 60 and hook(record) in (1, 2, 3, 4, 5))
                or (kind in CALL_KINDS and flags & (128 | 256 | 512))
                or kind in (65, 67)):
            return None
    for record, _ in extents:
        if max(latest, record['ts']) <= min(store['ts'], record['end']):
            return None
    return {r['seq'] for r in anchors if r['seq'] > 0}


def construct_stores(lifetime, stop, records, barriers, extents, reads):
    # R15, R18, R23-R24: state is local; barriers precede equal-stamp stores.
    stores = sorted((r for r in records if r['kind'] == 1),
                    key=lambda r: (r['ts'], r['seq']))
    first = stores[0] if stores else None
    anchor = (first_store_anchor(first, records, reads, extents)
              if first is not None else None)
    events = [(stamp, 0, 0, barrier) for stamp, barrier in barriers.items()]
    events.extend((r['ts'], 1, r['seq'], r) for r in stores)
    events.sort(key=lambda event: event[:3])
    fragments = []
    active = None
    state = 'unknown'

    def finish(variant, boundary, sources=(), labels=()):
        # R05, R16-R18: retain base sources separately for symmetric conflicts.
        active['variant'] = variant
        active['boundary'] = boundary
        active['base_sources'].update(sources)
        active['labels'].update(labels)
        fragments.append(active)

    for stamp, event_type, _, event in events:
        if event_type == 0:
            # R18: a barrier supplies neither an observed end nor an end bound.
            if active is not None:
                finish('L', stamp, event['sources'], event['labels'])
                active = None
            state = 'unknown'
            continue
        record = event

        # R18: store loss excludes all stores; address loss permits on-store only.
        eligible = True
        for extent, _ in extents:
            if extent['ts'] <= stamp < extent['end']:
                if extent['kind'] == 61 or not record['flags'] & 64:
                    eligible = False
        if not eligible:
            continue
        word = record['val']
        if active is not None:
            # R15-R16: the closing changed-word store belongs to both fragments.
            if active['opening']['val'] == word:
                active['base_sources'].add(record['seq'])
                continue
            finish('S', stamp, (record['seq'],))
            active = None
            state = 'zero'
        if word == 0:
            state = 'zero'
            continue

        # R15: unproved starts, including the owner-switch case, stay null.
        start = stamp if state == 'zero' else None
        sources = {record['seq']}
        if record is first and anchor is not None:
            start = stamp
            sources.update(anchor)
        active = {'opening': record, 'start': start, 'base_sources': sources,
                  'labels': set(), 'conflicting_calls': set()}
        state = 'active'

    if active is not None:
        # R17, R22: only an actual lifetime exit gives X and an exit source.
        if lifetime['exit_stamp'] is not None:
            exit_record = next(r for r in records if r['kind'] == 50)
            finish('X', lifetime['exit_stamp'], (exit_record['seq'],))
        else:
            finish('T' if stop >= active['opening']['ts'] else 'Z', stop)
    return fragments


def qualify_ownership(records, calls, fragments, extents):
    # R19: all raw call supports participate, including raw-only 62/63.
    supports = [r for r in records if r['kind'] in SUPPORT_KINDS]
    for fragment in fragments:
        fragment_support = fragment['opening']['ts'], fragment['boundary']
        for record in supports:
            if not overlaps(fragment_support, support(record)):
                continue
            fragment['conflicting_calls'].add(record['seq'])
            call = calls.get(record['seq'])
            if call is not None:
                call['ownership'] = 'unknown'
                call['notes'].add('store_call_overlap')
                call['source_seqs'].update(fragment['base_sources'])

    # R20: accumulate every independent ownership qualification without erasure.
    for record in supports:
        call = calls.get(record['seq'])
        if call is None:
            continue
        if record['flags'] & 512:
            call['ownership'] = 'unknown'
            call['notes'].add('ownership_unknown')
        for extent, label in extents:
            if overlaps(support(record), support(extent)):
                call['ownership'] = 'unknown'
                call['notes'].add(label)
                call['source_seqs'].add(extent['seq'])
        for other in supports:
            if other['seq'] != record['seq'] and overlaps(support(record), support(other)):
                call['ownership'] = 'unknown'
                call['notes'].add('call_overlap')
                call['source_seqs'].add(other['seq'])


def store_observation(fragment):
    # R05, R15-R19: implement each store column, with independent uncertainties.
    result = observation(fragment['opening'])
    variant = fragment['variant']
    start = fragment['start']
    conflict = bool(fragment['conflicting_calls'])
    result.update(word_status='store', timing_source='store_probe', start=start,
                  start_status='observed' if start is not None else 'unobserved',
                  source_seqs=fragment['base_sources'] | fragment['conflicting_calls'])
    if start is None:
        result['notes'].add('first_store_start_unknown')
    if conflict:
        result['notes'].add('store_call_overlap')
    if variant == 'S':
        owned = start is not None and not conflict
        result.update(kind='store_wait', end=fragment['boundary'], end_status='observed',
                      ownership='store' if owned else 'unknown',
                      duration_ns=fragment['boundary'] - start if owned else None)
    elif variant == 'X':
        result.update(kind='diagnostic', end_status='unobserved_bounded',
                      end_upper=fragment['boundary'],
                      ownership='unknown' if conflict else 'none')
        result['notes'].update(('terminated', 'trailing_store_at_exit'))
    elif variant == 'T':
        result.update(kind='open_at_stop', end_status='unknown_at_stop', ownership='unknown')
        result['notes'].add('may_still_be_open')
    elif variant == 'L':
        result.update(kind='diagnostic', end_status='unobserved', ownership='unknown')
        result['notes'].update(fragment['labels'])
    else:
        result.update(kind='diagnostic', end_status='unobserved',
                      ownership='unknown' if conflict else 'none')
        result['notes'].add('stop_precedes_observation')
    return result


def transparent(record):
    # R12-R13: skip these failures only; all unsequenced records are transparent.
    return record['kind'] == 60 and hook(record) in (1, 2, 5, 6)


def continuation(record, by_sequence):
    # R14: exact sequence triple and flags; no positive-sequence skipping.
    q = record['seq']
    retry, latch = by_sequence.get(q + 1), by_sequence.get(q + 2)
    return (record['kind'] == 66 and record['val'] >> 24 in (5, 6, 8, 9)
            and bool(record['flags'] & 32) and record['flags'] & ~(8 | 16 | 32) == 0
            and retry is not None and retry['kind'] == 30 and retry['flags'] == 16
            and retry['ts'] == retry['end'] == record['end']
            and latch is not None and latch['kind'] == 32 and latch['flags'] == 16
            and latch['val'] == record['val']
            and latch['ts'] == latch['end'] and latch['ts'] >= retry['ts'])


def episodes_and_points(records, calls):
    # R11-R14, R23-R24: scan positive sequences after final ownership is known.
    sequenced = sorted((r for r in records if r['seq'] > 0), key=lambda r: r['seq'])
    by_sequence = {r['seq']: r for r in sequenced}
    pending = None
    armed = False
    predecessor = None
    annotated_retries = {}
    consumed = set()
    points = []
    for record in sequenced:
        kind, sequence = record['kind'], record['seq']
        if sequence in consumed:
            # R14: consumed markers have no ordinary-scan processing.
            predecessor = record
            continue
        if transparent(record):
            continue
        if kind in (20, 53):
            # R12: episode sharing copies no preceding provenance.
            current = calls[sequence]
            if (pending is not None and armed and pending['word'] != 'unknown'
                    and current['word'] != 'unknown' and pending['word'] == current['word']
                    and pending['ownership'] == current['ownership'] == 'kernel'):
                current['episode'] = pending['episode']
            pending = current if kind == 20 else None
            armed = False
        elif kind == 30:
            # R12: repeated retries annotate the same pending call.
            if pending is not None:
                pending['source_seqs'].add(sequence)
                pending['notes'].add('retry')
                annotated_retries[sequence] = pending
                armed = True
        elif kind == 31:
            # R12: timeout markers annotate endpoints without changing them.
            if pending is not None:
                pending['source_seqs'].add(sequence)
                pending['notes'].add('timeout_completion')
            pending, armed = None, False
        elif kind == 32:
            # R13: predecessor relation survives only the specified transparent failures.
            retry_precedes = predecessor is not None and predecessor['kind'] == 30
            attached = (annotated_retries.get(predecessor['seq'])
                        if retry_precedes else None)
            if attached is not None:
                attached['source_seqs'].add(sequence)
                attached['notes'].add('latch_completion')
            elif record['val'] != 0:
                point = observation(record)
                point.update(kind='point', word_status='latch', timing_source='point',
                             end=record['ts'], end_status='observed',
                             no_kernel_wait=not retry_precedes)
                if retry_precedes:
                    point['source_seqs'].add(predecessor['seq'])
                    point['notes'].add('retry_without_observed_call')
                points.append(point)
            pending, armed = None, False
        elif kind == 66:
            # R14: this is independent of the ordinary epoll pending state.
            pending, armed = None, False
            if continuation(record, by_sequence):
                calls[sequence]['source_seqs'].update((sequence + 1, sequence + 2))
                calls[sequence]['notes'].update(('retry', 'latch_completion'))
                consumed.update((sequence + 1, sequence + 2))
        else:
            # R12, R21: all other positive-sequence kinds clear the epoll state.
            pending, armed = None, False
        predecessor = record
    return points


def reconstruct(stream):
    """Return the closed waits answer without modifying the supplied stream."""
    # R01, R03: INVALID is returned unchanged, with no lifetime salvage.
    if stream['status'] == 'INVALID':
        return stream

    # R02, R22: only the terminal supplies stop; optional run facts infer nothing.
    stop = next(r['ts'] for r in stream['run']['records'] if r['kind'] == 78)
    answer = {'status': 'VALID', 'lifetimes': []}
    for lifetime in sorted(stream['lifetimes'], key=lambda item: (item['pid'], item['lifetime_index'])):
        # R03, R23: independently identify all evidence before constructing calls.
        records = lifetime['observations']
        candidates, matches = failure_candidates(records)
        barriers, extents = losses(records)
        reads = word_reads(records)
        calls = construct_calls(records, candidates, matches)
        fragments = construct_stores(lifetime, stop, records, barriers, extents, reads)
        qualify_ownership(records, calls, fragments, extents)
        points = episodes_and_points(records, calls)
        observations = list(calls.values()) + [store_observation(f) for f in fragments] + points

        # R04-R05, R24-R25: closed fields and sorted sets; no raw or run projection.
        for item in observations:
            item['source_seqs'] = sorted(item['source_seqs'])
            item['notes'] = sorted(item['notes'])
        observations.sort(key=lambda item: item['id'])
        answer['lifetimes'].append({
            'pid': lifetime['pid'], 'lifetime_index': lifetime['lifetime_index'],
            'exit_stamp': lifetime['exit_stamp'], 'observations': observations,
        })
    # R26-R27: no repair of undetectable loss, initial coverage, or direct zero writes.
    return answer


def reconstruct_with_stream(stream):
    # R04, R25: integration callers retain the very same upstream object separately.
    return reconstruct(stream), stream


def json_output(result):
    # R05, R25: exact integer JSON tokens with sorted keys, no floating-point work.
    return json.dumps(result, sort_keys=True, separators=(',', ':'), allow_nan=False)


def numeric_filename(path):
    # TASK item 2: numeric filename order, independently of fixture labels.
    match = re.match(r'[0-9]+', path.name)
    if match is None:
        raise Ambiguous('"runs every scenario in numeric filename order": '
                        'a filename without an initial number could sort lexically '
                        'or be rejected; no numeric ordering is defined for it.')
    return int(match.group()), path.name


def main(argv=None):
    # R02, R25: delegate fixture expansion and validation to the unchanged upstream.
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--scenario')
    mode.add_argument('--all', metavar='DIRECTORY')
    args = parser.parse_args(argv)
    try:
        if args.scenario:
            _, upstream, _ = stream_validate.read_scenario(args.scenario)
            print(json_output(reconstruct(upstream)))
            return 0

        # TASK item 2: labels select output names only and never reconstruction.
        results = pathlib.Path('results')
        results.mkdir(exist_ok=True)
        count = 0
        for path in sorted(pathlib.Path(args.all).glob('*.json'), key=numeric_filename):
            fixture, upstream, _ = stream_validate.read_scenario(path)
            identifier = fixture.get('id') if isinstance(fixture, dict) else None
            if (type(identifier) is not str or not identifier
                    or pathlib.Path(identifier).name != identifier
                    or identifier in ('.', '..')):
                raise Ambiguous('"writes results/<id>.json": an id that is not '
                                'a filename could be rejected or encoded; neither '
                                'an encoding nor a rejection rule is specified.')
            result = reconstruct(upstream)
            (results / (identifier + '.json')).write_text(json_output(result) + '\n', encoding='utf-8')
            count += 1
        print('DONE', count)
        return 0
    except Ambiguous as error:
        print('AMBIGUOUS:', error)
        return 3


if __name__ == '__main__':
    sys.exit(main())
