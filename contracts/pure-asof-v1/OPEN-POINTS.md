# Resolved rulings and qualification

Revision r4. Refs #1007.

The owner selected Option N and a limited answer round. Runtime behavior is specified; executable r4 claims remain NOT_RUN.

## O01 — Derived eligibility

Resolved: K usability is necessary for a checkpoint but does not replace S validation of the exact derived stream. R04 carries the S refusal without salvaging figures or altering captured records.

The as-of point-pair admission guard additionally refuses unequal duplicated halves if upstream S has accepted them. It changes no upstream result.

K R14's prescribed stop order excludes the identified stop-dependent failures in a conforming integrated writer. The frozen recorder alone does not establish that production integration follows that order. Scenarios 01, 02 and 80 retain the refusal behavior for contrary container evidence.

## O02 — Complete immutable evidence

Resolved: input includes accepted container evidence, actual FINAL and complete K diagnostics. Historical selectors and finished reconstruction are stateless.

The same successful historical selector's numerical projection is stable across longer prefixes, while current selection and snapshot-wide diagnostics can change. A selector invalidated by new evidence no longer satisfies that property's OK precondition.

## O03 — Synthetic counter and split cursor

Resolved: the synthetic zero enables internal candidate arithmetic but is never an observed output. K's cursor and stopped latch control publication.

Width rejection, unavailable samples, component differences and hidden native wrap are distinct. No stronger overflow-detection claim is added to K.

Without a trusted as-of checkpoint, the finished cursor is null even if K has a usable but as-of-ineligible checkpoint.

## O04 — Source disposition

Resolved: omission means unknown. FINAL takes precedence over source disposition, including when terminal evidence is absent. Terminal without FINAL cannot establish actual writer success.

Source disposition changes neither finished acceptance nor warning identity, reason or W.

## O05 — Growth and exit closure

Resolved: growth names class-row final_ns and final counts across trusted checkpoint evaluations, within lifetimes and in their sums. Pending quantities, observed-but-not-final counts, row sets, annotations and availability are excluded.

A selected exit closes its lifetime through the exit stamp, including endpoint facts and count stamps at exit. It removes the horizon restriction on the last segment but cannot repair missing snapshots or bypass Sc.

A warned finished result is not a trusted continuation of contradicted live values. Its values come from the complete actual recording.

## F01 — Eligibility failure followed by another checkpoint

Fail-closed sentence retained:

> At a derived eligibility failure, stop the as-of history: that attempt and later checkpoint selectors return ASOF_INELIGIBLE using its original reason.

Any recovery alternative requires a specified proof-preserving algorithm. This does not revise K's usable history or automatically invalidate the separate whole-run result.

An eligibility stop does not suppress the final-tail comparison against an earlier trusted checkpoint.

## F02 — Annotations of unclosed lifetimes

Fail-closed sentence:

> For an unclosed checkpoint lifetime, annotation_state is PENDING for the lifetime; episode, sources and notes remain provisional.

Exit and accepted actual finish close this state. More permissive pre-exit annotation closure requires a mechanical predicate and separating continuations.

## F03 — Finite preservation backstop

Fail-closed sentence retained:

> A preservation failure is RETROACTIVE_EVIDENCE even if neither direct test detects it.

Scenario 69 supplies the witness. Removing the backstop would require a proof covering every accepted grammar continuation, not only observed recorder behavior.

At an admitted finish this diagnostic requires the warning and independent actual reconstruction. It no longer refuses the finished result.

## F04 — Owner decision: whole-valid finish after a contradicted checkpoint

Resolved by the owner on 2026-12-02:

> keep live fail-closed (withdraw and stop live certification immediately), and after a clean stop where the whole recording validates, show the full finished result with a prominent warning that a live checkpoint was contradicted during the run.

R03, O6 and O7 implement this decision for every K reader reason and RETROACTIVE_EVIDENCE.

Historical certificates remain withdrawn. Before accepted final writer evidence, behavior remains fail-closed. After admitted finish, current selects finished; full actual observations and figures are returned, with null top-level refusal fields and retained certificate diagnostics.

LIVE_CHECKPOINT_CONTRADICTED is a closed warning label. Its conditional O payload identifies the first responsible physical attempt, its W with an explicit trust state, and the selected reason. A final-tail-only contradiction names the checkpoint used for comparison without changing the existing null certificate_checkpoint convention.

A schema-faulty checkpoint may have no trustworthy W. Retain a decodable raw W as UNTRUSTED, or null as UNAVAILABLE. Neither may be formatted as a reliable time or used in arithmetic.

K's stronger successful-finished-container definition remains unchanged and is not an extra acceptance condition for this as-of finished path.

## F05 — Final zero after a stopped checkpoint latch

Fail-closed policy retained:

> On other segments use ordinary A results, unless this container contains checkpoint attempts and K's final split latch is stopped; then add ASOF_SPLIT_NOT_CHECKED and withhold the triple.

Scenario 75 pins this choice. Earlier individually preserved certified triples survive; raw recordings without accepted checkpoint attempts retain ordinary A behavior.

All accepted CLEAN and FAILED frames count as attempts, including defective bodies. Only semantically valid samples affect the latch; invalid bodies cannot reopen it.

## Decisions on the second author's nine points

| Point | Decision | Location and corpus effect |
|---|---|---|
| 1 — Unequal point-pair halves | Fail closed at the as-of admission boundary. Require equality on every duplicated point pair. If S accepted unequal halves, return ASOF_INELIGIBLE or FINISHED_INVALID with FIELD_COMBINATION, without mutating S/K or publishing partial figures. | R04 and R03; no original scenario exercises unequal halves. |
| 2 — Lifetime assignment stamp | Use raw ts for lifetime assignment and observation stamp for sequencing/cut membership. A span starting before an exit and extending beyond it remains in the ending lifetime and fails LIFETIME_STRUCTURE. | R05; no original scenario separates the two readings. |
| 3 — Direct and preservation witnesses | R4 supersedes the r3 rule: preservation supplies no ordinal; select the minimum direct-test ordinal across lifetimes, or null. Direct 7 plus preservation and lowest new ordinal 5 selects 7 unless a lower direct-test failure exists. | R06; 19 original witness fields reconsidered; scenarios 84–88 separate the rules. |`
| 4 — What counts as a checkpoint attempt | Any accepted CLEAN or FAILED frame counts, including semantically defective frames and FAILED-only recordings. Rejected frames do not count. | O6; no original finished answer separates these readings. |
| 5 — Final split-latch evidence | Start from descriptor availability; scan every semantically valid CLEAN/FAILED sample and every accepted locally well-formed positive kind 73. A stopped latch never reopens. | R07; preserves 64 and 75. |
| 6 — Finished cursor without a trusted checkpoint | Null. K usability alone supplies no as-of trusted cursor. | R07/R11; preserves the reconciled scenario-80 answers. |
| 7 — Final comparison after an eligibility stop | Still compare admitted finish with the last trusted checkpoint before that stop, unless an earlier R06 retrospective stop already supplies the diagnostic. No trusted checkpoint means no comparison. | R06; no original scenario exercises the separating case. |
| 8 — Raw-only first kind-1 record | Find the first kind-1 record by `(ts,seq)` across all lifetime records before eligibility filtering. A raw-only first record prevents a later store from using the special first-store anchor. | R05; no original scenario exercises the separating case. |
| 9 — Fixture ring targets | Count all preceding S process kinds, including kind 65 and unsequenced kinds, in physical DATA order before cut/semantic filtering; assign round-robin at 72 bytes per record. | R02; no original answer changes. |

The decisions retain the fail-closed behavior for unexercised cases. Point 3 determines diagnostic identity, not acceptance; either direct-test or preservation failure establishes RETROACTIVE_EVIDENCE, including when its witness is null.

## Scenario 77 — Both endpoints contribute reasons

Resolved: a segment carries every applicable A reason for both endpoints. In particular, the pending `[150,200)` segment carries SNAPSHOT_CONFLICT for its start stamp and MISSING_SNAPSHOT for its end stamp, along with the applicable as-of reasons.

The pair-membership acceptance rule is unchanged: a new pair equal to an existing member of a conflicting horizon set is not a new-pair contradiction.

This agrees with the supplied third-author derivation and reference evaluator. Correcting the two answers that omitted the start conflict is an r2 answer correction, not an additional r3 semantic change.

## Upstream wording to tighten in a later revision

No upstream file changes in this revision.

- S: explicitly connect duplicated point-pair equality to FIELD_COMBINATION in its refusal text. Until then, the as-of admission guard is mandatory; it must not silently revise an upstream result.
- W: state that “first kind-1 record” is selected before raw-only/eligible filtering and includes raw-only records, with `(ts,seq)` ordering. The as-of projection uses that conservative reading now.
- K: spell out S's process-kind classification for fixture ring-target construction, including kind 65 and unsequenced process records, across all preceding DATA frames before semantic/cut filtering. This remains fixture construction only.

## Qualification remaining

Required execution work includes:

- Two fresh independent limited r4 overlays and reconciliation under REVISION-r4.md.
- Immutable r3 base verification and enforcement of the 19-field overlay boundary.
- Complete-field differential comparison and property checks, including P12's separate warned-finish branch.
- Every required mutant, with proof it reached its intended assertion.
- Generated witnesses for the clarified rules not exercised by supplied scenarios.
- Full 86-stream replay plus J21–J23 real W/B replay with stated evidence substitutions.
- Generated rebatching, all-block-boundary prefixes and clipped restored-triple cases.
- Ubuntu 6.8 and OL9/UEK 6.12 barrier qualification.
- Publication-after-sync and actual kill/power-loss persistence checks.
- Integrated-writer confirmation of the prescribed stop/checkpoint ordering.

Prior answers and reference reports retain their original revision provenance; they do not establish r4 execution. This authoring revision marks no claim or mutant passing.

**Open point 1:** R03 selector-refusal precedence and R06 combined-diagnostic precedence remain distinct. Sonnet Q2 needs a separating qualification test; a K/R06 tie with a null R06 witness remains unexercised. Preserve K’s tie win without inventing a sixth addition.

**Open point 2:** Nullable diagnostic existence is settled textually and exercised by 86; consumer/integration checks must still use certificate_reason, preserve historical diagnostics and retain the correct finished warning.

**Open point 3:** Lowest-across-lifetimes now has input 88 and two separating mutant variants; reviewed evaluator, independent-answer and production mutation evidence remain separate obligations.

**Open point 4:** Existing properties remain blind to witness selection; the independent checker and its demonstrated failure cases are mandatory landing work. P10’s prior zero denominator and P09’s buffer-and-recompute adapter do not qualify general rebatching or an independent incremental implementation.

**Open point 5:** Durable provenance is pending until both exact r3 bases, inventories and r4 overlays are committed and the real extractor rejects bypasses. Old derivations must never be presented as fresh r4 derivations.

**Open point 6:** Neutral descriptions, five two-process inputs, final-tail null/null wording, Sonnet Q1 and stale-text replacements are settled by this document; mechanical assembly verification remains required.

**Open point 7:** R17’s recorder argument does not eliminate grammar-level preservation. Replay, broader multi-fault combinations, unequal-half admission, unavailable warning W, safe O6 restoration, integrated stop ordering, kernel barriers, publication and persistence retain their existing outstanding obligations.

**Open point 8:** After contract landing, a separately scoped integration unit must update reference/answer pins, independently resolve fixed witness expectations, remove witness exclusions and compare those fields exactly. P7 must aggregate direct ordinals and preservation failure independently; contract landing alone does not qualify P7 or the production pipeline.
