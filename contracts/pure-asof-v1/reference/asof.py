#!/usr/bin/env python3
"""Plain pure-asof-v1 r4 evaluator. Only the four supplied libraries are used."""
import argparse
import collections
import copy
import json
import pathlib
import re
import sys

import stream_validate as S
import waits as W
import accounting as A
import checkpoint_reader as K

U64 = (1 << 64) - 1
STRUCTURAL = (*A.OTHER_CLASSES, 'pending')
SIX = ('completed_waits', 'point_events', 'unclassified_calls',
       'ends_not_observed', 'open_at_stop', 'unattributed_completions')
PAIR = SIX[:2]
COMPONENTS = A.COMPONENTS
SUCCESS = {'OK', 'FINISHED_OK'}


class HarnessError(Exception):
    pass


class Ambiguous(Exception):
    pass


def encoded(value):
    # R11, R15: exact integers, deterministic object keys, no non-JSON numbers.
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def identity(lifetime):
    # R05: copy S identities rather than deriving them from pid and stamps.
    return lifetime['pid'], lifetime['lifetime_index']


def intersect(a, b):
    # R09: compare before subtracting; mathematical integers throughout.
    return max(0, min(a[1], b[1]) - max(a[0], b[0]))


def horizon(lifetime):
    # R05: greatest positive sequence, never a diagnostic or synthetic stop.
    records = [r for r in lifetime['observations'] if r['seq'] > 0]
    return S.observation_stamp(max(records, key=lambda r: r['seq'])) if records else None


def synthetic(kind, stamp=0):
    # R04: these are expanded records, with every unassigned field zero.
    record = dict.fromkeys(S.FIELDS, 0)
    record.update(kind=kind, flags=16)
    if kind == 78:
        record.update(ts=stamp, end=stamp, pre1=stamp)
    return S.WIRE.pack(*(record[name] for name in S.FIELDS))


def fixture_snapshots(fixture):
    # R02: validate only the outer harness shape here; K owns container errors.
    required = {'id', 'description', 'container', 'snapshots', 'windows'}
    if (type(fixture) is not dict or not required <= fixture.keys()
            or fixture.keys() - required - {'source_disposition'}
            or type(fixture['id']) is not str or type(fixture['description']) is not str
            or type(fixture['snapshots']) is not list or not fixture['snapshots']
            or type(fixture['windows']) is not list or not fixture['windows']
            or fixture.get('source_disposition', 'unknown') not in ('live', 'closed', 'unknown')):
        raise HarnessError('Malformed outer fixture')
    counts = fixture['snapshots']
    if (any(type(n) is not int or n < 0 for n in counts)
            or any(a >= b for a, b in zip(counts, counts[1:]))):
        raise HarnessError('Malformed snapshot indices')
    container = fixture['container']
    if type(container) is dict and type(container.get('blocks')) is list:
        if counts[-1] > len(container['blocks']):
            raise HarnessError('Snapshot beyond original block count')
    try:
        # R02: original extents come from encoding before byte transformations.
        original = K.fixture_bytes({k: v for k, v in container.items()
                                    if k not in ('duplicate', 'corrupt', 'truncate')})
        transformed = K.fixture_bytes(container)
    except (K.Malformed, AttributeError, TypeError, ValueError, OverflowError):
        return [(None, K.initial_result('MALFORMED_FIXTURE')) for _ in counts]
    end = int.from_bytes(original[12:16], 'little')
    offsets = [end]
    while end < len(original):
        end += int.from_bytes(original[end:end + 4], 'little')
        offsets.append(end)
    return [(transformed[:min(offsets[n], len(transformed))], None) for n in counts]


def accepted(data, result):
    # R01-R03: inspect accepted bytes only, including semantic-fault frames.
    if data is None or result['stream'] is None:
        return None, [], [], None
    _, descriptor, frames = K.accepted_frames(data, result)
    records = []
    final = None
    history = dict(counters=K.loss_baselines(descriptor) + [p['skip'] for p in descriptor['programs']],
                   rings=[dict(target=r['producer'], reached=r['consumer']) for r in descriptor['rings']])
    writer_failed = False
    for frame in frames:
        if frame['kind'] == 1:
            for i in range(0, len(frame['payload']), 64):
                records.append(K.record(frame['payload'][i:i + 64], len(records), frame['b'] + 40 + i))
        elif frame['kind'] in (2, 3):
            # R03/R07: use K's unchanged writer predicate to distinguish semantic
            # faults even after an earlier persistent failure filled failure.
            cp = frame['cp']
            frame['semantic_reason'] = None
            if cp is None:
                frame['semantic_reason'] = 'CHECKPOINT_SCHEMA'
                continue
            reasons, classification = K.writer_reasons(descriptor, cp, history, writer_failed)
            if (not K.barrier_consistent(cp) or cp['class'] != classification
                    or frame['kind'] == 2 and reasons
                    or frame['kind'] == 3 and cp['reasons'] != reasons):
                frame['semantic_reason'] = 'CHECKPOINT_EVIDENCE'
                continue
            for i, value in enumerate(cp['loss'] + cp['skips']):
                if value is not None:
                    history['counters'][i] = value
            for old, current in zip(history['rings'], cp['rings']):
                for field in ('target', 'reached'):
                    if current[field] is not None:
                        old[field] = current[field]
            writer_failed |= cp['class'] == 2
        elif frame['kind'] == 4:
            payload = frame['payload']
            final = ({0: 'UNKNOWN', 1: 'OK', 2: 'ERROR'}[payload[0]],
                     int.from_bytes(payload[2:10], 'little') if payload[1] else None)
    return descriptor, frames, records, final


def make_model(raw, writer, records, process, checkpoint=None, cursor=None, oracle=False):
    # R04, R05, O6: S and W are authoritative; never invent a projection on refusal.
    stream = S.validate_bytes(raw, *writer)
    model = dict(raw=raw, writer=writer, stream=stream, records=records,
                 process=set(process), checkpoint=checkpoint, cursor=cursor,
                 prepared={}, waits=None, assignments={}, admission_reason=None)
    if stream['status'] != 'VALID':
        model['admission_reason'] = stream['reason']
        return model
    # R04: duplicated point pairs are an additional admission guard, never a
    # change to S's result or its reason precedence. Do not construct partial W/A.
    points = {1, 30, 31, 32, 50, 67}
    if any((r['kind'] in points or r['kind'] == 68 and r['val'] in (1, 2))
           and (r['pre0'] != r['pre1'] or r['slp0'] != r['slp1'])
           for lt in stream['lifetimes'] for r in lt['observations']):
        model['admission_reason'] = 'FIELD_COMBINATION'
        return model
    wait_result = W.reconstruct(stream)
    model['waits'] = wait_result
    model['stop'] = next(r['ts'] for r in stream['run']['records'] if r['kind'] == 78)
    model['wake'] = A.wake_evidence(stream)
    wait_map = {identity(lt): lt for lt in wait_result['lifetimes']}
    # R06: match global ordinals to actual S-assigned raw records, with multiplicity.
    assigned = collections.defaultdict(collections.deque)
    for lt in stream['lifetimes']:
        key = identity(lt)
        for r in lt['observations']:
            assigned[tuple(r[f] for f in S.FIELDS)].append(key)
        prepare = oracle_prepare if oracle else A.prepare_lifetime
        model['prepared'][key] = dict(base=prepare(lt, wait_map[key], model['stop']),
                                     raw=lt, waits=wait_map[key], h=horizon(lt))
    for ordinal in sorted(process):
        fields = records[ordinal]['fields']
        model['assignments'][ordinal] = assigned[tuple(fields[f] for f in S.FIELDS)].popleft()
    return model


def candidates(prepared, finished):
    # R08 O4/O6, A R17-R21: candidate categories and stamps precede window tests.
    result = []
    for support in prepared['supports']:
        if 'observation' not in support:
            continue
        o = support['observation']
        kind = o['kind']
        category = word = stamp = None
        if kind in ('completed_kernel_call', 'store_wait') and o['end_status'] == 'observed':
            owned = support['named'] and not any(A.overlap(support['interval'], mask)
                                                for mask in prepared['masks'])
            category = 'completed_waits' if owned else 'unattributed_completions'
            word = o['word'] if owned else None
            stamp = o['end']
        elif kind == 'point':
            category, word, stamp = 'point_events', o['word'], o['observed_at']
        elif kind == 'unclassified_call':
            category, stamp = 'unclassified_calls', o['end']
        elif kind == 'open_at_stop':
            if finished:
                category, stamp = 'open_at_stop', prepared['stop']
        elif kind == 'end_not_observed' or o['end_status'] == 'unobserved_bounded':
            category, stamp = 'ends_not_observed', o['end_upper']
        elif support['interrupted_at'] is not None:
            category, stamp = 'ends_not_observed', support['interrupted_at']
        if category is not None and stamp <= prepared['boundary']:
            result.append((o['id'], category, word, stamp))
    return result


def count_objects(entry, window, finished):
    # O4, O6, R12: named totals are sums of the very same named-row candidates.
    named = {w: {state: dict.fromkeys(PAIR, 0) for state in ('observed', 'final')}
             for w in entry['base']['words']}
    counts = dict(observed=dict.fromkeys(SIX, 0), final=dict.fromkeys(SIX, 0))
    for _, category, word, stamp in candidates(entry['base'], finished):
        if not window[0] <= stamp < window[1]:
            continue
        states = ['observed']
        if finished or entry['raw']['exit_stamp'] is not None or entry['h'] is not None and stamp < entry['h']:
            states.append('final')
        for state in states:
            if category in PAIR:
                named[word][state][category] += 1
            else:
                counts[state][category] += 1
    for state in ('observed', 'final'):
        for category in PAIR:
            counts[state][category] = sum(v[state][category] for v in named.values())
    return named, counts


def project_observation(o, h, finished, closed=False):
    # R08 O3/O6, R10-R11: endpoint finality is independent of occupation.
    def fact(value, final):
        return dict(value=value, state=('UNAVAILABLE' if value is None else
                                       'FINAL' if final else 'PENDING'))
    result = {k: o[k] for k in ('id', 'kind', 'word_status', 'timing_source',
                                'ownership', 'call_family', 'syscall', 'end_status')}
    result.update(word=o['word'] if type(o['word']) is int else None,
                  observed_at_ns=o['observed_at'])
    for field in ('start', 'end', 'end_upper'):
        value = o[field]
        result[field] = fact(value, finished or closed or value is not None and h is not None and value < h)
    duration_final = (finished or closed or h is not None and o['start'] is not None
                      and o['end'] is not None and o['start'] < h and o['end'] < h)
    result['duration'] = fact(o['duration_ns'], duration_final)
    notes = list(o['notes'])
    if not finished and o['kind'] == 'open_at_stop':
        result.update(kind='pending_at_checkpoint', end_status='unknown_at_checkpoint')
        notes = [n for n in notes if n != 'may_still_be_open']
    result['annotation'] = dict(episode=o['episode'], source_seqs=list(o['source_seqs']), notes=notes)
    labels = []
    if not finished and not closed:
        labels.append('ANNOTATION_PENDING')
    if result['kind'] == 'pending_at_checkpoint':
        labels.append('PENDING_AT_CHECKPOINT')
    if result['kind'] == 'open_at_stop':
        labels.append('OPEN_AT_STOP_END_UNKNOWN')
    if o['timing_source'] == 'store_probe' and o['start'] is None:
        labels.append('START_NOT_OBSERVED')
    if result['word'] is None:
        labels.append('WORD_UNKNOWN')
    result['labels'] = sorted(labels)
    return result


def restoration_key(key, segment):
    # O6: matching requires the same S identity, whole boundaries, class and word.
    return (*key, segment['start_ns'], segment['end_ns'], segment['class'], segment['word'])


def preserved_triple(source, actual, token, triple, oracle=False):
    # R06, R08 O6: establish preservation from actual identity, boundaries and
    # unique endpoint pairs, independently of run-wide missing-wake evidence.
    key = token[:2]
    start, end, category, word = token[2:]
    entry = actual['prepared'].get(key)
    if entry is None or any(actual['assignments'].get(i) != key
                            for i, old_key in source['assignments'].items() if old_key == key):
        return False
    if not any(s['interval'] == (start, end) and s['class'] == category and s['word'] == word
               for s in entry['base']['segments']):
        return False
    before = entry['base']['pairs'].get(start, set())
    after = entry['base']['pairs'].get(end, set())
    arithmetic = oracle_arithmetic if oracle else A.arithmetic
    if len(before) != 1 or len(after) != 1 or arithmetic(before, after, end - start):
        return False
    p0, s0 = next(iter(before))
    p1, s1 = next(iter(after))
    return triple == dict(on_cpu_ns=end - start - (p1 - p0) - (s1 - s0),
                          run_queue_ns=p1 - p0, asleep_ns=s1 - s0)


def cells(entry, model, window, finished, restored=None, latch_stopped=False):
    # R05, R08 O1: refine A boundaries without inventing endpoint snapshots.
    base, h = entry['base'], entry['h']
    closed = entry['raw']['exit_stamp'] is not None
    opens = [s for s in base['supports'] if 'observation' in s
             and s['observation']['timing_source'] == 'store_probe'
             and s['observation']['end_status'] == 'unknown_at_stop']
    output = []
    key = identity(entry['raw'])
    for segment in base['segments']:
        left, right = segment['interval']
        cuts = {left, right}
        if not finished:
            if h is not None and left < h < right:
                cuts.add(h)
            for support in opens:
                cuts.update(t for t in (support['observation']['observed_at'], base['boundary'])
                            if left < t < right)
        cuts = sorted(cuts)
        for start, end in zip(cuts, cuts[1:]):
            clipped_start, clipped_end = max(start, window[0]), min(end, window[1])
            if clipped_start >= clipped_end:
                continue
            category, word, cause = segment['class'], segment['word'], segment['cause']
            if not finished and category != 'uncovered':
                covering = [s for s in opens if s['observation']['observed_at'] <= start
                            and end <= base['boundary']]
                if covering:
                    words = {s['word'] for s in covering}
                    category, word, cause = 'pending', next(iter(words)) if len(words) == 1 else None, 'OPEN_STORE_FRAGMENT'
                elif not closed and (h is None or start >= h):
                    category, word, cause = 'pending', None, 'NO_RECORD_SINCE_H'
            final = finished or closed or category != 'pending' and h is not None and end <= h
            cell = dict(start_ns=start, end_ns=end,
                        clipped_start_ns=clipped_start, clipped_end_ns=clipped_end,
                        **{'class': category}, word=word, cause=cause, final=bool(final),
                        split=None, split_reasons=[])
            # R08 O2/O6: fixed A accumulates reasons at BOTH endpoints, including
            # a conflicting start with a missing end. Query edges are not evidence.
            candidate = dict(segment, interval=(start, end))
            _, figures = A.scheduler([candidate], base['pairs'], model['wake'], window)
            reasons = set(figures['reasons'])
            if not finished:
                if category == 'pending':
                    reasons.add('ASOF_PENDING')
                if not closed and (h is None or end >= h):
                    reasons.add('ASOF_HORIZON')
                if model['cursor'] is None or end >= model['cursor']:
                    reasons.add('ASOF_SPLIT_NOT_CHECKED')
            else:
                # R08 O6: certify complete evidence segments before clipping.
                certified = (restored or {}).get(restoration_key(key, cell))
                if certified is not None:
                    reasons = set() if clipped_start == start and clipped_end == end else {'WINDOW_CUT'}
                    if not reasons:
                        cell['split'] = dict(certified)
                elif latch_stopped:
                    reasons.add('ASOF_SPLIT_NOT_CHECKED')
            if not reasons and cell['split'] is None:
                cell['split'] = dict(figures['total'])
            cell['split_reasons'] = sorted(reasons)
            output.append(cell)
    return sorted(output, key=lambda s: (s['start_ns'], s['end_ns']))


def scheduler_sum(segments):
    # R12, A R15: aggregate the union; never add nullable child totals.
    ns = sum(s['clipped_end_ns'] - s['clipped_start_ns'] for s in segments)
    split_ns = sum(s['clipped_end_ns'] - s['clipped_start_ns'] for s in segments if s['split'] is not None)
    sums = {c: sum(s['split'][c] for s in segments if s['split'] is not None) for c in COMPONENTS}
    measured = sums if ns == 0 or split_ns else dict.fromkeys(COMPONENTS)
    return dict(split_ns=split_ns, not_split_ns=ns - split_ns,
                measured=measured, total=dict(measured) if ns == split_ns else dict.fromkeys(COMPONENTS),
                reasons=sorted({r for s in segments for r in s['split_reasons']}))


def rows(words, segments, named):
    # R12: fixed structural rows, numeric words (including zero-time words).
    result = []
    for category, word in [('named_wait', w) for w in words] + [(c, None) for c in STRUCTURAL]:
        selected = [s for s in segments if s['class'] == category
                    and (category != 'named_wait' or s['word'] == word)]
        result.append(dict(**{'class': category}, word=word,
                           ns=sum(s['clipped_end_ns'] - s['clipped_start_ns'] for s in selected),
                           final_ns=sum(s['clipped_end_ns'] - s['clipped_start_ns'] for s in selected if s['final']),
                           scheduler=scheduler_sum(selected),
                           counts=copy.deepcopy(named[word]) if category == 'named_wait' else None))
    return result


def project(model, window, scenario, window_index, restored=None, latch_stopped=False):
    # R03, R08, R11: call the unmodified A evaluator before applying overrides.
    finished = model['checkpoint'] is None
    upstream = A.evaluate(model['stream'], model['waits'], window, scenario, window_index)
    assert upstream['status'] == 'OK'
    upstream_map = {identity(lt): lt for lt in upstream['lifetimes']}
    lifetimes, all_segments = [], []
    total_named = {}
    total_counts = dict(observed=dict.fromkeys(SIX, 0), final=dict.fromkeys(SIX, 0))
    for key, entry in sorted(model['prepared'].items()):
        segments = cells(entry, model, window, finished, restored, latch_stopped)
        named, counts = count_objects(entry, window, finished)
        coverage = copy.deepcopy(upstream_map[key]['coverage'])
        if not finished and coverage['end_kind'] == 'stop':
            coverage['end_kind'] = 'checkpoint'
        lifetime = dict(pid=key[0], lifetime_index=key[1], coverage=coverage,
                        labels=sorted({s['cause'] for s in segments if s['class'] == 'pending'}),
                        rows=rows(entry['base']['words'], segments, named), segments=segments,
                        counts=counts)
        lifetimes.append(lifetime)
        all_segments.extend(segments)
        for word, value in named.items():
            target = total_named.setdefault(word, {state: dict.fromkeys(PAIR, 0) for state in ('observed', 'final')})
            for state in target:
                for field in PAIR:
                    target[state][field] += value[state][field]
        for state in ('observed', 'final'):
            for field in SIX:
                total_counts[state][field] += counts[state][field]
    # O5, R12: window coordinates and outside-envelope amounts are not summed.
    totals = dict(state='FINISHED_RECORDED' if finished else 'SO_FAR',
                  rows=rows(sorted(total_named), all_segments, total_named), counts=total_counts)
    return lifetimes, totals


def observation_lifetimes(model):
    # R05, R08 O3/O6, R11: annotations close once per lifetime, independently of queries.
    finished = model['checkpoint'] is None
    return [dict(pid=key[0], lifetime_index=key[1], horizon_ns=entry['h'],
                 exit_ns=entry['raw']['exit_stamp'], qualifications=list(entry['base']['qualifications']),
                 annotation_state='FINAL' if finished or entry['raw']['exit_stamp'] is not None else 'PENDING',
                 observations=[project_observation(o, entry['h'], finished, entry['raw']['exit_stamp'] is not None)
                               for o in entry['waits']['observations']])
            for key, entry in sorted(model['prepared'].items())]


def preservation(previous, current):
    # R06: finite, window-independent preservation on the union of boundaries.
    if any(previous['assignments'][i] != current['assignments'][i]
           for i in previous['assignments'].keys() & current['assignments'].keys()):
        return False
    before = project(previous, [0, U64], '', 0)[0]
    after = project(current, [0, U64], '', 0)[0]
    new_map = {identity(lt): lt for lt in after}
    old_observations = {identity(lt): lt for lt in observation_lifetimes(previous)}
    new_observations = {identity(lt): lt for lt in observation_lifetimes(current)}
    for old in before:
        key = identity(old)
        new = new_map.get(key)
        if new is None:
            return False
        for segment in old['segments']:
            if not segment['final']:
                continue
            matching = [s for s in new['segments']
                        if intersect((s['start_ns'], s['end_ns']), (segment['start_ns'], segment['end_ns']))]
            if sum(intersect((s['start_ns'], s['end_ns']), (segment['start_ns'], segment['end_ns']))
                   for s in matching) != segment['end_ns'] - segment['start_ns']:
                return False
            if any(s['class'] != segment['class'] or segment['class'] == 'named_wait'
                   and s['word'] != segment['word'] for s in matching):
                return False
        observations = {o['id']: o for o in new_observations[key]['observations']}
        for o in old_observations[key]['observations']:
            for field in ('start', 'end', 'end_upper', 'duration'):
                if o[field]['state'] == 'FINAL':
                    if o['id'] not in observations or observations[o['id']][field]['value'] != o[field]['value']:
                        return False
            if old_observations[key]['annotation_state'] == 'FINAL':
                if o['id'] not in observations or observations[o['id']]['annotation'] != o['annotation']:
                    return False
        old_entry, new_entry = previous['prepared'][key], current['prepared'][key]
        old_counts = {c for c in candidates(old_entry['base'], False)
                      if old_entry['raw']['exit_stamp'] is not None or old_entry['h'] is not None and c[3] < old_entry['h']}
        if not old_counts <= set(candidates(new_entry['base'], current['checkpoint'] is None)):
            return False
        # Published scheduler segments retain full base boundaries and triples.
        for s in old['segments']:
            if s['split'] is not None:
                # For actual finish, positive/missing wake evidence may be
                # restored by O6; compare the underlying endpoint arithmetic.
                token = (s['start_ns'], s['end_ns'], s['class'], s['word'])
                matching = [b for b in new_entry['base']['segments']
                            if (*b['interval'], b['class'], b['word']) == token]
                if not matching:
                    return False
                _, candidate = A.scheduler(matching, new_entry['base']['pairs'],
                                           dict(reason=None, rq_direction='not_asserted'), [0, U64])
                if candidate['total'] != s['split']:
                    return False
    return True


def retrospective(previous, current):
    # R06: the two direct tests supply ordinals; preservation independently establishes failure.
    new_ids = current['assignments']
    added = sorted(current['process'] - previous['process'])
    failures = []
    for ordinal in added:
        key = new_ids[ordinal]
        if key not in previous['prepared']:
            continue
        old = previous['prepared'][key]
        h = old['h']
        if h is None:
            continue
        r = current['records'][ordinal]['fields']
        exception = (r['kind'] == 61 and any(o['kind'] == 60 and o['val'] & 255 == 4
                                              and o['ts'] == r['ts'] for o in old['raw']['observations']))
        if r['ts'] < h and not exception:
            failures.append(ordinal)
        # R06, A R11: compare newly supplied pairs, including two new pairs.
        supplied = A.snapshots([r], h, h).get(h, set())
        existing = A.snapshots(old['raw']['observations'], h, h).get(h, set())
        if existing and not supplied <= existing:
            failures.append(ordinal)
    # R06: always perform preservation; its failure supplies no ordinal.
    preservation_failed = not preservation(previous, current)
    if not failures and not preservation_failed:
        return None
    # R06: preservation-only failure has a null witness, even with newly selected process records.
    return dict(reason='RETROACTIVE_EVIDENCE', witness_record=min(failures, default=None))


class Snapshot:
    def __init__(self, data, malformed=None, oracle=False):
        # R03: byte facts, surviving K history, derived cuts, then R06 history.
        self.data = data
        self.k = malformed if malformed is not None else K.read_bytes(data)
        self.descriptor, self.frames, self.records, self.final = accepted(data, self.k)
        self.clean = [f for f in self.frames if f['kind'] == 2]
        self.terminal = any(r['fields']['kind'] == 78 and K.locally_valid(r['raw']) for r in self.records)
        self.models = {}
        self.ineligible = None
        self.retro = None
        self.restored = {}
        self.restoration_sources = {}
        self.cursor = None
        self.last = None
        self.oracle = oracle
        last_k = self.k['last_clean']['checkpoint'] if self.k['last_clean'] else 0
        for frame in self.clean:
            ordinal = frame['ordinal']
            if ordinal > last_k:
                continue
            # R04/R07: K on this historical prefix reconstructs its exact cut
            # and cursor; final-prefix invalidations have already bounded last_k.
            historical = K.read_bytes(data[:frame['end']])
            cp = frame['cp']
            process, run = K.selected_records(self.records, frame['b'], cp['W'])
            chosen = sorted(set(process + run))
            raw = b''.join(self.records[i]['raw'] for i in chosen if self.records[i]['fields']['kind'] != 73)
            raw += synthetic(73) + synthetic(78, cp['W'])
            model = make_model(raw, ('OK', 0), self.records, process, ordinal,
                               historical['split_checked_through'], oracle)
            model['boundary'] = cp['W']
            self.models[ordinal] = model
            if self.ineligible is not None or self.retro is not None:
                continue
            if model['admission_reason'] is not None:
                self.ineligible = dict(checkpoint=ordinal, reason=model['admission_reason'])
                continue
            if self.last is not None:
                failure = retrospective(self.last, model)
                if failure:
                    self.retro = dict(checkpoint=ordinal, **failure)
                    continue
            self.last = model
            self.cursor = model['cursor']
            # O6: cache publication candidates only inside this immutable call.
            for lt in project(model, [0, U64], '', 0)[0]:
                for s in lt['segments']:
                    if s['split'] is not None:
                        token = restoration_key(identity(lt), s)
                        self.restoration_sources.setdefault(token, []).append((model, dict(s['split'])))
        raw = b''.join(r['raw'] for r in self.records)
        process = [r['ordinal'] for r in self.records if r['fields']['kind'] in S.PROCESS]
        self.finished = make_model(raw, self.final or ('UNKNOWN', None), self.records, process, oracle=oracle)
        if self.finished['admission_reason'] is None and self.last is not None and self.retro is None:
            failure = retrospective(self.last, self.finished)
            if failure:
                self.retro = dict(checkpoint=None, **failure)
        # R08 O6: an earlier retrospective stop does not suppress these individual
        # comparisons. Never copy a triple over missing/conflicting actual pairs.
        if self.finished['admission_reason'] is None:
            for token, sources in self.restoration_sources.items():
                for source, triple in sources:
                    if preserved_triple(source, self.finished, token, triple, oracle):
                        self.restored[token] = triple
                        break
        # R07/O6: K's cursor is historical; independently determine final latch.
        self.latch_stopped = False
        if self.descriptor is not None:
            baseline = [c['counters'][2] for c in self.descriptor['cpus']]
            self.latch_stopped = any(v is None for v in baseline)
            for frame in self.frames:
                if frame['kind'] == 1:
                    self.latch_stopped |= any(r['position'] >= frame['b'] and r['position'] < frame['end']
                                              and r['fields']['kind'] == 73 and r['fields']['end'] > 0
                                              and K.locally_valid(r['raw']) for r in self.records)
                elif frame['kind'] in (2, 3) and frame['cp'] is not None:
                    # Only semantically valid attempts update the latch.
                    if frame['semantic_reason'] is None:
                        self.latch_stopped |= any(v is None or v != b for v, b in zip(frame['cp']['missing_wake'], baseline))
        # R06: earliest affected checkpoint, K wins ties; final tail sorts last.
        certificate = self.k['certificate']
        kcp = None
        if certificate['reason'] is not None:
            if certificate['invalidated_checkpoints']:
                kcp = min(certificate['invalidated_checkpoints'])
            if certificate['reason'] in ('CHECKPOINT_SCHEMA', 'CHECKPOINT_EVIDENCE'):
                kcp = min(f['ordinal'] for f in self.frames
                          if f.get('semantic_reason') == certificate['reason'])
        self.diagnostic = None
        if certificate['reason'] is not None:
            self.diagnostic = dict(checkpoint=kcp, reason=certificate['reason'],
                                   witness_record=certificate['witness_record'])
        if self.retro is not None:
            rank = lambda n: U64 + 1 if n is None else n
            if self.diagnostic is None or rank(self.retro['checkpoint']) < rank(kcp):
                self.diagnostic = self.retro

    def selectors(self):
        # R02: all physical CLEAN claims, finished if terminal OR FINAL, else null.
        result = [f['ordinal'] for f in self.clean]
        if self.terminal or self.final is not None:
            result.append('finished')
        return result or [None]

    def status(self, selector, window_index=None, window=None):
        # R03: this ordered decision also serves window-independent current resolution.
        if selector is None:
            return 'NO_CHECKPOINT', 'NO_USABLE_CHECKPOINT', None
        if selector != 'finished':
            if selector in self.k['certificate']['invalidated_checkpoints']:
                return 'CERTIFICATE_INVALID', self.k['certificate']['reason'], self.k_invalid_checkpoint()
            if self.retro is not None and self.retro['checkpoint'] is not None and selector >= self.retro['checkpoint']:
                return 'CERTIFICATE_INVALID', 'RETROACTIVE_EVIDENCE', self.retro['checkpoint']
            if self.ineligible is not None and selector >= self.ineligible['checkpoint']:
                return 'ASOF_INELIGIBLE', self.ineligible['reason'], self.ineligible['checkpoint']
            if selector not in self.models:
                raise HarnessError('Selector is outside the runtime domain')
        else:
            if self.finished['admission_reason'] is not None:
                return 'FINISHED_INVALID', self.finished['admission_reason'], None
            # R03: accepted actual finish remains successful with any combined
            # K/R06 diagnostic; O7 exposes the historical contradiction as warning.
        if window_index is not None and not A.valid_window(window):
            return 'INVALID_WINDOW', 'INVALID_WINDOW', None
        return ('FINISHED_OK' if selector == 'finished' else 'OK'), None, None

    def current(self):
        # R01: resolve without a query; the actual finished result has priority.
        if self.status('finished')[0] == 'FINISHED_OK':
            return 'finished'
        return next((f['ordinal'] for f in reversed(self.clean)
                     if self.status(f['ordinal'])[0] == 'OK'), None)

    def answer(self, fixture, snapshot_index, selector, window_index=None):
        # R01-R03, R11: O and Q have separate closed shapes and refusal matrices.
        if selector == 'current':
            selector = self.current()
        token = 'null' if selector is None else str(selector)
        observation_key = f'{snapshot_index}/{token}'
        window = fixture['windows'][window_index] if window_index is not None else None
        status, reason, refusal = self.status(selector, window_index, window)
        out = dict(key=observation_key, scenario=fixture['id'], snapshot_index=snapshot_index,
                   checkpoint=selector, status=status, reason=reason, refusal_checkpoint=refusal,
                   boundary_ns=None, split_checked_ns=None, labels=[], lifetimes=[])
        model = None
        if status in SUCCESS:
            model = self.finished if selector == 'finished' else self.models[selector]
            out['boundary_ns'] = model['stop'] if selector == 'finished' else model['boundary']
            out['split_checked_ns'] = self.cursor if selector == 'finished' else model['cursor']
        if window_index is not None:
            # R02, R09, R10: Q projects original windows, coordinate lengths and figures only.
            out.update(key=f'{observation_key}/{window_index}', observation_key=observation_key,
                       window_index=window_index, window=copy.deepcopy(window),
                       checked_window_ns=None, unchecked_window_ns=None, totals=None)
            if status in SUCCESS:
                out['checked_window_ns'] = max(0, min(window[1], out['boundary_ns']) - window[0])
                out['unchecked_window_ns'] = window[1] - window[0] - out['checked_window_ns']
                out['lifetimes'], out['totals'] = project(model, window, fixture['id'], window_index,
                    self.restored, any(f['kind'] in (2, 3) for f in self.frames) and self.latch_stopped)
                if out['unchecked_window_ns']:
                    out['labels'] = ['UNCHECKED_WINDOW']
                if status == 'FINISHED_OK' and self.diagnostic is not None:
                    out['labels'] = sorted(out['labels'] + ['LIVE_CHECKPOINT_CONTRADICTED'])
            return out
        # R11: actual evidence and combined diagnostics exist even on O refusals.
        failure, streak = self.k['failure'], self.k['not_completed']
        diagnostic, stream = self.diagnostic, self.k['stream']
        disposition = fixture.get('source_disposition', 'unknown')
        out.update(current_checkpoint=self.current(), source_disposition=disposition,
                   terminal_present=self.terminal, final_writer_evidence_present=self.final is not None,
                   stream_status=stream['status'] if stream else None,
                   stream_reason=stream['reason'] if stream else None, scan_stop=self.k['prefix']['stop'],
                   certificate_reason=diagnostic['reason'] if diagnostic else None,
                   certificate_checkpoint=diagnostic['checkpoint'] if diagnostic else None,
                   witness_record=diagnostic['witness_record'] if diagnostic else None,
                   failure_checkpoint=failure['checkpoint'] if failure else None,
                   failure_reasons=list(failure['reasons']) if failure else [], incomplete_count=streak['count'],
                   incomplete_since_ns=streak['since'], incomplete_reason=streak['reason'])
        if status in SUCCESS:
            out['lifetimes'] = observation_lifetimes(model)
        # R08 O7, R10: FINAL precedence, persistent checking label, cursor-relative split label.
        labels = set()
        if self.final is not None:
            labels.add('RECORDING_COMPLETE' if stream and stream['status'] == 'VALID' else 'RECORDING_FAILED')
        elif self.terminal:
            labels.add('FINAL_WRITER_EVIDENCE_NOT_PRESENT')
        else:
            labels.add({'live': 'PENDING_TAIL', 'closed': 'ENDED_WITHOUT_TERMINAL',
                        'unknown': 'TERMINAL_EVIDENCE_NOT_PRESENT'}[disposition])
        if self.k['last_clean'] is None:
            labels.add('NO_CHECKPOINT')
        if diagnostic is not None:
            labels.add('CHECKPOINT_EVIDENCE_INVALID')
            if status == 'FINISHED_OK':
                labels.add('LIVE_CHECKPOINT_CONTRADICTED')
                out['live_checkpoint_warning'] = self.warning()
        if status == 'ASOF_INELIGIBLE':
            labels.add('ASOF_INELIGIBLE')
        if streak['count']:
            labels.add('CHECKS_NOT_COMPLETING')
        if failure is not None:
            labels.add('CHECKING_ENDED')
        if set(out['failure_reasons']) & {'RECORD_LOSS', 'ADMISSION_REFUSED', 'STORE_SITE_MISSING',
                                         'POINTER_COVERAGE_UNKNOWN', 'POINTER_ZERO_GUARD',
                                         'POINTER_TRACKING_FAILED', 'PROGRAM_SKIPPED'}:
            labels.add('DATA_LOST')
        if status == 'OK':
            labels.update(('CHECKED', 'SO_FAR'))
            if out['split_checked_ns'] is None or out['split_checked_ns'] < out['boundary_ns']:
                labels.add('SPLIT_NOT_CHECKED')
        out['labels'] = sorted(labels)
        return out

    def warning(self):
        # R08 O7, R11: physical responsible attempt; a final-tail-only stop
        # instead identifies the last trusted comparison checkpoint.
        ordinal = self.diagnostic['checkpoint']
        if ordinal is None:
            ordinal = self.last['checkpoint']
        frame = next(f for f in self.frames if f.get('ordinal') == ordinal)
        if frame['cp'] is not None:
            stamp, state = frame['cp']['W'], 'VALIDATED'
        elif len(frame['payload']) >= 16:
            stamp, state = int.from_bytes(frame['payload'][8:16], 'little'), 'UNTRUSTED'
        else:
            stamp, state = None, 'UNAVAILABLE'
        return dict(checkpoint=ordinal, W_ns=stamp, W_state=state,
                    reason=self.diagnostic['reason'])

    def k_invalid_checkpoint(self):
        # R03/R06: FAILED semantic faults may precede the first invalid CLEAN.
        cert = self.k['certificate']
        if cert['reason'] in ('CHECKPOINT_SCHEMA', 'CHECKPOINT_EVIDENCE'):
            return min(f['ordinal'] for f in self.frames if f.get('semantic_reason') == cert['reason'])
        possible = list(cert['invalidated_checkpoints'])
        return min(possible) if possible else None


def evaluate_fixture(fixture, oracle=False):
    # R02/R12: physical ordinals survive, snapshot and window indices start at zero.
    answers, contexts = {}, []
    for si, (data, malformed) in enumerate(fixture_snapshots(fixture)):
        context = Snapshot(data, malformed, oracle)
        contexts.append(context)
        for selector in context.selectors():
            observation = context.answer(fixture, si, selector)
            answers[observation['key']] = observation
            for wi in range(len(fixture['windows'])):
                figure = context.answer(fixture, si, selector, wi)
                answers[figure['key']] = figure
    return answers, contexts


def oracle_prepare(lifetime, wait_lifetime, stop):
    # R13, A R05-R11/R22: a contract-only reconstruction, independent of A.prepare.
    raw, observations = lifetime['observations'], wait_lifetime['observations']
    boundary = min(stop, lifetime['exit_stamp']) if lifetime['exit_stamp'] is not None else stop
    evidence = [r['ts'] for r in raw if r['kind'] in A.EVIDENCE and r['ts'] <= boundary]
    start = min(evidence) if evidence else None
    masks = [(r['ts'], r['end']) for r in raw if r['kind'] in (61, 68)]
    for r in raw:
        if r['kind'] == 60 and r['val'] & 255 == 4:
            stores = [s['ts'] for s in raw if s['kind'] == 1 and r['ts'] <= s['ts'] <= boundary
                      and not any(e['kind'] in (61, 68) and e['ts'] <= s['ts'] < e['end']
                                  and (e['kind'] == 61 or not s['flags'] & 64) for e in raw)]
            masks.append((r['ts'], min(stores) if stores else boundary))
    supports = []
    qualifications = set()
    for o in observations:
        begin = o['observed_at'] if o['timing_source'] != 'kernel_call' else o['start']
        interruption = None
        if o['kind'] == 'point' or 'stop_precedes_observation' in o['notes']:
            end = begin
        elif o['end_status'] == 'observed':
            end = o['end']
        elif o['end_status'] == 'unobserved_bounded':
            end = o['end_upper']
        elif o['end_status'] == 'unknown_at_stop':
            end = stop
        else:
            interruption = min(r['ts'] for r in raw if r['seq'] in o['source_seqs']
                               and r['ts'] >= begin and (r['kind'] in (61, 68)
                               or r['kind'] == 60 and r['val'] & 255 == 4))
            end = interruption
        named = (o['kind'] == 'completed_kernel_call' and o['ownership'] == 'kernel'
                 or o['kind'] == 'store_wait' and o['ownership'] == 'store' and o['duration_ns'] is not None)
        uncertain = (o['timing_source'] == 'kernel_call' and (o['kind'] in ('end_not_observed', 'open_at_stop')
                     or o['ownership'] == 'unknown') or o['timing_source'] == 'store_probe' and not named)
        causes = set()
        if o['timing_source'] == 'kernel_call' and o['ownership'] == 'unknown' or 'store_call_overlap' in o['notes']:
            causes.add('ownership_conflict')
        if interruption is not None:
            causes.add('end_unobserved')
        if o['timing_source'] == 'store_probe' and o['start'] is None:
            causes.add('start_unknown')
        if o['end_status'] == 'unobserved_bounded':
            causes.add('end_bounded')
        if o['end_status'] == 'unknown_at_stop':
            causes.add('open_at_stop')
        supports.append(dict(interval=(begin, end), uncertain=uncertain,
                             cause=next((c for c in A.CAUSES if c in causes), None),
                             word=o['word'] if type(o['word']) is int else None, named=named,
                             unclassified=o['kind'] == 'unclassified_call' and o['ownership'] == 'kernel',
                             observation=o, interrupted_at=interruption))
        if 'call_overlap' in o['notes']:
            qualifications.add('CALL_OVERLAP')
        if 'store_call_overlap' in o['notes']:
            qualifications.add('STORE_CALL_OVERLAP')
    raw_calls = [r for r in raw if r['kind'] in (62, 63)]
    for r in raw_calls:
        conflict = any(r['seq'] in o['source_seqs'] and (
            o['timing_source'] == 'kernel_call' and 'call_overlap' in o['notes']
            or o['timing_source'] == 'store_probe' and 'store_call_overlap' in o['notes']) for o in observations)
        if any(other is not r and max(r['ts'], other['ts']) < min(r['end'], other['end']) for other in raw_calls):
            qualifications.add('CALL_OVERLAP')
            conflict = True
        supports.append(dict(interval=(r['ts'], r['end']), uncertain=conflict,
                             cause='ownership_conflict' if conflict else None,
                             word=None, named=False, unclassified=False))
    sequenced = sorted((r for r in raw if r['seq']), key=lambda r: r['seq'])
    for i, r in enumerate(sequenced):
        if r['kind'] == 67:
            begin = S.observation_stamp(sequenced[i - 1]) if i else r['ts']
            supports.append(dict(interval=(begin, r['ts']), uncertain=True, cause='start_unknown',
                                 word=None, named=False, unclassified=False))
    pairs = {}
    def add(t, p, s):
        if start is not None and start <= t <= boundary:
            pairs.setdefault(t, set()).add((p, s))
    for r in raw:
        if r['kind'] in (20, 22, 53, 54, 62, 63, 66):
            add(r['ts'], r['pre0'], r['slp0'])
            add(r['end'], r['pre1'], r['slp1'])
        elif r['kind'] in (1, 30, 31, 32, 50, 67):
            add(r['ts'], r['pre0'], r['slp0'])
        elif r['kind'] == 68 and r['val'] in (1, 2):
            add(r['end'], r['pre0'], r['slp0'])
        if r['kind'] in A.EVIDENCE and r['ts'] > boundary or r['kind'] in S.SPANS and r['end'] > boundary:
            qualifications.add('EVIDENCE_AFTER_BOUNDARY')
        if r['kind'] == 1 and not r['flags'] & 64 and any(e['kind'] == 68 and e['ts'] <= r['ts'] < e['end'] for e in raw):
            qualifications.add('AFTER_STORE_DURING_ADDRESS_LOSS')
    if any(len(v) > 1 for v in pairs.values()):
        qualifications.add('SNAPSHOT_CONFLICT')
    stamps = sorted(pairs)
    for a, b in zip(stamps, stamps[1:]):
        qualifications.update(oracle_arithmetic(pairs[a], pairs[b], b - a))
    boundaries = set()
    if start is not None:
        boundaries.update((start, boundary))
        boundaries.update(t for support in supports for t in support['interval'] if start <= t <= boundary)
        boundaries.update(t for mask in masks for t in mask if start <= t <= boundary)
        boundaries.update(r['ts'] for r in raw if start <= r['ts'] <= boundary
                          and (r['kind'] in (61, 68) or r['kind'] == 60 and r['val'] & 255 == 4))
        boundaries.update(pairs)
    boundaries = sorted(boundaries)
    segments = []
    for a, b in zip(boundaries, boundaries[1:]):
        covered = [s for s in supports if max(a, s['interval'][0]) < min(b, s['interval'][1])]
        uncertain = [s for s in covered if s['uncertain']]
        word = cause = None
        if any(max(a, m[0]) < min(b, m[1]) for m in masks):
            category = 'uncovered'
        elif uncertain:
            category = 'ownership_not_established'
            cause = min((s['cause'] for s in uncertain), key=A.CAUSES.index)
            words = {s['word'] for s in uncertain}
            word = next(iter(words)) if len(words) == 1 else None
        elif any(s['named'] for s in covered):
            category = 'named_wait'
            word = next(s['word'] for s in covered if s['named'])
        elif any(s['unclassified'] for s in covered):
            category = 'unclassified_kernel_call'
        else:
            category = 'outside_wait'
        segments.append(dict(interval=(a, b), **{'class': category}, word=word, cause=cause))
    keys = {(s['cause'], s['word']) for s in segments if s['class'] == 'ownership_not_established'}
    return dict(pid=lifetime['pid'], lifetime_index=lifetime['lifetime_index'], start=start, boundary=boundary,
                end_kind='exit' if lifetime['exit_stamp'] is not None and lifetime['exit_stamp'] <= stop else 'stop',
                segments=segments, pairs=pairs, words=sorted({o['word'] for o in observations if type(o['word']) is int}),
                keys=sorted(keys, key=lambda x: (x[0], x[1] is not None, x[1] or 0)),
                qualifications=sorted(qualifications), supports=supports, masks=masks, stop=stop)


def oracle_arithmetic(before, after, duration):
    # R13, A R13: direct integer tests, independent of A.arithmetic.
    if len(before) != 1 or len(after) != 1:
        return set()
    p0, s0 = next(iter(before))
    p1, s1 = next(iter(after))
    if p1 < p0 or s1 < s0:
        return {'TOTAL_REGRESSION'}
    return {'OFFCPU_EXCEEDS_SEGMENT'} if p1 - p0 + s1 - s0 > duration else set()


def oracle_cells(entry, model, window, finished, restored, stopped):
    # R13, O1/O2/O6: independent segment classification and scheduler oracle.
    base, h = entry['base'], entry['h']
    result = []
    closed = entry['raw']['exit_stamp'] is not None
    open_words = [(o['observed_at'], o['word']) for o in entry['waits']['observations']
                  if o['timing_source'] == 'store_probe' and o['end_status'] == 'unknown_at_stop']
    for original in base['segments']:
        a, b = original['interval']
        edges = sorted({a, b} | (set() if finished else
                       {t for t in ([h] if h is not None else []) + [t for t, _ in open_words] + [base['boundary']] if a < t < b}))
        for left, right in zip(edges, edges[1:]):
            x, y = max(left, window[0]), min(right, window[1])
            if x >= y:
                continue
            category, word, cause = original['class'], original['word'], original['cause']
            if not finished and category != 'uncovered':
                words = {w for t, w in open_words if t <= left < base['boundary']}
                if words:
                    category, word, cause = 'pending', next(iter(words)) if len(words) == 1 else None, 'OPEN_STORE_FRAGMENT'
                elif not closed and (h is None or left >= h):
                    category, word, cause = 'pending', None, 'NO_RECORD_SINCE_H'
            reasons = set()
            if original['class'] == 'uncovered':
                reasons.add('UNCOVERED')
            if original['class'] == 'ownership_not_established':
                reasons.add('OWNERSHIP_NOT_ESTABLISHED')
            before, after = base['pairs'].get(left, set()), base['pairs'].get(right, set())
            if not before or not after:
                reasons.add('MISSING_SNAPSHOT')
            if len(before) > 1 or len(after) > 1:
                reasons.add('SNAPSHOT_CONFLICT')
            reasons.update(oracle_arithmetic(before, after, right - left))
            wake = [r['end'] for r in model['stream']['run']['records'] if r['kind'] == 73]
            if not wake:
                reasons.add('MISSING_WAKE_COUNTER')
            if len(wake) > 1:
                reasons.add('MULTIPLE_WAKE_COUNTERS')
            if any(wake):
                reasons.add('MISSING_WAKE')
            if x != left or y != right:
                reasons.add('WINDOW_CUT')
            if not finished:
                if category == 'pending':
                    reasons.add('ASOF_PENDING')
                if not closed and (h is None or right >= h):
                    reasons.add('ASOF_HORIZON')
                if model['cursor'] is None or right >= model['cursor']:
                    reasons.add('ASOF_SPLIT_NOT_CHECKED')
            cell = dict(start_ns=left, end_ns=right,
                        clipped_start_ns=x, clipped_end_ns=y, **{'class': category}, word=word,
                        cause=cause, final=bool(finished or closed or category != 'pending' and h is not None and right <= h), split=None)
            certified = restored.get(restoration_key(identity(entry['raw']), cell)) if finished else None
            if certified is not None:
                reasons = {'WINDOW_CUT'} if (x, y) != (left, right) else set()
                if not reasons:
                    cell['split'] = dict(certified)
            else:
                if finished and stopped:
                    reasons.add('ASOF_SPLIT_NOT_CHECKED')
                if not reasons:
                    p0, s0 = next(iter(before))
                    p1, s1 = next(iter(after))
                    cell['split'] = dict(on_cpu_ns=right - left - (p1 - p0) - (s1 - s0),
                                         run_queue_ns=p1 - p0, asleep_ns=s1 - s0)
            cell['split_reasons'] = sorted(reasons)
            result.append(cell)
    return result


def oracle_rows(words, segments, named):
    # R13, R12: independently sum each partition row and its scheduler subset.
    output = []
    for category, word in [('named_wait', w) for w in words] + [(c, None) for c in STRUCTURAL]:
        members = [s for s in segments if s['class'] == category and (category != 'named_wait' or s['word'] == word)]
        length = sum(s['clipped_end_ns'] - s['clipped_start_ns'] for s in members)
        measured = dict.fromkeys(COMPONENTS, 0)
        split_length = 0
        for segment in members:
            if segment['split'] is not None:
                split_length += segment['end_ns'] - segment['start_ns']
                for component in COMPONENTS:
                    measured[component] += segment['split'][component]
        if length and not split_length:
            measured = dict.fromkeys(COMPONENTS)
        scheduler = dict(split_ns=split_length, not_split_ns=length - split_length,
                         measured=measured, total=dict(measured) if split_length == length else dict.fromkeys(COMPONENTS),
                         reasons=sorted(set(r for segment in members for r in segment['split_reasons'])))
        output.append(dict(**{'class': category}, word=word, ns=length,
                           final_ns=sum(s['clipped_end_ns'] - s['clipped_start_ns'] for s in members if s['final']),
                           scheduler=scheduler, counts=copy.deepcopy(named[word]) if category == 'named_wait' else None))
    return output


def oracle_project(context, model, window):
    # R13: independently use upstream count selection and apply only O4 filters.
    finished = model['checkpoint'] is None
    lifetimes, union, total_named = [], [], {}
    total_counts = dict(observed=dict.fromkeys(SIX, 0), final=dict.fromkeys(SIX, 0))
    stopped = any(f['kind'] in (2, 3) for f in context.frames) and context.latch_stopped
    for key, entry in sorted(model['prepared'].items()):
        p = entry['base']
        segs = oracle_cells(entry, model, window, finished, context.restored, stopped)
        no_stop = copy.deepcopy(p)
        if not finished:
            no_stop['supports'] = [s for s in no_stop['supports'] if 'observation' not in s or s['observation']['kind'] != 'open_at_stop']
        named_observed, counts_observed = A.observation_counts(no_stop, window)
        limit = min(window[1], entry['h']) if entry['h'] is not None else window[0]
        final_window = window if finished or entry['raw']['exit_stamp'] is not None else [window[0], max(window[0], limit)]
        named_final, counts_final = A.observation_counts(no_stop, final_window)
        named = {w: {state: {f: data[w][f] for f in PAIR}
                     for state, data in (('observed', named_observed), ('final', named_final))} for w in p['words']}
        counts = dict(observed=counts_observed['observed'], final=counts_final['observed'])
        length = intersect((p['start'], p['boundary']), window) if p['start'] is not None else 0
        coverage = dict(start_ns=p['start'], end_ns=p['boundary'], end_kind=(p['end_kind'] if finished or p['end_kind'] == 'exit' else 'checkpoint'),
                        window_ns=length, outside_envelope_ns=window[1] - window[0] - length,
                        reason='NO_ACCOUNTING_EVIDENCE' if p['start'] is None else None)
        lifetimes.append(dict(pid=key[0], lifetime_index=key[1], coverage=coverage,
                              labels=sorted({s['cause'] for s in segs if s['class'] == 'pending'}),
                              rows=oracle_rows(p['words'], segs, named), segments=segs, counts=counts))
        union.extend(segs)
        for w in p['words']:
            target = total_named.setdefault(w, {s: dict.fromkeys(PAIR, 0) for s in ('observed', 'final')})
            for state in target:
                for f in PAIR:
                    target[state][f] += named[w][state][f]
        for state in ('observed', 'final'):
            for f in SIX:
                total_counts[state][f] += counts[state][f]
    return lifetimes, dict(state='FINISHED_RECORDED' if finished else 'SO_FAR',
                           rows=oracle_rows(sorted(total_named), union, total_named), counts=total_counts)


def oracle_observations(model):
    # R13, R08 O3/O6: project W facts independently from the primary projector.
    finished = model['checkpoint'] is None
    result = []
    for key, entry in sorted(model['prepared'].items()):
        observations = []
        for o in entry['waits']['observations']:
            # R13/O3: check every observation value and annotation independently.
            obs = {f: o[f] for f in ('id', 'kind', 'word_status', 'timing_source', 'ownership', 'call_family', 'syscall', 'end_status')}
            obs.update(word=None if o['word'] == 'unknown' else o['word'], observed_at_ns=o['observed_at'])
            for f, source in (('start', 'start'), ('end', 'end'), ('end_upper', 'end_upper'), ('duration', 'duration_ns')):
                value = o[source]
                final = finished or entry['raw']['exit_stamp'] is not None
                if not final and entry['h'] is not None:
                    if f == 'duration':
                        final = o['start'] is not None and o['end'] is not None and max(o['start'], o['end']) < entry['h']
                    else:
                        final = value is not None and value < entry['h']
                obs[f] = dict(value=value, state='UNAVAILABLE' if value is None else 'FINAL' if final else 'PENDING')
            replace = not finished and o['kind'] == 'open_at_stop'
            if replace:
                obs.update(kind='pending_at_checkpoint', end_status='unknown_at_checkpoint')
            obs['annotation'] = dict(episode=o['episode'], source_seqs=o['source_seqs'],
                                     notes=[n for n in o['notes'] if not (replace and n == 'may_still_be_open')])
            obs['labels'] = sorted(([] if finished or entry['raw']['exit_stamp'] is not None else ['ANNOTATION_PENDING'])
                                   + (['PENDING_AT_CHECKPOINT'] if replace else ['OPEN_AT_STOP_END_UNKNOWN'] if o['kind'] == 'open_at_stop' else [])
                                   + (['START_NOT_OBSERVED'] if o['timing_source'] == 'store_probe' and o['start'] is None else [])
                                   + (['WORD_UNKNOWN'] if o['word'] == 'unknown' else []))
            observations.append(obs)
        result.append(dict(pid=key[0], lifetime_index=key[1], horizon_ns=entry['h'],
                           exit_ns=entry['raw']['exit_stamp'], qualifications=entry['base']['qualifications'],
                           annotation_state='FINAL' if finished or entry['raw']['exit_stamp'] is not None else 'PENDING',
                           observations=observations))
    return result


def oracle_answer(context, fixture, si, selector, wi=None):
    # R13, R01-R03/R09-R11: independent status, identity, diagnostics and labels.
    cert = context.k['certificate']
    if cert['reason'] in ('CHECKPOINT_SCHEMA', 'CHECKPOINT_EVIDENCE'):
        kbad = min(f['ordinal'] for f in context.frames if f.get('semantic_reason') == cert['reason'])
    else:
        kbad = min(cert['invalidated_checkpoints'], default=None)
    def decision(selection):
        if selection is None:
            return 'NO_CHECKPOINT', 'NO_USABLE_CHECKPOINT', None
        if type(selection) is int:
            if selection in cert['invalidated_checkpoints']:
                return 'CERTIFICATE_INVALID', cert['reason'], kbad
            if context.retro is not None and context.retro['checkpoint'] is not None and selection >= context.retro['checkpoint']:
                return 'CERTIFICATE_INVALID', 'RETROACTIVE_EVIDENCE', context.retro['checkpoint']
            if context.ineligible is not None and selection >= context.ineligible['checkpoint']:
                return 'ASOF_INELIGIBLE', context.ineligible['reason'], context.ineligible['checkpoint']
            return 'OK', None, None
        if context.finished['admission_reason'] is not None:
            return 'FINISHED_INVALID', context.finished['admission_reason'], None
        return 'FINISHED_OK', None, None
    current = 'finished' if decision('finished')[0] == 'FINISHED_OK' else max(
        (f['ordinal'] for f in context.clean if decision(f['ordinal'])[0] == 'OK'), default=None)
    status, reason, refusal = decision(selector)
    if status in SUCCESS and wi is not None and not A.valid_window(fixture['windows'][wi]):
        status, reason, refusal = 'INVALID_WINDOW', 'INVALID_WINDOW', None
    okey = f'{si}/{"null" if selector is None else selector}'
    result = dict(key=okey, scenario=fixture['id'], snapshot_index=si, checkpoint=selector,
                  status=status, reason=reason, refusal_checkpoint=refusal,
                  boundary_ns=None, split_checked_ns=None, labels=[], lifetimes=[])
    model = None
    if status in SUCCESS:
        model = context.finished if selector == 'finished' else context.models[selector]
        result['boundary_ns'] = model['stop']
        result['split_checked_ns'] = context.cursor if selector == 'finished' else model['cursor']
    if wi is not None:
        window = fixture['windows'][wi]
        result.update(key=f'{okey}/{wi}', observation_key=okey, window_index=wi, window=copy.deepcopy(window),
                      checked_window_ns=None, unchecked_window_ns=None, totals=None)
        if model is not None:
            checked = max(0, min(window[1], result['boundary_ns']) - window[0])
            result.update(checked_window_ns=checked, unchecked_window_ns=window[1] - window[0] - checked)
            result['labels'] = ['UNCHECKED_WINDOW'] if result['unchecked_window_ns'] > 0 else []
            if status == 'FINISHED_OK' and context.diagnostic is not None:
                result['labels'] = sorted(result['labels'] + ['LIVE_CHECKPOINT_CONTRADICTED'])
            result['lifetimes'], result['totals'] = oracle_project(context, model, window)
        return result
    diag, failure, streak = context.diagnostic, context.k['failure'], context.k['not_completed']
    stream = context.k['stream']
    disposition = fixture.get('source_disposition', 'unknown')
    result.update(current_checkpoint=current, source_disposition=disposition,
                  terminal_present=context.terminal, final_writer_evidence_present=context.final is not None,
                  stream_status=None if stream is None else stream['status'],
                  stream_reason=None if stream is None else stream['reason'], scan_stop=context.k['prefix']['stop'],
                  certificate_reason=None if diag is None else diag['reason'],
                  certificate_checkpoint=None if diag is None else diag['checkpoint'],
                  witness_record=None if diag is None else diag['witness_record'],
                  failure_checkpoint=None if failure is None else failure['checkpoint'],
                  failure_reasons=[] if failure is None else list(failure['reasons']),
                  incomplete_count=streak['count'], incomplete_since_ns=streak['since'], incomplete_reason=streak['reason'])
    if model is not None:
        result['lifetimes'] = oracle_observations(model)
    recording = ('RECORDING_COMPLETE' if stream and stream['status'] == 'VALID' else 'RECORDING_FAILED') if context.final is not None else (
        'FINAL_WRITER_EVIDENCE_NOT_PRESENT' if context.terminal else
        {'live': 'PENDING_TAIL', 'closed': 'ENDED_WITHOUT_TERMINAL', 'unknown': 'TERMINAL_EVIDENCE_NOT_PRESENT'}[disposition])
    predicates = {'CHECKED': status == 'OK', 'SO_FAR': status == 'OK',
                  'NO_CHECKPOINT': context.k['last_clean'] is None,
                  'CHECKPOINT_EVIDENCE_INVALID': diag is not None,
                  'LIVE_CHECKPOINT_CONTRADICTED': status == 'FINISHED_OK' and diag is not None,
                  'ASOF_INELIGIBLE': status == 'ASOF_INELIGIBLE',
                  'CHECKS_NOT_COMPLETING': streak['count'] > 0, 'CHECKING_ENDED': failure is not None,
                  'DATA_LOST': bool(set(result['failure_reasons']) & set('RECORD_LOSS ADMISSION_REFUSED STORE_SITE_MISSING POINTER_COVERAGE_UNKNOWN POINTER_ZERO_GUARD POINTER_TRACKING_FAILED PROGRAM_SKIPPED'.split())),
                  'SPLIT_NOT_CHECKED': status == 'OK' and (result['split_checked_ns'] is None or result['split_checked_ns'] < result['boundary_ns'])}
    result['labels'] = sorted([recording] + [label for label, applies in predicates.items() if applies])
    if status == 'FINISHED_OK' and diag is not None:
        # R13, O7: independently derive the warning from accepted payload bytes.
        responsible = diag['checkpoint'] if diag['checkpoint'] is not None else context.last['checkpoint']
        frame = next(f for f in context.frames if f.get('ordinal') == responsible)
        payload = frame['payload']
        state = 'VALIDATED' if frame['cp'] is not None else 'UNTRUSTED' if len(payload) >= 16 else 'UNAVAILABLE'
        result['live_checkpoint_warning'] = dict(checkpoint=responsible,
            W_ns=None if state == 'UNAVAILABLE' else int.from_bytes(payload[8:16], 'little'),
            W_state=state, reason=diag['reason'])
    return result


def schema_ok(answer):
    # R11/R12, R14 P17: exact keys, vocabularies, ordering and refusal matrix.
    fields = {
        'common': 'key scenario snapshot_index checkpoint status reason refusal_checkpoint boundary_ns split_checked_ns labels lifetimes',
        'O': 'current_checkpoint source_disposition terminal_present final_writer_evidence_present stream_status stream_reason scan_stop certificate_reason certificate_checkpoint witness_record failure_checkpoint failure_reasons incomplete_count incomplete_since_ns incomplete_reason',
        'Q': 'observation_key window_index window checked_window_ns unchecked_window_ns totals',
        'OL': 'pid lifetime_index horizon_ns exit_ns qualifications annotation_state observations',
        'QL': 'pid lifetime_index coverage labels rows segments counts',
        'coverage': 'start_ns end_ns end_kind window_ns outside_envelope_ns reason',
        'row': 'class word ns final_ns scheduler counts',
        'segment': 'start_ns end_ns clipped_start_ns clipped_end_ns class word cause final split split_reasons',
        'scheduler': 'split_ns not_split_ns measured total reasons',
        'triple': 'on_cpu_ns run_queue_ns asleep_ns', 'counts': 'observed final',
        'named': 'observed final', 'pair': 'completed_waits point_events',
        'six': 'completed_waits point_events unclassified_calls ends_not_observed open_at_stop unattributed_completions',
        'observation': 'id kind word word_status timing_source ownership call_family syscall observed_at_ns start end end_upper duration end_status annotation labels',
        'fact': 'value state', 'annotation': 'episode source_seqs notes', 'totals': 'state rows counts'}
    def shape(obj, kind):
        return type(obj) is dict and set(obj) == set(fields[kind].split())
    def n(v, maximum=None):
        return type(v) is int and v >= 0 and (maximum is None or v <= maximum)
    def nullable(v, maximum=U64):
        return v is None or n(v, maximum)
    def ordered(xs, allowed=None):
        return type(xs) is list and xs == sorted(set(xs)) and (allowed is None or set(xs) <= allowed)
    def triple(obj):
        return shape(obj, 'triple') and all(v is None or n(v) for v in obj.values())
    def counts(obj):
        return shape(obj, 'counts') and all(shape(obj[t], 'six') and all(n(v) for v in obj[t].values()) for t in ('observed', 'final'))
    scheduler_reasons = set('UNCOVERED OWNERSHIP_NOT_ESTABLISHED MISSING_SNAPSHOT SNAPSHOT_CONFLICT TOTAL_REGRESSION OFFCPU_EXCEEDS_SEGMENT MISSING_WAKE_COUNTER MULTIPLE_WAKE_COUNTERS MISSING_WAKE WINDOW_CUT ASOF_PENDING ASOF_HORIZON ASOF_SPLIT_NOT_CHECKED'.split())
    def row_array(xs):
        words = [r['word'] for r in xs if r['class'] == 'named_wait']
        if words != sorted(set(words)) or any(not n(w, (1 << 32) - 1) for w in words):
            return False
        if [(r['class'], r['word']) for r in xs] != [('named_wait', w) for w in words] + [(c, None) for c in STRUCTURAL]:
            return False
        for r in xs:
            if not shape(r, 'row') or not n(r['ns']) or not n(r['final_ns']) or r['final_ns'] > r['ns']:
                return False
            sched = r['scheduler']
            if not (shape(sched, 'scheduler') and triple(sched['measured']) and triple(sched['total'])
                    and n(sched['split_ns']) and n(sched['not_split_ns'])
                    and sched['split_ns'] + sched['not_split_ns'] == r['ns']
                    and ordered(sched['reasons'], scheduler_reasons)):
                return False
            if r['class'] == 'named_wait':
                if not shape(r['counts'], 'named') or any(not shape(r['counts'][t], 'pair') or not all(n(v) for v in r['counts'][t].values()) for t in ('observed', 'final')):
                    return False
            elif r['counts'] is not None:
                return False
        return True
    is_q = 'window_index' in answer
    required = set((fields['common'] + ' ' + fields['Q' if is_q else 'O']).split())
    warned = (not is_q and answer['status'] == 'FINISHED_OK'
              and answer['certificate_reason'] is not None)
    if warned:
        required.add('live_checkpoint_warning')
    if set(answer) != required:
        return False
    # R11, O7: warning payload is mandatory exactly on a successful contradicted
    # finish O. The diagnostic remains populated while top-level reason is null.
    if not is_q:
        if ('LIVE_CHECKPOINT_CONTRADICTED' in answer['labels']) != warned:
            return False
        if warned:
            warning = answer['live_checkpoint_warning']
            if (type(warning) is not dict or set(warning) != {'checkpoint', 'W_ns', 'W_state', 'reason'}
                    or not n(warning['checkpoint']) or not warning['checkpoint']
                    or warning['W_state'] not in {'VALIDATED', 'UNTRUSTED', 'UNAVAILABLE'}
                    or not nullable(warning['W_ns'])
                    or (warning['W_ns'] is None) != (warning['W_state'] == 'UNAVAILABLE')
                    or warning['reason'] != answer['certificate_reason']
                    or warning['reason'] not in {'CHECKPOINT_SCHEMA', 'CHECKPOINT_EVIDENCE', 'LATE_RECORD',
                                                 'ADDRESS_GAP', 'STREAM_PREFIX_INVALID', 'RETROACTIVE_EVIDENCE'}
                    or answer['certificate_checkpoint'] is not None
                    and warning['checkpoint'] != answer['certificate_checkpoint']):
                return False
    if not ordered(answer['labels']) or not n(answer['snapshot_index']):
        return False
    statuses = SUCCESS | {'NO_CHECKPOINT', 'CERTIFICATE_INVALID', 'ASOF_INELIGIBLE', 'FINISHED_INVALID'} | ({'INVALID_WINDOW'} if is_q else set())
    if answer['status'] not in statuses:
        return False
    if answer['status'] not in SUCCESS:
        return (answer['lifetimes'] == [] and answer['reason'] is not None
                and answer['boundary_ns'] is None and answer['split_checked_ns'] is None
                and (not is_q or answer['totals'] is None and answer['labels'] == []
                     and answer['checked_window_ns'] is None and answer['unchecked_window_ns'] is None))
    if answer['reason'] is not None or answer['refusal_checkpoint'] is not None or not n(answer['boundary_ns'], U64) or not nullable(answer['split_checked_ns']):
        return False
    lifetimes = answer['lifetimes']
    if [identity(lt) for lt in lifetimes] != sorted({identity(lt) for lt in lifetimes}):
        return False
    for lt in lifetimes:
        if not shape(lt, 'QL' if is_q else 'OL') or not n(lt['pid'], (1 << 32) - 1) or not lt['pid'] or not n(lt['lifetime_index']):
            return False
        if is_q:
            if not (shape(lt['coverage'], 'coverage') and counts(lt['counts']) and row_array(lt['rows'])
                    and ordered(lt['labels'], {'NO_RECORD_SINCE_H', 'OPEN_STORE_FRAGMENT'})):
                return False
            c = lt['coverage']
            if c['end_kind'] not in ('checkpoint', 'exit', 'stop') or not nullable(c['start_ns']) or not n(c['end_ns'], U64) or not n(c['window_ns']) or not n(c['outside_envelope_ns']):
                return False
            if lt['segments'] != sorted(lt['segments'], key=lambda x: (x['start_ns'], x['end_ns'])):
                return False
            for seg in lt['segments']:
                if not (shape(seg, 'segment') and type(seg['final']) is bool
                        and seg['class'] in {'named_wait', *STRUCTURAL}
                        and nullable(seg['word'], (1 << 32) - 1)
                        and seg['cause'] in {None, *A.CAUSES, 'OPEN_STORE_FRAGMENT', 'NO_RECORD_SINCE_H'}
                        and ordered(seg['split_reasons'], scheduler_reasons)
                        and (seg['split'] is None) == bool(seg['split_reasons'])
                        and (seg['split'] is None or triple(seg['split']))
                        and all(n(seg[f], U64) for f in ('start_ns', 'end_ns', 'clipped_start_ns', 'clipped_end_ns'))
                        and seg['start_ns'] <= seg['clipped_start_ns'] < seg['clipped_end_ns'] <= seg['end_ns']):
                    return False
        else:
            if (not nullable(lt['horizon_ns']) or not nullable(lt['exit_ns'])
                    or not ordered(lt['qualifications'], set('AFTER_STORE_DURING_ADDRESS_LOSS CALL_OVERLAP EVIDENCE_AFTER_BOUNDARY OFFCPU_EXCEEDS_SEGMENT SNAPSHOT_CONFLICT STORE_CALL_OVERLAP TOTAL_REGRESSION'.split()))
                    or lt['annotation_state'] not in ('PENDING', 'FINAL')):
                return False
            if [o['id'] for o in lt['observations']] != sorted({o['id'] for o in lt['observations']}):
                return False
            for o in lt['observations']:
                if not (shape(o, 'observation') and shape(o['annotation'], 'annotation')
                        and o['kind'] in set('completed_kernel_call unclassified_call end_not_observed open_at_stop point store_wait diagnostic pending_at_checkpoint'.split())
                        and o['word_status'] in ('entry', 'exit', 'unknown', 'latch', 'store')
                        and o['timing_source'] in ('kernel_call', 'point', 'store_probe')
                        and o['ownership'] in ('kernel', 'store', 'unknown', 'none')
                        and o['call_family'] in ('epoll', 'file', 'unknown', 'none')
                        and o['syscall'] in {None, 17, 18, 232, 295, 296, 426}
                        and o['end_status'] in ('observed', 'unobserved_bounded', 'unknown_at_stop', 'unknown_at_checkpoint', 'unobserved')
                        and nullable(o['word'], (1 << 32) - 1) and n(o['observed_at_ns'], U64)
                        and n(o['id']) and o['id'] > 0 and ordered(o['labels'], set('ANNOTATION_PENDING OPEN_AT_STOP_END_UNKNOWN PENDING_AT_CHECKPOINT START_NOT_OBSERVED WORD_UNKNOWN'.split()))):
                    return False
                for field in ('start', 'end', 'end_upper', 'duration'):
                    f = o[field]
                    if not (shape(f, 'fact') and f['state'] in ('FINAL', 'PENDING', 'UNAVAILABLE')
                            and nullable(f['value']) and (f['value'] is None) == (f['state'] == 'UNAVAILABLE')):
                        return False
                if not ordered(o['annotation']['source_seqs']) or not ordered(o['annotation']['notes']) or not n(o['annotation']['episode']) or not o['annotation']['episode']:
                    return False
    return not is_q or (shape(answer['totals'], 'totals') and row_array(answer['totals']['rows'])
                        and counts(answer['totals']['counts'])
                        and answer['totals']['state'] == ('SO_FAR' if answer['status'] == 'OK' else 'FINISHED_RECORDED'))


def property_results(runs):
    # R14: checks are assertions over supplied evaluations; zero means unexercised.
    stats = {f'P{i:02}': dict(checks=0, violations=0) for i in range(1, 21)}
    # R14 P12: actual-projection checks of warned finishes are NOT counted as
    # preservation successes. Keep a separate branch denominator and refusals.
    stats['P12_WARNING'] = dict(checks=0, violations=0)
    witnesses = {}
    def check(number, condition, witness):
        name = f'P{number:02}' if type(number) is int else number
        stats[name]['checks'] += 1
        if not condition:
            stats[name]['violations'] += 1
            witnesses.setdefault(name, witness)
    def exact(value):
        if type(value) is float:
            return False
        if type(value) is dict:
            return all(exact(v) for k, v in value.items() if k != 'window')
        if type(value) is list:
            return all(exact(v) for v in value)
        return True
    for fixture, answers, contexts in runs:
        original = copy.deepcopy(fixture)
        oracle_answers, oracle_contexts = evaluate_fixture(fixture, oracle=True)
        observations = {k: a for k, a in answers.items() if 'window_index' not in a}
        figures = {k: a for k, a in answers.items() if 'window_index' in a}
        check(20, set(answers) == set(oracle_answers), fixture['id'])
        for key, answer in answers.items():
            witness = fixture['id'] + ':' + key
            si, selector = answer['snapshot_index'], answer['checkpoint']
            wi = answer.get('window_index')
            context, oracle_context = contexts[si], oracle_contexts[si]
            expected = oracle_answer(oracle_context, fixture, si, selector, wi)
            # P01: every O/Q field, with independently reconstructed numerical payloads.
            check(1, answer == expected, witness)
            check(17, schema_ok(answer), witness)
            token = 'null' if selector is None else str(selector)
            okey = f'{si}/{token}'
            canonical = key == answer['key'] == (okey if wi is None else f'{okey}/{wi}')
            canonical &= (wi is None or answer['observation_key'] == okey and okey in observations)
            check(20, canonical, witness)
            if wi is not None:
                has_warning = 'live_checkpoint_warning' in observations[okey]
                check(20, ('LIVE_CHECKPOINT_CONTRADICTED' in answer['labels'])
                      == (answer['status'] == 'FINISHED_OK' and has_warning)
                      and 'live_checkpoint_warning' not in answer, witness)
            if answer['status'] == 'ASOF_INELIGIBLE':
                check(16, answer['lifetimes'] == [] and (wi is None or answer['totals'] is None)
                      and context.ineligible is not None and answer['reason'] == context.ineligible['reason'], witness)
            if answer['status'] not in SUCCESS:
                continue
            finished = selector == 'finished'
            model = context.finished if finished else context.models[selector]
            # P15: rerun on the same upstream objects; only the arbitrary input window may be fractional.
            before = copy.deepcopy((model['stream'], model['waits']))
            if wi is None:
                observation_lifetimes(model)
            else:
                project(model, answer['window'], fixture['id'], wi, context.restored,
                        any(f['kind'] in (2, 3) for f in context.frames) and context.latch_stopped)
            check(15, before == (model['stream'], model['waits']) and fixture == original and exact(answer)
                  and json.loads(encoded(answer)) == answer, witness)
            if wi is None:
                continue
            for lt in answer['lifetimes']:
                entry = model['prepared'][identity(lt)]
                segs, coverage = lt['segments'], lt['coverage']
                partition = sum(r['ns'] for r in lt['rows']) == coverage['window_ns']
                partition &= sum(t['clipped_end_ns'] - t['clipped_start_ns'] for t in segs) == coverage['window_ns']
                partition &= all(a['clipped_end_ns'] == b['clipped_start_ns'] for a, b in zip(segs, segs[1:]))
                check(2, partition, witness + ':' + str(identity(lt)))
                if not finished:
                    h, boundary = entry['h'], coverage['end_ns']
                    closed = entry['raw']['exit_stamp'] is not None
                    for t in segs:
                        if t['class'] == 'outside_wait':
                            check(3, h is not None and intersect((t['clipped_start_ns'], t['clipped_end_ns']), (h, boundary)) == 0, witness)
                        opens = [support for support in entry['base']['supports'] if 'observation' in support
                                 and support['observation']['timing_source'] == 'store_probe'
                                 and support['observation']['end_status'] == 'unknown_at_stop']
                        for support in opens:
                            if intersect((t['clipped_start_ns'], t['clipped_end_ns']), (support['observation']['observed_at'], boundary)):
                                masked = any(intersect((t['start_ns'], t['end_ns']), m) for m in entry['base']['masks'])
                                check(3, t['class'] == ('uncovered' if masked else 'pending')
                                      and (masked or t['cause'] == 'OPEN_STORE_FRAGMENT'), witness)
                        if t['split'] is not None:
                            check(6, answer['split_checked_ns'] is not None and t['end_ns'] < answer['split_checked_ns']
                                  and (closed or h is not None and t['end_ns'] < h), witness)
                for t in segs:
                    if t['clipped_start_ns'] != t['start_ns'] or t['clipped_end_ns'] != t['end_ns']:
                        check(7, t['split'] is None and 'WINDOW_CUT' in t['split_reasons'], witness)
                    if t['split'] is not None:
                        check(7, all(type(v) is int and v >= 0 for v in t['split'].values())
                              and sum(t['split'].values()) == t['end_ns'] - t['start_ns']
                              and t['clipped_start_ns'] == t['start_ns'] and t['clipped_end_ns'] == t['end_ns'], witness)
                # P08: A's independent candidate selection includes its boundary predicate.
                expected_lt = next(e for e in expected['lifetimes'] if identity(e) == identity(lt))
                check(8, lt['counts'] == expected_lt['counts'] and all(a['counts'] == b['counts']
                      for a, b in zip(lt['rows'], expected_lt['rows']))
                      and (finished or lt['counts']['observed']['open_at_stop'] == 0), witness)
        for si, context in enumerate(contexts):
            obs = [a for a in observations.values() if a['snapshot_index'] == si]
            # P19/P20: enumerate exactly once, and resolve current before invalid windows.
            expected_selectors = context.selectors()
            check(20, [a['checkpoint'] for a in obs] == expected_selectors
                  and len([q for q in figures.values() if q['snapshot_index'] == si]) == len(obs) * len(fixture['windows']), f'{fixture["id"]}:{si}')
            current = ('finished' if any(a['status'] == 'FINISHED_OK' for a in obs) else
                       max((a['checkpoint'] for a in obs if a['status'] == 'OK'), default=None))
            for o in obs:
                check(19, o['current_checkpoint'] == current, o['key'])
            selected = context.answer(fixture, si, 'current')
            check(19, selected['checkpoint'] == current and (current is not None or selected['status'] == 'NO_CHECKPOINT'), f'{fixture["id"]}:{si}')
            for wi in range(len(fixture['windows'])):
                q = context.answer(fixture, si, 'current', wi)
                check(19, q['checkpoint'] == current and (A.valid_window(fixture['windows'][wi]) or q['status'] == ('NO_CHECKPOINT' if current is None else 'INVALID_WINDOW')), f'{fixture["id"]}:{si}/{wi}')
                chain = sorted((a for a in figures.values() if a['snapshot_index'] == si and a['window_index'] == wi
                                and a['status'] == 'OK'), key=lambda a: a['checkpoint'])
                for before, after in zip(chain, chain[1:]):
                    witness = f'{fixture["id"]}:{si}/{before["checkpoint"]}->{after["checkpoint"]}/{wi}'
                    compare_final(before, after, lambda n, ok: check(n, ok, witness))
                    if {identity(t) for t in after['lifetimes']} - {identity(t) for t in before['lifetimes']}:
                        compare_final(before, after, lambda n, ok: check(14, ok, witness), totals=False)
                completed = figures.get(f'{si}/finished/{wi}')
                if completed and completed['status'] == 'FINISHED_OK':
                    if context.diagnostic is not None:
                        # P12 warning branch: independently reconstruct ALL actual
                        # finished figures, even where live values were contradicted.
                        expected_finished = oracle_answer(oracle_contexts[si], fixture, si, 'finished', wi)
                        check('P12_WARNING', completed == expected_finished,
                              f'{fixture["id"]}:{completed["key"]}')
                    else:
                        for before in chain:
                            witness = f'{fixture["id"]}:{before["key"]}->finished'
                            compare_final(before, completed, lambda n, ok: check(12, ok, witness))
                            compare_splits(before, completed, lambda ok: check(12, ok, witness))
            complete_o = observations.get(f'{si}/finished')
            if complete_o and complete_o['status'] == 'FINISHED_OK':
                if context.diagnostic is not None:
                    expected_finished = oracle_answer(oracle_contexts[si], fixture, si, 'finished')
                    check('P12_WARNING', complete_o == expected_finished, f'{fixture["id"]}:{si}/finished')
                    # Check actual endpoint preservation for EACH restored triple,
                    # even when an earlier R06 stop suppressed final-tail checking.
                    for token, triple in context.restored.items():
                        check('P12_WARNING', any(preserved_triple(source, context.finished, token, triple, True)
                              for source, _ in context.restoration_sources[token]), f'{fixture["id"]}:{token}')
                for before_o in obs:
                    if before_o['status'] != 'OK' or context.diagnostic is not None:
                        continue
                    witness = f'{fixture["id"]}:{before_o["key"]}->finished facts'
                    compare_facts(before_o, complete_o, lambda ok: check(12, ok, witness))
                    # Count candidates preserve identity/category/stamp/word, not only sums.
                    prior = context.models[before_o['checkpoint']]
                    for life_key, entry in prior['prepared'].items():
                        old_candidates = {c for c in candidates(entry['base'], False)
                                          if entry['raw']['exit_stamp'] is not None or entry['h'] is not None and c[3] < entry['h']}
                        new_entry = context.finished['prepared'].get(life_key)
                        check(12, new_entry is not None and old_candidates <= set(candidates(new_entry['base'], True)), witness)
            if context.data is not None:
                # P09: supply precisely this snapshot, through incremental byte feeds.
                incremental = K.IncrementalReader()
                for offset in range(0, len(context.data), 97):
                    incremental.feed(context.data[offset:offset + 97])
                rebuilt = Snapshot(bytes(incremental.data))
                equal = incremental.result() == context.k
                for selector in context.selectors():
                    for wi in [None, *range(len(fixture['windows']))]:
                        value = rebuilt.answer(fixture, si, selector, wi)
                        equal &= value == answers[value['key']]
                check(9, equal, f'{fixture["id"]}:{si}')
            # P11: FINAL has priority even when the actual terminal is absent.
            source_labels = {'PENDING_TAIL', 'ENDED_WITHOUT_TERMINAL', 'TERMINAL_EVIDENCE_NOT_PRESENT'}
            for selector in context.selectors():
                for wi in [None, *range(len(fixture['windows']))]:
                    variants = []
                    for disposition in ('live', 'closed', 'unknown'):
                        changed = dict(fixture, source_disposition=disposition)
                        v = context.answer(changed, si, selector, wi)
                        if wi is None:
                            v.pop('source_disposition')
                            v['labels'] = [label for label in v['labels'] if label not in source_labels]
                        variants.append(v)
                    check(11, variants[0] == variants[1] == variants[2], f'{fixture["id"]}:{si}')
        # P13/P18: every longer supplied prefix, restricted to selectors still OK.
        for old_si, old_context in enumerate(contexts):
            for new_si in range(old_si + 1, len(contexts)):
                new_context = contexts[new_si]
                failed = new_context.k['failure'] is not None or new_context.k['stream'] is not None and new_context.k['stream']['reason'] == 'WRITER_CLOSE_FAILED'
                for selector in old_context.selectors():
                    if type(selector) is not int:
                        continue
                    old_o, new_o = observations[f'{old_si}/{selector}'], observations.get(f'{new_si}/{selector}')
                    if new_o is None or old_o['status'] != 'OK' or new_o['status'] != 'OK':
                        continue
                    witness = f'{fixture["id"]}:{old_si}->{new_si}/{selector}'
                    equal_o = old_o['lifetimes'] == new_o['lifetimes'] and all(old_o[f] == new_o[f] for f in ('boundary_ns', 'split_checked_ns'))
                    check(18, equal_o, witness)
                    if failed:
                        check(13, equal_o, witness)
                    for wi in range(len(fixture['windows'])):
                        old, new = figures[f'{old_si}/{selector}/{wi}'], figures[f'{new_si}/{selector}/{wi}']
                        if old['status'] == new['status']:
                            equal = all(old[f] == new[f] for f in ('boundary_ns', 'split_checked_ns', 'checked_window_ns', 'unchecked_window_ns', 'lifetimes', 'totals'))
                            check(18, equal, witness)
                            if failed:
                                check(13, equal, witness)
    return stats, witnesses


def compare_facts(before, after, check):
    # R14 P12: use observation identity and each previously final fact.
    later = {identity(lt): lt for lt in after['lifetimes']}
    for lt in before['lifetimes']:
        other = later.get(identity(lt))
        check(other is not None)
        if other is None:
            continue
        observations = {o['id']: o for o in other['observations']}
        for o in lt['observations']:
            for field in ('start', 'end', 'end_upper', 'duration'):
                if o[field]['state'] == 'FINAL':
                    check(o['id'] in observations and observations[o['id']][field] == o[field])
            if lt['annotation_state'] == 'FINAL':
                check(o['id'] in observations and observations[o['id']]['annotation'] == o['annotation'])


def compare_splits(before, after, check):
    # R14 P12: only whole segments can contain previously published triples.
    later = {identity(lt): lt for lt in after['lifetimes']}
    for lt in before['lifetimes']:
        for cell in lt['segments']:
            if cell['split'] is not None:
                key = restoration_key(identity(lt), cell)
                check(any(restoration_key(identity(lt), s) == key and s['split'] == cell['split']
                          for s in later.get(identity(lt), {}).get('segments', [])))


def compare_final(before, after, check, totals=True):
    # R14 P04/P05/P12/P14: values on final support, with missing words as zero.
    new_lifetimes = {identity(lt): lt for lt in after['lifetimes']}
    for lt in before['lifetimes']:
        other = new_lifetimes.get(identity(lt))
        check(4, other is not None)
        if other is None:
            continue
        for s in lt['segments']:
            if not s['final']:
                continue
            a, b = s['clipped_start_ns'], s['clipped_end_ns']
            overlapping = [t for t in other['segments'] if intersect((a, b), (t['clipped_start_ns'], t['clipped_end_ns']))]
            check(4, sum(intersect((a, b), (t['clipped_start_ns'], t['clipped_end_ns'])) for t in overlapping) == b - a
                  and all(s['class'] == t['class'] and (s['class'] != 'named_wait' or s['word'] == t['word'])
                          for t in overlapping))
        compare_growth(lt, other, check)
    if totals:
        compare_growth(before['totals'], after['totals'], check)


def compare_growth(before, after, check):
    # R14 P05: only the named final numerical fields are monotone obligations.
    left = {(r['class'], r['word']): r for r in before['rows']}
    right = {(r['class'], r['word']): r for r in after['rows']}
    for key in left.keys() | right.keys():
        a, b = left.get(key), right.get(key)
        check(5, (a['final_ns'] if a else 0) <= (b['final_ns'] if b else 0))
        if key[0] == 'named_wait':
            for field in PAIR:
                check(5, (a['counts']['final'][field] if a else 0) <= (b['counts']['final'][field] if b else 0))
    for field in SIX:
        check(5, before['counts']['final'][field] <= after['counts']['final'][field])


def scenario_paths(directory):
    # TASK: numeric filename ordering is a harness convention, never evidence.
    def numeric(path):
        match = re.match(r'[0-9]+', path.name)
        if match is None:
            raise HarnessError('Numeric filename order requires a leading decimal number')
        return int(match.group()), path.name
    return sorted(pathlib.Path(directory).glob('*.json'), key=numeric)


def load_fixture(path):
    # R02: JSON NaN/Infinity are not arbitrary JSON values.
    return json.loads(pathlib.Path(path).read_text(encoding='utf-8'),
                      parse_constant=lambda value: (_ for _ in ()).throw(HarnessError('Non-JSON constant: ' + value)))


def write_report(runs, stats, witnesses):
    # TASK: compact parallel entries retain every scenario and all rule changes in <=60 lines.
    objects = sum(len(a) for _, a, _ in runs)
    observation_count = sum('window_index' not in a for _, answers, _ in runs for a in answers.values())
    lines = ['pure-asof-v1 r4 reference evaluator; supplied files only.',
             f'Evaluated {len(runs)} scenarios, {objects} output evaluations ({observation_count} O, {objects - observation_count} Q).',
             'Scenario entries: id=evaluations [top-level status=count], including O and Q.']
    entries = []
    for fixture, answers, _ in runs:
        counts = collections.Counter(a['status'] for a in answers.values())
        entries.append(f'{fixture["id"]}={len(answers)} [' + ','.join(f'{k}:{v}' for k, v in sorted(counts.items())) + ']')
    lines.extend(' ; '.join(entries[i:i + 5]) for i in range(0, len(entries), 5))
    lines.append('Properties: checks / violations (zero checks means not exercised).')
    properties = [f'{name}: {result["checks"]} / {result["violations"]}' + ('; first witness ' + witnesses[name] if name in witnesses else '')
                  for name, result in stats.items()]
    lines.extend(' ; '.join(properties[i:i + 2]) for i in range(0, len(properties), 2))
    # TASK revision note: report this session's changes, with controlling sentences.
    lines.extend([
        'Rule audit: read R01-R17 and the four supplied upstream contracts; checked each evaluator block against r4. Only R06 semantics and revision/report text changed from the supplied r3 evaluator; other rules below are retained.',
        'R01 retained: resolve current to FINISHED_OK, including a warned finish, then greatest OK attempt, then null, independently of window validity.',
        'R02 retained: original extents and K transformation order; cumulative process-kind ring targets; every CLEAN/finished/null selector and canonical O/Q identity; malformed-container enumeration.',
        'R03 retained: K invalidation before R06 stop before eligibility; actual S/admission before window validation. A combined certificate diagnostic warns on an accepted finish and does not refuse it.',
        'R04 retained: exact process/run cut, remove only kind 73, append synthetic zero counter and terminal, successful synthetic writer inputs; S refusal then duplicated-point-pair admission guard.',
        'R05 retained: S raw-ts identities, positive-sequence horizons, A envelopes, selected-exit closure, open-store support at observed_at and first kind-1 before eligibility filtering. Fixed W implements that first-store interpretation.',
        'R06 r4: preservation supplies no ordinal; select the minimum direct-test ordinal across all lifetimes or null. Failure existence is independent of witness nullability. K wins diagnostic ties; final-tail-only diagnostics may have null checkpoint and witness.',
        'R06 controlling sentences: "A preservation failure supplies no ordinal." "The witness is the lowest ordinal supplied by either direct test across all lifetimes in this comparison, or null when neither direct test fails." "A contradiction detected only by preservation remains RETROACTIVE_EVIDENCE with a null witness; simultaneous preservation failure does not erase a direct-test witness." Removed causal/fallback construction; both direct tests and unconditional preservation remain.',
        'R06 retained: first failing comparison stops history; earlier trusted cuts remain; eligibility stops retain their reason; final-tail comparisons use the last trusted checkpoint; K ties and physical semantic-FAILED ordinals are preserved.',
        'R07 verified unchanged: "If there is no trusted checkpoint, this cursor is null"; physical final latch reconstruction includes valid CLEAN/FAILED and positive kind 73 after history stops. No K-last-usable cursor substitution.',
        'R08 O1-O5 verified unchanged: loss/open-store/horizon precedence, exited finality, both endpoint reasons, WINDOW_CUT, window-independent observations, candidate count predicates and once-only SO_FAR totals. Fixed A already checks conflicting start plus missing end cumulatively.',
        'R08 O6/O7 retained: full actual admitted finish and exact warning; scheduler restoration independently verifies identity, exact boundaries/class/word and actual unique endpoint arithmetic, including after an R06 stop and before query clipping.',
        'R09/R10 retained: original windows, coordinate lengths, refusal nulls and sorted closed labels. Warning does not override INVALID_WINDOW; refused Q has no labels.',
        'R11/R12 retained: mandatory and conditional keys, null/empty/absent distinctions, numeric ordering, exact sums, five structural rows and omitted upstream projections.',
        'R13 retained: independently reconstruct A intermediate supports, masks, segmentation, arithmetic and actual finished figures; independently project O/Q statuses, warnings and labels. Fixed S/W and R06 history logic remain shared.',
        'R14 retained: P01-P20 denominators above include refusals where applicable. P12_WARNING counts actual finished projection/warning/restoration separately from preservation.',
        'R15 verified: worked calculations are consistent with the admitted projection and numbered overrides.',
        'Undecided contract sentences: none, including unexercised rules. No ambiguity fallback or affected scenarios.',
        'No alias module needed: checkpoint_reader.py imports stream_validate directly. The four upstream evaluators and contracts were not edited.',
        'The supplied contracts fix S r3, W r2, A r2 and K r4; the r4 task controls this run.',
        'P10: zero supplied pairs of rebatched own evaluations, hence zero checks. P09 uses K’s buffer-and-recompute incremental adapter; it is not an independent incremental implementation.',
        'P12_WARNING checks are actual-projection checks, never preservation successes. Refusals outside P12’s preservation precondition follow; all remain in P01/P17 denominators.',
    ])
    refusals = []
    for fixture, answers, _ in runs:
        for a in answers.values():
            if 'window_index' in a:
                continue
            if a['checkpoint'] == 'finished' and a['status'] != 'FINISHED_OK':
                refusals.append(f'{fixture["id"]}:{a["key"]}={a["status"]}')
            elif type(a['checkpoint']) is int and a['status'] != 'OK' and f'{a["snapshot_index"]}/finished' in answers:
                refusals.append(f'{fixture["id"]}:{a["key"]}={a["status"]}')
    lines.append('P12 outside-precondition refusals (not dropped from P01/P17): ' + (' ; '.join(refusals) or 'none') + '.')
    lines.append('R16/R17: supplied-file evaluation is not implementation qualification; kept-recording replay, kernel/barrier integration, successful-sync publication and persistence qualification were not run or claimed.')
    if len(lines) > 60:
        raise AssertionError('Report exceeds 60 lines')
    pathlib.Path('REPORT.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def main(argv=None):
    # TASK, R02: exactly one JSON document for --scenario; artifacts for --all.
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--scenario')
    mode.add_argument('--all', metavar='DIRECTORY')
    mode.add_argument('--properties', metavar='DIRECTORY')
    args = parser.parse_args(argv)
    try:
        if args.scenario:
            answers, _ = evaluate_fixture(load_fixture(args.scenario))
            print(encoded(answers))
            return 0
        runs = []
        for path in scenario_paths(args.all or args.properties):
            fixture = load_fixture(path)
            answers, contexts = evaluate_fixture(fixture)
            runs.append((fixture, answers, contexts))
        stats, witnesses = property_results(runs)
        write_report(runs, stats, witnesses)
        if args.all:
            destination = pathlib.Path('results')
            destination.mkdir(exist_ok=True)
            for fixture, answers, _ in runs:
                identifier = fixture['id']
                if not identifier or pathlib.Path(identifier).name != identifier or identifier in ('.', '..'):
                    raise HarnessError('Result id must be a filename')
                (destination / (identifier + '.json')).write_text(encoded(answers) + '\n', encoding='utf-8')
            print('DONE', len(runs), sum(len(a) for _, a, _ in runs))
        else:
            for name, result in stats.items():
                print(f'{name} checks={result["checks"]} violations={result["violations"]}')
        return 1 if any(s['violations'] for s in stats.values()) else 0
    except (Ambiguous, S.Ambiguous, W.Ambiguous, A.Ambiguous, K.Ambiguous) as error:
        message = 'AMBIGUOUS: ' + str(error)
        pathlib.Path('REPORT.md').write_text(message + '\n', encoding='utf-8')
        print(message)
        return 3
    except (HarnessError, OSError, UnicodeError, json.JSONDecodeError) as error:
        print('HARNESS_ERROR:', error, file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
