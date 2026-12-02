# Revision r3

Refs #1007.

This revision follows `tests/results/pure-mvp/u1d/ckpt/REVISION-R3-REQUEST.md` and the reference-reader author's `reference-r2-AMBIGUITY-REPORT.md`. It changes only the specification of result representation.

## Record-list decision

Reading A is selected: `cut.process_records` and `cut.run_records` contain integer global DATA-record ordinals in strictly increasing order. They do not contain decoded S record objects.

R13 already defines record membership, R12 uses record ordinals for witnesses, and R18 P04 preserves cut record ordinals under rebatching. None of those rules requires decoded objects in the result. R08 and R15 still inspect the underlying records for validation, and R15 still extracts their unchanged bytes; those operations do not require copying records into answer JSON.

R01 defines the term at its first use:

> A global record ordinal is the zero-based index of a DATA record in physical concatenation order across all DATA frames accepted under R05, counting every contained record regardless of kind or S validity and counting no records from torn or rejected frames.

The numbering includes both process and run records and does not restart at a DATA boundary, checkpoint or selected list. R05's framing stop still prevents any subsequent frame from being accepted.

R01 also makes the checkpoint numbering base explicit:

> Physical checkpoint ordinals are one-based counts of accepted CLEAN and FAILED frames, including semantically defective frames; the header, DATA, FINAL and rejected frames do not consume them.

R13 now states:

> Use R01's global record ordinals without renumbering either selected list.

> Return each list as a JSON array of integer global DATA-record ordinals in strictly increasing order, never decoded record objects. The record bytes remain unchanged in the file; the result refers to them by ordinal.

## Complete output-field sweep

R16's former definition bullets are replaced by a normative field table covering every result field, including fields whose existing representation was already settled. The sentences below are the deciding sentences in that table. They preserve the derivations in R05, R06 and R08–R15.

| Field touched | Deciding sentence now in R16 |
|---|---|
| `prefix` | Always an object with exactly `end`, `blocks`, `stop` and `error_offset`; never null. |
| `prefix.end` | A nonnegative integer giving the zero-based file byte offset immediately after accepted framing; zero without an accepted header. |
| `prefix.blocks` | A nonnegative integer count of all accepted frames, including DATA, CLEAN, FAILED, FINAL and semantically defective checkpoint frames, excluding the header and rejected frames; zero when no frame was accepted. |
| `prefix.stop` | A string equal to one of `EOF`, `HEADER_TRUNCATED`, `HEADER_MAGIC`, `HEADER_VERSION`, `HEADER_SCHEMA`, `HEADER_CRC`, `TRAILING_BYTES`, `BLOCK_TRUNCATED`, `BLOCK_LENGTH`, `BLOCK_CRC`, `BLOCK_SCHEMA`, `BLOCK_SEQUENCE`, `BLOCK_LINK`, `FINAL_SCHEMA` or `MALFORMED_FIXTURE`, selected by R05/R19; never a numeric code or null. |
| `prefix.error_offset` | Null at EOF; otherwise a nonnegative integer giving the zero-based file byte offset of the rejected unit's start, with TRAILING_BYTES using the accepted FINAL end and MALFORMED_FIXTURE using zero. |
| `last_clean` | Null when no usable checkpoint exists; otherwise an object with exactly `checkpoint`, `block`, `offset`, `end` and `W` identifying the last usable checkpoint. |
| `last_clean.checkpoint` | A positive integer giving the one-based physical checkpoint ordinal defined in R01. |
| `last_clean.block` | A positive integer giving the checkpoint frame's one-based sequence among all accepted frames, excluding the header; it is neither a zero-based fixture block index nor a checkpoint-only ordinal. |
| `last_clean.offset` | A nonnegative integer giving B as a zero-based file byte offset. |
| `last_clean.end` | A nonnegative integer giving E as an exclusive zero-based file byte offset immediately after the checkpoint frame's checksum. |
| `last_clean.W` | A positive integer giving the checkpoint's CLOCK_MONOTONIC stamp in nanoseconds in the descriptor's boot identity; never a string. |
| `split_checked_through` | A positive integer CLOCK_MONOTONIC nanosecond stamp equal to R10's greatest split-eligible W among surviving usable candidates, or null when none exists; never a checkpoint ordinal, object or string. |
| `certificate` | Always an object with exactly `status`, `reason`, `witness_record` and `invalidated_checkpoints`; never null. |
| `certificate.status` | A string equal to `CERTIFICATE_INVALID` if R12 found any reader fault, otherwise `CHECKED` if last_clean exists, otherwise `NOT_CHECKED`. |
| `certificate.reason` | Null when R12 found no reader fault; otherwise the string `CHECKPOINT_SCHEMA`, `CHECKPOINT_EVIDENCE`, `LATE_RECORD`, `ADDRESS_GAP` or `STREAM_PREFIX_INVALID` selected by R12's diagnostic precedence, never a numeric code or list. |
| `certificate.witness_record` | A nonnegative integer global record ordinal defined in R01 when the selected diagnostic is LATE_RECORD or ADDRESS_GAP; otherwise null, including schema, evidence, prefix-invalid and no-fault cases. |
| `certificate.invalidated_checkpoints` | An array of positive integer one-based physical checkpoint ordinals for exactly the CLEAN frames specified by R12, in strictly increasing order without duplicates; use `[]` when none are invalidated, never null. |
| `failure` | Null when R11 has no persistent checkpoint failure; otherwise an object with exactly `checkpoint`, `W_attempt`, `class` and `reasons` for the first such failure in physical attempt order. |
| `failure.checkpoint` | A positive integer giving the failing frame's one-based physical checkpoint ordinal defined in R01, including when its body is semantically defective. |
| `failure.W_attempt` | Null for CHECKPOINT_SCHEMA; otherwise a positive integer giving the failing attempt's schema-valid CLOCK_MONOTONIC W in nanoseconds, including CHECKPOINT_EVIDENCE. |
| `failure.class` | The string `PERSISTENT`, never its wire code or another class. |
| `failure.reasons` | A nonempty array of reason-name strings: writer reasons in ascending R09 wire-code order without duplicates, or the single reader-assigned string `CHECKPOINT_SCHEMA` or `CHECKPOINT_EVIDENCE`; never numeric codes, null or an empty array. |
| `not_completed` | Always an object with exactly `count`, `since` and `reason`; the empty streak is `{"count":0,"since":null,"reason":null}`, never null. |
| `not_completed.count` | A nonnegative integer count of R11's consecutive trailing semantically valid NOT_COMPLETED attempts; zero when that streak is empty. |
| `not_completed.since` | A positive integer CLOCK_MONOTONIC nanosecond W of the first attempt in the nonempty streak, or null exactly when count is zero; it is a stamp, not an elapsed duration or string. |
| `not_completed.reason` | The single R09 reason-name string having the lowest wire code in the latest attempt of the nonempty streak, or null exactly when count is zero; never a numeric code or array. |
| `cut` | Always an object with exactly `checkpoint`, `process_records` and `run_records`; never null. |
| `cut.checkpoint` | A positive integer equal to last_clean.checkpoint when a usable checkpoint exists, otherwise null; it is a one-based physical checkpoint ordinal, not a frame sequence, byte offset or object. |
| `cut.process_records` | An array of nonnegative integer global DATA-record ordinals defined in R01 for exactly R13's selected process records, in strictly increasing order without renumbering or decoded record objects; use `[]` when none are selected, including when no usable checkpoint exists, never null. |
| `cut.run_records` | An array of nonnegative integer global DATA-record ordinals defined in R01 for exactly R13's selected run records, in strictly increasing order without renumbering or decoded record objects; use `[]` when none are selected, including when no usable checkpoint exists, never null. |
| `disposition` | The string `FINAL_EVIDENCE_PRESENT` if FINAL was accepted, otherwise the string `NO_FINAL_EVIDENCE`. |
| `activity` | Always the string `UNKNOWN`. |
| `durability` | Always the string `UNOBSERVABLE`. |
| `stream` | Null until the header is accepted; thereafter an object with exactly `status` and `reason` reporting R15's unchanged S evaluation. |
| `stream.status` | The string `VALID` or `INVALID` returned by S under R15, never a numeric code or null. |
| `stream.reason` | Null when stream.status is VALID; otherwise the exact S refusal-name string selected by S, never a numeric code, array or decoded record object. |

The common representation sentences following the R16 table now state:

> All keys are mandatory whenever their containing object is present. Nullable objects use JSON null when absent, not an omitted key or an object filled with null members. No extra diagnostics or output defaults are allowed. JSON integers are exact, unquoted base-10 integer tokens, never booleans, fractional or exponent notation, or strings. Ignore object-key order and whitespace only; compare every array position and value.

Thus fixture block indices remain zero-based under R19, output frame sequences remain one-based, checkpoint ordinals remain one-based, and record ordinals remain zero-based. A certificate witness uses the same global record numbering as both cut lists. Output reasons are names even where fixtures accept numeric wire codes. Stamps remain exact integer nanoseconds.

## Scope retained

No field decision forces a scenario, claim, property or mutant change. All scenario files, CLAIMS.tsv, MUTANTS.md, OPEN-POINTS.md and REVISION-r2.md remain unchanged. No expected values are added or edited.

TASK.md remains unchanged: it describes the unchanged r2 scenario set and already requires exactly CONTRACT.md's R16 object, every mandatory key, exact integers, strings, nulls and array positions.

The container header remains version 1.1 and checkpoint payloads remain version 2. R03's wire table and R19's fixture encoding are unchanged. No writer predicate, checkpoint membership rule, failure transition, diagnostic precedence, split-latch behavior, stream verdict or persistence rule changes.

Within CONTRACT.md, changes are limited to revision/authority identification, R01's ordinal definitions, R13's result-list representation, and R16's explicit output field table and common JSON representation rules.

This was repository reading and text authoring only. No files were edited and no builds, SSH operations, gates, scenario evaluations or mutant executions were performed. No claim status is promoted.
