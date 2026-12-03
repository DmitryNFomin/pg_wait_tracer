# Revision r3

Refs #1007.

This is a research-and-writing revision implementing the owner's 2026-12-02 finished-result decision and resolving the supplied answer-author questions. It changes no product code, recorder, upstream contract, independent expected-answer file or tolerance.

The lead's exact-brief gate pass is supplied by the request. No gate, build, evaluator, replay, SSH operation or eBPF program was run for this revision. Repository evidence was read with `cat`, `sed`, `rg`, `git show` and read-only JSON inspection. No files were edited or created in the workspace.

All r3 claim and mutant statuses remain NOT_RUN.

## Controlling decision

The owner directed:

> keep live fail-closed (withdraw and stop live certification immediately), and after a clean stop where the whole recording validates, show the full finished result with a prominent warning that a live checkpoint was contradicted during the run.

Boundary scenario 7 now states this behavior. The other nine boundary items are retained.

## Finished-result changes

R03 no longer returns CERTIFICATE_INVALID for an otherwise admitted finished recording merely because K or R06 found a checkpoint contradiction. This covers CHECKPOINT_SCHEMA, CHECKPOINT_EVIDENCE, LATE_RECORD, ADDRESS_GAP, STREAM_PREFIX_INVALID and RETROACTIVE_EVIDENCE.

An admitted finish requires actual whole-stream S VALID, actual accepted final writer evidence and the explicit as-of point-pair admission guard. K's unchanged stronger definition of a successful finished container is not an additional gate.

At an admitted contradicted finish:

- O and valid Q have status FINISHED_OK.
- Their reason and refusal_checkpoint are null.
- Boundary, cursor, query lengths, observations, lifetimes and totals follow the full actual finished projection.
- O retains certificate_reason, certificate_checkpoint, witness_record and every other snapshot diagnostic.
- O gains LIVE_CHECKPOINT_CONTRADICTED and its conditional live_checkpoint_warning payload.
- Successful finished Q gains LIVE_CHECKPOINT_CONTRADICTED and refers to the payload through observation_key.
- Current resolves to finished in every O object for that snapshot, including historical refused O objects.
- Historical checkpoint statuses and numerical projections do not change.

An invalid finished window still yields INVALID_WINDOW with null figures and empty labels. Its O remains successful and warned. Window validity does not change current selection.

Before accepted final writer evidence, the existing live refusals and certification stops remain in force. A whole-valid finish never repairs a historical certificate.

The warning names the combined diagnostic's first responsible physical attempt. A final-tail-only retrospective diagnostic instead names the last trusted checkpoint used for that comparison, while certificate_checkpoint remains null. W is accompanied by VALIDATED, UNTRUSTED or UNAVAILABLE. Schema-fault data cannot invent a trustworthy display time.

The warning payload is conditional rather than a new mandatory-null field on all O objects. Q does not repeat it. Consequently, this schema extension does not alter unaffected r2 objects.

## Full reconstruction and preservation

O6 reconstructs actual finished observations and figures from all accepted DATA. It cannot return checkpoint figures under a new status, cut the finished result at an old W, discard the contradictory records or force finished values to equal live values.

The existing stopped-latch and ordinary scheduler uncertainty policies remain. Restoration of an old triple requires an individual comparison against actual finished identity, boundaries, class, word and unique endpoint arithmetic. This comparison still runs for a restoration candidate when an earlier retrospective stop prevented the general final-tail comparison.

P12 now separates:

1. Preservation at an accepted finish without a certificate contradiction.
2. Independent full actual reconstruction with a mandatory warning after a contradiction.

The second branch must not be reported as a successful preservation check. P05's monotonicity scope is explicitly trusted checkpoint continuation.

## Exactly which original r2 objects change

The supplied r2 reference report enumerates 605 objects: 186 O and 419 Q across scenarios 01–80. Reading the supplied finished observation objects identifies scenario 78 as the only original finished selection refused solely by the reserved contradiction rule.

Relative to the reconciled r2 baseline, exactly these five original objects change:

| Scenario | Family | Key | Required change |
|---|---|---|---|
| 78-finished-after-retrospective-evidence | O | 2/1 | Only current_checkpoint changes from 1 to finished. |
| 78-finished-after-retrospective-evidence | O | 2/2 | Only current_checkpoint changes from 1 to finished. Historical CERTIFICATE_INVALID and its null figure fields remain. |
| 78-finished-after-retrospective-evidence | O | 2/finished | FINISHED_OK replaces CERTIFICATE_INVALID; refusal fields clear; actual boundary/cursor and full actual observation lifetimes appear; current becomes finished; warning label and payload appear. Existing certificate diagnostics remain. |
| 78-finished-after-retrospective-evidence | Q | 2/finished/0 | FINISHED_OK replaces CERTIFICATE_INVALID; refusal fields clear; actual boundary/cursor, window lengths, complete figures and totals appear; warning label appears. |
| 78-finished-after-retrospective-evidence | Q | 2/finished/1 | Same transition for window index 1. |

The finished warning in this scenario identifies physical attempt 2, W=400, W_state VALIDATED and RETROACTIVE_EVIDENCE. The retained certificate witness is global record ordinal 3. The warning uses the R06 stopping attempt; it does not withdraw attempt 1's historical cut.

The remaining 600 original objects retain their reconciled r2 content. Scenario 78's earlier snapshots and all of its historical Q objects remain unchanged. Scenario 80 retains its null finished cursor.

These counts describe the permitted semantic delta derived from the supplied artifacts; they are not a report of an executed r3 differential check.

### Scenario-77 reconciliation

The r2 disagreement concerns only Q keys `0/1/1` and `1/1/1` in scenario 77. The third author's derivation and reference evaluator include SNAPSHOT_CONFLICT on the pending segment starting at stamp 150.

That inclusion is the controlling reconciled r2 baseline. R3 makes it explicit in O2. An answer set that omitted the reason must be corrected, including affected scheduler reason unions, but this is not permission for two additional semantic changes from the reconciled baseline. Pair-membership acceptance, statuses and numerical values remain unchanged.

## Nine author questions

| Point | R3 decision | Original-corpus consequence |
|---|---|---|
| 1 | As-of admission refuses unequal duplicated point-pair halves with FIELD_COMBINATION if S accepted them; upstream outputs remain untouched. | No original fixture has unequal point halves. |
| 2 | Lifetime assignment uses raw ts; a span crossing its assigned exit is invalid, regardless of its observation stamp. | No separating original fixture. |
| 3 | Minimum witness selection includes both direct witnesses and the non-unique preservation fallback; direct 7 plus fallback 5 selects 5. | Existing cases have the same lowest relevant ordinal. |
| 4 | Any accepted CLEAN or FAILED frame counts as a checkpoint attempt, including defective bodies and FAILED-only containers. | No separating original finished fixture. |
| 5 | Final latch includes descriptor availability, all semantically valid CLEAN/FAILED samples and all accepted locally well-formed positive kind-73 records. | Preserves 64 and 75. |
| 6 | Finished cursor is null without a trusted as-of checkpoint. | Preserves the reconciled scenario-80 reading. |
| 7 | Eligibility stop does not suppress final comparison against an earlier trusted checkpoint. | No separating original fixture. |
| 8 | First kind-1 means first by `(ts,seq)` before eligibility filtering, including raw-only records. | No separating original fixture. |
| 9 | Fixture ring targets count all preceding S process kinds in physical order, including kind 65 and unsequenced kinds. | No original answer changes. |

The unexercised cases use fail-closed handling. Point 3 resolves diagnostic selection without weakening refusal. No ambiguity is delegated to the evaluator.

## Changed and new files

- CONTRACT.md: r3 status precedence, current rule, full finished reconstruction, restoration safeguards, warning schema and labels, status matrix, nine decisions, both-endpoint split reasons, properties and boundary item 7.
- CLAIMS.tsv: replaces the reserved refusal claim, updates affected claims/properties, and adds explicit warning and clarification obligations. All rows remain NOT_RUN.
- MUTANTS.md: reverses M69 and adds separating warning, live-refusal, full-reconstruction, schema and clarification mutants. No execution credit is assigned.
- TASK.md: requires independent r3 derivation, conditional warnings, exact current/window behavior and lead-only comparison against the r2 delta.
- OPEN-POINTS.md: closes the owner choice and all nine questions; records future upstream wording work.
- REVISION-r3.md: this revision record.
- BOUNDARY-SCENARIOS-asof-contract.md: r3 owner handout reproducing the contract's ten items, with item 7 implementing the decision.
- scenarios/78-finished-after-retrospective-evidence.json: neutral description updated to distinguish its checkpoint cuts and accepted final evidence. Execution input, snapshots, windows, id and all canonical keys are unchanged.
- scenarios/81-finished-after-late-record.json: new reader-invalidated finish with an earlier checkpoint, a terminal-without-FINAL cut, actual FINAL, valid windows and an invalid window.
- scenarios/82-finished-after-tail-only-retrospective.json: new final-tail-only contradiction with no second checkpoint, including a terminal-without-FINAL cut.
- scenarios/83-finished-after-checkpoint-schema-fault.json: new semantic checkpoint-schema fault with a decodable untrusted W, pre-FINAL cut and whole-valid actual finish.

Scenario 78 already exercises a whole-valid finish after a retrospective checkpoint stop and the same recording before final evidence. The new cases additionally separate K reader invalidation, terminal-only refusal, final-tail warning identity and untrusted checkpoint time.

Every scenario contains inputs only. No expected values, answer objects or tolerances have been inserted into a scenario.

All other r2 bundle files remain unchanged, including REVISION-r2.md as a historical record. Its reserved-choice text describes r2 and is superseded by this revision.

## Upstream wording to tighten in a later revision

No upstream contract changes are part of r3.

- S: explicitly associate point-pair equality with its refusal vocabulary. R04 provides the as-of interface's own conservative admission behavior.
- W: explicitly identify the first kind-1 record before raw-only filtering. R05 fixes the as-of projection's interpretation.
- K: explicitly enumerate the process-record scope used for fixture ring targets, including kind 65 and unsequenced kinds. R02 fixes this bundle's expansion interpretation.

## Remaining execution obligations

Fresh independent answers, reconciliation, differential checks and mutant execution remain required. Generated witnesses are still needed for the unexercised clarifications, all applicable K reader-reason finished paths, warning selection with multiple faults, missing W bytes and unsafe scheduler restoration.

No prior agreement or reference result supplies those executions. Replay, platform barriers, successful-sync publication and persistence qualification remain separate obligations.

## Lead's edit after the adviser's hand-back (2026-12-02)

One line of CONTRACT.md was changed by the lead: the row for K in the table of upstream contracts now names
pure-checkpoint-v1 r4 (a wording-only revision of r3 whose 137 answers are identical to r3's) and its bundle path.
Nothing else was edited. The answer round for r3 was run with that r4 text as CHECKPOINT-CONTRACT.md.
