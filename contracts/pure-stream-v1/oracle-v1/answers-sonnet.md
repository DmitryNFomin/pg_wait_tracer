# answers (r2, sonnet author)

## 01-two-lifetimes

```json
{"status":"VALID","lifetimes":[{"pid":7,"lifetime_index":0,"exit_stamp":20,"observations":[{"ts":10,"end":4096,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":1,"seq":1,"kind":1,"flags":24},{"ts":11,"end":4100,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":2,"kind":1,"flags":16},{"ts":12,"end":18,"pre0":0,"pre1":2,"slp0":0,"slp1":3,"pid":7,"val":2,"seq":3,"kind":20,"flags":16},{"ts":20,"end":20,"pre0":2,"pre1":2,"slp0":3,"slp1":3,"pid":7,"val":0,"seq":4,"kind":50,"flags":16}]},{"pid":7,"lifetime_index":1,"exit_stamp":40,"observations":[{"ts":30,"end":30,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":3,"seq":1,"kind":32,"flags":24},{"ts":40,"end":40,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":2,"kind":50,"flags":16}]}],"run":{"writer_close_status":"OK","writer_write_errors":0,"nice_opt_in":false,"test_only_kinds_present":false,"records":[{"ts":50,"end":50,"pre0":0,"pre1":60,"slp0":0,"slp1":0,"pid":0,"val":0,"seq":0,"kind":78,"flags":16}]}}
```

Exits 20 and 40 split pid 7; records ts<=20 are lifetime 0, ts 30/40 lifetime 1 (exit at ts 40 belongs to the ending lifetime). Kind 20 sorts by end=18.
Ordering by (observation stamp, seq); run.records keeps physical order (terminal only).

## 02-reuse-delayed-exit

```json
{"status":"VALID","lifetimes":[{"pid":7,"lifetime_index":0,"exit_stamp":20,"observations":[{"ts":10,"end":10,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":1,"kind":30,"flags":24},{"ts":20,"end":20,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":2,"kind":50,"flags":16}]},{"pid":7,"lifetime_index":1,"exit_stamp":40,"observations":[{"ts":30,"end":30,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":9,"seq":1,"kind":32,"flags":24},{"ts":40,"end":40,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":2,"kind":50,"flags":16}]}],"run":{"writer_close_status":"OK","writer_write_errors":0,"nice_opt_in":false,"test_only_kinds_present":false,"records":[{"ts":50,"end":50,"pre0":0,"pre1":60,"slp0":0,"slp1":0,"pid":0,"val":0,"seq":0,"kind":78,"flags":16}]}}
```

Exit 20 delivered after successor record ts 30: lifetime index = exits strictly less than ts, so ts 10 and exit 20 -> lifetime 0; ts 30 and exit 40 -> lifetime 1.
No equal-stamp ambiguity (seq-1 stamps 10, 30 differ from exits 20, 40).

## 03-sequence-gap

```json
{"status":"INVALID","reason":"SEQUENCE_GAP"}
```

Positive sequences are 1,3 (no duplicate, no regression); not 1..N so SEQUENCE_GAP.

## 04-sequence-duplicate

```json
{"status":"INVALID","reason":"SEQUENCE_DUPLICATE"}
```

Two records carry seq 2 in the lifetime; duplicate (priority 19) precedes the gap check.

## 05-first-flag-missing

```json
{"status":"INVALID","reason":"FIRST_FLAG"}
```

seq=1 without flag 8; first-flag fault, flags 16 are otherwise legal. FIRST_FLAG.

## 06-first-flag-misplaced

```json
{"status":"INVALID","reason":"FIRST_FLAG"}
```

seq=2 carries flag 8 while seq 1 also has it; flag 8 present iff seq 1 is violated. FIRST_FLAG.

## 07-only-stop-observation

```json
{"status":"VALID","lifetimes":[{"pid":7,"lifetime_index":0,"exit_stamp":null,"observations":[{"ts":10,"end":30,"pre0":0,"pre1":2,"slp0":0,"slp1":5,"pid":7,"val":1,"seq":1,"kind":53,"flags":2104}]}],"run":{"writer_close_status":"OK","writer_write_errors":0,"nice_opt_in":false,"test_only_kinds_present":false,"records":[{"ts":30,"end":30,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":0,"seq":0,"kind":79,"flags":16},{"ts":30,"end":30,"pre0":0,"pre1":40,"slp0":0,"slp1":0,"pid":0,"val":0,"seq":0,"kind":78,"flags":16}]}}
```

Kind 53 (flags 2104 = 2048+32+16+8) end=30 equals terminal ts 30; kind 79 ts 30 equals terminal ts. Lifetime has no kind 50, so exit_stamp null; observation stamp is end=30.
run.records: 79 then 78 in physical order.

## 08-terminal-missing

```json
{"status":"INVALID","reason":"UNFINISHED"}
```

No kind 78 present and no earlier fault: UNFINISHED.

## 09-terminal-not-last

```json
{"status":"INVALID","reason":"TERMINAL_NOT_LAST"}
```

Single kind 78 followed by kind 73: TERMINAL_NOT_LAST.

## 10-terminal-duplicated

```json
{"status":"INVALID","reason":"TERMINAL_DUPLICATE"}
```

Two kind-78 records: TERMINAL_DUPLICATE (priority 6).

## 11-terminal-nonzero

```json
{"status":"INVALID","reason":"TERMINAL_FAILED"}
```

Terminal val=1 flags 48 (valid failed terminal); no earlier reason applies. TERMINAL_FAILED.

## 12-writer-close-failure

```json
{"status":"INVALID","reason":"WRITER_CLOSE_FAILED"}
```

writer_close_status ERROR: WRITER_CLOSE_FAILED (status/count are known, so priority 8 does not apply).

## 13-unknown-kind

```json
{"status":"INVALID","reason":"UNKNOWN_KIND"}
```

Kind 81 is outside the grammar; UNKNOWN_KIND (priority 2).

## 14-kind-scoped-reserved-flag

```json
{"status":"INVALID","reason":"RESERVED_FLAG"}
```

Flag 2 is outside kind 30's mask (BASE+8): RESERVED_FLAG.

## 15-high-flag-bit

```json
{"status":"INVALID","reason":"RESERVED_FLAG"}
```

Flag bit 12 (4096) set: RESERVED_FLAG.

## 16-refusal-and-failed-run

```json
{"status":"INVALID","reason":"RUN_INVALID_RECORD"}
```

Kind 72 (priority 11) outranks kind 65 (12) and failed terminal (16). The kind-65/72/78 records are locally well formed.

## 17-refusal-and-success-terminal

```json
{"status":"INVALID","reason":"ADMISSION_REFUSED"}
```

Kind 65 seq=1 flags 24 val 2 is well formed; ADMISSION_REFUSED despite the success terminal.

## 18-positive-skip-counter

```json
{"status":"INVALID","reason":"PROGRAM_SKIPPED"}
```

Kind 69 end=2=(6-4), slp0=0x66 ('f'), flags 16: valid skip record, run invalid: PROGRAM_SKIPPED.

## 19-settings-changed

```json
{"status":"INVALID","reason":"SETTINGS_CHANGED"}
```

Category 3 is 'none' at start and 'voluntary' at stop, both safe, so not unsafe; difference is SETTINGS_CHANGED (kind 79 ts 20 equals terminal ts).

## 20-nice-opt-in-and-diagnostics

```json
{"status":"VALID","lifetimes":[{"pid":7,"lifetime_index":0,"exit_stamp":null,"observations":[{"ts":10,"end":10,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":1,"kind":30,"flags":24}]}],"run":{"writer_close_status":"OK","writer_write_errors":0,"nice_opt_in":true,"test_only_kinds_present":false,"records":[{"ts":0,"end":0,"pre0":3472606529396631918,"pre1":3548113480641965883,"slp0":0,"slp1":0,"pid":0,"val":4,"seq":0,"kind":71,"flags":17},{"ts":0,"end":0,"pre0":49,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":1,"seq":0,"kind":71,"flags":17},{"ts":0,"end":0,"pre0":8243112480108406132,"pre1":7103854,"slp0":0,"slp1":0,"pid":0,"val":2,"seq":0,"kind":71,"flags":17},{"ts":0,"end":0,"pre0":1701736302,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":3,"seq":0,"kind":71,"flags":17},{"ts":20,"end":20,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":0,"seq":0,"kind":79,"flags":16},{"ts":0,"end":0,"pre0":49,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":1,"seq":0,"kind":71,"flags":18},{"ts":0,"end":0,"pre0":8243112480108406132,"pre1":7103854,"slp0":0,"slp1":0,"pid":0,"val":2,"seq":0,"kind":71,"flags":18},{"ts":0,"end":0,"pre0":1701736302,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":3,"seq":0,"kind":71,"flags":18},{"ts":0,"end":0,"pre0":8462091215828511603,"pre1":7020677651335836782,"slp0":7308324465885667702,"slp1":0,"pid":0,"val":0,"seq":0,"kind":70,"flags":16},{"ts":0,"end":3,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":0,"seq":0,"kind":73,"flags":16},{"ts":20,"end":20,"pre0":0,"pre1":30,"slp0":0,"slp1":0,"pid":0,"val":0,"seq":0,"kind":78,"flags":16}]}}
```

Valid category-4 record precedes the process record and kind 79; settings equal and safe; kinds 70/73 are retained facts. nice_opt_in true.
Pid 7 lifetime 0 has no exit so exit_stamp null. Texts packed little-endian into pre0..slp1.

## 21-thread-counters

```json
{"status":"VALID","lifetimes":[{"pid":7,"lifetime_index":0,"exit_stamp":null,"observations":[{"ts":10,"end":10,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":1,"kind":30,"flags":24}]}],"run":{"writer_close_status":"OK","writer_write_errors":0,"nice_opt_in":false,"test_only_kinds_present":false,"records":[{"ts":20,"end":5,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":0,"seq":0,"kind":77,"flags":16},{"ts":20,"end":4,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":1,"seq":0,"kind":77,"flags":16},{"ts":20,"end":0,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":2,"seq":0,"kind":77,"flags":16},{"ts":20,"end":0,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":3,"seq":0,"kind":77,"flags":16},{"ts":20,"end":0,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":4,"seq":0,"kind":77,"flags":16},{"ts":20,"end":0,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":5,"seq":0,"kind":77,"flags":16},{"ts":20,"end":0,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":6,"seq":0,"kind":77,"flags":16},{"ts":20,"end":0,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":7,"seq":0,"kind":77,"flags":16},{"ts":20,"end":0,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":8,"seq":0,"kind":77,"flags":16},{"ts":20,"end":0,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":9,"seq":0,"kind":77,"flags":16},{"ts":20,"end":0,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":10,"seq":0,"kind":77,"flags":16},{"ts":20,"end":0,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":11,"seq":0,"kind":77,"flags":16},{"ts":20,"end":2,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":12,"seq":0,"kind":77,"flags":16},{"ts":20,"end":0,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":13,"seq":0,"kind":77,"flags":16},{"ts":20,"end":0,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":14,"seq":0,"kind":77,"flags":16},{"ts":20,"end":0,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":0,"val":15,"seq":0,"kind":77,"flags":16},{"ts":20,"end":20,"pre0":0,"pre1":30,"slp0":0,"slp1":0,"pid":0,"val":0,"seq":0,"kind":78,"flags":16}]}}
```

All kind 77 ts 20 equal terminal ts; ids 13-15 have count zero; counts do not affect validity. Records retained in physical order.

## 22-test-only-kinds

```json
{"status":"VALID","lifetimes":[{"pid":7,"lifetime_index":0,"exit_stamp":20,"observations":[{"ts":10,"end":10,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":1,"kind":30,"flags":24},{"ts":11,"end":8192,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":5,"seq":0,"kind":2,"flags":0},{"ts":11,"end":8192,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":5,"seq":0,"kind":2,"flags":0},{"ts":12,"end":12,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":0,"kind":40,"flags":1},{"ts":13,"end":13,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":0,"kind":41,"flags":0},{"ts":14,"end":14,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":0,"kind":40,"flags":0},{"ts":15,"end":15,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":0,"kind":42,"flags":0},{"ts":16,"end":16,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":0,"kind":41,"flags":0},{"ts":17,"end":4096,"pre0":4096,"pre1":123,"slp0":0,"slp1":0,"pid":7,"val":1,"seq":0,"kind":64,"flags":16},{"ts":20,"end":20,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":2,"kind":50,"flags":16}]}],"run":{"writer_close_status":"OK","writer_write_errors":0,"nice_opt_in":false,"test_only_kinds_present":true,"records":[{"ts":30,"end":30,"pre0":0,"pre1":40,"slp0":0,"slp1":0,"pid":0,"val":0,"seq":0,"kind":78,"flags":16}]}}
```

Test-only kinds (2,40,41,42,64) keep seq 0 and are distinct records, retained in the lifetime. Kind 50 seq 2 = N. test_only_kinds_present true.
All stamps distinct so sorted order equals physical order.

## 23-raw-field-roles

```json
{"status":"VALID","lifetimes":[{"pid":7,"lifetime_index":0,"exit_stamp":80,"observations":[{"ts":10,"end":4096,"pre0":18446744073709551602,"pre1":1,"slp0":1107968,"slp1":4096,"pid":7,"val":524801,"seq":1,"kind":60,"flags":24},{"ts":10,"end":20,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":2,"kind":20,"flags":272},{"ts":25,"end":4096,"pre0":18446744073709551602,"pre1":1,"slp0":1052928,"slp1":4096,"pid":7,"val":524802,"seq":3,"kind":60,"flags":16},{"ts":25,"end":30,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":167772161,"seq":4,"kind":22,"flags":148},{"ts":35,"end":40,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":2,"seq":5,"kind":66,"flags":560},{"ts":40,"end":40,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":6,"kind":30,"flags":16},{"ts":45,"end":45,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":7,"kind":31,"flags":16},{"ts":46,"end":47,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":8,"kind":62,"flags":16},{"ts":48,"end":49,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":16909060,"seq":9,"kind":63,"flags":16},{"ts":50,"end":4096,"pre0":18446744073709551602,"pre1":1,"slp0":4352,"slp1":4096,"pid":7,"val":525316,"seq":10,"kind":60,"flags":16},{"ts":50,"end":60,"pre0":3,"pre1":1,"slp0":1,"slp1":0,"pid":7,"val":1,"seq":11,"kind":61,"flags":16},{"ts":60,"end":8192,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":1,"seq":12,"kind":1,"flags":80},{"ts":61,"end":65,"pre0":2,"pre1":2,"slp0":3,"slp1":3,"pid":7,"val":1,"seq":13,"kind":68,"flags":16},{"ts":70,"end":70,"pre0":2,"pre1":2,"slp0":3,"slp1":3,"pid":7,"val":295,"seq":14,"kind":67,"flags":16},{"ts":75,"end":80,"pre0":2,"pre1":2,"slp0":3,"slp1":3,"pid":7,"val":1,"seq":15,"kind":66,"flags":1072},{"ts":80,"end":80,"pre0":2,"pre1":2,"slp0":3,"slp1":3,"pid":7,"val":0,"seq":16,"kind":50,"flags":16}]},{"pid":8,"lifetime_index":0,"exit_stamp":null,"observations":[{"ts":90,"end":100,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":8,"val":167772162,"seq":1,"kind":54,"flags":2104}]},{"pid":9,"lifetime_index":0,"exit_stamp":null,"observations":[{"ts":95,"end":100,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":9,"val":3,"seq":1,"kind":68,"flags":24}]}],"run":{"writer_close_status":"OK","writer_write_errors":0,"nice_opt_in":false,"test_only_kinds_present":false,"records":[{"ts":100,"end":100,"pre0":0,"pre1":110,"slp0":0,"slp1":0,"pid":0,"val":0,"seq":0,"kind":78,"flags":16}]}}
```

All field relations hold (kind 60 payloads decode to hook 1/2/4 stage 2/2/4; kind 66 flag 1024 closes at exit 80; pid 8 kind 54 and pid 9 kind 68 reason 3 end=100=terminal ts).
Pid 7 sorted by observation stamp then seq equals seq order; pids 8 and 9 have no exit.

## 24-sequence-regression

```json
{"status":"INVALID","reason":"SEQUENCE_REGRESSION"}
```

Seq 3 has stamp 20 while smaller seq 2 has stamp 30 (strictly later): SEQUENCE_REGRESSION; seqs 1..3 exist so no gap.

## 25-post-terminal-write-error

```json
{"status":"INVALID","reason":"WRITE_ERROR"}
```

External write error count 1 is positive: WRITE_ERROR.

## 26-equal-exit-stamps

```json
{"status":"INVALID","reason":"LIFETIME_AMBIGUOUS"}
```

Two kind-50 records of pid 7 with equal ts 20: LIFETIME_AMBIGUOUS (a); no earlier fault.

## 27-first-on-exit-stamp

```json
{"status":"INVALID","reason":"LIFETIME_AMBIGUOUS"}
```

Non-exit kind 32 with seq 1 and ts 20 equals pid 7's kind-50 ts 20: LIFETIME_AMBIGUOUS (b).

## 28-reordered-within-lifetime

```json
{"status":"VALID","lifetimes":[{"pid":7,"lifetime_index":0,"exit_stamp":20,"observations":[{"ts":10,"end":4096,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":1,"seq":1,"kind":1,"flags":24},{"ts":11,"end":4100,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":2,"kind":1,"flags":16},{"ts":12,"end":18,"pre0":0,"pre1":2,"slp0":0,"slp1":3,"pid":7,"val":2,"seq":3,"kind":20,"flags":16},{"ts":20,"end":20,"pre0":2,"pre1":2,"slp0":3,"slp1":3,"pid":7,"val":0,"seq":4,"kind":50,"flags":16}]},{"pid":7,"lifetime_index":1,"exit_stamp":40,"observations":[{"ts":30,"end":30,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":3,"seq":1,"kind":32,"flags":24},{"ts":40,"end":40,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":2,"kind":50,"flags":16}]}],"run":{"writer_close_status":"OK","writer_write_errors":0,"nice_opt_in":false,"test_only_kinds_present":false,"records":[{"ts":50,"end":50,"pre0":0,"pre1":60,"slp0":0,"slp1":0,"pid":0,"val":0,"seq":0,"kind":78,"flags":16}]}}
```

Same lifetimes as scenario 01; sorting by observation stamp (10,11,18,20) restores the order, physical order is irrelevant. run.records only the terminal.

## 29-unknown-word-nonzero

```json
{"status":"INVALID","reason":"FIELD_COMBINATION"}
```

Flag 256 requires val=0 but val=5: FIELD_COMBINATION (local, priority 4).

## 30-termination-bound-mismatch

```json
{"status":"INVALID","reason":"LIFETIME_STRUCTURE"}
```

Kind 66 with flag 1024 must close at its lifetime's kind-50 stamp 20 but end=19: exit-stamp relationship fault, LIFETIME_STRUCTURE.

## 31-writer-status-unknown

```json
{"status":"INVALID","reason":"WRITER_STATUS_UNKNOWN"}
```

write-error count null: WRITER_STATUS_UNKNOWN.

## 32-malformed-sequence-boolean

```json
{"status":"INVALID","reason":"MALFORMED_INPUT"}
```

seq is a JSON boolean: rejected by the fixture adapter as MALFORMED_INPUT, no bytes.

## 33-exact-chunk-invalid-text

```json
{"status":"INVALID","reason":"RUN_INVALID_RECORD"}
```

The 32 payload bytes are all non-NUL, followed by an all-zero terminating chunk at offset 32 (valid text, kind 72). RUN_INVALID_RECORD outranks TERMINAL_FAILED.

## 34-unsafe-preemption

```json
{"status":"INVALID","reason":"SETTING_UNSAFE"}
```

Preemption model 'full' in both phases: equal (no change) but unsafe: SETTING_UNSAFE.

## 35-known-before-unknown-word

```json
{"status":"VALID","lifetimes":[{"pid":7,"lifetime_index":0,"exit_stamp":null,"observations":[{"ts":5,"end":4096,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":5,"seq":1,"kind":1,"flags":24},{"ts":10,"end":20,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":2,"kind":20,"flags":272}]}],"run":{"writer_close_status":"OK","writer_write_errors":0,"nice_opt_in":false,"test_only_kinds_present":false,"records":[{"ts":30,"end":30,"pre0":0,"pre1":40,"slp0":0,"slp1":0,"pid":0,"val":0,"seq":0,"kind":78,"flags":16}]}}
```

Known word then flag-256 placeholder (val 0), seq 1,2 with flag 8 only on seq 1; no exit so exit_stamp null. Valid.

## Ambiguities

none
