# Ambiguities (questions the supplied contracts do not determine)

None of these changes an answer in the 137 supplied scenarios unless stated; each was resolved fail-closed.

Q1. R12/R08 and S FIRST_FLAG. Is a sequenced record with `seq=1` but no flag 8 (or flag 8 with seq>1) "locally well-formed" for LATE_RECORD/ADDRESS_GAP witnesses (R12), or does FIRST_FLAG (S priority 22, a stream rule) make it only a prefix-check fault? Witness: kind 1, pid 7, seq 1, flags 16, ts 99 after a CLEAN with W=100. Taken: well-formed (grammar = S priorities 2-4 only), so it is a LATE_RECORD witness and also FIRST_FLAG in prefix checks. No scenario exercises it.

Q2. R11 streak after a semantic fault. "consecutive trailing sequence of semantically valid NOT_COMPLETED attempts": after a CHECKPOINT_SCHEMA/EVIDENCE attempt (count reset), may a later semantically valid FAILED/NOT_COMPLETED start a new streak, or are all later checkpoints treated as untrusted? Witness: CLEAN W=100 with /class=3, then FAILED NOT_COMPLETED W=200 COUNTER_UNAVAILABLE. Taken: later valid NOT_COMPLETED counts (count 1 since 200). No scenario exercises it.

Q3. R03 identity rules: is `boot_id` required nonzero when qualified=1 (the text says nonzero only for capture_id, and "both UUIDs remain nonzero" for qualified=0)? Is ring id = cpu_id+1 a header validation rule or only construction guidance? Witness: descriptor /boot_id all zero with qualified=1; descriptor /rings/0/id=7. Taken: boot_id must be nonzero in both modes; ring id not validated beyond positive/ordered.

Q4. R12 ADDRESS_GAP for a kind 68 that precedes C, has ts<W and also end<W (scenario 97 shape). The text says "whether r precedes or follows C and whether its end is below, equal to or above W", so I applied it literally (candidate invalidated); the scenario name ("closed-address-gap-before-checkpoint") might suggest the opposite. Witness: scenario 97.

Q5. R08 selection scope. Process records physically before B with stamp >= W are grammar-checked and text/terminal-checked but excluded from lifetime/sequence checks (selection by R13). The alternative (all preceding process records enter lifetime checks) gives the same answers in all supplied scenarios; witness would be a pid whose only preceding records are seq 2 with stamp >= W.

Q6. S section 8 lifetime assignment uses "ts" in its prose; ordering uses the observation stamp. I assigned lifetimes by `ts` (so a span starting before an exit but ending after it is LIFETIME_STRUCTURE). Alternative: by observation stamp. No scenario distinguishes them.

Q7. R14 FINAL "valid encodings" for the prior-sync receipt when checkpoints exist: I require status OK/ERROR with known duration (same as a later checkpoint) and, with no checkpoint, exactly NONE/0/null. Not witnessed except by derived FINALs.

Q8. S kind 42 "Exactly 0" and kind 64 "Exactly 16": treated as allowed-bit masks 0 and 16 (same as kinds 2/41), so other bits are RESERVED_FLAG rather than FIELD_COMBINATION. Not witnessed.
