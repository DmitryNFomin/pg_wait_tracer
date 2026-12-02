# Revision r4

Refs #1007.

This wording-only revision follows `tests/results/pure-mvp/u1d/ckpt/REVISION-R4-REQUEST.md`. It resolves every question in `answers-r3/sol/AMBIGUITIES.md`, `answers-r3/sonnet-a/AMBIGUITIES.md`, `answers-r3/sonnet-b/AMBIGUITIES.md` and `answers-r3/sonnet-c/AMBIGUITIES.md`, relative to the checkpoint work directory. The sol file is empty. The supplied reference-reader report identifies no further undecided contract sentence.

No r3 answer object can change: all 137 retain exactly their existing R16 values. This is a statement of the revision's scope and decisions, not a claim that scenario evaluations were rerun.

## 1. Default digest bytes

Logged by sonnet-a item 1 and sonnet-b item 4; witness scenario 02.

Old R19 sentence:

> recorder, loader, postgres, sites, kernel, qualification: respectively 32 repetitions of `03,04,05,06,07,08`.

New R19 sentence:

> Each of the six digests is 32 bytes of its own value: recorder is 32 `03` bytes, loader is 32 `04` bytes, postgres is 32 `05` bytes, sites is 32 `06` bytes, kernel is 32 `07` bytes, and qualification is 32 `08` bytes; all byte values are hexadecimal.

Each digest repeats its own single byte. The six-byte cycle repeated and truncated into each digest is not the selected encoding. Correcting an encoder that used that alternative changes digest bytes and dependent CRC values, not encoded lengths or any agreed R16 answer field. No r3 answer object changes.

## 2. Seven default interval timestamps

Logged by sonnet-a item 2 and sonnet-c item 1; witnesses scenarios 02 and 134.

Old R19 sentence:

> Seven times are W, W+1, W+2, W+3, W+4, W+5, W+6.

New R19 sentence:

> W is the explicitly supplied checkpoint field; the seven interval fields default to barrier_begin=W, barrier_end=W+1, positions_begin=W+2, positions_end=W+3, drain_end=W+4, evidence_begin=W+5 and evidence_end=W+6.

W remains separate from the seven interval fields. The selected assignment is the reading used in both timestamp questions. No r3 answer object changes.

## 3. Cumulative fixture ring targets

Logged by sonnet-b item 5.

Old R19 sentences:

> For fixture targets only, assign preceding process records round-robin to descriptor rings in physical process-record order, starting at the first ring. Each consumes 72 ring bytes. Target and reached equal that ring's initial position plus its assigned bytes.

New R19 sentences:

> For fixture targets only, assign process records cumulatively across all DATA blocks physically preceding the checkpoint, in physical process-record order, round-robin to descriptor rings starting at the first ring for the first process record in the file. Neither a DATA boundary nor a checkpoint restarts the assignment or byte count. Classify record kinds using S's process/run classification. Each assigned process record consumes 72 ring bytes. Target and reached equal that ring's initial position plus its cumulative assigned bytes.

This makes the existing absolute-position reading explicit. Assignment includes process records in all preceding DATA blocks, rather than only records since the previous checkpoint. The process/run classification remains S's classification. No r3 answer object changes.

## 4. Test-only and unknown kinds consume no fixture ring bytes

Logged by sonnet-c item 2; witness scenario 132.

Old R19 sentence:

> Run records consume no ring bytes.

New R19 sentence:

> Run records and test-only or unknown kinds outside S's process-kind classification, including kind 90, consume no ring bytes and do not advance the round-robin assignment.

This clarifies fixture construction only. It does not admit kind 90 into S or alter its stream-prefix refusal. Scenario 132 retains STREAM_PREFIX_INVALID and every other existing answer field. No r3 answer object changes.

## 5. Certificate reasons do not create a failure object

Logged by sonnet-b item 2 and sonnet-c item 3; witnesses scenarios 57, 91, 92, 97, 132 and 133.

Old R16 `failure` field sentence:

> Null when R11 has no persistent checkpoint failure; otherwise an object with exactly `checkpoint`, `W_attempt`, `class` and `reasons` for the first such failure in physical attempt order.

New R16 `failure` field sentences:

> Null when R11 has no persistent checkpoint failure; otherwise an object with exactly `checkpoint`, `W_attempt`, `class` and `reasons` for the first such failure in physical attempt order. LATE_RECORD, ADDRESS_GAP and STREAM_PREFIX_INVALID are certificate reasons, not persistent checkpoint failures: when certificate.reason is one of these, failure remains null unless a separate R11 persistent checkpoint failure exists; such a failure is still reported.

The named witnesses retain `failure:null`. Only CHECKPOINT_SCHEMA and CHECKPOINT_EVIDENCE create reader-assigned persistent checkpoint failures. The clarification preserves R11's independent reporting of a persistent checkpoint failure if one coexists with a certificate contradiction; it does not erase such a failure based on diagnostic precedence. No r3 answer object changes.

## 6. Empty DATA records list

Logged by sonnet-b item 1; witness scenario 77.

Old R19 sentence:

> Encodable violations, including unknown kinds, reach the reader.

New R19 sentences:

> Encodable violations, including unknown kinds, reach the reader. An explicitly empty DATA records list is encodable, not MALFORMED_FIXTURE: `"records":[]` produces a zero-byte payload and a 44-byte frame, which, if reached without an earlier framing fault or byte modification, is rejected at R05 step 7 with BLOCK_SCHEMA.

This distinguishes fixture encodability from accepted DATA framing. The positive-record requirement in R02/R05 remains unchanged. Scenario 77 retains BLOCK_SCHEMA at offset 658, with the accepted header and its existing stream verdict. No r3 answer object changes.

## 7. Semantic-fault checkpoint samples and the split latch

Logged by sonnet-b item 3; witness scenario 85.

Old R10 sentences:

> At every semantically valid checkpoint, permanently stop the split latch if a current missing-wake sample is unavailable or differs from its baseline. Also stop it when an accepted DATA frame contains a locally well-formed kind 73 with positive count.

New R10 sentences:

> At every semantically valid checkpoint, permanently stop the split latch if a current missing-wake sample is unavailable or differs from its baseline. Samples in a checkpoint with CHECKPOINT_SCHEMA or CHECKPOINT_EVIDENCE do not change the split latch. Also stop it when an accepted DATA frame contains a locally well-formed kind 73 with positive count.

Both kinds of semantic fault are outside the existing “semantically valid checkpoint” condition. The separate kind-73 DATA rule remains unchanged. Scenario 85 retains CHECKPOINT_EVIDENCE and a null split cursor. No r3 answer object changes.

## 8. Revision identification

Old CONTRACT.md sentence:

> Revision r3, draft for qualification. Refs #1007.

New CONTRACT.md sentence:

> Revision r4, draft for qualification. Refs #1007.

The existing authority sentence is retained:

> Revision r3 clarifies output representation under `tests/results/pure-mvp/u1d/ckpt/REVISION-R3-REQUEST.md`; all other r2 rules remain unchanged.

A new authority sentence follows it; there was no corresponding r4 sentence in r3:

> Revision r4 resolves the logged wording questions under `tests/results/pure-mvp/u1d/ckpt/REVISION-R4-REQUEST.md`; no rule, scenario or r3 answer object changes.

Old TASK.md sentence:

> Revision r2. Refs #1007.

New TASK.md sentence:

> Revision r4. Refs #1007.

Only TASK.md's revision label changes. Its reference to the r2 scenario set remains accurate because the scenario files remain unchanged. Revision identification changes no r3 answer object.

## Scope retained

Only CONTRACT.md and TASK.md change, and this REVISION-r4.md is added. All other r3 files remain unchanged.

No rule, scenario, expected value, tolerance, property, mutant or claim status changes. The ten owner-approved boundary scenarios remain verbatim. Container version 1.1, checkpoint payload version 2, S r3, writer predicates, certificate precedence, record membership, failure transitions, split behavior and persistence requirements remain unchanged.

This work consists of repository reading and text authoring only. No repository files were edited and no builds, SSH operations, gates or scenario evaluations were run.
