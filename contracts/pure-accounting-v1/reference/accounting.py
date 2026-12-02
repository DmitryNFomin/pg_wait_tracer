#!/usr/bin/env python3
"""Naive reference evaluator for pure-accounting-v1 revision r2."""

import argparse
import json
import pathlib
import re
import sys

import stream_validate
import waits


# R05, R07, R11, R22: these sets have separate evidence and snapshot roles.
EVIDENCE = {1, 20, 22, 30, 31, 32, 50, 53, 54, 61, 62, 63, 66, 67, 68}
SPANS = {20, 22, 53, 54, 61, 62, 63, 66, 68}
SNAPSHOT_SPANS = {20, 22, 53, 54, 62, 63, 66}
SNAPSHOT_POINTS = {1, 30, 31, 32, 50, 67}
CAUSES = ('ownership_conflict', 'end_unobserved', 'start_unknown',
          'end_bounded', 'open_at_stop')
OTHER_CLASSES = ('unclassified_kernel_call', 'ownership_not_established',
                 'outside_wait', 'uncovered')
COMPONENTS = ('on_cpu_ns', 'run_queue_ns', 'asleep_ns')


class Ambiguous(Exception):
    """An undecided sentence must not silently become an implementation rule."""


def overlap(left, right):
    # R07, R08, R17, R24: strict overlap excludes empty and reversed intervals.
    return max(left[0], right[0]) < min(left[1], right[1])


def intersection_length(left, right):
    # R06, R16, R24: compare before subtracting; use mathematical integers.
    start, end = max(left[0], right[0]), min(left[1], right[1])
    return end - start if start < end else 0


def wake_evidence(stream):
    # R12: preserve absence and multiplicity, and inspect every positive count.
    values = [r['end'] for r in stream['run']['records'] if r['kind'] == 73]
    if not values:
        state, value, reason = 'absent', None, 'MISSING_WAKE_COUNTER'
    elif len(values) > 1:
        state, value, reason = 'multiple', None, 'MULTIPLE_WAKE_COUNTERS'
    else:
        value = values[0]
        state, reason = ('positive' if value > 0 else 'zero'), None
    return {'state': state, 'value': value,
            'rq_direction': ('downward_bias' if any(v > 0 for v in values)
                             else 'not_asserted'),
            'reason': reason}


def loss_interruption(observation, records):
    # R07, R20: the first sourced raw barrier ts is the disposition stamp.
    sources = observation['source_seqs']
    stamps = [r['ts'] for r in records
              if r['seq'] in sources and r['ts'] >= observation['observed_at']
              and (r['kind'] in (61, 68)
                   or (r['kind'] == 60 and r['val'] & 255 == 4))]
    return min(stamps)


def observation_support(observation, records, stop):
    # R07: preserve original supports, including points and empty diagnostics.
    kind, timing = observation['kind'], observation['timing_source']
    interrupted_at = None
    start = (observation['observed_at'] if timing in ('store_probe', 'point')
             else observation['start'])
    if kind == 'point' or 'stop_precedes_observation' in observation['notes']:
        end = start
    elif observation['end_status'] == 'observed':
        end = observation['end']
    elif observation['end_status'] == 'unobserved_bounded':
        end = observation['end_upper']
    elif observation['end_status'] == 'unknown_at_stop':
        end = stop
    else:
        interrupted_at = loss_interruption(observation, records)
        end = interrupted_at

    # R07: endpoint uncertainty, word uncertainty and ownership are independent.
    named = ((kind == 'completed_kernel_call' and observation['ownership'] == 'kernel')
             or (kind == 'store_wait' and observation['ownership'] == 'store'
                 and observation['duration_ns'] is not None))
    uncertain = ((timing == 'kernel_call'
                  and (kind in ('end_not_observed', 'open_at_stop')
                       or observation['ownership'] == 'unknown'))
                 or (timing == 'store_probe' and not named))
    causes = set()
    if ((timing == 'kernel_call' and observation['ownership'] == 'unknown')
            or (timing == 'store_probe' and 'store_call_overlap' in observation['notes'])):
        causes.add('ownership_conflict')
    if interrupted_at is not None:
        causes.add('end_unobserved')
    if timing == 'store_probe' and observation['start'] is None:
        causes.add('start_unknown')
    if observation['end_status'] == 'unobserved_bounded':
        causes.add('end_bounded')
    if observation['end_status'] == 'unknown_at_stop':
        causes.add('open_at_stop')
    cause = next((c for c in CAUSES if c in causes), None)
    word = observation['word'] if type(observation['word']) is int else None
    return {'interval': (start, end), 'uncertain': uncertain, 'cause': cause,
            'word': word, 'named': named,
            'unclassified': kind == 'unclassified_call' and observation['ownership'] == 'kernel',
            'observation': observation, 'interrupted_at': interrupted_at}


def loss_masks(records, boundary):
    # R08: original extents are also retained for completion attribution.
    extents = [r for r in records if r['kind'] in (61, 68)]
    masks = [(r['ts'], r['end']) for r in extents]
    for failure in records:
        if failure['kind'] != 60 or failure['val'] & 255 != 4:
            continue
        eligible = []
        for store in records:
            if store['kind'] != 1 or not failure['ts'] <= store['ts'] <= boundary:
                continue
            permitted = True
            for extent in extents:
                if extent['ts'] <= store['ts'] < extent['end']:
                    if extent['kind'] == 61 or not store['flags'] & 64:
                        permitted = False
            if permitted:
                eligible.append(store['ts'])
        masks.append((failure['ts'], min(eligible) if eligible else boundary))
    return masks


def snapshots(records, start, boundary):
    # R11, R13: only assigned snapshot roles; unequal pairs remain conflicting.
    result = {}

    def add(stamp, p, s):
        if start is not None and start <= stamp <= boundary:
            result.setdefault(stamp, set()).add((p, s))

    for record in records:
        kind = record['kind']
        if kind in SNAPSHOT_SPANS:
            add(record['ts'], record['pre0'], record['slp0'])
            add(record['end'], record['pre1'], record['slp1'])
        elif kind in SNAPSHOT_POINTS:
            add(record['ts'], record['pre0'], record['slp0'])
        elif kind == 68 and record['val'] in (1, 2):
            add(record['end'], record['pre0'], record['slp0'])
    return result


def arithmetic(left, right, length):
    # R13, R24: no arithmetic across missing/conflicting pairs or regressions.
    if len(left) != 1 or len(right) != 1:
        return set()
    p0, s0 = next(iter(left))
    p1, s1 = next(iter(right))
    if p1 < p0 or s1 < s0:
        return {'TOTAL_REGRESSION'}
    if (p1 - p0) + (s1 - s0) > length:
        return {'OFFCPU_EXCEEDS_SEGMENT'}
    return set()


def prepare_lifetime(lifetime, wait_lifetime, stop):
    # R05, R23: lifetime identity and evidence come directly from this lifetime.
    records, observations = lifetime['observations'], wait_lifetime['observations']
    exit_stamp = lifetime['exit_stamp']
    boundary = min(stop, exit_stamp) if exit_stamp is not None else stop
    end_kind = 'exit' if exit_stamp is not None and exit_stamp <= stop else 'stop'
    evidence = [r['ts'] for r in records if r['kind'] in EVIDENCE and r['ts'] <= boundary]
    start = min(evidence) if evidence else None
    supports = [observation_support(o, records, stop) for o in observations]
    masks = loss_masks(records, boundary)

    # R07, R22: use W provenance; only raw-only/raw-only conflicts are rechecked.
    raw_calls = [r for r in records if r['kind'] in (62, 63)]
    conflicting = set()
    qualifications = set()
    for observation in observations:
        if 'call_overlap' in observation['notes']:
            qualifications.add('CALL_OVERLAP')
        if 'store_call_overlap' in observation['notes']:
            qualifications.add('STORE_CALL_OVERLAP')
        if ((observation['timing_source'] == 'kernel_call'
             and 'call_overlap' in observation['notes'])
                or (observation['timing_source'] == 'store_probe'
                    and 'store_call_overlap' in observation['notes'])):
            for record in raw_calls:
                if record['seq'] in observation['source_seqs']:
                    conflicting.add(record['seq'])
    for i, record in enumerate(raw_calls):
        for other in raw_calls[i + 1:]:
            if overlap((record['ts'], record['end']), (other['ts'], other['end'])):
                conflicting.update((record['seq'], other['seq']))
                qualifications.add('CALL_OVERLAP')
    for record in raw_calls:
        # R07, R10: even nonconflicting raw supports supply segment boundaries.
        supports.append({'interval': (record['ts'], record['end']),
                         'uncertain': record['seq'] in conflicting,
                         'cause': 'ownership_conflict' if record['seq'] in conflicting else None,
                         'word': None, 'named': False, 'unclassified': False})

    # R07: unmatched exits use the preceding positive sequence, not a birth.
    sequenced = sorted((r for r in records if r['seq'] > 0), key=lambda r: r['seq'])
    for index, record in enumerate(sequenced):
        if record['kind'] != 67:
            continue
        previous = sequenced[index - 1] if index > 0 else None
        stamp = (previous['end'] if previous['kind'] in SPANS else previous['ts']) if previous else record['ts']
        supports.append({'interval': (stamp, record['ts']), 'uncertain': True,
                         'cause': 'start_unknown', 'word': None,
                         'named': False, 'unclassified': False})

    # R11, R13, R22: qualifications are computed once, before any query window.
    pairs = snapshots(records, start, boundary)
    stamps = sorted(pairs)
    if any(len(values) > 1 for values in pairs.values()):
        qualifications.add('SNAPSHOT_CONFLICT')
    for left, right in zip(stamps, stamps[1:]):
        qualifications.update(arithmetic(pairs[left], pairs[right], right - left))
    for record in records:
        if record['kind'] in EVIDENCE and record['ts'] > boundary:
            qualifications.add('EVIDENCE_AFTER_BOUNDARY')
        if record['kind'] in SPANS and record['end'] > boundary:
            qualifications.add('EVIDENCE_AFTER_BOUNDARY')
        if record['kind'] == 1 and not record['flags'] & 64:
            if any(r['kind'] == 68 and r['ts'] <= record['ts'] < r['end'] for r in records):
                qualifications.add('AFTER_STORE_DURING_ADDRESS_LOSS')

    # R10: retain every distinct boundary, even when adjacent classes agree.
    boundaries = set()
    if start is not None:
        boundaries.update((start, boundary))
        for support in supports:
            boundaries.update(t for t in support['interval'] if start <= t <= boundary)
        for mask in masks:
            boundaries.update(t for t in mask if start <= t <= boundary)
        for record in records:
            if record['kind'] in (61, 68) or (record['kind'] == 60 and record['val'] & 255 == 4):
                if start <= record['ts'] <= boundary:
                    boundaries.add(record['ts'])
        boundaries.update(pairs)
    boundaries = sorted(boundaries)
    segments = []
    for left, right in zip(boundaries, boundaries[1:]):
        # R09: the slow, direct precedence test for each elementary interval.
        interval = (left, right)
        covering = [s for s in supports if overlap(s['interval'], interval)]
        uncertain = [s for s in covering if s['uncertain']]
        cause, word = None, None
        if any(overlap(mask, interval) for mask in masks):
            category = 'uncovered'
        elif uncertain:
            category = 'ownership_not_established'
            cause = next(c for c in CAUSES if any(s['cause'] == c for s in uncertain))
            candidates = {s['word'] for s in uncertain}
            word = next(iter(candidates)) if len(candidates) == 1 else None
        elif any(s['named'] for s in covering):
            category = 'named_wait'
            word = next(s['word'] for s in covering if s['named'])
        elif any(s['unclassified'] for s in covering):
            category = 'unclassified_kernel_call'
        else:
            category = 'outside_wait'
        segments.append({'interval': interval, 'class': category, 'word': word, 'cause': cause})

    # R04, R23: numeric words and uncertainty keys are established run-wide.
    words = sorted({o['word'] for o in observations if type(o['word']) is int})
    keys = {(s['cause'], s['word']) for s in segments if s['class'] == 'ownership_not_established'}
    keys = sorted(keys, key=lambda key: (key[0], key[1] is not None,
                                        key[1] if key[1] is not None else 0))
    return {'pid': lifetime['pid'], 'lifetime_index': lifetime['lifetime_index'],
            'start': start, 'boundary': boundary, 'end_kind': end_kind,
            'segments': segments, 'pairs': pairs, 'words': words, 'keys': keys,
            'qualifications': sorted(qualifications), 'supports': supports,
            'masks': masks, 'stop': stop}


def scheduler(segments, pairs, wake, window):
    # R14-R16: each positive clipped contribution is split in full or withheld.
    length = split = 0
    sums = dict.fromkeys(COMPONENTS, 0)
    reasons = set()
    for segment in segments:
        left, right = segment['interval']
        clipped = intersection_length(segment['interval'], window)
        if clipped == 0:
            continue
        length += clipped
        failures = set()
        if segment['class'] == 'uncovered':
            failures.add('UNCOVERED')
        if segment['class'] == 'ownership_not_established':
            failures.add('OWNERSHIP_NOT_ESTABLISHED')
        before, after = pairs.get(left, set()), pairs.get(right, set())
        if not before or not after:
            failures.add('MISSING_SNAPSHOT')
        if len(before) > 1 or len(after) > 1:
            failures.add('SNAPSHOT_CONFLICT')
        failures.update(arithmetic(before, after, right - left))
        if wake['reason'] is not None:
            failures.add(wake['reason'])
        if wake['rq_direction'] == 'downward_bias':
            failures.add('MISSING_WAKE')
        if clipped < right - left:
            failures.add('WINDOW_CUT')
        if failures:
            reasons.update(failures)
        else:
            p0, s0 = next(iter(before))
            p1, s1 = next(iter(after))
            split += right - left
            sums['run_queue_ns'] += p1 - p0
            sums['asleep_ns'] += s1 - s0
            sums['on_cpu_ns'] += (right - left) - (p1 - p0) - (s1 - s0)

    # R15: empty sets have numeric zeros; withheld nonempty sets have nulls.
    measured = sums if split > 0 or length == 0 else dict.fromkeys(COMPONENTS)
    total = dict(measured) if split == length else dict.fromkeys(COMPONENTS)
    return length, {'basis': 'measured', 'split_ns': split,
                    'not_split_ns': length - split, 'measured': measured,
                    'total': total, 'reasons': sorted(reasons)}


def observation_counts(prepared, window):
    # R17-R21: decide completion attribution on original supports and masks.
    named = {word: {'basis': 'observed', 'completed_waits': 0, 'point_events': 0}
             for word in prepared['words']}
    observed = dict.fromkeys(('completed_waits', 'point_events', 'unclassified_calls',
                              'ends_not_observed', 'open_at_stop', 'unattributed_completions'), 0)

    def selected(stamp):
        # R21: counts at the envelope boundary are allowed, even with no time.
        return window[0] <= stamp < window[1] and stamp <= prepared['boundary']

    for support in prepared['supports']:
        if 'observation' not in support:
            continue
        observation = support['observation']
        kind = observation['kind']
        if kind in ('completed_kernel_call', 'store_wait') and observation['end_status'] == 'observed':
            attributable = (support['named']
                            and not any(overlap(support['interval'], mask) for mask in prepared['masks']))
            if selected(observation['end']):
                if attributable:
                    named[observation['word']]['completed_waits'] += 1
                else:
                    observed['unattributed_completions'] += 1
        elif kind == 'point':
            # R18: reconstructed points alone count, irrespective of loss.
            if selected(observation['observed_at']):
                named[observation['word']]['point_events'] += 1
        elif kind == 'unclassified_call':
            # R19: unknown-word calls use this category exclusively.
            if selected(observation['end']):
                observed['unclassified_calls'] += 1
        elif kind == 'open_at_stop':
            # R20: neither an observed return nor an additional unknown end.
            if selected(prepared['stop']):
                observed['open_at_stop'] += 1
        elif kind == 'end_not_observed' or observation['end_status'] == 'unobserved_bounded':
            if selected(observation['end_upper']):
                observed['ends_not_observed'] += 1
        elif support['interrupted_at'] is not None:
            if selected(support['interrupted_at']):
                observed['ends_not_observed'] += 1

    # R21: lifetime named counts are sums, never a second observation count.
    observed['completed_waits'] = sum(n['completed_waits'] for n in named.values())
    observed['point_events'] = sum(n['point_events'] for n in named.values())
    return named, {'basis': 'observed', 'observed': observed,
                   'population_totals': None, 'reason': 'POPULATION_NOT_CERTIFIED'}


def query_lifetime(prepared, wake, window):
    # R04, R15: rows and subrows use the same segment aggregation procedure.
    named, counts = observation_counts(prepared, window)
    classes = []
    row_keys = [('named_wait', word) for word in prepared['words']]
    row_keys.extend((category, None) for category in OTHER_CLASSES)
    for category, word in row_keys:
        segments = [s for s in prepared['segments']
                    if s['class'] == category and (category != 'named_wait' or s['word'] == word)]
        ns, figures = scheduler(segments, prepared['pairs'], wake, window)
        subrows = None
        if category == 'ownership_not_established':
            subrows = []
            for cause, candidate in prepared['keys']:
                children = [s for s in segments if (s['cause'], s['word']) == (cause, candidate)]
                child_ns, child_scheduler = scheduler(children, prepared['pairs'], wake, window)
                subrows.append({'cause': cause, 'word': candidate,
                                'ns': child_ns, 'scheduler': child_scheduler})
        classes.append({'class': category, 'word': word, 'ns': ns,
                        'scheduler': figures, 'counts': named[word] if category == 'named_wait' else None,
                        'subrows': subrows})

    # R05-R06, R16: exterior window coordinates never become occupation.
    start, boundary = prepared['start'], prepared['boundary']
    length = intersection_length((start, boundary), window) if start is not None else 0
    return {'pid': prepared['pid'], 'lifetime_index': prepared['lifetime_index'],
            'coverage': {'start_ns': start, 'end_ns': boundary, 'end_kind': prepared['end_kind'],
                         'window_ns': length, 'outside_envelope_ns': window[1] - window[0] - length,
                         'reason': 'NO_ACCOUNTING_EVIDENCE' if start is None else None},
            'qualifications': list(prepared['qualifications']), 'classes': classes, 'counts': counts}


def valid_window(window):
    # R03: integer JSON tokens only; booleans are deliberately excluded.
    return (type(window) is list and len(window) == 2
            and all(type(value) is int for value in window)
            and 0 <= window[0] < window[1] <= 18446744073709551615)


def evaluate(stream, wait_result, window, scenario, window_index):
    """Evaluate one query without modifying either upstream runtime object."""
    # R01, R03-R04: stream refusal precedes the window check and all accounting.
    answer = {'scenario': scenario, 'window_index': window_index,
              'status': 'OK', 'reason': None, 'missing_wake': None, 'lifetimes': []}
    if stream['status'] == 'INVALID':
        answer.update(status='INVALID_STREAM', reason=stream['reason'])
        return answer
    if not valid_window(window):
        answer.update(status='INVALID_WINDOW', reason='INVALID_WINDOW')
        return answer

    # R03, R05, R12, R23: prepare whole-lifetime evidence before window clipping.
    wake = wake_evidence(stream)
    stop = next(r['ts'] for r in stream['run']['records'] if r['kind'] == 78)
    wait_lifetimes = {(lt['pid'], lt['lifetime_index']): lt for lt in wait_result['lifetimes']}
    answer['missing_wake'] = wake
    for lifetime in sorted(stream['lifetimes'], key=lambda lt: (lt['pid'], lt['lifetime_index'])):
        wait_lifetime = wait_lifetimes[(lifetime['pid'], lifetime['lifetime_index'])]
        prepared = prepare_lifetime(lifetime, wait_lifetime, stop)
        answer['lifetimes'].append(query_lifetime(prepared, wake, window))
    return answer


def scenario_answers(path):
    # R02, R26: expand and validate only with the supplied upstream libraries.
    fixture, stream, _ = stream_validate.read_scenario(path)
    wait_result = waits.reconstruct(stream)
    answers = {str(index): evaluate(stream, wait_result, window, fixture['id'], index)
               for index, window in enumerate(fixture['windows'])}
    return fixture, answers


def json_output(result):
    # R04, R23-R24: sorted object keys, material array ordering, exact integers.
    return json.dumps(result, sort_keys=True, separators=(',', ':'), allow_nan=False)


def numeric_filename(path):
    # TASK item 2: numeric filename ordering does not use scenario labels.
    match = re.match(r'[0-9]+', path.name)
    if match is None:
        raise Ambiguous('"2. `python3 -B accounting.py --all scenarios` runs '
                        'every scenario in numeric filename order and writes '
                        'results/<id>.json.": '
                        'a filename without an initial number could sort lexically '
                        'or be rejected; no numeric ordering is defined for it.')
    return int(match.group()), path.name


def main(argv=None):
    # R02, R26 and TASK: each mode emits exactly the specified answer artifacts.
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--scenario')
    mode.add_argument('--all', metavar='DIRECTORY')
    args = parser.parse_args(argv)
    try:
        if args.scenario:
            _, answers = scenario_answers(args.scenario)
            print(json_output(answers))
            return 0
        results = pathlib.Path('results')
        results.mkdir(exist_ok=True)
        scenarios = evaluations = 0
        for path in sorted(pathlib.Path(args.all).glob('*.json'), key=numeric_filename):
            fixture, answers = scenario_answers(path)
            identifier = fixture['id']
            if (type(identifier) is not str or not identifier
                    or pathlib.Path(identifier).name != identifier or identifier in ('.', '..')):
                raise Ambiguous('"2. `python3 -B accounting.py --all scenarios` runs '
                                'every scenario in numeric filename order and writes '
                                'results/<id>.json.": an id that is not '
                                'a filename could be rejected or encoded; neither '
                                'an encoding nor a rejection rule is specified.')
            (results / (identifier + '.json')).write_text(json_output(answers) + '\n', encoding='utf-8')
            scenarios += 1
            evaluations += len(answers)
        print('DONE', scenarios, evaluations)
        return 0
    except (Ambiguous, stream_validate.Ambiguous, waits.Ambiguous) as error:
        print('AMBIGUOUS:', error)
        return 3


if __name__ == '__main__':
    sys.exit(main())
