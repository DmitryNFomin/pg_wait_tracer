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

## Revision r3 witnesses

Each row below is an additional required mutant. The witness is the complete scenario with that numeric prefix. Where a row names alternative faults, each alternative is a separate required variant of that mutant; the same witness must catch each variant. These are specifications for future mutation runs, not passing claims.

| Id | Deliberate fault | Intended witness |
|---|---|---|
| M49 | Classify non-integer ftrace text only as SETTING_UNSAFE. | 36 |
| M50 | Accept an empty ftrace value as a syntactically valid setting. | 37 |
| M51 | Require 128 or 256 on every kind 22. | 38 |
| M52 | Treat kind-2 flag 16 only as FIELD_COMBINATION. | 39 |
| M53 | Treat kind-41 flag 16 only as FIELD_COMBINATION. | 40 |
| M54 | Special-case only flag 16 as reserved on kind 2. | 41 |
| M55 | Classify flag 8 on kind 41 as FIRST_FLAG. | 42 |
| M56 | Reject hooks 3/5/6, legal injection, natural eligible failure, retained syscall, or hook-6 unequal addresses. | 43 |
| M57 | Accept hook 1 stage 4. | 44 |
| M58 | Allow bit 18 on injected hook 5 stage 4. | 45 |
| M59 | Allow the end-store bit without injection. | 46 |
| M60 | Ignore the reserved val-bit mask. | 47 |
| M61 | Allow a nonnegative helper result. | 48 |
| M62 | Accept ownership state 3. | 49 |
| M63 | Accept an unlisted retained syscall. | 50 |
| M64 | Skip the hook-specific syscall constraint. | 51 |
| M65 | Allow an ordinal on hook 3. | 52 |
| M66 | Omit the word-read address relation. | 53 |
| M67 | Allow ordinal zero with bit 19 clear. | 54 |
| M68 | Allow another negative errno for injection. | 55 |
| M69 | Allow injection and task-birth interpretation together. | 56 |
| M70 | Reject exit/stop extents or pointer state 0/2, or convert the pointer birth token. | 57 |
| M71 | Allow kind-61 reason 4. | 58 |
| M72 | Ignore kind-61 slp1. | 59 |
| M73 | Allow kind-68 reason 4. | 60 |
| M74 | Allow unequal recovery snapshot endpoints. | 61 |
| M75 | Allow accounting on a stop address extent. | 62 |
| M76 | Accept pointer state 3. | 63 |
| M77 | Ignore pointer-witness sleep fields. | 64 |
| M78 | Accept zero deltas as locally well formed. | 65 |
| M79 | Reject unsigned wrap as a field error. | 66 |
| M80 | Ignore the skip-delta equality. | 67 |
| M81 | Accept an unterminated program name. | 68 |
| M82 | Accept arbitrary kind-70 text. | 69 |
| M83 | Accept positive counts in reserved thread slots. | 70 |
| M84 | Accept an unlisted thread producer. | 71 |
| M85 | Retain arbitrary settings categories. | 72 |
| M86 | Deduplicate identical opt-in records. | 73 |
| M87 | Allow pid zero on process records. | 74 |
| M88 | Treat seq zero as an unsequenced ordinary record. | 75 |
| M89 | Accept sequence numbers on diagnostics. | 76 |
| M90 | Accept process ids on run records. | 77 |
| M91 | Accept sequence values on run records. | 78 |
| M92 | Ignore the required ordinary mode bit. | 79 |
| M93 | Ignore point pre equality. | 80 |
| M94 | Ignore point sleep equality. | 81 |
| M95 | Allow distinct marker stamps. | 82 |
| M96 | Retain arbitrary retry/timeout words. | 83 |
| M97 | Accept exit state 3. | 84 |
| M98 | Allow a zero span start. | 85 |
| M99 | Allow reversed span endpoints. | 86 |
| M100 | Accept zero as a known epoll word. | 87 |
| M101 | Accept a non-I/O file word. | 88 |
| M102 | Allow both word-quality flags. | 89 |
| M103 | Allow a stop span without the end-unobserved flag. | 90 |
| M104 | Allow a stop span without the coverage-boundary flag. | 91 |
| M105 | Allow kind 66 without flag 32. | 92 |
| M106 | Ignore the unresolved caller-match word class. | 93 |
| M107 | Allow nonzero kind-62 words. | 94 |
| M108 | Accept an I/O word on kind 63. | 95 |
| M109 | Accept arbitrary missing-entry syscall numbers. | 96 |
| M110 | Classify seq-2 refusal only as admission refusal. | 97 |
| M111 | Accept an unlisted refusal reason. | 98 |
| M112 | Ignore unused refusal fields. | 99 |
| M113 | Accept witness accounting. | 100 |
| M114 | Accept scheduler diagnostic words. | 101 |
| M115 | Allow unequal scheduler stamps. | 102 |
| M116 | Omit kind-53 stop-stamp equality. | 103 |
| M117 | Omit kind-54 stop-stamp equality. | 104 |
| M118 | Omit kind-61 stop-stamp equality. | 105 |
| M119 | Omit kind-68 stop-stamp equality. | 106 |
| M120 | Omit kind-61 exit-stamp equality. | 107 |
| M121 | Omit kind-68 exit-stamp equality. | 108 |
| M122 | Ignore thread-counter stop equality. | 109 |
| M123 | Ignore pending stop equality. | 110 |
| M124 | Accept unused run payload values. | 111 |
| M125 | Ignore terminal time equality. | 112 |
| M126 | Ignore terminal completion ordering. | 113 |
| M127 | Accept arbitrary nonzero native result codes. | 114 |
| M128 | Ignore the result/failed-flag relationship. | 115 |
| M129 | Ignore terminal write-error evidence. | 116 |
| M130 | Treat UNKNOWN close as OK. | 117 |
| M131 | Use a global chunk cursor, forbid repeated completed messages, compare uname settings, or require both phases. | 118 |
| M132 | Accept an orphan continuation. | 119 |
| M133 | Allow a skipped text offset. | 120 |
| M134 | Discard an unfinished prefix on offset zero. | 121 |
| M135 | Implicitly terminate the final full chunk. | 122 |
| M136 | Ignore nonzero trailing text padding. | 123 |
| M137 | Accept both phase bits together. | 124 |
| M138 | Treat unreadable ftrace -1 as informational. | 125 |
| M139 | Apply only safety checks to ftrace, or choose unsafe before changed. | 126 |
| M140 | Compare only start against stop. | 127 |
| M141 | Check opt-in placement only against sequenced records. | 128 |
| M142 | Ignore opt-in placement relative to kind 79. | 129 |
| M143 | Accept a stop-phase opt-in. | 130 |
| M144 | Accept other requested nice values. | 131 |
| M145 | Use <= for lifetime boundaries, global exit stamps, physical tie ordering for sequences, address ordering for witnesses, or invent diagnostic sequence 1. | 132 |
| M146 | Allow a nonfinal exit sequence. | 133 |
| M147 | Assign spans by end to move a crossing span into a successor, or omit the span/exit bound. | 134 |
| M148 | Use span starts for regression checks. | 135 |
| M149 | Classify the missing first flag as FIELD_COMBINATION. | 136 |
| M150 | Compare against a fabricated zero terminal stamp. | 137 |
| M151 | Ignore high reserved payload bits. | 138 |
| M152 | Allow epoll syscall on a file hook. | 139 |
| M153 | Check address equality but permit zero. | 140 |
| M154 | Treat flag 16 as optional on pointer witnesses. | 141 |
| M155 | Recognise disabled-rule kinds 51/52. | 142 |
| M156 | Recognise the removed switch-record family. | 143 |
| M157 | Accept process-style timestamps on settings. | 144 |
| M158 | Accept arbitrary invalidation categories. | 145 |
| M159 | Preserve arbitrary pending payload. | 146 |
| M160 | Require observations, settings or positive coverage before accepting terminal success. | 147 |
| M161 | Select unknown kind before malformed input. | 148 |
| M162 | Select reserved flag before unknown kind. | 149 |
| M163 | Select local field errors before reserved flags. | 150 |
| M164 | Select unfinished before local grammar errors. | 151 |
| M165 | Select writer status before duplicate terminals. | 152 |
| M166 | Select writer status before terminal position. | 153 |
| M167 | Select close failure before unavailable count. | 154 |
| M168 | Select write errors before close failure. | 155 |
| M169 | Select run-invalid message before write errors. | 156 |
| M170 | Select skip before refusal. | 157 |
| M171 | Select changed settings before skip. | 158 |
| M172 | Select failed terminal before unsafe setting. | 159 |
| M173 | Select lifetime ambiguity before terminal failure. | 160 |
| M174 | Select another pid's structure error before ambiguity. | 161 |
| M175 | Select sequence duplication before lifetime structure. | 162 |
| M176 | Select regression before duplication. | 163 |
| M177 | Select a gap before regression. | 164 |
| M178 | Select first-flag failure before a sequence gap. | 165 |
| M179 | Allow caller-match on stop file records. | 166 |
| M180 | Accept exit-read on kind 62. | 167 |
| M181 | Accept retained quality flags on kind 63. | 168 |
| M182 | Accept exit-read on unresolved records. | 169 |
| M183 | Admit retry hook/stage 7/2. | 170 |
| M184 | Accept a repeated continuation offset. | 171 |
| M185 | Merge start/stop chunk assembly state. | 172 |
| M186 | Reject the second complete invalidation message as a field error. | 173 |
| M187 | Numerically normalise ftrace before safety comparison. | 174 |
| M188 | Select unknown writer status before missing terminal. | 175 |
| M189 | Bind stop equality to the first of multiple terminals. | 176 |
| M190 | Treat only native result 1 as failure. | 177 |
| M191 | Check the first flag only for the pid's initial lifetime. | 178 |
