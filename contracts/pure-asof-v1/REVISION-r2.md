# Revision r2

Refs #1007.

This is the complete research-and-writing bundle. The four upstream contracts and recorder are unchanged. The 66 existing input scenarios are retained; scenario 47's reason list is corrected. Eleven challenge fixtures are added as 67–77, with three additional input-only cases as 78–80.

No expected values are embedded in scenarios. No r2 evaluator, build, replay, gate or eBPF program was run during this authoring turn.

## Findings and changes

| Finding | Change | Location |
|---|---|---|
| 1 — Healthy pending tail raised SPLIT_NOT_CHECKED | Checkpoint label depends only on Sc being null or below selected W; pending segment reasons do not trigger it. Finished scheduler reasons remain explicit without comparing Sc to T. | CONTRACT.md R10; 09, 35, 40, 41; M59 |
| 2 — Audit fixture had an incomplete reason list | Added BARRIER_FAILED before BARRIER_AUDIT_FAILED in K wire-code order. | Scenario 47; M41 |
| 3 — Persistent non-loss failure lacked a label | CHECKING_ENDED applies whenever K.failure is non-null and carries existing failure_reasons. DATA_LOST remains a separate predicate. | CONTRACT.md R10; 47, 67; M68 |
| 4 — CHECKPOINT_UNUSABLE lacked a distinct trigger | Removed it. R03 is first-applicable-wins; K's CLEAN-after-persistent behavior is CHECKPOINT_EVIDENCE. | CONTRACT.md R03; 67; M60 |
| 5 — “Differs from any” had two meanings | Defined exact membership in the existing set of pairs; a pair equal to one conflicting-set member is accepted by this test. | CONTRACT.md R06; 77; M63 |
| 6 — Refusal boundary/cursor fields were ambiguous | All refusal objects have null boundary and cursor. One matrix covers every top-level field for each status and both output families. | CONTRACT.md R11; 01, 08, 61, 76; M64 |
| 7 — Identical-pair acceptance lacked a witness | Added X04 as 70 and the mutant rejecting any new pair at h. | 70; M58 |
| 8 — Preservation mutant lacked a witness | Added X03 as 69; M55 now requires the anchored extent to reach and fail preservation. | CONTRACT.md R06; 69; M55 |
| 9 — Base-segment machinery was unexercised | h is a segmentation boundary; removed both base fields. Added X08 as 73 and explained why no publishable figure changes merely from this simplification. | CONTRACT.md O1/O2/R11; 73; M71 |
| 10 — Refusal-before-invalid-window lacked a witness | Added X11 as 76. | CONTRACT.md R03; 76; M64 |
| 11 — FINAL without terminal could say pending tail | Accepted FINAL selects RECORDING_COMPLETE or RECORDING_FAILED from actual S, independently of caller disposition. | CONTRACT.md O7; 68; M61 |
| 12 — Current selection and prefix stability were unstated | Defined current resolution and its output metadata; added precise same-selector prefix-extension equality. | CONTRACT.md R01/P18/P19; 45–49, 67, 75, 78; M60/M73 |
| 13 — Finished equality was partly definitional; stopped-latch finish unpinned | P12 now compares previously final facts against actual finished evidence. Added X10 as 75 and retained fail-closed zero-counter behavior. | CONTRACT.md O6/P12; 75; M65 |
| 14 — Observations repeated for every window | One observation object per snapshot/selector; window objects carry figures, their metadata and a canonical observation reference. | CONTRACT.md R02/R11; TASK.md; M66 |
| 15 — Exit left final evidence provisional | Selected exit closes occupation, counts, facts and annotations through exit; last split loses only its horizon restriction. | CONTRACT.md R05/O1–O4/P06/P08; 33, 74; M62 |
| 16 — Substitution count and conformance wording | Enumerated all three substitutions. Narrowed the conformance argument to K's prescribed stop order and identified the remaining synthetic-closure failures. | CONTRACT.md R04/R17; 01, 02, 80 |
| 17 — Ordinals, duplicate offsets, malformed multiplicity, replay scope | Defined K attempt ordinals, original extents after equal-length replacement, exact malformed output count, and J21–J23 real-W/B replay obligation. | CONTRACT.md R01/R02/R16; 46, 79; M67/M70 |

All ten ordered changes in the challenge are adopted.

The first evaluator's key-string gap is resolved in R02: observation keys are `snapshot/selector`; evaluation keys append `/window`, with literal `finished` and `null` tokens. TASK.md requires both writers and evaluators to use those strings.

## Fixture mapping and additions

| Challenge input | r2 scenario |
|---|---|
| X01 | 67-clean-after-persistent-failure |
| X02 | 68-final-without-terminal-live |
| X03 | 69-anchored-extent-over-final-wait |
| X04 | 70-identical-pair-at-horizon |
| X05 | 71-pid-reuse-across-checkpoint |
| X06 | 72-open-store-closed-by-other-word |
| X08 | 73-horizon-inside-segment |
| X09 | 74-exited-lifetime-two-checkpoints |
| X10 | 75-stopped-latch-zero-counter-at-finish |
| X11 | 76-invalid-window-on-ineligible |
| X12 | 77-new-pair-at-conflicting-horizon |

X05 is included because scenario 34 has pid reuse within one cut, not the transition across checkpoints. X06 is included because scenario 17 closes pending support with zero, not a changed nonzero word that opens another pending fragment.

Scenario 78 pins the reserved whole-valid-but-contradicted finished choice. Scenario 79 pins malformed-container output multiplicity and refusal precedence. Scenario 80 pins retained actual terminal plus synthetic-terminal duplication while distinguishing derived eligibility from actual whole-run validity.

## Clarifications and retained safeguards

No numbered finding is rejected. Two optional simplifications need explicit limits:

- Per-observation annotation state/reason fields are removed, but a lifetime annotation_state remains. Exit makes it nonconstant among checkpoint lifetimes; the controlling revision request explicitly closes exit facts at `tests/results/pure-mvp/u1d/asof/REVISION-REQUEST.md:29`.
- The old separate identity-change branch is folded into finite preservation rather than eliminating identity preservation. Historical cuts still use unchanged S identities, and changed assignment of retained records must not silently pass.

The narrowed recorder argument relies on `tests/results/pure-mvp/u1d/ckpt/bundle-r3/CONTRACT.md:492`, which stops production and checkpoint attempts before finishing DATA. It is a protocol argument, not production qualification.

For scenario 69, successful stores close the gap before emission at `tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j15/k22.bpf.c:498` and `:510`. This supports the challenge's non-producibility inference while leaving the grammar-level backstop necessary.

The contract removes repeated authority prose, base fields, constant basis/population fields and per-observation annotation-state duplication. It retains all seven semantic overrides and the finite preservation invariant.

The owner section now has ten items. It restores “the recording must be restarted” and idle-session pending dominance with scoped figures, and covers current selection, exited sessions, missing final writer evidence and the reserved finished-result choice.

## Prior evaluator evidence

The supplied `reference-r1b/REPORT.md` reports 66 scenarios and 324 evaluations, with no sentence judged undecided. Its literal refusal-boundary interpretation is intentionally replaced by the r2 matrix. Its P10 had zero checks; P09 used a buffer-and-recompute incremental adapter; P01 shared row aggregation and metadata plumbing between paths.

Those results do not validate r2's changed schema, exit behavior, labels, new fixtures or canonical keys.

## Supplied challenge replay — r1b, not r2 execution

The following figures and limits are reproduced from section A of `tests/results/pure-mvp/u1d/asof/CONTRACT-CHALLENGE-fable.md`. “V,” “I,” “mine” and “I” belong to that challenge's author and execution, not this authoring turn. FS there denotes `tests/results/pure-mvp/u1d/asof/fable-scratch`.

Ran: FS/replay_asof.py (driver) on FS/asofx.py (my reading of R04–R08), layered on the reference stream_validate, waits and accounting evaluators.
- **Sample:** 27 streams. 22 of the 86 kept (12 EL8, 10 Ubuntu; 9 sleep-heavy c1/c2/threads, 6 reset/mid, 7 saturated at 340k–1.35M records) with synthetic W. 5 checkpointed (J21 tpcb-c32, J22 tpcb and select1, J23 A and B) with real W and real B; a 6th (J22 select1-c8-b100-r1) at three checkpoints.
- **Evaluations:** 422 as-of evaluations, 129 at real checkpoint stamps (132 with the 6th stream), and 26 finished evaluations.
- **R04 refusals: 0 of 422 (V).** No real cut was ineligible, including all 98 real checkpoints of J23-B and all 9 of each J22 stream.
- **RETROACTIVE_EVIDENCE: 0 (V).** Start test: 6,159,103 newly selected records between checkpoints plus 224,155 tail records. Pair test at h1: 7,248 lifetime-steps plus 761 at finish.
- **Whole-stream scan: 0 reach-backs, 0 pair conflicts (V).** horizon_scan.py over all 86 streams: 32,116,121 consecutive pairs, 2,861 lifetimes, 127 equal-stamp starts.
- **Final at W1 equals W2 (P04/P05, R06 backstop): 0 violations (V)** in 44.0M final cells, 44.0M published triples, 22.0M final counts, 66.0M endpoint facts.
- **Outside-wait never inside [h,b) (P03): 0 violations (V)** in 29.8M cells.
- **No triple at or after h or Sc (P06/P07): 0 violations (V)** in 59.5M published segments.
- **Finished property: 0 violations (V)** in 26 streams: 15.0M cells, 15.0M triples, 7.5M counts, 22.5M facts that were final at the last W equal the finished-run values.
- **"Completed" is computable only in one direction (V).** O6:318 defines it as re-evaluation, so the equality in P12 is true by definition. The falsifiable part is "final at the last eligible checkpoint implies equal at finish", which is what I ran (finding 13).
- **Differential oracle (P01): not independently checkable by one implementation.** I checked refinement conservation against accounting.query_lifetime on [0,2^64) and [0,h): 80,440 rows, 0 mismatches. My fast prepare equals the reference prepare_lifetime on 4,303 real lifetimes and 88 scenario lifetimes.
- **Real record stamped exactly W (V).** J22 select1-c8-b100-r1 checkpoint 53: a kind-20 record, physically before B, is excluded there (h stays at seq 93878) and included at checkpoint 54, with 0 hits.
- **Pending share of covered time at W, last second before W, per stream:**

| Streams | Median of medians | Maximum |
|---|---|---|
| 12 workload | 2.15% | 82.6% (crash stream; 55–59% at the end of two select runs, when clients go idle) |
| 15 sleep-heavy/small | 38.3% | 99.5% |

Over the whole envelope the workload figures are 0.56% and 16.1%. 742 real open-store pending supports were seen.

- **Limits:**
  - One implementation, mine; the overrides are my reading.
  - Legacy checkpoints are synthetic: stamp cut, Sc := W, and W capped below the 131 records delivered after stop evidence.
  - All checkpointed streams are EL8; no Ubuntu or OL9 barrier stream exists.
  - J21 covers the first 3 checkpoints only; J23-A every 11th; 64 of the 86 kept streams were not run.
  - Kinds 60, 61, 62, 63, 65, 67, 68 occur in no kept stream, so those rules rest on fixtures and code reading.
  - Writer inputs were assumed OK/0.

These denominators retain the challenge's distinction between its main 27-stream replay, additional three-checkpoint equality check and separate all-86 horizon scan. They are not combined into a larger claimed r2 replay.

The earlier accepted owner text also reported 501 of 11,386,046 kernel calls lasting at least one second, carrying 11.3% of recorded call time, largest 10 s; that was a benchmark load, not a field rate. It does not measure live-preview capability.

## Known unexercised rules

Every r2 claim and mutant remains NOT_RUN. Fresh answer derivation, fixture encoding, complete-field comparison, exit finality, current selection, the refusal matrix and observation-object multiplicity await execution.

The supplied challenge exercises r1b under the limits above; it does not establish r2 preservation, a production eligibility theorem, Ubuntu/OL9 barrier behavior, successful-sync publication or crash durability. Generated rebatching, clipped restored-triple cases, broader multi-fault precedence combinations and the integrated writer's stop schedule require separate checks.

No proposed mutant is credited as caught, and no prior numerical agreement changes a r2 status.
