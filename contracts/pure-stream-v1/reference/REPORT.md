01-two-lifetimes: VALID; 02-reuse-delayed-exit: VALID
03-sequence-gap: INVALID SEQUENCE_GAP; 04-sequence-duplicate: INVALID SEQUENCE_DUPLICATE
05-first-flag-missing: INVALID FIRST_FLAG; 06-first-flag-misplaced: INVALID FIRST_FLAG
07-only-stop-observation: VALID; 08-terminal-missing: INVALID UNFINISHED
09-terminal-not-last: INVALID TERMINAL_NOT_LAST; 10-terminal-duplicated: INVALID TERMINAL_DUPLICATE
11-terminal-nonzero: INVALID TERMINAL_FAILED; 12-writer-close-failure: INVALID WRITER_CLOSE_FAILED
13-unknown-kind: INVALID UNKNOWN_KIND; 14-kind-scoped-reserved-flag: INVALID RESERVED_FLAG
15-high-flag-bit: INVALID RESERVED_FLAG; 16-refusal-and-failed-run: INVALID RUN_INVALID_RECORD
17-refusal-and-success-terminal: INVALID ADMISSION_REFUSED; 18-positive-skip-counter: INVALID PROGRAM_SKIPPED
19-settings-changed: INVALID SETTINGS_CHANGED; 20-nice-opt-in-and-diagnostics: VALID
21-thread-counters: VALID; 22-test-only-kinds: VALID
23-raw-field-roles: VALID; 24-sequence-regression: INVALID SEQUENCE_REGRESSION
25-post-terminal-write-error: INVALID WRITE_ERROR; 26-equal-exit-stamps: INVALID LIFETIME_AMBIGUOUS
27-first-on-exit-stamp: INVALID LIFETIME_AMBIGUOUS; 28-reordered-within-lifetime: VALID
29-unknown-word-nonzero: INVALID FIELD_COMBINATION; 30-termination-bound-mismatch: INVALID LIFETIME_STRUCTURE
31-writer-status-unknown: INVALID WRITER_STATUS_UNKNOWN; 32-malformed-sequence-boolean: INVALID MALFORMED_INPUT
33-exact-chunk-invalid-text: INVALID RUN_INVALID_RECORD; 34-unsafe-preemption: INVALID SETTING_UNSAFE
35-known-before-unknown-word: VALID
Contract ambiguities judged: none. Section 7 dependency rules govern absent terminals and exit stamps.
Checked all 34 serializable fixtures through the byte decoder and raw-stream CLI; the malformed fixture is rejected before decoding. Boundary checks cover framing, widths, flags, text, priority and lifetimes.
