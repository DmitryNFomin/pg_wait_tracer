# Revision r2

Refs #1007.

All eight ordered changes in the supplied challenge are adopted under the lead's ruling. The stream and waits contracts remain unchanged.

The bundle retains scenarios 01–72, changes the two requested descriptions, adds the challenge's eight scratch cases as 73–80, and adds ten input-only cases for the new rules. No expected values are included.

## Changes by finding

| Finding | Disposition and location |
|---|---|
| 1 — emitter arithmetic and equal-stamp race | Adopted. R11–R13 retain endpoint roles and the two substantive arithmetic checks. R13 and R22 expressly state that SNAPSHOT_CONFLICT can be a preemption race in a conformant recorder. Fail-closed handling remains. Scenarios 48–49 and mutants M48–M49 distinguish conflict from agreement. |
| 2 — unclassified-call support ambiguity | Adopted. R07 separately names completed_kernel_call and unclassified_call both in support construction and unknown-ownership membership. R09 preserves uncertainty precedence; R19 keeps the separate observed unclassified count. Scenario 17/M17 separates the readings. |
| 3 — loss barrier stamp ambiguity | Adopted. R07 and R20 explicitly use the raw barrier record's ts, never a kind-61/68 observation stamp end. Scratch a1 becomes 73; C73/M73 cover support and count placement. |
| 4 — recovery at address-loss end | Adopted. R08 and R22 use ts <= t < end. Scratch a2 becomes 74. The source path closes the gap before emitting the same-stamp recovery store: B:324 and B:499. |
| 5 — snapshot adjacency and qualification scope | Adopted. R13 defines adjacency over the complete ordered set of snapshot stamps, retaining conflicted stamps and never bridging them. R03/R22 make qualifications window-independent; R14 keeps split reasons local to contributing segments. Scratch a3/a4 become 75/76. |
| 6 — kind-67 preceding support | Adopted. R07 adds start_unknown support from the preceding positive-sequence record's observation stamp to the kind-67 exit. No predecessor means empty support; unsequenced diagnostics do not supply the predecessor. No wait, duration or count is fabricated. Scenarios 81 and 88 supplement 70; B:242–250 establishes the observed-exit meaning. |
| 7 — masked named completion | Adopted. R17 routes a named completion candidate whose original support intersects a loss mask to unattributed_completions. The decision precedes query clipping. Scenario 35's new interpretation is covered by corrected C35/M35; scratch b1 becomes 78. Scenario 86 preserves the legitimate zero-support exception. |
| 8 — cause and word on uncertainty | Adopted under the lead's display ruling. R04 adds uncertainty subrows; R07 supplies a closed cause vocabulary and priority; R09 determines one subrow per segment. Known words remain when unambiguous. The structural class identifier is retained but its meaning is explicit and is not prescribed display text. Scratch b2 becomes 79; 83,84,89,90 cover combinations. OPEN-POINTS.md point 5 reserves the display choice and states that both displays require no contract change. |
| 9 — one derivation for per-word counts | Adopted. R04/R17/R18 place completed_waits and point_events on named rows. R21 derives lifetime totals only by summing those rows. Scenario 85/C85/M85 separates per-word attribution and lifetime totals. |
| 10 — denominators, build scope and decision C | Adopted. R25 and OPEN-POINTS.md points 6–7 distinguish off-CPU denominator on sleep-heavy loads from run-queue denominator under saturation; identify k19 and its variant on 5.14/6.12; and explicitly resolve H:103 against the controlling no-reconstruction decision and measured endpoint accounting. J:54 provides the corrected denominators. |
| 11 — scenario gaps, neutral descriptions and W notes | Adopted. Scratch a5 becomes 77. Scenario 82 adds hook-4 failure and store at the same stamp. Descriptions 31 and 42 state input facts without naming the governing conclusion. R07/R22 consume W conflict notes; only a raw-only/raw-only 62/63 pair uses a fallback predicate, exercised by 87. |
| 12 — missing-wake policy | Adopted. R12 and R25 retain run-wide withholding and explicitly state that on-CPU is unaffected by the missing-wake allocation mechanism but withheld anyway. OPEN-POINTS.md point 3 records this as a conservative limit and the supplied 0/86 positive-counter measurement. Scratch b3 becomes 80. |

No finding is rejected. The following explicit elaborations close choices left unspecified by the findings:

- The fifth uncertainty cause, end_unobserved, represents a loss-interrupted fragment. W R18 says the interruption is neither an observed end nor an end bound; calling it end_bounded would contradict the unchanged input contract.
- Cause precedence is ownership_conflict, end_unobserved, start_unknown, end_bounded, open_at_stop. Counts remain tied to the observation's actual disposition rather than to the selected occupation cause.
- Overlapping uncertainty supports use a numeric word only when every covering support supplies the same known word. Otherwise the overlap has no uniquely attributable word. Whole-support qualifications still retain known words on portions where there is no competing word.
- Uncertainty is represented as subrows beneath one class subtotal, preserving a disjoint top-level partition.
- R13 uses adjacent stamps without deleting conflicted stamps. No cross-conflict regression inference is added.
- Unclassified calls retain their separate R19 category. They never enter the named completed-wait population addressed by finding 7.

## Scratch-scenario mapping

| Scratch input | Revision-r2 scenario |
|---|---|
| a1-fragment-then-positive-loss | 73-fragment-then-positive-loss |
| a2-store-at-address-extent-end | 74-store-at-address-extent-end |
| a3-conflict-between-regressing-stamps | 75-conflict-between-stamps |
| a4-qualification-outside-window | 76-qualification-outside-window |
| a5-address-extent-reason-2 | 77-address-extent-reason-2 |
| b1-on-store-wait-inside-address-loss | 78-on-store-wait-inside-address-loss |
| b2-open-call-at-stop | 79-open-call-at-stop |
| b3-positive-counter-cpu | 80-positive-counter-cpu |

Their records, writer inputs and windows are retained; identifiers and filenames are renumbered. Descriptions remain neutral input descriptions.

## Measured on kept recordings

The figures below are the challenge's supplied section-M results, not a new execution or independent verification in this writing round.

Evidence directory:

`tests/results/pure-mvp/u1c/fable-scratch/`

Reported measurement procedure: `acct_measure.py`, interpreting r1 R05–R16 at whole-run windows over all 86 entries of streams.list, using validate.py and waits.py as libraries. Supplied output files are summary-all.txt, summary-groups.txt, summary-cut.txt, kinds-scan.txt and k73-scan.txt.

### Whole-run results

The challenge reports:

- 86/86 streams VALID.
- Exactly one zero kind-73 value in every stream; positive counter in 0/86.
- Covered occupation 23,043.1 seconds and 59,975,411 segments.
- 100.0000% of named-wait time and 100.0000% of outside-wait time receiving a split at whole-run windows.
- No segment hitting MISSING_SNAPSHOT, SNAPSHOT_CONFLICT, TOTAL_REGRESSION or OFFCPU_EXCEEDS_SEGMENT.
- OWNERSHIP_NOT_ESTABLISHED as the only observed withholding reason.

Class shares of covered time, as reported:

| Cell group | Streams | Covered seconds | Named wait | Outside wait | Ownership not established | Per-stream uncertainty share |
|---|---:|---:|---:|---:|---:|---:|
| Workload sequences | 24, including 8 Ubuntu | 17,011 | 93.19% | 5.51% | 1.29% | 0.32–2.06% |
| Crash / pid reuse | 5 | 2,134 | 84.64% | 6.98% | 8.38% | 7.95–9.86% |
| Mid-workload attach | 4 | 1,052 | 98.65% | 0.23% | 1.12% | 0.23–3.68% |
| Reset, approximately 6.5-second runs | 21 | 129 | 70.31% | 2.61% | 27.08% | 0.49–35.72% |
| Controls c1/c2/threads | 32 | 2,718 | 28.27% | 0.17% | 71.56% | 0.14–92.11% |

Rounded shares need not sum to exactly 100%.

Uncovered and unclassified occupation were zero throughout. Outside the controls, uncertainty was effectively kind-53 open-at-stop time, with 0.0038 seconds of first-store unknown-start support across the entire corpus. In the controls, kind-66 and kind-53 support accounted for approximately 40.5% and 31.0% of covered time respectively; these are covered-time shares, not percentages of the uncertainty subtotal.

For kind-53 support, the challenge reports a known word, W ownership kernel, and clean endpoint totals. In the 15 j15 workload/crash/mid streams, those endpoint totals indicate 100.0% asleep. Revision r2 retains the word and open-at-stop cause while continuing to withhold the split and wait duration.

### Window cuts

The challenge measured a fixed window grid on 15 j15 workload/crash/mid streams. These are shares of each class's time lying in segments cut by window edges:

| Grid width | Named-wait time in cut segments | Outside-wait time in cut segments |
|---|---:|---:|
| 0.1 seconds | 11.09% | 4.61% |
| 1 second | 2.28% | 2.23% |
| 10 seconds | 0.51% | 0.01% |
| 60 seconds | 0.03% | 0.00% |

At one-second windows, the worst reported named share was 8.40% in the EL8 mid-workload stream. The worst outside share was 16.02% in pg17-R0-sel, comprising 5.57 seconds in 79 segments.

Only 0.036 seconds of the cut outside time had zero off-CPU delta. These measurements do not support replacing the declared whole-segment policy with an exact clipping shortcut. R14–R16 remain unchanged in that respect.

### Where measured run-queue time lies

The challenge reports 5,624 seconds of 5,708 seconds of measured run-queue time inside named waits: 98.53%. The more detailed summary gives 5,624.4 seconds inside and 84.0 seconds outside.

This is the wake-to-run tail within the kernel-call interval. On Ubuntu w1, run-queue was approximately 82% of named-wait time.

Therefore the per-word scheduler triple on named rows carries the owner's run-queue requirement. An outside-wait split alone would omit most of the measured run-queue quantity.

### Measurement limits

The challenge states these limits:

- One implementation, the challenger's, unreviewed. Its can-fire control, control.py, trips every reason on 14 draft scenarios. That is not independent validation of the corpus results or an r2 pass.
- The measurement replaced waits.py's quadratic qualify_ownership with the sweep in fast_waits.py. It was byte-equal on 95 waits scenarios and 57 small streams, and unchecked on 29 large streams.
- Writer inputs were assumed to be `("OK",0)`.
- The kept process streams contain only kinds 1,20,22,30,32,50,53,66 and no flags 128/256/512. The run-level kinds listed below are also present.
- Loss rules, kind 67, kinds 62/63, kind 54, flags 256/512 and a positive kind-73 count are unmeasured on real data in this corpus.
- Every recording stops after its load ended. All 512 survivors end in an open call; the separate on-CPU survivor-tail case never occurs.
- Whole-run split availability does not imply availability at arbitrary windows, complete physical populations or exact scheduler timing.
- The supplied measurement interpreted revision r1. The r2 bundle has not been run by that measurement here.

## Authoring evidence and scope

Read-only source inspection included the revision request, r1 bundle, challenge and scratch inputs, both upstream contracts, the frozen emitter and loader excerpts, layouts, decision text and retained measurement outputs.

The requested gate prohibition was respected. No build, SSH command, gate, implementation execution or repository edit was performed. No scratch artifact was created.

The attempted tracked-source read:

`git show origin/master:docs/PURE_TRACING_MVP_HANDOVER_2026-11-28-v2.md`

returned:

`fatal: path 'docs/PURE_TRACING_MVP_HANDOVER_2026-11-28-v2.md' exists on disk, but not in 'origin/master'`

The supplied local handover was then read for its cited passages. This does not substitute current product behavior for the contract.

All claim statuses remain NOT_RUN. Independent answers and implementation qualification remain subsequent work.

## Known unexercised rules

The supplied kinds-scan.txt reports these process kinds present across the 86 kept streams:

`1,20,22,30,32,50,53,66`.

It additionally reports run kinds:

`71,73,77,78,79`.

Among the accepted stream grammar's process kinds, the kept corpus does not exercise:

`2,31,40,41,42,54,60,61,62,63,64,65,67,68`.

Among its listed run kinds, it does not exercise:

`69,70,72`.

Kinds 65,69,72 are refusal evidence and would not belong to these VALID recordings. Their absence is not proof that refusal handling works.

The supplied flag scan checked and found no occurrences of:

- 128 — word read at exit;
- 256 — word unknown;
- 512 — ownership unknown.

The scan did report terminated kind-66 records with flag 1024. It does not justify claiming that all exceptional flags were absent.

Consequently, real-data exercise is absent here for:

- All loss masks and hook-4 interruption paths.
- Address-loss reasons 1,2,3 and their distinct snapshot roles.
- Kind-67 preceding-support accounting.
- Kinds 62/63 and their raw-only conflict fallback.
- Kind-54 open file-call support.
- Exit-read and unknown-word classification.
- Flag-512 ownership uncertainty.
- Positive, absent or multiple missing-wake counters.
- Missing-snapshot, conflicting-snapshot, regression and off-CPU-inequality failures.
- A survivor tail outside an open call when stopping during load.

Synthetic scenarios represent these rule families, but this writing round asserts no scenario execution.

The bundle also does not exhaust every upstream refusal reason, every raw-kind overlap permutation, every first-store anchor branch, every simultaneous-conflict combination, or every uint64 overflow combination. Nonmutation requires its integration harness. The inactive first-store owner-switch alternative remains outside this version. Identical-byte physical histories cannot have a positive detection witness from these inputs.

These limits authorize neither passing claim statuses nor guessed repairs.
