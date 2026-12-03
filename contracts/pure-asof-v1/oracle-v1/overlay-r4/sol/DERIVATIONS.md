# Independent r4 limited delivery

Author: OpenAI Codex independent answerer. Local session identity:
`pure-asof-v1-r4-sol-2026-12-03-independent-01`.
Authored constructor: `answer-r4.py revision 1`, written from the supplied
contracts and scenario inputs in this session. No prior evaluator, answer set,
implementation, source citation target, repository or external source was used.
All paths here are relative to the supplied working directory.

This delivery contains exactly the PERMITTED.tsv witness triples, in their
listed order, and complete R11 O/Q objects for additions 84–88. There are 19
witness objects, 29 O objects and 63 Q objects. No other old answer fields are
returned. Input descriptions and filenames were not used as evidence.

The constructor is deliberately limited to these answer obligations. It is not
a general replacement for S/W/A/K. Its numerical construction handles the store
and recovery-extent grammar of the successful new selectors; direct tests also
handle the permitted old call/snapshot records. K and S facts for the five
additions are proved below from their default fixture bodies. Refused candidate
cuts do not receive numerical projections. The local assertions check delivery
shape, sums, counts, mandatory fields and historical selector stability; they do
not establish a production implementation claim.

## Witness selection from R06

Global DATA ordinals count every record, across DATA blocks, starting at zero.
No checkpoint consumes a record ordinal. Process classification and stamp roles
come from S, K R01/R13 and as-of R02/R04. These fixtures have no exits, so each
pid has lifetime_index 0. Raw ts is used for lifetime assignment and the direct
support-start test; the record's observation stamp is used for cut admission
and h.

For every previously present lifetime with a greatest-sequence horizon h1:

1. Every newly admitted process record with raw ts<h1 fails the first direct
   test, except kind61 anchored to an already selected kind60 hook4 at the same
   ts. This exception waives only this test.
2. Collect the set H of already supplied A R11 pairs at h1. If H is nonempty,
   each new pair at h1 must be a member. A conflict already in H is not a reason
   to reject an equal member; if H is empty, the first acquisition alone is not
   a changed-pair failure. Kind61's counter payload supplies no snapshot.
3. Independently compare final interval classes/named words on the common
   refinement, final count identities/categories/stamps/words, final endpoint
   and duration facts, publishable scheduler segments/triples, retained lifetime
   identity and closed annotations. Open-store pending occupation and unclosed
   annotations have the specified exclusions. A failure of this preservation
   comparison alone supplies no ordinal.
4. Minimize the union of direct-test ordinals across all lifetimes. Do not use
   the first newly selected process record, the first lifetime visited, a loss
   barrier source sequence or the first preservation change as the witness.
   When that union is empty, the witness is null even on a contradiction.

The selected diagnostic is snapshot-wide: earlier still-OK selectors carry its
witness too. Its witness is not selected afresh from an earlier selector's cut.

| Old scenario | Previous h | Newly admitted direct failure | Selected witness | Permitted keys |
|---|---:|---|---:|---|
| 08 | 180 | ordinal3 kind20, ts150<180 | 3 | 1/1, 1/2 |
| 10 | 180 | ordinal3 kind20, ts150<180 | 3 | 1/1, 1/2 |
| 14 | 180 | ordinal3 kind22, ts130<180 | 3 | 1/1, 1/2 |
| 16 | 150 | ordinal2 kind20 supplies (6,20) at150, outside old H={(5,20)} | 2 | 1/1, 1/2 |
| 65 | 150 | ordinal2 kind61, ts120<150, no selected hook4 at120 | 2 | 1/1, 1/2 |
| 69 | 190 | no direct failure; see preservation below | null | 1/1, 1/2 |
| 78 | 180 | ordinal3 kind20, ts150<180 | 3 | 1/1, 1/2, 2/1, 2/2, 2/finished |
| 82 | 180 | actual-tail ordinal3 kind20, ts150<180 | 3 | 2/1, 2/finished |

For 08/10 the newly returned call overlaps the previously completed store
support, qualifying the whole store and call under W R19 and changing old final
occupation. For 14 the file call's support overlaps and disqualifies previously
owned store occupation; its entry-read/ownership evidence also affects the
first-store inference. These preservation failures do not replace the direct
witness. For 16 there is also a conflicted endpoint after admission; equality
of raw ts to h makes the support-start test false, but does not waive the
changed-pair test.

In 69, ordinal5 is kind61 [150,300) anchored at the selected ordinal1 hook4 at150.
Its raw ts150<190 is exempt; it supplies no A snapshot. Ordinal6 is a zero store
at300, with no direct failure. The old hook4 mask ended at the eligible store at
170. The old hook4 barrier had reset store state to unknown, so the nonzero
store170 creates store_wait id3 with null start, observed end180 and null
duration/unknown ownership. Its support [170,180) is final
ownership_not_established with cause start_unknown, and its unattributed
completion at180<h190 and observed end180 are final. (The first kind1 was
zero90, so the later store170 receives no special first-store anchor.) The new
kind61 makes the stores at170,180,190 raw-only and masks that former uncertainty
interval, as well as formerly final outside time [180,190). Final cells and the
final observation/count fail preservation, so attempt2 stops history with a
null witness. The new zero store at300 does not supply a smaller direct ordinal.

In 78, attempt2 stops live history before finish. An accepted finish retains
this diagnostic and witness3; no final comparison restarts history. In 82 there
is only attempt1: admitted actual finish is compared against it, yielding a
final-tail-only diagnostic with certificate_checkpoint null and witness3.
Terminal presence without accepted FINAL is not admitted finish and does not
perform that comparison.

## History, precedence and K facts

K invalidation precedes R06 selector refusal, which precedes eligibility failure;
actual S/admission refusal precedes query validation for finished. For combined
diagnostics, the earliest affected physical attempt wins and K wins a tie.
A K fault on FAILED still has its physical attempt ordinal even if its list of
invalidated CLEAN claims is empty. Schema/evidence/prefix faults have null K
witnesses; record contradictions retain K's ordinal rule. These precedence
rules were considered; none of the five additions has a K reader fault to
compete with R06.

Every new container uses the default descriptor, ordinary DATA, default CLEAN
bodies and, when present, an ordinary successful FINAL. There are no sets,
corruptions, duplicates, truncations, unknown kinds, invalid widths or invalid
windows. Default ring targets assign all preceding process records round-robin
at72 bytes per process record; both reached values equal their targets and
positions are aligned and nondecreasing. All six zero loss baselines/current
sums, individual skips, settings, audit samples, reader/writer errors and sync
receipts satisfy K. Checkpoint stamps increase. There is no reason to infer a
positive sampled counter merely from a kind61 record. K does not require that
inference and kind61 is not a kind68 address-gap certificate contradiction.

For every later process record in these additions, its observation stamp is at
least200 after attempt1: pid8 store250, extent end300, later zero store300, and
any call end300. Thus no K LATE_RECORD is present. No kind68 is present. The
pre-checkpoint selections have complete positive sequences, correct first
flags, ordinary point-pair equality and valid local grammar, with no stop-phase
DATA or actual terminal before a checkpoint. Their K R08 checks and as-of
synthetic-closure S checks succeed. The actual S stream is UNFINISHED before a
terminal; with a single last terminal but no FINAL it is WRITER_STATUS_UNKNOWN;
with accepted successful FINAL it is VALID. There is no unequal duplicated
point pair to trigger the extra as-of admission guard.

All accepted frames scan to EOF. K failure is null and its incomplete streak is
empty throughout: failure_checkpoint null, failure_reasons [], incomplete_count
0, incomplete_since_ns null, incomplete_reason null. K has usable CLEANs,
including after an as-of R06 stop, so NO_CHECKPOINT is absent. R06 contradictions
do not manufacture a K persistent failure or CHECKING_ENDED label.

The descriptor missing-wake baselines and all CLEAN samples are zero. Actual
kind73, when present, is exactly one well-formed zero record. The final latch
remains open. For every successful historical selector here Sc=200; for accepted
finish Sc is the last trusted cursor200. The K-only cursor may have reached400
or450, but stopped as-of history supplies no newer trusted cursor. Neither a
healthy pending tail nor the comparison of200 with finished T500 adds the
SPLIT_NOT_CHECKED observation label.

At the first R06 failure, the failing candidate and every later checkpoint are
refused; the last earlier trusted checkpoint remains selectable using exactly
its own cut. No new baseline is chosen past the stop. Eligibility failure would
likewise stop history and would not suppress a final-tail comparison against the
last earlier trusted state; that conditional branch is not exercised by these
five inputs.

## Reusable complete successful projections

The following profiles specify all successful nested fields and figures used
by the new objects. All pids have lifetime_index0 and exit_ns null. There is no
qualification in any successful profile. Lifetimes, observations, rows and
segments follow R12 order. No interval is coalesced. The numeric word w is
83886081. Every row not assigned positive occupation below has ns=final_ns=0,
empty scheduler reasons, measured=total=(0,0,0), split_ns=not_split_ns=0; named
rows additionally have both count pairs zero unless stated otherwise. The five
structural rows always exist in order unclassified_kernel_call,
ownership_not_established, outside_wait, uncovered, pending. Totals have the
union of named keys, then those same structural rows.

For any positive row its scheduler is aggregated from its actual contributing
segments: split_ns is full publishable length, not_split_ns is the remaining
clipped length; measured is the sum of published triples, or (null,null,null)
when no positive length is split; total is null in every component when any
length is unsplit. Reasons are the sorted distinct union, with no arithmetic
on null child totals. Zero-occupation rows use empty-set zeros, including a
known-word row on which no duration is assigned.

### Profile C7: successful checkpoint1 pid7

Selected records are ordinals0–2: zero at90 seq1, w at100 seq2, zero at150 seq3.
Accounting start90, b200, h150. Coverage has start_ns90, end_ns200,
end_kind checkpoint, reason null. The envelope is [90,200). The snapshots at
90,100,150 are all uniquely (0,0).

Observation id2 is store_wait, word w, word_status store, timing_source
store_probe, ownership store, call_family none, syscall null, observed_at_ns100.
Start is {value:100,state:FINAL}; end is {value:150,state:PENDING}; end_upper is
{value:null,state:UNAVAILABLE}; duration is {value:50,state:PENDING}. End status
is observed. Annotation is episode2, source_seqs [2,3], notes []; its containing
lifetime has annotation_state PENDING and the observation label is exactly
[ANNOTATION_PENDING]. The horizon is not a synthetic stop snapshot.

| Evidence segment | Public class | Word | Cause | Final | Split / complete reason set |
|---|---|---:|---|---|---|
| [90,100) | outside_wait | null | null | true | (10,0,0), [] |
| [100,150) | named_wait | w | null | true | null, [ASOF_HORIZON] |
| [150,200) | pending | null | NO_RECORD_SINCE_H | false | null, [ASOF_HORIZON, ASOF_PENDING, ASOF_SPLIT_NOT_CHECKED, MISSING_SNAPSHOT] |

Thus [0,200] gives coverage.window_ns110, outside_envelope_ns90, pending label
NO_RECORD_SINCE_H, named occupation50/final50, outside10/final10,
pending50/final0. Named observed completed_waits=1 at150, final completed_waits=0
because150 is not strictly below h. All point counts and other six-count
categories are zero. The lifetime and cross-lifetime count objects have both
observed and final groups, including all six mandatory categories.

For [0,500], all these segments and counts are unchanged; coverage.window_ns110,
outside_envelope_ns390; checked_window_ns200 and unchecked_window_ns300 add the
Q label UNCHECKED_WINDOW. For [0,200], those lengths are200 and0 and Q labels [].
For [100,150], only the full named segment contributes: coverage.window_ns50,
outside_envelope_ns0, labels [], named ns=final_ns50, scheduler withheld solely
by ASOF_HORIZON; every count is zero because t150 is excluded by the query's
right edge. Its checked length50 and unchecked length0. No WINDOW_CUT arises
for these C7 windows because their positive intersections are full segments.

### Profile C8: checkpoint1 pid8 when already present

In 85/88, pid8 has seq1 zero90 and seq2 zero150, so a90,b200,h150 and unique zero
pairs at90,150. ObservationLifetime has annotation_state PENDING but
observations=[]; it has no named rows. Segment [90,150) is outside_wait, word
and cause null, final true, split null with [ASOF_HORIZON]. Segment [150,200)
is the same pending segment/reason set as C7. For [0,200], coverage110,
outside-envelope90, outside occupation60/final60, pending50/final0, counts all
zero and figure label NO_RECORD_SINCE_H. The absence of reconstructed waits
does not remove this raw-evidence lifetime.

For 85/88, totals sum C7+C8: named50/final50, outside70/final70,
pending100/final0. The outside scheduler has split_ns10, not_split_ns60,
measured(10,0,0), total all null, reasons [ASOF_HORIZON]. Pending reasons are
unchanged under union. Counts equal C7's observed completion1/final0. Totals
state is SO_FAR, with exactly one named row w and all five structural rows.

### Profile F: admitted actual finish in 86/87

All accepted actual DATA are evaluated independently. T500, a7=90, b7=500,
h7=300, a8=250, b8=500, h8=250. No exit is inferred. Ordinary A segmentation is
used, all cells and non-null facts/counts are final, no pending replacement.
Both lifetime annotation states are FINAL and their qualifications are [].

The kind61 barrier at150 precedes the zero store at150, which is raw-only
inside [150,300). It interrupts the w fragment at150. Pid7 observation id2 is
therefore diagnostic, word w, word_status store, timing_source store_probe,
ownership unknown, call_family none, syscall null, observed_at_ns100.
Start is {value:100,state:FINAL}; end, end_upper and duration are each
{value:null,state:UNAVAILABLE}; end_status unobserved. Annotation is episode2,
source_seqs [2,4], notes [store_coverage_lost], labels []. Pid8 has observations
[]. The eligible zero store at300 establishes zero, not a missing completion.

A R11 still uses the raw-only store snapshot at150; it does not filter
snapshots through W store eligibility. Pid7 has unique zero pairs at
90,100,150,300; pid8 has a unique zero pair at250. Kind61 supplies no pair, and
terminal500 supplies no pair.

| Pid | Evidence segment | Class | Word | Cause | Split / ordinary complete reason set |
|---:|---|---|---:|---|---|
| 7 | [90,100) | outside_wait | null | null | (10,0,0), [] |
| 7 | [100,150) | ownership_not_established | w | end_unobserved | null, [OWNERSHIP_NOT_ESTABLISHED] |
| 7 | [150,300) | uncovered | null | null | null, [UNCOVERED] |
| 7 | [300,500) | outside_wait | null | null | null, [MISSING_SNAPSHOT] |
| 8 | [250,500) | outside_wait | null | null | null, [MISSING_SNAPSHOT] |

Every segment has final true. Figure-lifetime labels are [] and there is no
pending occupation. Pid7 still has a named w row because the diagnostic retains
its numeric word, but the row's occupation and counts are zero.

For window [0,200], pid7 coverage110/outside-envelope90; uncertainty50/final50,
outside10/final10, uncovered50/final50. The uncovered segment retains evidence
boundaries150,300 and clipping150,200, so its reasons are [UNCOVERED,WINDOW_CUT].
Pid8 remains in the output with coverage0/outside-envelope200 and empty segments,
all structural rows zero. Totals equal these pid7 rows. The unknown-end
disposition at barrier150 increments ends_not_observed to1 in both observed and
final counts; completed_waits is zero. Pending rows remain zero.

For window [0,500], pid7 coverage410/outside-envelope90; outside210/final210,
uncertainty50/final50, uncovered150/final150. Pid8 coverage250/outside-envelope250,
outside250/final250. Totals: outside460/final460 with split_ns10, not_split_ns450,
measured(10,0,0), total all null, reasons [MISSING_SNAPSHOT]; uncertainty50 with
null measured/total and [OWNERSHIP_NOT_ESTABLISHED]; uncovered150 with null
measured/total and [UNCOVERED]. All other occupation is zero. The unknown-end
count remains1, all other count categories zero. No query cut occurs.

For window [100,150], pid7 coverage50/outside-envelope0, only the complete
uncertainty segment50/final50 contributes, with [OWNERSHIP_NOT_ESTABLISHED].
Pid8 coverage0/outside-envelope50, all rows zero. The barrier150 count is outside
the query, so all observed and final counts are zero. Q checked50, unchecked0.

Every successful finished Q has checked length equal to its query length,
unchecked0 and labels [LIVE_CHECKPOINT_CONTRADICTED]. Totals state is
FINISHED_RECORDED. The final cursor200 does not restrict ordinary A splits when
the actual final latch is open. O6's individual restoration test preserves the
old [90,100) outside triple: identity, complete boundaries, class, word and unique
actual pairs agree and yield(10,0,0). It is also independently publishable by
ordinary A here. The old [100,150) named segment had no published triple, and its
actual class differs; no triple is copied into its uncertainty support. The
warned finish is not a preservation success for the old named class.

## Complete O/Q enumeration and scenario-specific derivation

Every O includes its exact scenario, zero-based snapshot_index, concrete
checkpoint and canonical key; every Q additionally includes its ordered window,
window_index, key and observation_key. There is no literal current key. All
arrays are ordered, and every refusal has boundary_ns and split_checked_ns null,
Q checked/unchecked lengths null, lifetimes [], Q totals null, Q labels [].
Successful top-level reason and refusal_checkpoint are null. No warning payload
occurs in any Q or any O other than the two successful finished O objects.

All successful checkpoint objects use C7 (plus C8 only where stated), boundary
and cursor200 and totals SO_FAR. All historical numerical projections remain
identical across snapshots, including at the accepted finish. Snapshot-wide
diagnostics, recording labels and current resolution can change independently.
Observation label sets below are combined with CHECKED and SO_FAR exactly on
status OK. Add CHECKPOINT_EVIDENCE_INVALID exactly when a diagnostic exists.
Add LIVE_CHECKPOINT_CONTRADICTED exactly on successful warned finished O.
The selected recording label always occurs once and all labels are sorted.

### 84

Snapshots are original block-prefix counts2 and4. Snapshot0 enumerates1;
snapshot1 enumerates1,2. Windows=[[0,200]], hence3 O and3 Q objects. The actual
stream is INVALID/UNFINISHED, scan EOF, source unknown, terminal_present false,
final_writer_evidence_present false at both snapshots. The recording label is
TERMINAL_EVIDENCE_NOT_PRESENT.

At snapshot0, no diagnostic exists: certificate_reason, certificate_checkpoint,
witness_record are null. Selector1 is OK/current1 with C7.
At snapshot1, new ordinal3 is pid8's first store250, so it has no prior lifetime
comparison. New ordinal4 is pid7 kind61 [140,300), raw ts140<h150, with no hook4
exception. It is the only direct failure; ordinal5 zero300 does not fail.
The extent also changes old final named occupation on [140,150) and interrupts
the fragment. Diagnostic is RETROACTIVE_EVIDENCE/checkpoint2/witness4.
Selector1 remains OK/current1/C7; selector2 is CERTIFICATE_INVALID with reason
RETROACTIVE_EVIDENCE/refusal_checkpoint2. No finished selector is enumerated and
no warning payload exists.

### 85

The same snapshot/selector/window enumeration gives3 O and3 Q objects. Source,
actual stream/evidence/scan/recording label are exactly the no-terminal facts
of84. Successful selector1 includes C7 and C8; totals are their summed profile.
Snapshot0 has no diagnostic.

At snapshot1, pid7's new ordinal5 kind61 starts at150=h150, so no support-start
failure; it supplies no snapshot. Nevertheless its barrier makes the old store
fragment diagnostic over [100,150), changing a previously final named cell to
uncertainty, so preservation fails. New pid8 ordinal6 is kind20 [140,300),
ts140<h150: it supplies the direct failure and global witness6. Ordinal7 is
pid7 zero300, with no direct failure. Diagnostic is
RETROACTIVE_EVIDENCE/checkpoint2/witness6. Selector1 remains OK/current1; selector2
is CERTIFICATE_INVALID, reason RETROACTIVE_EVIDENCE/refusal_checkpoint2.
The earlier ordinal5 preservation change cannot become a witness.

### 86

Snapshots2,3,4,5 yield selectors [1], [1], [1,finished], [1,finished], respectively:
6 O and12 Q for windows [0,200],[0,500]. Source is closed. Every successful
checkpoint result is C7. At snapshots0/1 there is no terminal/FINAL, actual
INVALID/UNFINISHED and recording label ENDED_WITHOUT_TERMINAL. At snapshot2 the
terminal exists but FINAL does not; actual INVALID/WRITER_STATUS_UNKNOWN,
recording label FINAL_WRITER_EVIDENCE_NOT_PRESENT. At snapshot3 both are present,
actual VALID/reason null, recording label RECORDING_COMPLETE. Scan EOF always.

There is no second checkpoint. At snapshot1 the newly appended extent [150,300)
and pid8 store250 do not trigger K invalidation. An unfinished tail is not a
trusted comparison, so no R06 diagnostic appears at snapshots0,1,2. Current is1.
The snapshot2 finished O and its two Q are FINISHED_INVALID with reason
WRITER_STATUS_UNKNOWN, refusal_checkpoint null and the full refusal null/empty
matrix. Terminal presence cannot supply successful final writer evidence.

At snapshot3, admitted actual finish is compared against C7. The pid7 extent
ordinal4 starts at h150, not below, and has no snapshot; ordinal5 zero300 also
passes both tests. New pid8 ordinal3 has no previous lifetime. Thus the direct
union is empty. Preservation fails on old final named [100,150), now uncertainty.
Diagnostic RETROACTIVE_EVIDENCE has certificate_checkpoint null and witness null.
Current is finished. Selector1 stays OK using C7, with the snapshot-wide
diagnostic; finished is FINISHED_OK with full F and null top-level refusal
fields. Its warning is exactly checkpoint1, W_ns200, W_state VALIDATED,
reason RETROACTIVE_EVIDENCE. This is the last trusted checkpoint used for the
final-tail-only comparison; it is not misreported as an R06 stopping attempt.

### 87

Snapshots2,4,5,6,7 give selector lists [1], [1,2], [1,2,3],
[1,2,3,finished], [1,2,3,finished]. This gives14 O and42 Q for ordered windows
[0,200],[100,150],[0,500]. Source is closed and successful checkpoint figures
are C7. Prefixes before terminal have actual INVALID/UNFINISHED, both evidence
booleans false and label ENDED_WITHOUT_TERMINAL. At snapshot3, terminal true,
FINAL false, actual INVALID/WRITER_STATUS_UNKNOWN and recording label
FINAL_WRITER_EVIDENCE_NOT_PRESENT. At snapshot4 both evidence booleans are true,
actual VALID/reason null and label RECORDING_COMPLETE. Scan EOF throughout.

Snapshot0 has no diagnostic. At snapshot1, the new extent ordinal4 has ts150=h150,
no point pair, and no direct failure. Ordinal3 is a new pid8 and ordinal5 is zero
at300. The same changed final named cell as86 fails preservation at attempt2,
so the snapshot diagnostic is RETROACTIVE_EVIDENCE/checkpoint2/witness null.
This stop persists at snapshots2,3,4; attempt3 at450 is not a new trusted baseline.
Selectors2/3 are CERTIFICATE_INVALID, reason RETROACTIVE_EVIDENCE and
refusal_checkpoint2 wherever enumerated; selector1 remains OK. Current is1 through
snapshot3. The snapshot3 finished selector and all three Q are FINISHED_INVALID
with reason WRITER_STATUS_UNKNOWN and null refusal_checkpoint, despite the
retained certificate diagnostic. R03 applies actual finish refusal here.

At snapshot4 current becomes finished. Finish is FINISHED_OK with F for all
three windows and retains the original checkpoint-stop diagnostic; no further
final-tail comparison is used to replace it. The warning identifies stopping
attempt2, W_ns400, W_state VALIDATED, reason RETROACTIVE_EVIDENCE. It does not
identify attempt1, attempt3, witness null or T500. Historical selectors2/3 stay
refused and selector1 continues to use its original cut. No live certification
is reopened by the accepted finish.

### 88

Snapshots2/4, one window [0,200], selector lists [1] and [1,2], give3 O and3 Q.
Source unknown, actual INVALID/UNFINISHED, no terminal/FINAL, scan EOF, recording
label TERMINAL_EVIDENCE_NOT_PRESENT. Selector1 includes C7+C8. Snapshot0 has no
diagnostic. At snapshot1 new ordinal5 pid8 kind20 [140,300) and ordinal6 pid7
kind61 [140,300) both fail raw ts140<h150. Global minimum5 wins even if a
lifetime-order scan encounters pid7 ordinal6 first. The preservation change in
pid7 is additional evidence, not an alternate ordinal. Diagnostic is
RETROACTIVE_EVIDENCE/checkpoint2/witness5. Selector1 stays OK/current1; selector2
is CERTIFICATE_INVALID with reason RETROACTIVE_EVIDENCE/refusal_checkpoint2.

## Executed local checks and property applicability

`python3 -I -B answer-r4.py` constructs all artifacts deterministically using
exact Python integers. Its assertions executed for the returned artifacts:
canonical unique O/Q keys, the19 permitted triples, closed top-level and nested
field sets in the exercised schemas, conditional warning presence, fact null
states, sorted reason/label sets, positive-segment partition sums, row sums,
count sums, complete-segment triple sums, query lengths, totals, refusal nulls
and empties, and equal historical numerical projections across snapshots.
Manual contract derivation above supplies independent boundary/count/reason
calculations and the K/S acceptance argument. No S/W/A/K implementation was
imported or run, and there is no differential comparison with external results.

| As-of property | Applicability and execution limit |
|---|---|
| P01 | Entire requested projection constructed from R13; external differential evaluator NOT_RUN. |
| P02 | Partition/occupation assertions executed on every successful returned Q; annotations allocate no extra support. |
| P03 | C7/C8 pending tails checked; no open-store case among the successful new cuts. |
| P04 | Preservation comparison identifies the supplied contradictions; no later contradictory state is trusted. |
| P05 | There is no second trusted checkpoint in the new histories; no nontrivial monotonic-growth execution claimed. |
| P06 | Published checkpoint endpoints strictly before200 checked; only C7 [90,100) publishes and its end is also strictly below h150. No exited lifetime case here. |
| P07 | Published triples sum to whole segments; F's clipped loss segment gets WINDOW_CUT. |
| P08 | Count predicates checked, especially completion150 at h and excluded t150 in [100,150]. No synthetic-stop counts emitted. |
| P09 | No incremental reader implemented/run; NOT_RUN. |
| P10 | No rebatched encoding generated/run; NOT_RUN. |
| P11 | Closed and unknown inputs use their required labels; no disposition-mutation experiment run. |
| P12 | Warned-finish branch derived independently as F and individual old triple checked; un-warned preservation branch absent. Changed old class is a contradiction, not a preservation success. |
| P13 | Historical cuts remain unchanged with uncertified tail and without FINAL; no ordinary positive-counter/failed-close new fixture. |
| P14 | New pid8 kept separately; no lifetime merging. No generated new-lifetime old-window metamorphic experiment. |
| P15 | Exact integer construction; supplied files only read. No runtime upstream identity/nonmutation harness run. |
| P16 | No derived eligibility failure in new scenarios; NOT_EXERCISED. |
| P17 | Executed shape/null/order assertions for every exercised schema; unused variants are not claimed covered. |
| P18 | Historical successful O lifetimes and complete Q figures checked equal across snapshots. |
| P19 | Current resolutions and finish priority checked; no current literal emitted. |
| P20 | O/Q multiplicity and identities checked:29 O,63 Q; two warning payloads in successful finished O only. |

K's byte-level incremental/rebatch/corruption properties, real recordings,
operation traces, barrier qualification, live publication, sync durability,
platform integration and all production r4 executable claims remain NOT_RUN.
No tolerance, contract, scenario or immutable upstream input was edited.
