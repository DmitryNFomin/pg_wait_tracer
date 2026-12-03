"""Candidate-only computational faults, each with a reached witness.

No output object is patched to manufacture a difference. Unique source anchors
are replaced only in a temporary candidate tree, never in the expected tree.
"""

from dataclasses import dataclass
from pathlib import Path
import shutil

from .protocol import InfrastructureError


@dataclass(frozen=True)
class Fault:
    name: str
    stage: str
    witness: str
    module: str
    anchor: str
    replacement: str
    assertion: str


def hit(name):
    return "__p0_hit__('" + name + "')"


FAULTS = [
    Fault('S_lifetime_by_end', 'S', 'span-crossing-exit', 'stream_validate.py',
          "index = bisect.bisect_left(exits[record['pid']], record['ts'])",
          "index = bisect.bisect_left(exits[record['pid']], "
          "(__p0_hit__('S_lifetime_by_end') or observation_stamp(record)))",
          'complete.S.raw_ts_lifetime_assignment'),
    Fault('S_tied_record_deduplication', 'S', '132', 'stream_validate.py',
          "'observations': [r for _, r in observations]",
          "'observations': list({observation_stamp(r): r for _, r in observations}.values()) "
          "if (__p0_hit__('S_tied_record_deduplication') or True) else []",
          'complete.S.equal_stamp_multiplicity'),
    Fault('S_wrong_sequence_priority', 'S', '163', 'stream_validate.py',
          "'SEQUENCE_DUPLICATE', 'SEQUENCE_REGRESSION', 'SEQUENCE_GAP', 'FIRST_FLAG',",
          "'SEQUENCE_REGRESSION', 'SEQUENCE_DUPLICATE', 'SEQUENCE_GAP', 'FIRST_FLAG',",
          'complete.S.duplicate_before_regression'),
    Fault('K_inclusive_W', 'K', '05', 'checkpoint_reader.py',
          "if f['kind'] in S.PROCESS and S.observation_stamp(f) < w:",
          "if f['kind'] in S.PROCESS and (__p0_hit__('K_inclusive_W') or S.observation_stamp(f) <= w):",
          'complete.K.strict_W_cut'),
    Fault('K_split_latch_reopening', 'K', '32', 'checkpoint_reader.py',
          "            if any(value is None or value != base for value, base in zip(cp['missing_wake'], missing_baseline)):\n"
          "                split_open = False",
          "            split_open = not (__p0_hit__('K_split_latch_reopening') or "
          "any(value is None or value != base for value, base in zip(cp['missing_wake'], missing_baseline)))",
          'complete.K.permanent_split_latch'),
    Fault('W_nonunique_failure_matching', 'W', '95', 'waits.py',
          "if len(possible) == 1 and len(users[possible[0]['seq']]) == 1:",
          "if possible and (__p0_hit__('W_nonunique_failure_matching') or True):",
          'complete.W.bipartite_unique_match'),
    Fault('W_asymmetric_overlap', 'W', '49', 'waits.py',
          "            if call is not None:\n                call['ownership'] = 'unknown'\n"
          "                call['notes'].add('store_call_overlap')",
          "            if call is not None and (__p0_hit__('W_asymmetric_overlap') or False):\n"
          "                call['ownership'] = 'unknown'\n                call['notes'].add('store_call_overlap')",
          'complete.W.symmetric_store_call_conflict'),
    Fault('W_loss_crossing_anchor', 'W', '90', 'waits.py',
          "if max(latest, record['ts']) <= min(store['ts'], record['end']):",
          "if max(latest, record['ts']) <= min(store['ts'], record['end']) "
          "and (__p0_hit__('W_loss_crossing_anchor') or False):",
          'complete.W.first_store_loss_barrier'),
    Fault('W_truncated_sources', 'W', '43', 'waits.py',
          "item['source_seqs'] = sorted(item['source_seqs'])",
          "item['source_seqs'] = (__p0_hit__('W_truncated_sources') or sorted(item['source_seqs'])[:1])",
          'complete.W.all_provenance_sources'),
    Fault('A_null_to_zero', 'A', '51', 'accounting.py',
          "measured = sums if split > 0 or length == 0 else dict.fromkeys(COMPONENTS)",
          "measured = sums if split > 0 or length == 0 else "
          "(__p0_hit__('A_null_to_zero') or dict.fromkeys(COMPONENTS, 0))",
          'complete.A.withheld_nonempty_triples'),
    Fault('A_interpolated_window_split', 'A', '04', 'accounting.py',
          "        if clipped < right - left:\n            failures.add('WINDOW_CUT')\n"
          "        if failures:\n            reasons.update(failures)\n        else:\n"
          "            p0, s0 = next(iter(before))\n            p1, s1 = next(iter(after))\n"
          "            split += right - left\n            sums['run_queue_ns'] += p1 - p0\n"
          "            sums['asleep_ns'] += s1 - s0\n"
          "            sums['on_cpu_ns'] += (right - left) - (p1 - p0) - (s1 - s0)",
          "        if clipped < right - left:\n            __p0_hit__('A_interpolated_window_split')\n"
          "        if failures:\n            reasons.update(failures)\n        else:\n"
          "            p0, s0 = next(iter(before))\n            p1, s1 = next(iter(after))\n"
          "            split += clipped\n"
          "            rq = (p1 - p0) * clipped // (right - left)\n"
          "            slp = (s1 - s0) * clipped // (right - left)\n"
          "            sums['run_queue_ns'] += rq\n            sums['asleep_ns'] += slp\n"
          "            sums['on_cpu_ns'] += clipped - rq - slp",
          'complete.A.no_partial_segment_split'),
    Fault('F_wrong_synthetic_terminal', 'F', '29', 'asof.py',
          "record.update(ts=stamp, end=stamp, pre1=stamp)",
          "record.update(ts=stamp + 1, end=stamp + 1, "
          "pre1=stamp + 1 + int(__p0_hit__('F_wrong_synthetic_terminal')))",
          'complete.F.exact_synthetic_stop'),
    Fault('F_omitted_preservation', 'F', '69', 'asof.py',
          "preservation_failed = not preservation(previous, current)",
          "preservation_failed = (__p0_hit__('F_omitted_preservation') or False)",
          'complete.F.anchored_extent_preservation_backstop'),
    Fault('F_frozen_silent_boundary', 'F', '63', 'asof.py',
          "            model['boundary'] = cp['W']",
          "            model['boundary'] = cp['W']\n"
          "            if self.last is not None:\n"
          "                for key, entry in model['prepared'].items():\n"
          "                    old = self.last['prepared'].get(key)\n"
          "                    if old is not None and entry['h'] == old['h']:\n"
          "                        __p0_hit__('F_frozen_silent_boundary')\n"
          "                        entry['base'] = copy.deepcopy(old['base'])",
          'complete.F.silent_lifetime_moving_boundary'),
    Fault('F_blind_finished_restoration', 'F', '64', 'asof.py',
          "certified = restored.get(restoration_key(identity(entry['raw']), cell)) if finished else None",
          "certified = (__p0_hit__('F_blind_finished_restoration') or "
          "next(iter(restored.values()), None)) if finished else None",
          'complete.F.individual_finished_segment_restoration'),
    Fault('F_suppressed_warning', 'F', '78', 'asof.py',
          "result['live_checkpoint_warning'] = dict(checkpoint=responsible,",
          "__p0_hit__('F_suppressed_warning')\n"
          "        discarded_warning = dict(checkpoint=responsible,",
          'complete.F.required_finished_warning_payload'),
]


# These are assertion locations, never expected answers. A difference elsewhere
# cannot qualify the intended fault. Full responses must still compare exactly.
ASSERTION_PATHS = {
    'S_lifetime_by_end': ('reason',),
    'S_tied_record_deduplication': ('lifetimes', 1, 'observations'),
    'S_wrong_sequence_priority': ('reason',),
    'K_inclusive_W': ('cut', 'process_records'),
    'K_split_latch_reopening': ('split_checked_through',),
    'W_nonunique_failure_matching': ('lifetimes', 0, 'observations', 0, 'source_seqs'),
    'W_asymmetric_overlap': ('lifetimes', 0, 'observations', 1, 'ownership'),
    'W_loss_crossing_anchor': ('lifetimes', 1, 'observations', 0, 'duration_ns'),
    'W_truncated_sources': ('lifetimes', 0, 'observations', 0, 'source_seqs'),
    'A_null_to_zero': ('0', 'lifetimes', 0, 'classes', 0, 'scheduler', 'measured'),
    'A_interpolated_window_split': ('2', 'lifetimes', 0, 'classes', 4, 'scheduler', 'measured'),
    'F_wrong_synthetic_terminal': ('figures', 0, 'lifetimes', 0, 'coverage', 'end_ns'),
    'F_omitted_preservation': ('observation', 'status'),
    'F_frozen_silent_boundary': ('figures', 0, 'lifetimes', 0, 'rows', 4, 'ns'),
    'F_blind_finished_restoration': ('figures', 1, 'lifetimes', 0, 'rows', 2, 'scheduler', 'measured'),
    'F_suppressed_warning': ('observation', 'live_checkpoint_warning'),
}


def apply(fault, clean_tree, destination):
    """An absent/duplicate anchor or uncompilable fault is invalid, exit 2."""
    shutil.copytree(clean_tree, destination)
    path = Path(destination) / fault.module
    source = path.read_text(encoding='utf-8')
    count = source.count(fault.anchor)
    if count != 1:
        raise InfrastructureError(f'{fault.name}: anchor count={count}, required=1')
    replacement = fault.replacement
    if fault.name == 'S_wrong_sequence_priority':
        # Reach is recorded at the actual reason-choice computation, not import.
        # The priority tuple is the unique fault anchor; this trace expression
        # makes no additional semantic change.
        replacement += '\n'
    changed = source.replace(fault.anchor, replacement, 1)
    if fault.name == 'S_wrong_sequence_priority':
        reason_anchor = '    for reason in REASONS:\n        if reason in faults:'
        if changed.count(reason_anchor) != 1:
            raise InfrastructureError('priority witness anchor is not unique')
        changed = changed.replace(reason_anchor,
            "    __p0_hit__('S_wrong_sequence_priority')\n" + reason_anchor, 1)
    try:
        compile(changed, str(path), 'exec')
    except SyntaxError as error:
        raise InfrastructureError(f'{fault.name}: mutation syntax failure: {error}') from error
    path.chmod(0o644)
    path.write_text(changed, encoding='utf-8')
    return destination

# Frontier audit faults. These only change temporary candidate computations.
FAULTS += [
    Fault('N1_final_end_inclusive', 'F', 'w1', 'asof.py',
          "final = value is not None and value < entry['h']",
          "final = value is not None and (__p0_hit__('N1_final_end_inclusive') or value <= entry['h'])",
          'complete.F.endpoint_at_h_is_pending'),
    Fault('N1b_duration_inclusive', 'F', 'w1', 'asof.py',
          "final = o['start'] is not None and o['end'] is not None and max(o['start'], o['end']) < entry['h']",
          "final = o['start'] is not None and o['end'] is not None and (__p0_hit__('N1b_duration_inclusive') or max(o['start'], o['end']) <= entry['h'])",
          'complete.F.duration_at_h_is_pending'),
    Fault('N2_permanent_old_h', 'F', 'w2', 'asof.py',
          "            model['boundary'] = cp['W']",
          "            model['boundary'] = cp['W']\n"
          "            if self.last is not None:\n"
          "                for key, entry in model['prepared'].items():\n"
          "                    old = self.last['prepared'].get(key)\n"
          "                    if old is not None and old['h'] is not None:\n"
          "                        __p0_hit__('N2_permanent_old_h')\n"
          "                        retained = sorted(set(old.get('__p0_boundaries', []) + [old['h']]))\n"
          "                        entry['__p0_boundaries'] = retained\n"
          "                        pieces = []\n"
          "                        for segment in entry['base']['segments']:\n"
          "                            left, right = segment['interval']\n"
          "                            edges = [left] + [t for t in retained if left < t < right] + [right]\n"
          "                            pieces += [dict(segment, interval=(a, b)) for a, b in zip(edges, edges[1:])]\n"
          "                        entry['base']['segments'] = pieces",
          'complete.F.old_h_is_not_an_evidence_boundary'),
    Fault('N3_excluded_first_store_anchor', 'A', 'f1', 'waits.py',
          'sources.update(anchor)', "__p0_hit__('N3_excluded_first_store_anchor')",
          'complete.A.raw_first_store_anchor_conflict_membership'),
    Fault('N4_kind61_equal_store_skipped', 'F', 'w1', 'waits.py',
          "        label = 'address_coverage_lost' if kind == 68 else 'store_coverage_lost'",
          "        if kind == 61 and any(r['kind'] == 1 and r['ts'] == record['ts'] for r in records):\n"
          "            __p0_hit__('N4_kind61_equal_store_skipped')\n"
          "            continue\n"
          "        label = 'address_coverage_lost' if kind == 68 else 'store_coverage_lost'",
          'complete.F.equal_h_loss_reopens_closed_fragment'),

]
ASSERTION_PATHS.update({
    'N1_final_end_inclusive': ('observation', 'lifetimes', 0, 'observations'),
    'N1b_duration_inclusive': ('observation', 'lifetimes', 0, 'observations'),
    'N2_permanent_old_h': ('figures', 0, 'lifetimes', 0),
    'N3_excluded_first_store_anchor': ('0', 'lifetimes', 0, 'classes'),
    'N4_kind61_equal_store_skipped': ('observation', 'status'),
})


# A successor at exit+1 must belong to the successor lifetime. A one-tick
# tolerance silently folds it into the predecessor instead.
FAULTS.append(Fault('S_exit_slack_one', 'S', 'exit-plus-one', 'stream_validate.py',
    "index = bisect.bisect_left(exits[record['pid']], record['ts'])",
    "index = bisect.bisect_left(exits[record['pid']], (__p0_hit__('S_exit_slack_one') or max(0, record['ts'] - 1)))",
    'complete.S.successor_at_exit_plus_one'))
ASSERTION_PATHS['S_exit_slack_one'] = ('reason',)

# One tick below the accepted watermark is already late, including spans whose
# raw start is unrelated to their observation stamp.
FAULTS.append(Fault('NF5_late_W_minus_one', 'K', 'late-W-minus-one', 'checkpoint_reader.py',
    "S.observation_stamp(f) < candidate['W']:",
    "(__p0_hit__('NF5_late_W_minus_one') or S.observation_stamp(f) < candidate['W'] - 1):",
    'complete.K.late_record_at_W_minus_one'))
ASSERTION_PATHS['NF5_late_W_minus_one'] = ('certificate', 'reason')

FAULTS.append(Fault('NF2_old_counts_ignored', 'F', 'count-before-stop', 'asof.py',
    "if not old_counts <= set(candidates(new_entry['base'], current['checkpoint'] is None)):",
    "if (__p0_hit__('NF2_old_counts_ignored') or False):",
    'complete.F.final_count_retained_at_actual_finish'))
ASSERTION_PATHS['NF2_old_counts_ignored'] = ('observation', 'live_checkpoint_warning')
