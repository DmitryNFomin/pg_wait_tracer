# Revision r2

This revision applies the twelve adopted edits and the lead's rulings from REVISION-REQUEST.md. It retains the frozen record layout, the single profile, the closed reason list and its priority order. Refs #1007.

## Applied edits

| Edit | Applied in | Change |
|---|---|---|
| 1 | CONTRACT.md section 8; CLAIMS.tsv C32; MUTANTS.md M48 | A lifetime is emitted only when at least one process record is assigned to it. Empty trailing lifetime entries are forbidden. Existing scenarios 01, 02, 22 and 23 exercise this projection rule. |
| 2 | CONTRACT.md section 8; scenarios 26 and 27; CLAIMS.tsv C25; MUTANTS.md M40/M41 | Replaced the interpretive ambiguity description with the exact two-condition test: equal same-pid exit stamps, or a non-exit sequenced record with sequence 1 at a same-pid exit stamp. Such streams are rejected, not interpreted. Removed the reference to OPEN-POINTS.md. |
| 3 | CONTRACT.md section 7, reason 22 | Replaced the inverted first-flag wording with the two explicit mismatches between flag 8 and sequence 1. |
| 4 | CONTRACT.md section 7, immediately after the table | Assigned terminal-stamp equality violations, category-4 count/placement violations and unlisted kind-71 categories to FIELD_COMBINATION; assigned section 8 item 6 exit-stamp relationship violations to LIFETIME_STRUCTURE. |
| 5 | CONTRACT.md section 5.1, kind 65; section 7; TASK.md | Classified missing flag 8 at sequence 1 as FIRST_FLAG and a sequence other than 1 as FIELD_COMBINATION. Preserved the existing rule that the earliest applicable reason wins when admission refusal or another fault also applies. |
| 6 | CONTRACT.md section 11; MUTANTS.md introductory harness requirements; TASK.md | Required the harness to serialise expanded records into the 64-byte layout and supply bytes only to the implementation. M01 therefore exercises actual process-id offset decoding. |
| 7 | Scenario 28; CLAIMS.tsv C22; MUTANTS.md M37 | Added scenario 01 with its second and third physical records exchanged. M37 now points to a case with reverse physical sequence delivery within one lifetime. |
| 8 | Scenarios 29–32; CLAIMS.tsv C26–C29; MUTANTS.md M42–M45 | Added the requested kind-20 flags-272/val-5 case, kind-66 flags-1072 exit-bound mismatch, unavailable writer write-error count, and boolean sequence input, with corresponding claims and mutants. |
| 9 | Scenario 33; CONTRACT.md section 11; CLAIMS.tsv C13/C30; MUTANTS.md M20/M46; TASK.md | Added the supplied four uint64 payload words, the all-zero chunk at offset 32, and a terminal with val 1 and flags 48. The text shorthand remains limited to 31 bytes; explicit chunks represent the longer message. |
| 10 | CONTRACT.md section 2; TASK.md | Replaced the validity statement with the adopted supplied-bytes-and-writer-inputs wording, including the prohibition on publishing a number from VALID alone. Immediately beside it, added the lead's sentence allowing a later "full recording" profile while making no such claim for this version. |
| 11 | CONTRACT.md sections 6.2 and 7; scenario 34; CLAIMS.tsv C31; MUTANTS.md M47 | Removed "production" from the preemption-model restriction and its reason-table description. Retained SETTING_UNSAFE at priority 15 and added model "full" in both phases, as ruled by the lead. |
| 12 | CONTRACT.md section 6.3; scenario 20 | Replaced the opt-in payload with exactly `nice=-10;optin=1`, with no error name. |

## Consequential changes

- Sections 7 and TASK.md explicitly distinguish an individual fault's reason classification from the final priority selection. This keeps edit 5 consistent with the unchanged priority of ADMISSION_REFUSED.
- Sections 11, TASK.md and MUTANTS.md specify the fixture input-adapter boundary needed to combine edits 6 and 8. A JSON boolean has no distinct integer wire encoding; it must be rejected before serialisation. M45 targets that adapter, while the byte decoder still receives bytes only. No new wire representation or validator status is introduced.
- Section 11 explicitly states that multi-chunk messages use raw payload fields, keeping edit 9 consistent with the unchanged `text` shorthand.
- Section 6.3 reduces reader enforcement wording to one sentence and points to U5, following the challenge's scope finding.
- Scenario 35 and the C21/M35 references address the challenge's finding that the original M35 witness had no preceding known word. The added scenario supplies that word without changing scenario 23 or the raw-projection rule.
- C32/M48 make the empty-lifetime clarification observable using existing scenarios.
- MUTANTS.md adds a closed-reason witness map. It asserts no passing status and supplies no independent expected-answer files.
- TASK.md carries all revised authoring instructions and excludes REVISION-r2.md from the answer-writers' inputs.
- OPEN-POINTS.md is replaced by the decided points below.

## Edits not applied as written

None. The lead-selected alternatives for edits 11 and 12 are applied. The pre-serialisation handling described above makes the boolean fixture compatible with the bytes-only decoder requirement; it does not encode the boolean as an integer.

## Decided points

- **Equal-stamp process-id reuse:** fail closed using section 8's mechanical test. A stream satisfying either ambiguity condition is rejected, not interpreted; this version claims no support for a successor starting on its predecessor's exit stamp.
- **Validity boundary:** validate the supplied stream and the two writer inputs only. Optional metadata remains optional. A later version may add a "full recording" profile; this version makes no such claim.
- **Unsafe model:** retain SETTING_UNSAFE and test `full` in both phases.
- **Nice opt-in:** use exactly `nice=-10;optin=1`, with no error name.
