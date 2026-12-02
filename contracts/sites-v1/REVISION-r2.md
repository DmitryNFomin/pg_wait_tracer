# sites-v1 revision r2

This revision applies the fourteen edits in `CONTRACT-CHALLENGE-fable.md` under the lead’s rulings in `REVISION-REQUEST.md`. It contains the complete revised contract bundle, input-only scenarios, manifest, claim obligations, mutants, and independent answer-writing task. It contains no expected answers or qualification results.

## Edit record

| Edit | Applied in | Change |
|---|---|---|
| 1 | CONTRACT.md §1.3; CLAIMS.tsv C06; MUTANTS.md M60; TASK.md | A pointer continuation may itself be a return, call or jump. Independent entry and inventory-write restrictions determine eligibility; the instruction’s control-transfer class alone does not forbid it. |
| 2 | CONTRACT.md §§1.1, 2, 2.1–2.2; scenario 35; CLAIMS.tsv C09/C24; MUTANTS.md M56/M57; TASK.md | Only inventory writes and writes not proven unrelated are write barriers. Proven-unrelated memory writes may be crossed or carry the immediate-next probe. Removed the unresolved reading. |
| 3 | CONTRACT.md §§1.3, 2, 2.2; scenario 36; CLAIMS.tsv C25; MUTANTS.md M58; TASK.md | Returns and indirect calls/jumps may carry the immediate-next probe subject to all other restrictions. Traps cannot carry probes. Removed the unresolved reading. |
| 4 | CONTRACT.md §1.2; CLAIMS.tsv C03; MUTANTS.md M07; TASK.md | A `wait_unknown` store receives the required `VALUE_UNPROVEN` refusal regardless of available placement, while placement facts remain reportable. |
| 5 | CONTRACT.md §§1.1, 1.7, 3.3, 4.3–4.4; scenario 31; CLAIMS.tsv C19; MUTANTS.md M46/M63; TASK.md | Enumerate every overlapping direct write regardless of width. Applied the sidecar-only pre-installation rule, active-writer inventory rule, width refusal and unproven-relationship refusal. Added the eight-byte `48c747fc00000000` form before pointer installation. Stated explicitly that the four kept tables omit `pgstat_report_activity`, while a conforming table contains it; the `InitProcess` write has a sidecar entry without a row. |
| 6 | CONTRACT.md §4.3; CLAIMS.tsv C26; MUTANTS.md M61; TASK.md | Added the specified refusal-reason precedence and preservation of additional reasons. |
| 7 | CONTRACT.md §4.2; CLAIMS.tsv C21; MUTANTS.md M62; TASK.md | Canonical numeric hexadecimal fields have no leading zeros; zero is `0`. |
| 8 | CONTRACT.md §§3.3, 4.4 | Corrected the emulated-placement comparison to allow an eligible instruction later than the kept successor. Stated that the kept `FileWriteback` row agrees with the contract. The three kept after-store `copy_file` rows per Ubuntu build become on-store, with tail-dispatch evidence retained in the sidecar and no new resolved-tail class. |
| 9 | CONTRACT.md §§3.2, 4.3; CLAIMS.tsv C16/C17; MUTANTS.md M39/M43; TASK.md | Distinguished position-independent initializer relocations from fixed-address file values. Retained the single-subtraction limit and specified the header’s additional image-selection meaning. Removed the unresolved mapping reading. |
| 10 | MANIFEST.json; CONTRACT.md §§3.1, 3.3, 5; CLAIMS.tsv C22; MUTANTS.md M52 | Used the supplied verified manifest for every package URL and hash, executable/debug hash and build identity. Removed candidate fields, machine-copy addresses and unresolved acquisition placeholders. Added both supplementary debug members, sizes and hashes, and their cache requirement. The extraction action itself was not performed; see the exception below. |
| 11 | scenarios/33-later-target.json; CLAIMS.tsv C07; MUTANTS.md M54 | Added the scenario-11 graph with `e90affffff` targeting `100f` and transfer `["1100","100f"]`. |
| 12 | scenarios/34-emulation-classes.json, 35-unrelated-write.json, 36-trap-successor.json; CLAIMS.tsv C07/C09/C24/C25; MUTANTS.md M55–M58 | Added the requested multi-byte NOP/PUSH/POP/RET graph, unrelated-write graph and NOP variant, and immediate trap graph. Added the requested byte-class and write-barrier mutants. |
| 13 | CONTRACT.md §4.2; this file’s Decided points | Retained `PGWT_TABLE 2`, stated it as the settled wire version, and removed the version open point. |
| 14 | CONTRACT.md §§1.2, 4.1, 4.4, 6; CLAIMS.tsv C07/C23; MUTANTS.md M59; TASK.md | Added scenario 21 to C07, the migration-preservation claim and legacy-mode mutants, all nine missing input-key definitions, list-index/address variant-path rules, “before the coverage gate opens,” and analysis-neutral candidate-writer wording. |

## Exception to application as written

Edit 10 also asks to extract the two supplementary debug files into the cache. This revision assignment explicitly authorizes research and printed output only, with no edits and a read-only sandbox. No extraction was performed in this turn.

The supplied `binaries-MANIFEST.json` already records both supplementary members, extraction identities, sizes and hashes. Those recorded identities are incorporated into MANIFEST.json without a claim that this turn inspected or changed the cache. Later real-binary qualification must verify that the required objects are present and match; absence remains a failure.

All fourteen textual edits are applied. No other edit is left unapplied.

## Consequential consistency changes

- Moved the settled direct-writer rule into CONTRACT.md §1.7 and removed the obsolete unresolved-definitions section. Updated inventory and sidecar wording to distinguish primary rows from required sidecar-only entries.
- Replaced `OPEN-POINTS.md` with the Decided points below. TASK.md no longer instructs writers to preserve the former open readings.
- Applied the lead’s trap prohibition to pointer continuations as well as wait-store placement, keeping the general “cannot carry the probe” ruling consistent.
- Limited the no-leading-zero rule to numeric hexadecimal fields so it cannot corrupt fixed byte strings or build identities.
- Made variant replacement semantics explicit so the new input-only cases and existing variants have one interpretation.
- Added input-only variants in scenario 34 that remove PUSH and then POP, allowing the POP and RET branches of the requested emulation mutant to be exercised separately. Added private-stack evidence so the PUSH’s memory write does not introduce an unrelated destination ambiguity.
- Added the unproven-destination variant in scenario 35 so the requested “cross a write with unproven destination” mutant has a concrete input.
- Updated existing mutants where the adopted decisions change their wording, and added M58 and M60–M63 to keep trap, pointer-continuation, refusal-order, canonical-text and overlapping-writer claims testable.
- Preserved per-build immediate decoding in the `copy_file` migration rule. The retained Ubuntu 17 and Ubuntu 18 census inputs use different event constants; the challenge’s Ubuntu 17 literal examples must not be copied into Ubuntu 18. This is a consistency qualification, not an independent expected-row set.
- Preserved the challenge’s evidence distinction: the Ubuntu 17 tail-dispatch proof is recorded there; the corresponding Ubuntu 18 behavior is labeled inferred. The on-store ruling applies to both, and the sidecar must preserve that provenance until the remaining proof is supplied.
- Replaced the manifest’s top-level missing-debug-hash placeholder with a recorded `debug_file_sha256` for each build. Removed the unselected held-out identity placeholder while preserving selection after implementation freeze.
- Added the migration obligation as `later:migration`; it is not assigned to the synthetic answer-writers, who remain isolated from kept tables.

## Decided points

- Only inventory writes, including writes not proven unrelated, are write barriers.
- A trap cannot carry a probe.
- Direct active-word writers belong to the inventory; proven writes before installation to another word are sidecar-only.
- The single-`load` representability limit remains, with both offset-subtraction and image-selection meanings enforced.
- The supplied verified manifest replaces the former package-acquisition uncertainty and records both required Ubuntu supplementary debug files.
- The three kept after-store `copy_file` rows per Ubuntu build become on-store; tail-dispatch evidence stays in the sidecar without a new resolved class.
- The extended wire version is 2.
