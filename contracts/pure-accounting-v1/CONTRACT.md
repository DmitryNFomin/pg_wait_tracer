# pure-accounting-v1

Revision r2. Refs #1007.

Consumer: accounting and window evaluation in U6.

This contract consumes pure-stream-v1 revision r3 and pure-waits-v1 revision r2, supplied to answer-writers as STREAM-CONTRACT.md and WAITS-CONTRACT.md. Their validity, identities, observations, ownership decisions and declared limits remain unchanged.

This contract accounts for recorded evidence. It does not certify complete physical wait populations. Storage, publication, aggregation across backends, display and wait-name lookup are excluded.

## Authority and sources

The revision request's lead ruling controls this revision. All eight ordered changes in the challenge are adopted.

Source abbreviations:

- `K` = `tests/results/session-20261122-killtest/flagtest-20261123/killtest16`
- `B` = `K/j15/k22.bpf.c`
- `U` = `K/j15/k22.c`
- `J` = `K/j12/rq-diag/RESULT.md`
- `D` = `K/DECISIONS-A-E-comment.md`
- `H` = `docs/PURE_TRACING_MVP_HANDOVER_2026-11-28-v2.md`
- `W` = `tests/results/pure-mvp/u1b/bundle-r2/CONTRACT.md`
- `S` = `tests/results/pure-mvp/u1/bundle-r3/CONTRACT.md`

A citation such as `B:249` denotes that file and line. Citations establish provenance; answer-writers must not open the cited sources.

## Input and output

### R01 — Runtime input and upstream refusal

Runtime input consists of:

1. One stream result conforming to S section 9.
2. The corresponding waits result for that exact stream, conforming to W.
3. One query window.
4. The scenario identifier and zero-based window index supplied by the evaluation harness.

Mismatched or partially populated runtime objects are outside this interface's domain. There is no default for a missing runtime field.

For an INVALID stream, return the R04 object with `status="INVALID_STREAM"`, the unchanged upstream refusal `reason`, `missing_wake=null` and `lifetimes=[]`. Calculate no accounting and salvage no lifetime. Do not copy the waits refusal into the answer.

Upstream refusal takes precedence over invalid-window handling.

### R02 — Fixtures and defaults

Each scenario has exactly `id`, `description`, `inputs`, `records` and `windows`.

`inputs` supplies the two writer inputs defined by S. Neither has a default; S determines the result when one is absent.

Expand compact records according to S: omitted wire fields are zero, `kind` is mandatory, and optional `text` has exactly its upstream meaning. No additional record shorthand exists.

`windows` is an ordered, nonempty array. Evaluate each entry independently. There is no implicit whole-run window.

Scenario identifiers and descriptions supply no evidence. Missing optional run records remain missing. Metadata and diagnostic zeros do not supply accounting snapshots or counter values.

### R03 — Windows and evaluation order

A window must be a JSON array containing exactly two integer tokens `[l,r]`, satisfying:

`0 <= l < r <= 18446744073709551615`.

Booleans, nulls, strings, fractions, negatives, missing elements and extra elements are invalid.

After R01, an invalid window returns the R04 object with `status="INVALID_WINDOW"`, `reason="INVALID_WINDOW"`, `missing_wake=null` and `lifetimes=[]`.

For valid input and window:

1. Preserve lifetime identities and determine run-wide missing-wake evidence.
2. Determine lifetime envelopes.
3. Collect supports and loss masks.
4. Construct the partition and segments.
5. Collect snapshots and lifetime qualifications.
6. Intersect segments with the window and determine scheduler availability.
7. Count observations using their prescribed stamps.
8. Emit the closed, sorted answer.

Supports, masks, segmentation, uncertainty subrow keys and qualifications are determined before querying. Qualifications are window-independent. Scheduler reasons are evaluated for segments having positive intersection with the particular window.

### R04 — Closed answer schema

Every evaluation returns exactly one JSON object. No fields are omitted.

`Triple` means an object with exactly `on_cpu_ns`, `run_queue_ns` and `asleep_ns`. Each member is a nonnegative integer or null, as specified by R15.

This is the single field table for the accounting answer.

| Object | Field | Type and exact meaning |
|---|---|---|
| answer | `scenario` | Scenario id, unchanged |
| answer | `window_index` | Zero-based window index |
| answer | `status` | `OK`, `INVALID_STREAM`, or `INVALID_WINDOW` |
| answer | `reason` | Null for OK; unchanged S refusal reason for INVALID_STREAM; `INVALID_WINDOW` otherwise |
| answer | `missing_wake` | R12 object for OK; null otherwise |
| answer | `lifetimes` | R05 lifetime objects for OK; empty otherwise |
| missing_wake | `state` | `absent`, `zero`, `positive`, or `multiple` |
| missing_wake | `value` | Single kind-73 `end`; null when absent or multiple |
| missing_wake | `rq_direction` | `downward_bias` if any kind-73 `end` is positive; `not_asserted` otherwise |
| missing_wake | `reason` | `MISSING_WAKE_COUNTER` when absent; `MULTIPLE_WAKE_COUNTERS` when multiple; null otherwise |
| lifetime | `pid` | Upstream pid |
| lifetime | `lifetime_index` | Upstream lifetime index |
| lifetime | `coverage` | Coverage object below |
| lifetime | `qualifications` | Sorted distinct R22 strings |
| lifetime | `classes` | Ordered class rows below |
| lifetime | `counts` | Lifetime count object below |
| coverage | `start_ns` | First accounting-evidence stamp, or null |
| coverage | `end_ns` | Boundary b from R05 |
| coverage | `end_kind` | `exit` or `stop` |
| coverage | `window_ns` | Window intersection length with the envelope |
| coverage | `outside_envelope_ns` | `r-l-window_ns`; window-coordinate length, not process occupation |
| coverage | `reason` | `NO_ACCOUNTING_EVIDENCE` if start is null; null otherwise |
| class row | `class` | `named_wait`, `unclassified_kernel_call`, `ownership_not_established`, `outside_wait`, or `uncovered` |
| class row | `word` | Numeric wait word for named_wait; null otherwise |
| class row | `ns` | Window-clipped occupation assigned to the row |
| class row | `scheduler` | R15 scheduler object |
| class row | `counts` | Named-count object for named_wait; null otherwise |
| class row | `subrows` | Ordered uncertainty subrows for ownership_not_established; null otherwise |
| uncertainty subrow | `cause` | One R07 cause |
| uncertainty subrow | `word` | Numeric word selected by R09, or null |
| uncertainty subrow | `ns` | Window-clipped occupation assigned to this subrow |
| uncertainty subrow | `scheduler` | R15 scheduler object |
| named counts | `basis` | Always `observed` |
| named counts | `completed_waits` | R17 count for this word |
| named counts | `point_events` | R18 count for this word |
| scheduler | `basis` | Always `measured` |
| scheduler | `split_ns` | Occupation whose entire segment has a publishable split |
| scheduler | `not_split_ns` | Remaining occupation |
| scheduler | `measured` | Triple for the split subset |
| scheduler | `total` | Triple for the entire row or subrow |
| scheduler | `reasons` | Sorted distinct R14 reasons |
| lifetime counts | `basis` | Always `observed` |
| lifetime counts | `observed` | Object with the six integer fields below |
| lifetime counts | `population_totals` | Always null |
| lifetime counts | `reason` | Always `POPULATION_NOT_CERTIFIED` |
| counts.observed | `completed_waits` | Sum of named-row completed_waits, never separately reconstructed |
| counts.observed | `point_events` | Sum of named-row point_events, never separately reconstructed |
| counts.observed | `unclassified_calls` | R19 |
| counts.observed | `ends_not_observed` | R20 |
| counts.observed | `open_at_stop` | R20 |
| counts.observed | `unattributed_completions` | R17 |

All integers use mathematical integer arithmetic. Object-key order is immaterial; array order is material.

Each lifetime contains one named row for every numeric word in its W observations, including words appearing only in points or uncertain observations. Raw-only words do not create named rows. Sort named rows numerically. Follow them with exactly one row of each class, in this order:

1. `unclassified_kernel_call`
2. `ownership_not_established`
3. `outside_wait`
4. `uncovered`

`ownership_not_established` is retained as a structural identifier. Its meaning is occupation for which a start, end or owner is not established by the rules below. It does not assert that W marked every contributing observation's ownership unknown. Its subrows distinguish those cases; this identifier is not a prescribed display label.

For uncertainty subrows, construct the set of `(cause,word)` keys selected by positive-length R09 segments over the entire envelope, before window clipping. Emit one subrow for each key, including a zero row when this window misses its segments. Sort by ascending ASCII cause, then null word before numeric words in ascending order. Emit `[]` if there are no such segments.

The uncertainty parent is a subtotal of its subrows, not additional occupation. Compute its `ns` and scheduler object from the union of their segments under R15. Sum only top-level class rows when checking the partition length.

A zero named-row occupation means zero attributed occupation under this partition. It does not certify absence of physical waits. Uncertainty `ns` is support occupation, never a completed-wait duration.

The INVALID_STREAM reason vocabulary is exactly S section 7's vocabulary.

## Coverage, supports and partition

### R05 — Lifetime isolation and envelope

Use every upstream lifetime, sorted numerically by `(pid,lifetime_index)`. Never join lifetimes of a reused pid.

Let T be the terminal kind-78 stop stamp. Let b be the earlier of T and the lifetime's exit stamp, if an exit exists; otherwise b=T.

`end_kind="exit"` exactly when an exit exists at or before T, including equality. Otherwise it is `stop`.

Accounting-evidence kinds are:

`1,20,22,30,31,32,50,53,54,61,62,63,66,67,68`.

Their evidence-start stamp is `ts`. Let a be the least such stamp at most b. If none exists, `start_ns=null`, the envelope is empty and the coverage reason is NO_ACCOUNTING_EVIDENCE. Otherwise the envelope is `[a,b)`. Equality a=b is permitted.

A retained call start establishes evidence at its recorded `ts`, regardless of delivery position. Loss extents can establish an envelope. Diagnostics alone, including kinds 2,40,41,42,60,64, cannot.

No process birth, attachment stamp or initial zero cumulative baseline is inferred.

### R06 — Exterior time

Before a, process existence and occupation are not supplied. After exit, time is outside that lifetime. After stop for a survivor, time is outside recorded coverage. These regions are outside the accounting envelope and enter none of the five occupation classes.

`coverage.window_ns` is the intersection length with `[a,b)`, or zero when a is null.

`outside_envelope_ns` measures the remainder of the requested window. It must not be added across lifetimes or described as process occupation. A gap between reused-pid lifetimes belongs to neither lifetime.

Counts are independent of positive occupation. An observation at b can count in a window beginning at b.

### R07 — Supports and uncertainty causes

A support is a half-open interval for partitioning occupation, not necessarily a wait duration.

Construct supports as follows:

- W `completed_kernel_call`: `[start,end)`.
- W `unclassified_call`: `[start,end)`.
- W `end_not_observed` kernel call: `[start,end_upper)`.
- W `open_at_stop` kernel call: `[start,T)`.
- W point: empty support at `observed_at`.
- Every store fragment starts its support at `observed_at`, including when `start=null`.
- A store fragment with observed end ends its support at `end`.
- A store fragment with bounded unobserved end ends its support at `end_upper`.
- A store fragment open at stop ends its support at T.
- A loss-interrupted store fragment ends its support at its interrupting barrier's `ts` field.
- A stop-before-observation store diagnostic has empty support at `observed_at`.

For a loss-interrupted fragment, its interrupting stamp is the least raw `ts` at or after `observed_at` among its `source_seqs` naming kind 61, kind 68, or kind 60 with hook 4. W supplies at least one such source. Use `ts`, not the span record's observation stamp `end`.

Also construct raw call supports `[ts,end)` for kinds 62/63.

For each raw kind 67 at sequence q:

- If a preceding positive-sequence record exists in the same lifetime, choose the one with greatest sequence below q.
- Its observation stamp p is `end` for kinds 20,22,53,54,61,62,63,66,68, and `ts` for other sequenced kinds.
- Add uncertainty support `[p,kind67.ts)`.
- If there is no predecessor, add empty support at `kind67.ts`.
- Ignore unsequenced records when selecting the predecessor.
- Its word is null and cause is `start_unknown`.

This is a conservative accounting support, not an inferred entry or wait duration. Kind 67 records an exit without a retained matching start (`B:242–250`). The preceding sequenced observation supplies the recorded partition boundary. A preceding kind 66 at the same exit stamp yields empty additional support; its own support already retains its uncertainty.

An interval whose end is at or before its beginning has zero length. Keep original supports for conflict and completion-category decisions; clip them to the envelope for occupation.

The uncertainty-support set contains:

1. Every kind-66 and kind-53/54 support.
2. Every W `completed_kernel_call` and `unclassified_call` whose ownership is `unknown`.
3. Every store-fragment support except a `store_wait` with ownership `store` and non-null duration.
4. The whole support of a raw kind-62/63 outcome participating in a W call or store conflict, as defined below.
5. Every kind-67 support above.

For item 4, a raw-only call participates when its sequence appears in the source set of a W call carrying `call_overlap`, or of a W store fragment carrying `store_call_overlap`. Also include strictly overlapping pairs whose two outcomes are both raw-only kinds 62/63. For those raw-only pairs use W's predicate:

`max(s1,s2) < min(e1,e2)`.

Do not re-derive conflicts already represented by W notes.

The closed cause vocabulary is:

- `open_at_stop`: W end_status is unknown_at_stop.
- `end_bounded`: W end_status is unobserved_bounded.
- `start_unknown`: a store fragment has null start, or the support comes from kind 67.
- `ownership_conflict`: a reconstructed kernel call has ownership unknown; a store fragment has store_call_overlap; or the support is a conflicting raw kind-62/63 outcome.
- `end_unobserved`: a loss-interrupted store diagnostic has end_status unobserved and its R07 barrier.

The fifth cause is necessary because W explicitly says a loss interruption is neither an observed end nor an end bound.

A support can satisfy several causes. Its selected cause is the first matching entry in this priority list:

`ownership_conflict`, `end_unobserved`, `start_unknown`, `end_bounded`, `open_at_stop`.

For a W-derived support, its candidate word is W's numeric word, or null when W says unknown. Raw-only supports and kind-67 supports have null candidate word.

The cause name ownership_conflict includes an upstream unknown-ownership flag or loss qualification; it does not assert that two observed owners necessarily competed.

### R08 — Loss masks and barriers

Loss masks are the union of:

- Every kind-61 `[ts,end)`.
- Every kind-68 `[ts,end)`.
- For each kind-60 hook-4 failure, `[ts,t)`, where t is the first eligible kind-1 store stamp at or after that failure and at or before b; if none exists, t=b.

Store eligibility is exactly W R18:

- Inside any kind-61 interval, no kind-1 record is eligible.
- Inside kind-68 loss, only flag-64 stores are eligible.
- Outside both, stores with or without flag 64 are eligible.

All interval membership is half-open: `ts <= t < end`. Barriers precede stores at equal stamps. Consequently, a hook-4 failure and eligible store at the same stamp create an empty mask but still interrupt the prior fragment.

The frozen store path opens a gap at failure and closes it at the next successful store (`B:493–499`, `B:510–511`).

For occupation, clip masks to the envelope and take their union. For R17 use the original masks, before envelope or window clipping. Empty masks do not intersect a support.

Loss has priority even over on-store evidence inside address loss. W may reconstruct a fragment there; accounting still classifies masked time as uncovered.

Zero-length loss records consume no time but remain barriers for W and segment construction. Their payloads do not create waits or word transitions.

### R09 — Class and subrow precedence

Partition only `[a,b)`. For each elementary interval, apply the first matching rule:

1. In a loss mask: `uncovered`.
2. In any uncertainty support: `ownership_not_established`.
3. In a W completed_kernel_call with ownership kernel, or store_wait with ownership store and non-null duration: `named_wait` for its numeric word.
4. In a W unclassified_call with ownership kernel: `unclassified_kernel_call`.
5. Otherwise: `outside_wait`.

For rule 2, consider every uncertainty support covering that interval. Select the highest-priority cause under R07. Select a numeric word only if every covering uncertainty support has the same numeric candidate word. Otherwise select null. Thus distinct words, or a known word competing with an unknown word, do not acquire an arbitrary owner. This selection determines the uncertainty subrow.

Whole supports of qualified calls remain uncertain, including their non-overlapping remainders. Loss masks still win on their intersections. No endpoint uncertainty becomes named-wait duration merely because the word or scheduler totals are known.

Named store occupation starts at its observed start, never before its first observation.

Outside-wait is the complement of captured wait, uncertainty and loss supports. It is not proof that uncaptured physical waits were absent.

Disjointness follows from choosing exactly one ordered rule and, for uncertainty, one subrow key. Exhaustiveness follows from the final complement rule. Parent uncertainty totals do not add another allocation.

This partition proof is not a proof of scheduler accuracy.

### R10 — Segments

Construct segments before applying windows.

Collect within `[a,b]`:

- a and b;
- every support beginning and end;
- every loss-mask beginning and end;
- every kind-61/68 barrier `ts` and hook-4 failure `ts`;
- every R11 snapshot stamp.

Sort unique boundaries. Adjacent distinct boundaries define segments. Assign each by R09. Do not coalesce adjacent segments merely because their class, word or cause agrees.

Zero-length supports add their stamp when it lies in `[a,b]`, but consume no time.

Kinds 2,40,41,42,64 and kind 60 other than hook 4 add no boundary merely by having timestamps. Diagnostic scheduler transitions are not an alternate split algorithm.

## Scheduler accounting

### R11 — Snapshot roles

A snapshot is a cumulative pair `(P,S)` at one stamp.

Use only:

- Kinds 20,22,53,54,62,63,66: `(pre0,slp0)` at `ts`, `(pre1,slp1)` at `end`.
- Kinds 1,30,31,32,50,67: their duplicated point pair at `ts`.
- Kind 68 with reason 1 or 2: its duplicated point pair at `end`, never at `ts`.

Kind-68 reason 3 supplies no snapshot.

No other kind supplies snapshots. In particular, kind 61 contains counters, kind 60 failure payload, kind 64 pointer/birth evidence, kind 73 a count, and kind 78 write-error/completion evidence. Kinds 2,40,41,42 contain no cumulative totals.

A recorded zero pair is evidence; an absent pair is not zero.

Sources: `B:208–221`, `B:232–233`, `B:269–272`, `B:347–348`, `B:376–397`, `B:425–444`, `B:499–511`, `B:594`; stop construction `U:700–724`.

### R12 — Wake splitting and missing-wake evidence

S requires flag 16 on ordinary sequenced records. Unsupported mode is upstream refusal. Flag-zero scheduler diagnostics do not disable ordinary wake splitting.

The frozen scheduler charges:

- Runnable switch-out to P.
- Sleeping switch-out with a retained wake stamp: switch-out-to-wake to S, wake-to-run to P.
- Sleeping switch-out without a wake stamp: the whole stretch to S, incrementing the missing-wake counter on that switch-in.

Sources: `B:539–555`, `B:563–573`.

Without wake splitting, P would omit the wake-to-run part after sleeping switch-out. This version does not accept or relabel that mode.

Examine all kind-73 records:

- None: state absent, value null.
- Exactly one, end zero: state zero, value 0.
- Exactly one, end positive: state positive, value end.
- More than one: state multiple, value null.

Only state zero permits scheduler triples. Absent is not zero. Multiple records are neither summed nor resolved by choosing one.

Any positive record declares run-wide downward bias in recorded run-queue allocation from this mechanism, with the corresponding allocation to asleep. It identifies no lifetime, segment or window. Withhold all scheduler components for every positive-length segment throughout the run.

This is deliberately conservative for on-CPU: missing the wake stamp changes the distribution between P and S but not P+S, so the on-CPU remainder is unaffected by this mechanism (`B:553–555`). Revision r2 nevertheless withholds it with the other components. This is a declared policy limit, not a claim that CPU is corrupted.

The supplied challenge found a positive counter in 0 of 86 kept recordings. Revisit this policy when positive recorded evidence exists; there is no CPU-only mode in r2.

The direction is not a numerical lower bound against the kernel counter. Other discrepancies have both signs. A zero counter is not proof of exactness; the stop-copy fallback does not increment it (`U:700–706`).

### R13 — Arithmetic checks and equal-stamp conflicts

Group snapshots by lifetime and stamp, retaining only stamps in `[a,b]`.

If pairs at a stamp disagree, that stamp has no unique pair and produces SNAPSHOT_CONFLICT. Never select first, last, minimum or maximum.

A conflict can arise from preemption between the clock read and snapshot in a conformant recorder (`B:364–376`, `B:382–388`, and successive snapshots at `B:226` and `B:376`). It is not, by itself, proof of recorder nonconformance. The outcome remains fail-closed.

Sort all distinct snapshot stamps, including conflicted stamps. For each adjacent pair in this full list, evaluate arithmetic only if both stamps have unique pairs. Do not remove conflicted stamps and bridge across them.

Test separately:

- `P(next) >= P(previous)`;
- `S(next) >= S(previous)`.

A violation produces TOTAL_REGRESSION. Otherwise compute ΔP and ΔS. If `ΔP+ΔS > next-previous`, produce OFFCPU_EXCEEDS_SEGMENT.

These tests produce lifetime qualifications independent of the query window. They do not alter validity, occupation, endpoints or counts.

For an individual R10 segment, test its own endpoint pairs in the same way when both are unique. Because every snapshot stamp is a boundary, a segment has no unexamined interior snapshot. A boundary without a snapshot does not inherit one from a neighboring stamp.

The substantive arithmetic checks are nondecreasing cumulative totals and `ΔP+ΔS <= length`. CPU is subsequently the remainder; the resulting sum identity is not an independent correctness claim.

The emitter adds nonnegative durations (`B:550–555`), but clock/snapshot proximity is not an atomic physical-timing guarantee (`B:208–211`, `B:364–378`). A failed check means the supplied pairs cannot support the split; it does not diagnose the physical cause.

### R14 — Reasons for an unsplit segment

For each segment with positive window intersection, collect every matching reason:

- `UNCOVERED`: class uncovered.
- `OWNERSHIP_NOT_ESTABLISHED`: class ownership_not_established, regardless of subrow cause or word.
- `MISSING_SNAPSHOT`: either endpoint has no R11 snapshot.
- `SNAPSHOT_CONFLICT`: either endpoint has disagreeing snapshots.
- `TOTAL_REGRESSION`: unique endpoint pairs decrease in P or S.
- `OFFCPU_EXCEEDS_SEGMENT`: unique, nonregressing pairs have ΔP+ΔS above the whole segment length.
- `MISSING_WAKE_COUNTER`: R12 state absent.
- `MULTIPLE_WAKE_COUNTERS`: R12 state multiple.
- `MISSING_WAKE`: any kind-73 end is positive.
- `WINDOW_CUT`: positive window intersection is shorter than the whole segment.

This vocabulary is closed.

A conflicted endpoint is not a missing endpoint. Arithmetic reasons requiring unique pairs are not evaluated when either pair is missing or conflicting. All other matching reasons accumulate. A multiple-record set containing a positive record supplies both MULTIPLE_WAKE_COUNTERS and MISSING_WAKE.

A segment is split exactly when its reason set is empty. Otherwise its entire intersected length contributes once to not_split_ns. Publish no clipping bounds, proportional allocation or zero-delta shortcut.

### R15 — Figures

Apply these rules to every class row and uncertainty subrow.

Let L be its total clipped occupation. For each split segment:

- run-queue = ΔP;
- asleep = ΔS;
- on-CPU = whole segment length minus ΔP minus ΔS.

`split_ns` sums their whole lengths. `not_split_ns=L-split_ns`.

For `measured`:

- If split_ns is positive, emit the three sums, including legitimate zero components.
- If L is positive and split_ns is zero, emit three nulls.
- If L is zero, emit three zeros for the empty occupation set.

For `total`:

- If not_split_ns is zero, emit the same numeric triple as measured.
- Otherwise emit three nulls.

`reasons` is the sorted distinct union of reasons from positive-length unsplit contributions. An empty row has no reasons. Every withheld triple therefore has a nonempty reason list.

For the uncertainty parent, use the union of its subrows' segments. Do not add a parent allocation to the partition, and do not attempt arithmetic on null child totals.

All scheduler figures have basis measured, never exact.

### R16 — Window occupation

A segment `[s,e)` contributes:

`max(0,min(e,r)-max(s,l))`.

Clip occupation even when the split is withheld. A cut contributes its clipped length, not its full length, to not_split_ns.

An edge coinciding with an existing segment boundary does not cut that segment. An arbitrary query edge creates no snapshot.

Outside-envelope windows have zero occupation and empty-set scheduler zeros. Those zeros make no assertion about physical activity outside coverage.

## Counts

### R17 — Completed and unattributed completions

Count reconstructed observations, not episodes. Decide completion category before applying a query window.

Candidates are W completed_kernel_call and store_wait observations with an observed end. A candidate qualifies for its named row's completed_waits exactly when:

1. It is completed_kernel_call with ownership kernel, or store_wait with ownership store and non-null duration; and
2. Its original R07 support has no positive-length intersection with any original R08 loss mask.

Otherwise increment lifetime unattributed_completions. Use the observed `end` stamp in both cases.

Thus an unknown-start closed store, a completed flag-512 call, and a store completion whose support intersects address loss are unattributed completions. A completion intersecting a mask is not a completed named wait with zero attributed nanoseconds.

The intersection test is strict half-open interval overlap, independent of the query. A zero-length support intersects no mask; a legitimate zero-duration completion can count. A mask touching only the support's end or start does not intersect it.

Unclassified_call observations use R19 exclusively. They are never additionally counted here.

An uncertainty support supplies no completed wait or wait duration. Its associated observation can still supply an unattributed completion when the observed end meets this rule.

Unattributed completions are recorded observations, not certified distinct physical waits from overlapping evidence.

### R18 — Points

Count exactly W observations whose kind is point, at `observed_at`, on their numeric-word named rows.

Do not count every raw kind 32. Retry-attached latch markers and consumed kind-66 continuation markers create no extra point. A standalone nonzero point after an orphan retry still counts once even when no_kernel_wait is false.

Points have no occupied duration or synthetic scheduler weight. Loss masks do not erase observed points.

### R19 — Unclassified calls

Count each W unclassified_call once at observed `end`, including unknown ownership or loss intersection.

This is a count of word-unknown calls, not named completed waits. Flag 256 never becomes a known zero word.

A flag-128 known word follows R17. Do not erase its provenance or substitute a latch word.

Raw kinds 62/63 contribute none of the six observed count categories, while still supplying snapshots and conflict supports.

### R20 — Unknown ends and stop dispositions

`ends_not_observed` counts:

- An end_not_observed call at end_upper.
- A trailing store diagnostic with end_status unobserved_bounded at end_upper.
- A loss-interrupted store diagnostic at the interrupting raw `ts` selected by R07.

These are unknown-end dispositions, not estimates of lost waits or inferred return counts.

`open_at_stop` counts each W open_at_stop observation once at T, whether a kernel call or store fragment and whether its start is known.

Open-at-stop does not assert physical activity at T and is not additionally counted in ends_not_observed or completed_waits.

A stop-before-observation store diagnostic supplies neither count. Kind 67 creates no count.

### R21 — Count windows and population limits

Include a count exactly when its prescribed stamp t satisfies:

`l <= t < r` and `t <= b`.

A count at b is allowed; occupation remains half-open. Exclude post-boundary observations.

Loss masks do not delete points or dispositions. Their effect on named completion attribution is R17. Loss lengths and payloads supply no count estimates.

No count is created merely from a raw record of kind 2,30,31,40,41,42,50,60,61,62,63,64,67,68 or a run diagnostic. Effects through W observations remain as specified.

Compute named-row completed_waits and point_events once. The corresponding lifetime fields are only their sums. Do not perform a second observation scan to derive lifetime versions of those quantities.

The six lifetime observed counts and both named-row counts are integers, including zero when no matching observation is selected.

Complete physical population totals are null with POPULATION_NOT_CERTIFIED, even if all observed supports are classified. No number of missing waits, calls, points or threads is inferred.

## Qualifications and limits

### R22 — Qualifications and recorder conformance

The qualification vocabulary is:

- `AFTER_STORE_DURING_ADDRESS_LOSS`
- `CALL_OVERLAP`
- `EVIDENCE_AFTER_BOUNDARY`
- `OFFCPU_EXCEEDS_SEGMENT`
- `SNAPSHOT_CONFLICT`
- `STORE_CALL_OVERLAP`
- `TOTAL_REGRESSION`

Emit each condition once per lifetime in ascending ASCII order:

- CALL_OVERLAP: any W observation carries call_overlap; additionally, two raw-only outcomes from kinds 62/63 overlap strictly under W R19.
- STORE_CALL_OVERLAP: any W observation carries store_call_overlap.
- AFTER_STORE_DURING_ADDRESS_LOSS: a kind-1 record without flag 64 has stamp t satisfying `extent.ts <= t < extent.end` for a kind-68 extent.
- EVIDENCE_AFTER_BOUNDARY: an R05 accounting-evidence record has ts>b, or a span kind 20,22,53,54,61,62,63,66,68 has end>b.
- The three arithmetic conditions: R13.

Use W notes wherever W has an observation to carry the conflict. The raw-only/raw-only case is the narrowly defined fallback, not a second general ownership implementation.

Detect support conflicts on original supports before clipping. Detect arithmetic conditions within the envelope. Qualifications are identical for all valid query windows of the same lifetime.

Store/call overlap contradicts the frozen suppression and closure paths (`B:369`, `B:407`, `B:232–233`, `B:489`, `B:506`). After-store emission strictly inside address loss contradicts `B:321–325` and `B:491–498`. A recovery store exactly at the extent's end is permitted: gap closure precedes store emission (`B:324`, `B:499`).

SNAPSHOT_CONFLICT can instead be a conformant preemption race, as R13 states. Do not describe every qualification as producer nonconformance.

Post-stop scheduler diagnostics are not EVIDENCE_AFTER_BOUNDARY; bookkeeping can continue during detach. Qualifications neither invalidate S nor extend the envelope. Their absence is not a complete recorder-state-machine certificate.

### R23 — Ordering and nonmutation

Preserve upstream lifetime identities. Never carry store state, snapshots or counts across a lifetime boundary.

Follow R04 ordering. Preserve query order. Do not deduplicate equal-time distinct observations.

Answers contain no raw records or copied upstream objects. The integration harness must separately verify that both supplied runtime input objects remain unchanged.

### R24 — Integer arithmetic

Do not convert stamps or totals through floating point. Subtract only after checking order. Never wrap, clamp, saturate or round.

Evaluate ΔP+ΔS in a domain capable of detecting values above uint64. Overflow cannot turn an inequality failure into a small valid sum.

Emitted durations are bounded by query length. Counts are nonnegative mathematical integers.

### R25 — Declared physical and measurement limits

All limits of S and W remain in force:

- Same-number lost exit plus lost entry can already be combined in one delivered call. Identical bytes cannot identify that hidden history.
- An unproved first nonzero store has unknown start. W's alternative owner-switch sentence remains inactive.
- An unprobed direct zero write can retain stale store ownership, suppress a later call and create an over-long store fragment. An emitted overlap is not its expected signature.
- Decision C's announcement terminated before kernel entry is not reconstructed.
- Equal start/stop tracing settings cannot establish uninterrupted delivery.
- Missing or ambiguous failure provenance is not a successful read.
- Kind 66 supplies a bound, not a return. Kinds 53/54 supply neither a return nor an actual-return bound.
- Kind 67 supplies an observed exit without a start; its R07 support is uncertain occupation.
- Non-leader kernel calls are excluded. Kind 77 counts rejected hook hits, potentially including foreign tasks, not distinct threads or thread wait time.

H:103 says decision-C time is “accounted as run-queue.” In this contract the controlling decision C in D and unchanged W R17 establish that the announcement is not reconstructed; they provide no scheduler attribution for it. Apply R09 and measured endpoint arithmetic to the retained evidence. Do not force the entire exterior-to-wait stretch into run-queue.

The historical scheduler comparison in J used k19 and its delayed-dequeue variant on 5.14/6.12, not qualification of frozen k22 on 4.18/6.8. J:54 reports:

- Sleep-dominated load: recorder run-queue above the kernel counter by 0.07–0.14 percent of off-CPU time.
- Saturation: recorder run-queue below it by 0.01–0.06 percent of run-queue time; cause unresolved.

Those are scoped measurements, not tolerances, universal bounds or per-segment error bars. J:55 also limits the asleep comparison because the kernel has no asleep counter and the runtime comparison has unresolved differences.

H:314–316 reports earlier wake-split 99th-percentile differences of 3.6 microseconds on EL8 and 6.1 microseconds on the Intel system. No correction is applied.

Ordinary totals update at switch-in. The loader completes a pending stretch on a snapshot copy at stop after scheduler hooks are quiesced (`U:680–706`). These mechanisms do not establish arbitrary subwindow timing.

Missing-wake policy also withholds the unaffected on-CPU remainder, as R12 declares.

### R26 — Independent answers and comparison

Compare the complete accounting answer for every scenario/window pair. Ignore only object-key order and whitespace.

Descriptions and filenames supply no evidence. Do not add upstream answers to the accounting answer.

CLAIMS.tsv and MUTANTS.md identify separating witnesses. All claims initially remain NOT_RUN. Agreement between answer-writers is not an implementation pass.

REVISION-r2.md records changes and supplied measurements. OPEN-POINTS.md records limits and the reserved display choice. Neither document adds runtime rules.
