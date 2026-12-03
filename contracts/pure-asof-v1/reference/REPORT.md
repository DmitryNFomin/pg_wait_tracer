pure-asof-v1 r4 reference evaluator; supplied files only.
Evaluated 88 scenarios, 747 output evaluations (230 O, 517 Q).
Scenario entries: id=evaluations [top-level status=count], including O and Q.
01-stop-bound-call=2 [ASOF_INELIGIBLE:2] ; 02-finalization-record=2 [ASOF_INELIGIBLE:2] ; 03-wake-sample-one=2 [OK:2] ; 04-wake-sample-two=2 [OK:2] ; 05-finished-tail-word-a=9 [FINISHED_OK:3,OK:6]
06-finished-tail-word-b=9 [FINISHED_OK:3,OK:6] ; 07-earlier-checkpoint-140=6 [OK:6] ; 08-earlier-checkpoint-200=6 [CERTIFICATE_INVALID:2,OK:4] ; 09-d2-call-across-w=18 [OK:18] ; 10-d2-call-over-store=9 [CERTIFICATE_INVALID:3,OK:6]
11-d2-late-kind66=12 [OK:12] ; 12-d2-late-kind61=15 [OK:15] ; 13-d2-late-kind68=9 [CERTIFICATE_INVALID:6,OK:3] ; 14-d2-first-store-anchor=9 [CERTIFICATE_INVALID:3,OK:6] ; 15-d2-new-lifetime=12 [OK:12]
16-d2-equal-stamp-snapshot=9 [CERTIFICATE_INVALID:3,OK:6] ; 17-d2-store-across-w=12 [OK:12] ; 18-header-only=2 [NO_CHECKPOINT:2] ; 19-data-without-checkpoint=2 [NO_CHECKPOINT:2] ; 20-empty-checkpoints=15 [OK:15]
21-equality-before-frame=12 [OK:12] ; 22-equality-after-frame=12 [OK:12] ; 23-late-record=10 [CERTIFICATE_INVALID:4,OK:6] ; 24-sequence-gap=2 [CERTIFICATE_INVALID:2] ; 25-physical-reordering=3 [OK:3]
26-unsequenced-tail=3 [OK:3] ; 27-diagnostic-lifetime=2 [OK:2] ; 28-first-store-open=3 [OK:3] ; 29-store-closed=4 [OK:4] ; 30-redundant-open-store=4 [OK:4]
31-later-markers=9 [OK:9] ; 32-zero-duration-call=12 [OK:12] ; 33-exit-boundary=12 [FINISHED_OK:4,OK:8] ; 34-pid-reuse=4 [OK:4] ; 35-zero-snapshots=4 [OK:4]
36-snapshot-conflict=4 [OK:4] ; 37-total-regression=3 [OK:3] ; 38-offcpu-over-segment=3 [OK:3] ; 39-window-cuts=7 [OK:7] ; 40-nonzero-wake-baseline=3 [OK:3]
41-unavailable-wake-sample=15 [OK:15] ; 42-unavailable-wake-baseline=3 [OK:3] ; 43-restored-wake-sample=18 [OK:18] ; 44-positive-run-counter=12 [OK:12] ; 45-persistent-record-loss=6 [OK:6]
46-incomplete-then-clean=12 [OK:12] ; 47-failed-barrier-audit=4 [OK:4] ; 48-final-close-error=6 [FINISHED_INVALID:2,OK:4] ; 49-terminal-without-final=6 [FINISHED_INVALID:2,OK:4] ; 50-unknown-final-writer=4 [FINISHED_INVALID:2,OK:2]
51-unqualified-finished=4 [FINISHED_OK:4] ; 52-open-call-at-actual-stop=9 [FINISHED_OK:3,OK:6] ; 53-open-store-at-actual-stop=12 [FINISHED_OK:4,OK:8] ; 54-source-closed=2 [OK:2] ; 55-source-live=2 [OK:2]
56-source-unspecified=2 [OK:2] ; 57-torn-tail=4 [OK:4] ; 58-corrupt-tail=4 [OK:4] ; 59-hook4-pending-mask=4 [OK:4] ; 60-unknown-and-bounded-calls=6 [OK:6]
61-invalid-windows=10 [INVALID_WINDOW:8,OK:2] ; 62-large-integers=3 [OK:3] ; 63-three-silent-lifetimes=9 [OK:9] ; 64-positive-counter-at-finish=15 [FINISHED_OK:5,OK:10] ; 65-unanchored-late-kind61=9 [CERTIFICATE_INVALID:3,OK:6]
66-pointer-loss-counter=6 [CERTIFICATE_INVALID:2,OK:4] ; 67-clean-after-persistent-failure=4 [CERTIFICATE_INVALID:2,OK:2] ; 68-final-without-terminal-live=4 [FINISHED_INVALID:2,OK:2] ; 69-anchored-extent-over-final-wait=9 [CERTIFICATE_INVALID:3,OK:6] ; 70-identical-pair-at-horizon=9 [OK:9]
71-pid-reuse-across-checkpoint=9 [OK:9] ; 72-open-store-closed-by-other-word=24 [OK:24] ; 73-horizon-inside-segment=4 [OK:4] ; 74-exited-lifetime-two-checkpoints=9 [OK:9] ; 75-stopped-latch-zero-counter-at-finish=24 [FINISHED_OK:4,OK:20]
76-invalid-window-on-ineligible=3 [ASOF_INELIGIBLE:3] ; 77-new-pair-at-conflicting-horizon=9 [OK:9] ; 78-finished-after-retrospective-evidence=18 [CERTIFICATE_INVALID:6,FINISHED_OK:3,OK:9] ; 79-malformed-container=6 [NO_CHECKPOINT:6] ; 80-terminal-before-checkpoint=8 [ASOF_INELIGIBLE:4,FINISHED_INVALID:2,FINISHED_OK:2]
81-finished-after-late-record=20 [CERTIFICATE_INVALID:8,FINISHED_INVALID:4,FINISHED_OK:3,INVALID_WINDOW:2,OK:3] ; 82-finished-after-tail-only-retrospective=15 [FINISHED_INVALID:3,FINISHED_OK:3,OK:9] ; 83-finished-after-checkpoint-schema-fault=15 [CERTIFICATE_INVALID:9,FINISHED_INVALID:3,FINISHED_OK:3] ; 84-store-then-extent=6 [CERTIFICATE_INVALID:2,OK:4] ; 85-extent-then-call=6 [CERTIFICATE_INVALID:2,OK:4]
86-one-checkpoint-tail=18 [FINISHED_INVALID:3,FINISHED_OK:3,OK:12] ; 87-three-cleans-finish=56 [CERTIFICATE_INVALID:28,FINISHED_INVALID:4,FINISHED_OK:4,OK:20] ; 88-call-then-extent=6 [CERTIFICATE_INVALID:2,OK:4]
Properties: checks / violations (zero checks means not exercised).
P01: 747 / 0 ; P02: 394 / 0
P03: 228 / 0 ; P04: 94 / 0
P05: 1812 / 0 ; P06: 113 / 0
P07: 209 / 0 ; P08: 394 / 0
P09: 153 / 0 ; P10: 0 / 0
P11: 747 / 0 ; P12: 618 / 0
P13: 9 / 0 ; P14: 61 / 0
P15: 599 / 0 ; P16: 11 / 0
P17: 747 / 0 ; P18: 260 / 0
P19: 731 / 0 ; P20: 1507 / 0
P12_WARNING: 23 / 0
Rule audit: read R01-R17 and the four supplied upstream contracts; checked each evaluator block against r4. Only R06 semantics and revision/report text changed from the supplied r3 evaluator; other rules below are retained.
R01 retained: resolve current to FINISHED_OK, including a warned finish, then greatest OK attempt, then null, independently of window validity.
R02 retained: original extents and K transformation order; cumulative process-kind ring targets; every CLEAN/finished/null selector and canonical O/Q identity; malformed-container enumeration.
R03 retained: K invalidation before R06 stop before eligibility; actual S/admission before window validation. A combined certificate diagnostic warns on an accepted finish and does not refuse it.
R04 retained: exact process/run cut, remove only kind 73, append synthetic zero counter and terminal, successful synthetic writer inputs; S refusal then duplicated-point-pair admission guard.
R05 retained: S raw-ts identities, positive-sequence horizons, A envelopes, selected-exit closure, open-store support at observed_at and first kind-1 before eligibility filtering. Fixed W implements that first-store interpretation.
R06 r4: preservation supplies no ordinal; select the minimum direct-test ordinal across all lifetimes or null. Failure existence is independent of witness nullability. K wins diagnostic ties; final-tail-only diagnostics may have null checkpoint and witness.
R06 controlling sentences: "A preservation failure supplies no ordinal." "The witness is the lowest ordinal supplied by either direct test across all lifetimes in this comparison, or null when neither direct test fails." "A contradiction detected only by preservation remains RETROACTIVE_EVIDENCE with a null witness; simultaneous preservation failure does not erase a direct-test witness." Removed causal/fallback construction; both direct tests and unconditional preservation remain.
R06 retained: first failing comparison stops history; earlier trusted cuts remain; eligibility stops retain their reason; final-tail comparisons use the last trusted checkpoint; K ties and physical semantic-FAILED ordinals are preserved.
R07 verified unchanged: "If there is no trusted checkpoint, this cursor is null"; physical final latch reconstruction includes valid CLEAN/FAILED and positive kind 73 after history stops. No K-last-usable cursor substitution.
R08 O1-O5 verified unchanged: loss/open-store/horizon precedence, exited finality, both endpoint reasons, WINDOW_CUT, window-independent observations, candidate count predicates and once-only SO_FAR totals. Fixed A already checks conflicting start plus missing end cumulatively.
R08 O6/O7 retained: full actual admitted finish and exact warning; scheduler restoration independently verifies identity, exact boundaries/class/word and actual unique endpoint arithmetic, including after an R06 stop and before query clipping.
R09/R10 retained: original windows, coordinate lengths, refusal nulls and sorted closed labels. Warning does not override INVALID_WINDOW; refused Q has no labels.
R11/R12 retained: mandatory and conditional keys, null/empty/absent distinctions, numeric ordering, exact sums, five structural rows and omitted upstream projections.
R13 retained: independently reconstruct A intermediate supports, masks, segmentation, arithmetic and actual finished figures; independently project O/Q statuses, warnings and labels. Fixed S/W and R06 history logic remain shared.
R14 retained: P01-P20 denominators above include refusals where applicable. P12_WARNING counts actual finished projection/warning/restoration separately from preservation.
R15 verified: worked calculations are consistent with the admitted projection and numbered overrides.
Undecided contract sentences: none, including unexercised rules. No ambiguity fallback or affected scenarios.
No alias module needed: checkpoint_reader.py imports stream_validate directly. The four upstream evaluators and contracts were not edited.
The supplied contracts fix S r3, W r2, A r2 and K r4; the r4 task controls this run.
P10: zero supplied pairs of rebatched own evaluations, hence zero checks. P09 uses K’s buffer-and-recompute incremental adapter; it is not an independent incremental implementation.
P12_WARNING checks are actual-projection checks, never preservation successes. Refusals outside P12’s preservation precondition follow; all remain in P01/P17 denominators.
P12 outside-precondition refusals (not dropped from P01/P17): 48-final-close-error:1/finished=FINISHED_INVALID ; 49-terminal-without-final:1/finished=FINISHED_INVALID ; 50-unknown-final-writer:0/finished=FINISHED_INVALID ; 68-final-without-terminal-live:0/finished=FINISHED_INVALID ; 78-finished-after-retrospective-evidence:2/2=CERTIFICATE_INVALID ; 80-terminal-before-checkpoint:0/1=ASOF_INELIGIBLE ; 80-terminal-before-checkpoint:0/finished=FINISHED_INVALID ; 80-terminal-before-checkpoint:1/1=ASOF_INELIGIBLE ; 81-finished-after-late-record:1/1=CERTIFICATE_INVALID ; 81-finished-after-late-record:1/finished=FINISHED_INVALID ; 81-finished-after-late-record:2/1=CERTIFICATE_INVALID ; 82-finished-after-tail-only-retrospective:1/finished=FINISHED_INVALID ; 83-finished-after-checkpoint-schema-fault:1/1=CERTIFICATE_INVALID ; 83-finished-after-checkpoint-schema-fault:1/finished=FINISHED_INVALID ; 83-finished-after-checkpoint-schema-fault:2/1=CERTIFICATE_INVALID ; 86-one-checkpoint-tail:2/finished=FINISHED_INVALID ; 87-three-cleans-finish:3/2=CERTIFICATE_INVALID ; 87-three-cleans-finish:3/3=CERTIFICATE_INVALID ; 87-three-cleans-finish:3/finished=FINISHED_INVALID ; 87-three-cleans-finish:4/2=CERTIFICATE_INVALID ; 87-three-cleans-finish:4/3=CERTIFICATE_INVALID.
R16/R17: supplied-file evaluation is not implementation qualification; kept-recording replay, kernel/barrier integration, successful-sync publication and persistence qualification were not run or claimed.
