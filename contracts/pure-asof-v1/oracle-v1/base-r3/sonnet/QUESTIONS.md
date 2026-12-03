# QUESTIONS (writer B, revision r3)

No question below changes any answer in the 83 scenarios; each lists the smallest separating input that the supplied suite does not contain, and the fail-closed reading the evaluator takes.

## Q1 — "unique causal record" of a preservation failure (CONTRACT R06 witness, steps 2 and 3)

Rule: "A preservation failure with a unique causal record supplies that ordinal. A preservation failure without a unique causal record supplies the lowest newly selected process-record ordinal."
The contract never says how a causal record is established.
Reading taken: a newly selected process record r is causal when re-evaluating C2 (or the actual finished stream) without r yields no preservation failure and an admitted stream; the cause is unique when exactly one such r exists. Otherwise the lowest newly selected process ordinal. A direct failure never suppresses this fallback; the witness is the lowest non-null of all.
Smallest separating input: two newly selected records a<b where only b alone breaks preservation and a is harmless, with no direct failure (a is a point at a stamp above h1). The leave-one-out reading gives b; the "lowest new ordinal" reading gives a.
Affected fields: O.witness_record (and nothing else). Scenarios 8, 10, 14, 16, 65, 69, 78 and 82 give the same witness under both readings and under the r2 rule (checked by running all three).

## Q2 — R03 step 2 versus step 3 for an ordinal at or after both a K invalidation and an earlier R06 stop

Rule: step 2 says an ordinal "excluded by K reader invalidation" is CERTIFICATE_INVALID with K's reason and K's first affected attempt; step 3 says an ordinal at or after R06's stop is RETROACTIVE_EVIDENCE naming the stopping attempt. R06 only examines K-usable checkpoints, so a stop attempt s is always below K's first affected attempt a; an ordinal n>=a is in both sets. The list says the first applicable entry wins, so the evaluator returns K's reason with refusal_checkpoint a for n>=a, while the combined diagnostic (O.certificate_reason/certificate_checkpoint) selects the earlier attempt s (RETROACTIVE_EVIDENCE). The selector refusal and the diagnostic then name different attempts.
Smallest separating input: checkpoints 1 and 2 where 2 is retroactively contradicted by a record in DATA, plus a CLEAN 3 with a bad body (CHECKPOINT_SCHEMA) after it; selector 3.
Affected fields: O/Q reason and refusal_checkpoint for selector 3 only. No supplied scenario has both a K fault and an R06 stop (checked: in every CERTIFICATE_INVALID object the selector reason equals the combined diagnostic).

## Q3 — as-of admission guard history effect (CONTRACT R04 with R06 "eligibility stop")

The guard is stated as refusing "this as-of projection with FIELD_COMBINATION: ASOF_INELIGIBLE for a checkpoint". The evaluator treats it exactly like an S refusal of the derived stream: first eligibility failure, later attempts also ASOF_INELIGIBLE with that reason and first attempt, final-tail comparison still against the last trusted checkpoint before it. No supplied scenario has unequal point-pair halves, so this is unexercised (an in-memory probe with one kind-1 record, pre0=1 pre1=2, gave ASOF_INELIGIBLE/FIELD_COMBINATION for the checkpoint and FINISHED_INVALID/FIELD_COMBINATION for finished, while stream_status stayed K's actual VALID).

## Q4 — unreachable warning state

W_state UNAVAILABLE (payload shorter than 16 bytes) cannot be produced by the K R19 fixture grammar (CLEAN/FAILED payloads are at least 280 bytes and a corruption cannot change a frame length), so no scenario can exercise it; the evaluator implements the O7 rule and the self-check asserts W_ns is null exactly for UNAVAILABLE. Not an ambiguity; reported as an unexercised rule.

## Q5 — references in TASK.md that are not in the workspace

TASK.md refers to "all nine clarified readings in the contract" and to REVISION-r3.md. CONTRACT.md contains no numbered list of nine readings and REVISION-r3.md is not supplied. I applied every explicit interpretive sentence of R02, R04, R05, R06, R07 and R08 instead. If a clarified reading lives only in REVISION-r3.md, it may be missing from this evaluator.
