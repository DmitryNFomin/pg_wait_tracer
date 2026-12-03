# Independent answer-writing task

Produce independent answers for pure-asof-v1 revision r3.

Writer A and writer B receive separate workspaces containing only:

- CONTRACT.md
- STREAM-CONTRACT.md
- WAITS-CONTRACT.md
- ACCOUNTING-CONTRACT.md
- CHECKPOINT-CONTRACT.md
- scenarios/
- TASK.md

Supply exactly the unchanged upstream revisions named in CONTRACT.md. Neither workspace contains product code, product output, prior references, prior answers, the other writer's work or provenance source files. Use different model families where the dispatch system permits it.

## Deliverables

Each writer produces:

1. `observations/<scenario-id>.jsonl`
2. `answers/<scenario-id>.jsonl`
3. `DERIVATIONS.md`
4. `QUESTIONS.md`
5. `MANIFEST.tsv`

Each observations line is exactly one R11 O object, once per enumerated snapshot/selector. Each answers line is exactly one R11 Q object, once per enumerated snapshot/selector/window.

Order observation lines by snapshot_index and then R02 selector order. Order figure lines by snapshot_index, R02 selector order and window_index.

Use R02's canonical key strings exactly. Do not use a literal current selector in a key, a CLEAN-only ordinal, `None`, an empty string or a different null spelling. `scenario` together with `key` identifies an object; Q.observation_key refers to the same scenario's O object.

Do not copy observations or warning payloads into figure objects. Do not omit refusal objects or mandatory null fields. A selector observation object can succeed even when a requested figure window is invalid.

`live_checkpoint_warning` is conditionally mandatory only on a FINISHED_OK O object with a combined certificate diagnostic. Omit the key elsewhere; do not add null placeholders. Successful related finished Q objects carry LIVE_CHECKPOINT_CONTRADICTED in their labels and reference that O. Refused Q objects retain empty labels.

MANIFEST.tsv records every supplied file and content hash, writer identity, any authored evaluator revision, and each answer/observation file hash. These are provenance records, not implementation passing status.

## Procedure

Read all five contracts. Expand fixtures and obtain accepted prefixes under K, including transformations and original-extent snapshot slicing. Follow the explicit malformed-container multiplicity rule and the physical process-record rule for fixture ring targets.

Determine all snapshot-wide contradictions before answering a historical selector. Construct the exact derived stream, apply eligibility, the as-of point-pair admission guard, history checks, current resolution and the ordered status rules. Validate windows after selector refusal.

Compute with exact integers. Use the single schema and status matrix, including null boundary/cursor on every figure refusal.

For finished selection, use actual DATA and actual accepted final writer evidence. Any K reader certificate reason or RETROACTIVE_EVIDENCE becomes a warning on an otherwise admitted finished result. It does not refuse that result, clear its diagnostic, reopen historical certificates or authorize copying contradicted live values.

Do not use K's stronger successful-container definition as an extra finished gate. Restore a scheduler triple only after the actual-evidence comparison in O6. Preserve the final-latch policy and ordinary missing-evidence semantics.

An author may write a simple evaluator solely from these contracts in the isolated answer workspace. It must not import existing references, product implementations, previously generated answers or the other writer's work.

DERIVATIONS.md must explain:

- Derived-stream construction, S eligibility and the as-of admission guard.
- Lifetime assignment by ts separately from observation-stamp sequencing.
- Historical selection, retrospective pair membership, finite preservation and deterministic witness selection.
- Pending partition and h segmentation.
- Scheduler arithmetic, both-endpoint reason accumulation, cursor restrictions and exit closure.
- Count stamps and observed/final filters.
- Actual finish, individually preserved triples and stopped-latch policy.
- Current selection before window validation, including warned finished success.
- The warning's physical checkpoint identity, W trust state and reason.
- Final-tail-only warning identity without rewriting certificate_checkpoint.
- Window-independent observations, canonical keys, conditional schema and output multiplicity.
- Representative checks of P01–P20, recording applicability and zero-check cases.
- Which replay, operation-trace and platform obligations are unavailable in this workspace.

Particularly separate the identical-pair accept path in 70 from the conflicting-set membership case in 77; show that 69 reaches the preservation backstop. In 77, include SNAPSHOT_CONFLICT for the segment starting at the conflicted stamp, even when its other endpoint is missing.

Explain the two audit reasons in corrected 47 and the exit-boundary facts/counts in 33 and final segment in 74. In 80, the finished cursor is null because there is no trusted as-of checkpoint.

For 78 and 81–83, separately derive historical selectors, the pre-FINAL snapshot and full finished selection. Show that finished warnings do not relax live refusal. For 81's invalid window, distinguish successful warned O from refused Q.

Apply all nine clarified readings in the contract. No unexercised rule may be silently replaced by a more permissive interpretation.

Descriptions and filenames supply no evidence.

If ambiguity remains, put the smallest separating input, conflicting sentences and affected output fields in QUESTIONS.md. Continue on unaffected cases. Do not silently change a scenario, contract or tolerance. No expected answer belongs in a scenario file.

## Reconciliation and freeze

The lead compares both complete output families mechanically, ignoring only object-key order and whitespace. Investigate every difference against the contracts. Agreement alone is not an implementation pass.

After independent derivation, the lead compares the original 80 scenarios with the reconciled r2 baseline. REVISION-r3.md identifies the only original objects permitted to change. The two scenario-77 objects use the r2 reading that includes the start-stamp conflict; correcting an answer that omitted it is not a new r3 semantic change.

Do not give the old answers to the independent writers to enforce this comparison. The lead performs it after their independent outputs exist.

A semantic contract change requires a separately reviewed revision and invalidates dependent answers. Freeze reconciled answer hashes before implementation starts. Implementers may not adjust contracts, independent expected answers or tolerances to fit code.

Prior answer sets and reference reports are not r3 qualification. Fresh derivation and reconciliation are required for the revised contract; unaffected objects must still compare equal.

Kept-recording replay, mutants, publication traces, barrier qualification and persistence tests are separate execution obligations. This answer-writing task does not claim them complete.
