# Required mutants

These are deliberately broken validator or normaliser implementations, plus the explicitly identified fixture input-adapter mutant. A mutant is caught only if it builds, reaches the indicated case and fails the intended output assertion. A crash, unrelated failure or rejected fixture does not establish detection.

Compare the entire output object, including raw projections and the single invalid reason. Do not compare only `status`.

The harness serialises successfully expanded records into the 64-byte little-endian layout and passes bytes, together with the two writer inputs, to the implementation. Named fields must not bypass byte decoding. Malformed logical fixtures are handled at the input-adapter boundary specified in CONTRACT.md section 11; M45 targets that boundary explicitly.

| Id | Deliberate fault | Intended witness |
|---|---|---|
| M01_PID_OFFSET | Decode process id from offset 52 instead of 48 | 01 |
| M02_U64_TRUNCATION | Truncate `pre0` to uint32 | 23's encoded negative errno |
| M03_PID_ONLY | Combine every record for one pid into one lifetime | 01 |
| M04_APPEND_LIFETIME | Assign lifetimes from physical exit arrival | 02 |
| M05_RENUMBER_GAPS | Replace received sequence values by consecutive values | 03 |
| M06_DEDUP_SEQUENCE | Silently remove an identical duplicated sequenced record | 04 |
| M07_IGNORE_FIRST | Accept sequence 1 without flag 8 | 05 |
| M08_ALLOW_LATER_FIRST | Permit flag 8 after sequence 1 | 06 |
| M09_REJECT_FIRST_STOP | Reject a lifetime beginning with kind 53 | 07 |
| M10_SYNTHESIZE_STOP_EXIT | Supply an exit stamp or kind-50 observation at the coverage stop | 07 |
| M11_PENDING_IS_TERMINAL | Treat kind 79 as sufficient completion | 08 |
| M12_IGNORE_TERMINAL_POSITION | Accept records after a single terminal | 09 |
| M13_DEDUP_TERMINALS | Remove identical terminal duplicates before counting them | 10 |
| M14_IGNORE_TERMINAL_RESULT | Accept a terminal with nonzero `val` | 11 |
| M15_IGNORE_CLOSE | Trust terminal success despite external close failure | 12 |
| M16_IGNORE_FINAL_WRITE_ERRORS | Check only terminal `pre0`, ignoring the final external count | 25 |
| M17_ACCEPT_KIND81 | Recognise the abandoned identity kind 81 | 13 |
| M18_GLOBAL_FLAG_MASK | Accept any flag defined anywhere on every process kind | 14 |
| M19_ACCEPT_HIGH_FLAGS | Interpret bits 12–15 as syscall identity | 15 |
| M20_IGNORE_RUN_INVALID | Ignore kind 72 and choose the later refusal/terminal reason | 16/33 |
| M21_SALVAGE_REFUSAL | Ignore kind 65 when the terminal says success | 17 |
| M22_IGNORE_PROGRAM_SKIP | Treat kind 69 as nonfatal information | 18 |
| M23_CHECK_SETTINGS_IN_ISOLATION | Check allowed endpoint values but not their equality | 19 |
| M24_DROP_NICE_OPT_IN | Drop category 4 or leave `nice_opt_in=false` | 20 |
| M25_UNKNOWN_SKIP_IS_ZERO | Replace kind 70 with a fabricated zero skip count | 20 |
| M26_WAKE_COUNT_FATAL | Reject positive kind 73 in this raw-observation contract | 20 |
| M27_THREAD_AS_PROCESS | Feed kind 77 into lifetime/sequence handling | 21 |
| M28_DROP_RESERVED_THREAD_SLOTS | Omit ids 13–15 because their counts are zero | 21 |
| M29_REQUIRE_WAKE_FLAG_EVERYWHERE | Require flag 16 on kinds 2/40/41/42 | 22 |
| M30_DROP_TEST_KINDS | Filter test-only kinds out of the projection | 22 |
| M31_DEDUP_WITNESSES | Merge distinct identical kind-2 observations | 22 |
| M32_ADDRESS_AS_TIME | Sort a store observation using `end`, or replace its address by `ts` | 01/23 |
| M33_STRIP_QUALITY_FLAGS | Remove flags 128/256/512/1024/2048 from projected observations | 07/23 |
| M34_ADD_EXIT_READ_TO_NONWAIT | Add flag 128 to kinds 62/63 | 23 |
| M35_REPLACE_UNKNOWN_WORD | Replace a flag-256 placeholder with a preceding known word | 35 |
| M36_SORT_AWAY_REGRESSION | Sort solely by sequence and omit the stamp-order check | 24 |
| M37_PHYSICAL_SEQUENCE_ORDER | Treat physical delivery order as process sequence order | 28 |
| M38_PARTIAL_SALVAGE | Return usable lifetimes beside an invalid result | 03/08/17 |
| M39_INVENT_CONTINUITY_FACT | Add a fact asserting continuous tracing because endpoint settings match | 20 |
| M40_IGNORE_EQUAL_EXIT_STAMPS | Omit ambiguity condition (a), letting equal exit stamps proceed to ordinary lifetime or sequence checks | 26 |
| M41_SPLIT_EQUAL_STAMP_SUCCESSOR | Use a non-exit sequence reset at the predecessor's exit stamp to create a successor lifetime instead of rejecting ambiguity | 27 |
| M42_ACCEPT_NONZERO_UNKNOWN_WORD | Permit kind 20 with flag 256 and a nonzero `val` | 29 |
| M43_IGNORE_TERMINATION_BOUND | For kind 66 with flag 1024, accept `end` before the lifetime exit instead of requiring exact equality | 30 |
| M44_UNKNOWN_WRITE_ERRORS_AS_ZERO | Replace a null final write-error count with zero | 31 |
| M45_COERCE_BOOLEAN_SEQUENCE | In the fixture input adapter, accept JSON `true` as integer 1 and serialise it instead of returning `MALFORMED_INPUT` | 32 |
| M46_REJECT_ZERO_TERMINATING_CHUNK | Reject the all-zero chunk at offset 32 after a full non-NUL chunk, selecting `FIELD_COMBINATION` instead of assembling the run-invalid message | 33 |
| M47_ALLOW_UNSAFE_EQUAL_MODEL | Accept a preemption model outside `none`/`voluntary` whenever its start and stop values match | 34 |
| M48_EMIT_EMPTY_TRAILING_LIFETIME | Append a lifetime with empty observations after the final exit even when no process record is assigned to it | 01/02/22/23 |

M45 must execute the mutated adapter and compare its complete returned result with the independently frozen answer. A generic JSON parser accepting the fixture is not itself a failure: JSON permits booleans, while the contract's integer fields do not. This mutant makes no claim that a byte decoder can distinguish a coerced boolean from the integer 1.

## Closed-reason coverage

This is a witness map, not a passing-status ledger or an expected-answer bundle.

| Reason | Scenario witness | Required mutant |
|---|---|---|
| `MALFORMED_INPUT` | 32 | M45 |
| `UNKNOWN_KIND` | 13 | M17 |
| `RESERVED_FLAG` | 14/15 | M18/M19 |
| `FIELD_COMBINATION` | 29 | M42 |
| `UNFINISHED` | 08 | M11 |
| `TERMINAL_DUPLICATE` | 10 | M13 |
| `TERMINAL_NOT_LAST` | 09 | M12 |
| `WRITER_STATUS_UNKNOWN` | 31 | M44 |
| `WRITER_CLOSE_FAILED` | 12 | M15 |
| `WRITE_ERROR` | 25 | M16 |
| `RUN_INVALID_RECORD` | 16/33 | M20/M46 |
| `ADMISSION_REFUSED` | 17 | M21 |
| `PROGRAM_SKIPPED` | 18 | M22 |
| `SETTINGS_CHANGED` | 19 | M23 |
| `SETTING_UNSAFE` | 34 | M47 |
| `TERMINAL_FAILED` | 11 | M14 |
| `LIFETIME_AMBIGUOUS` | 26/27 | M40/M41 |
| `LIFETIME_STRUCTURE` | 30 | M43 |
| `SEQUENCE_DUPLICATE` | 04 | M06 |
| `SEQUENCE_REGRESSION` | 24 | M36 |
| `SEQUENCE_GAP` | 03 | M05 |
| `FIRST_FLAG` | 05/06 | M07/M08 |

The same-number double-loss limit cannot be tested by asking a byte-only validator to distinguish two worlds that produce the same bytes. It is a documented limit, not a detection claim.

The off/on-between-reads limit likewise forbids an inference of continuous delivery. M39 tests that the normaliser does not publish an invented fact; it does not demonstrate detection of the operator action.

The cases are a first increment, not exhaustive producer qualification. No platform, performance, physical timing, full recorder state-machine or persistence claim is attached to these mutants.
