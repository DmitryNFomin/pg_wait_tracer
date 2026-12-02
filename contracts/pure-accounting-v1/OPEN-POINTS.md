# Open points and evidence limits

Revision r2. Refs #1007.

The normative accounting policy is deterministic. The points below distinguish evidence limits from the display choice reserved for the owner. Measurement figures and their qualification limits are in REVISION-r2.md.

## 1. Physical occupation before first evidence

A process may have existed and worked before its first retained record, or observation may have begun immediately before that record. The frozen stream has no recording-start/admission stamp that distinguishes those histories.

R05 begins the accounting envelope at recorded accounting evidence. Exterior query length is not process occupation. This is a declared evidence limit, not an unresolved r2 rule. Showing earlier occupation requires new evidence in a later increment.

## 2. First nonzero store

A first nonzero store can begin a new wait or repeat a word whose wait began earlier. W's transition-anchor rules decide when a start is established.

Otherwise r2 retains start_unknown occupation with the known word, and an observed close is an unattributed completion. The upstream owner-switch alternative remains inactive.

The supplied challenge measured 0.0038 seconds of such support across the kept recordings. That small measured amount does not justify changing the rule. No new owner decision is needed for r2.

## 3. Missing-wake evidence

An absent kind-73 record does not distinguish zero missing wakes from an unrecorded counter. A positive count cannot locate the missing stamps.

The fail-closed r2 policy remains: publish triples only with exactly one zero counter. The challenge found positive counts in 0 of 86 kept recordings.

Missing a wake stamp changes P versus S but not their sum. On-CPU is therefore provably unaffected by this mechanism, yet r2 withholds it too. This is an explicit conservative limit. Reconsider a CPU-only policy when positive recording evidence exists; this is an adviser/qualification matter, not an owner display question for r2.

A zero count still does not establish physical exactness, including the uncounted stop-copy fallback.

## 4. Survivor tail

With no cumulative snapshot at stop, both an on-CPU tail and an off-CPU tail can fit the retained last process record and terminal.

The terminal's completion stamp is not a cumulative snapshot. R2 retains partition occupation but publishes no unsupported tail split.

The kept recordings stop after their loads ended. All 512 survivors end in open calls, so the separate on-CPU survivor-tail case is not exercised by those recordings. It is represented synthetically by scenario 42 and remains relevant to stopping under load.

## 5. Unknown ends: owner choice is display only

The data contract retains one uncertainty occupation class with subrows by cause and word:

- open_at_stop;
- end_bounded;
- start_unknown;
- ownership_conflict;
- end_unobserved for a loss-interrupted fragment that has no end bound.

These supports have no published scheduler split and do not become completed-wait duration. Cause selection and conflicting-word handling are explicit in R07–R09.

For a known-word open call, both displays are derivable from the output without a contract change:

1. Show its support under the wait's name, marked open at stop/end unknown.
2. Show that support in one unnamed uncertainty bucket.

The owner reserves this display choice. R2 selects neither. The historical structural identifier ownership_not_established is not a required UI label and does not override W's known kernel ownership.

A kind-66 return shortly after entry and one near its bound can fit the same record. A kind-53/54 call that returned without an observed exit and one continuing after stop can also fit the same record. Neither display may turn the support into completed duration.

## 6. Outside-wait occupation and missing populations

Kind 67 now contributes start_unknown support from the preceding sequenced observation stamp to its exit stamp. The actual entry remains unknown. With no predecessor, it creates no invented earlier occupation.

Other limits remain:

- An announced hot-site wait can terminate before kernel entry.
- Same-number double loss can hide two calls inside one delivered association.
- An unprobed direct zero write can leave a stale store-owned fragment.
- An off/on tracing excursion can occur between equal settings reads.

Outside_wait means the complement of retained wait, uncertainty and loss supports, not a complete physical event census.

H's literal statement that decision-C time is accounted as run-queue is not an arithmetic rule here. Decision C and the frozen emitter supply no such attribution. R25 states the controlling interpretation: use the recorded partition and measured endpoint split, without inventing the missing announcement.

## 7. Measured scheduler discrepancies

The historical comparison used k19 and its delayed-dequeue variant on kernels 5.14/6.12. It is not a k22 qualification on 4.18/6.8.

The retained figures are:

- Sleep-heavy loads: recorder run-queue exceeds the kernel counter by 0.07–0.14 percent of off-CPU time.
- Saturation: recorder run-queue is below it by 0.01–0.06 percent of run-queue time; cause unresolved.
- Earlier wake-split 99th-percentile differences: 3.6 microseconds on EL8 and 6.1 microseconds on the Intel system.

These are scoped measurements, not tolerances or correction factors. No universal error bound is supplied.

The kept-recording accounting measurement additionally shows that 98.53% of measured run-queue time lies inside named waits. The per-word scheduler split on named rows is consequently necessary to carry the owner's run-queue requirement. Reporting only the outside-wait split would omit most of that measured quantity.

## 8. Snapshot inconsistencies and conformance

Equal-stamp snapshots can disagree because of preemption between clock read and snapshot in a conformant recorder. Other arithmetic failures can have several causes. The contract reports failed conditions and withholds affected splits without inventing a diagnosis.

By contrast, the stated store/call and after-store-inside-address-loss invariants have specific emitter support. A store at the right edge of address loss is a conformant recovery case.

Qualifications are lifetime-wide facts. A query outside the affected segment still carries the qualification; it does not automatically lose otherwise supported local splits.

## 9. Threads

Kind-77 hits can arise from different numbers of threads and different amounts of excluded work, including foreign tasks. They supply no distinct-thread count, wait count or thread occupation.

The leader-only population is unchanged. Expanding it requires a later scope and evidence change.

## 10. Authoring and qualification status

This bundle is research and writing. It contains no expected answers and asserts no implementation pass, mutant catch or independent-answer agreement.

The challenge's measurement is retained as supplied evidence from one unreviewed implementation, with its limits in REVISION-r2.md. It is not an r2 execution result.

The requested gates were not run. No repository files were edited. Independent answer-writers must escalate any remaining normative ambiguity rather than infer a rule from source or implementation behavior.
