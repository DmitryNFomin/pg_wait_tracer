# pure-stream-v1

Status: contract draft r3 for U1's first increment. Refs #1007.

Consumer: the normaliser stage of U6's reconstruction library.

This contract describes the frozen k22 record format and defines its validation and raw projection. It adds one explicitly authorised user-space settings category for the reader's nice-value opt-in. The frozen recorder does not emit that category yet.

There is one profile. Offset 48 contains the operating-system process id. Lifetime indices are derived output, never wire fields. Kinds 81–84 are not introduced. This contract defines no wait durations, accounting buckets, windows, storage format, persistence protocol or partial-run salvage.

## 1. Sources and precedence

Source abbreviations below are path prefixes for line citations:

- `B` = `tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j15/k22.bpf.c`
- `U` = `tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j15/k22.c`
- `L15` = `tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j15/LAYOUT.txt`
- `L10` = `tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j10/LAYOUT.txt`
- `L6` = `tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j6/LAYOUT.txt`
- `LG` = `tests/results/session-20261122-killtest/flagtest-20261123/killtest16/g/LAYOUT.txt`
- `H` = `docs/PURE_TRACING_MVP_HANDOVER_2026-11-28-v2.md`
- `D` = `tests/results/session-20261122-killtest/flagtest-20261123/killtest16/DECISIONS-A-E-comment.md`

Thus `B:121` means the full path above followed by `:121`.

The brief's controlling ruling and H section 0 govern. Current k22 emitters determine current field construction; older layout descriptions supply inherited meanings only where they remain applicable. Disabled mutant branches are not additional accepted record kinds.

Tracked contract conventions were read from `origin/master` at `d911c8399f6e76ea57adca5efac6e6040713ab07`. The supplied local evidence files provide the frozen-recorder material.

## 2. Input and scope of validity

The validator receives:

1. One finite ordered stream of 64-byte records.
2. `writer_close_status`: `"OK"`, `"ERROR"` or `"UNKNOWN"`.
3. `writer_write_errors`: a nonnegative uint64 count, or `null` when unavailable. It includes errors through final flush and close, including errors after writing kind 78.

The writer inputs are evidence supplied by the caller. A terminal record cannot replace them: k22 can encounter flush or close failure after emitting its terminal (`U:810–822`, `L15:35–42`).

`VALID` is a statement about the supplied bytes and the two writer inputs only. It does not state that a recording took place, that coverage was ever opened (a terminal with `ts=0` is VALID), that settings, the missing-wake count or thread counters were captured, or that the stream agrees with any reference. A consumer must not publish a number from `VALID` alone.

A later contract version may add a "full recording" profile; this version makes no such claim.

It does not certify physical timing accuracy, completeness against external events, permission to use test settings, or successful application of a nice value.

Validation is whole-run. There is no usable lifetime projection from an invalid run. No result from this contract contains computed durations or totals.

The validator checks record grammar, declared run validity and sequencing. It does not reconstruct the recorder's complete call/store state machine or require a preceding failure record for every exceptional call outcome; those semantic relationships belong to later increments.

The required universal stream certificate is kind 78. Optional evidence is checked whenever present. Absence of optional metadata is not interpreted as a zero counter, unchanged setting or successful nice adjustment. Synthetic scenarios may therefore omit unrelated metadata. In particular, k22 has a test load-only path returning before ordinary stop evidence (`U:583`).

## 3. Wire layout

There is no header or padding inside a record. All integer fields are unsigned and little-endian. Decode exact integers, without floating-point conversion.

| Field | Offset | Width | General role |
|---|---:|---:|---|
| `ts` | 0 | 8 | Kind-specific stamp, or zero |
| `end` | 8 | 8 | Kind-specific stamp, address, count or text offset |
| `pre0` | 16 | 8 | Raw accounting snapshot or diagnostic payload |
| `pre1` | 24 | 8 | Raw accounting snapshot or diagnostic payload |
| `slp0` | 32 | 8 | Raw accounting snapshot or diagnostic payload |
| `slp1` | 40 | 8 | Raw accounting snapshot or diagnostic payload |
| `pid` | 48 | 4 | OS process id; zero for run-level records |
| `val` | 52 | 4 | Kind-specific value |
| `seq` | 56 | 4 | Lifetime sequence, or zero for unsequenced records |
| `kind` | 60 | 2 | Record kind |
| `flags` | 62 | 2 | Kind-scoped flags |

Sources: `B:120–122`, `U:90–91`, `L10:2–3`.

Actual observation stamps use monotonic nanoseconds (`B:364`, `B:382`, `B:486`, `B:578`, `U:148–150`). Accounting snapshots are unsigned cumulative nanoseconds (`B:208–221`, `B:549–555`). Their raw values are retained; this increment performs no accounting subtraction.

Addresses are unsigned byte addresses, not timestamps. Counts and sequence numbers are dimensionless integers. Text offsets are byte offsets.

The exceptional signed field is kind 60's helper result in `pre0`: its wire representation is the uint64 two's-complement encoding of a negative signed value (`B:315`). Projection preserves that unsigned representation.

Any incomplete final record, out-of-range logical integer, boolean substituted for an integer, or missing mandatory input is malformed. Do not scan past malformed framing to find another terminal.

## 4. Flags

Bits have meanings only for their listed kinds.

| Value | Meaning | Scope and source |
|---:|---|---|
| 1 | Start phase | Text kinds 71/72, `U:135–145`, `U:549–553` |
| 1 | Switched out runnable | Kind 40, `B:539–545` |
| 2 | Stop phase | Text kinds 71/72, `U:158–161` |
| 4 | Diagnostic caller-address match | File-call evidence, `B:415–422` |
| 8 | First sequenced observation | `B:215–216`; refusal `B:165–173`; loader `U:714`, `U:718`, `U:724` |
| 16 | Wake-split mode on ordinary records; fixed marker on user-space metadata | `B:215`, `U:138`, `U:494` |
| 32 | End unobserved | Kinds 53/54/66, `B:232–233`, `U:710–714` |
| 32 | Failed terminal | Kind 78 only, `U:815` |
| 64 | Observation on the store instruction | Kind 1, `B:502–511` |
| 128 | Word read at exit | Kinds 20/22, `B:390–397`, `B:437–444` |
| 256 | Word unknown; `val=0` is a placeholder | Kinds 20/22/53/54/66, `B:104–106`, `B:232–233`, `U:714` |
| 512 | Store ownership unknown | Kinds 20/22/53/54/66, `B:106`, `B:229–233`, `B:389`, `B:415`, `U:714` |
| 1024 | Process terminated; end bounds return or abandonment | Kind 66, `B:107`, `B:259–261`, `L10:8–10` |
| 2048 | `end` is the coverage boundary | Kinds 53/54, `U:687–714`, `L15:8–9` |

Bits 12–15, values 4096 through 32768, MUST be zero. No syscall identity is encoded there.

Ordinary sequenced records require flag 16: the frozen loader requires wake-split mode even in test configurations (`U:494`). Define `BASE` as flag 16 plus optional flag 8; section 8 determines when flag 8 is mandatory or forbidden.

Flag 16 does not appear on kinds 2, 40, 41 or 42. Do not impose it on those test diagnostics.

An allowed-bit mask does not permit arbitrary combinations. Required flags and combination restrictions below also apply. A bit outside a kind's allowed mask is `RESERVED_FLAG`; a missing required bit or forbidden combination is `FIELD_COMBINATION`, except first-flag errors, which use `FIRST_FLAG`.

## 5. Process records

All records in this section require positive `pid`.

Unless explicitly described otherwise, fields not assigned a meaning are zero.

`A` below means the four raw accounting fields `pre0,pre1,slp0,slp1`. For a point snapshot, `pre0=pre1` and `slp0=slp1`. For a span, they are the retained start and closing snapshots. This contract does not derive quantities from them.

### 5.1 Sequenced records

These kinds require `seq>=1`.

| Kind | Fields and meaning | Flags and restrictions | Sources |
|---:|---|---|---|
| 1 | `ts` store observation; `end` probe address; `val` observed/table-supplied word; `A` point snapshot | `BASE`, optionally 64; any uint32 word, including zero | `B:498–511` |
| 20 | `ts` observed epoll start; `end` observed exit; `val` word; `A` span snapshots | `BASE`; optional 128 or 256, never both; optional 512. Without 256, word is nonzero | `B:368–397` |
| 22 | `ts` observed file-call start; `end` observed exit; `val` word; `A` span snapshots | `BASE`; optional 4 and 512; optional 128 or 256, never both. Without 256, `val>>24=10` | `B:401–457` |
| 30 | Retry marker; `ts=end`; `val=0`; `A` point snapshot | `BASE` | `B:459–474`, `B:219–221` |
| 31 | Timeout-path marker; `ts=end`; `val=0`; `A` point snapshot | `BASE` | `B:468–474`, `B:219–221` |
| 32 | Latch-point observation; `ts=end`; `val` word, including zero; `A` point snapshot | `BASE` | `B:477–482`, `B:219–221` |
| 50 | Process exit; `ts=end`; `val` retained store state, 0, 1 or 2; `A` point snapshot | `BASE`; final sequenced record of its lifetime | `B:576–599`, especially `B:594` |
| 53 | Retained epoll start at stop; `ts` start; `end` coverage stop; `val` word; `A` retained/start and stop snapshots | `BASE` plus 32 and 2048; optional 256 and 512. Known word is nonzero | `U:687–715`, `L10:11–16` |
| 54 | Retained file-call start at stop; same field roles as 53 | Same flags as 53. Known word has `val>>24=10`. Flag 4 is not copied by this loader path | `U:708–715` |
| 60 | Failed read; detailed schema below | `BASE` only | `B:276–319` |
| 61 | Store-coverage-loss extent: `ts` first failed store, `end` closure; `val` reason 1 recovery, 2 process exit, 3 stop; `pre0` observed hooks, `pre1` uncertain candidate calls, `slp0` failed stores, `slp1=0` | `BASE` | `B:343–351`, `U:721–726`, `LG:29–33` |
| 62 | Entry read failed, exit read supplied a nonmatching epoll word: `ts` start, `end` exit, `val=0`; `A` span snapshots | `BASE` only; emitter does not preserve flag 128 here | `B:390–395` |
| 63 | Entry read failed, exit read supplied a non-I/O word: `ts` start, `end` exit; `val>>24!=10`; `A` span snapshots | `BASE` only; emitter does not preserve flags 4, 128 or 512 here | `B:437–442` |
| 65 | Admission refusal: `ts` refusal stamp; `val=1` state allocation refusal or `val=2` invalid/missing pointer admission; `end` and `A` zero | `seq=1`, flags 24 exactly. Whole run invalid, regardless of terminal value. Kind 65 with `seq=1` and flag 8 absent is `FIRST_FLAG`; `seq` other than 1 is `FIELD_COMBINATION` | `B:149–174`, `L6:3–4`, `U:785–787` |
| 66 | End not observed: `ts` retained start; `end` later same-leader observation or termination bound; `val` retained word; `A` retained/start and closing snapshots | `BASE` plus 32; optional 4, 256, 512, 1024. Known word is nonzero; if 4 is present with a known word, its high byte is 10. Flag 128 is not generated on this unresolved path | `B:225–234`, `B:259–261`, `L15:4–7` |
| 67 | Entry not observed: `ts=end` exit observation; `val` exiting syscall number; `A` point snapshot | `BASE` | `B:242–250`, `B:219–221`, `L10:17–19` |
| 68 | Address-loss extent: `ts` loss/first unavailable hook; `end` closure; `val=1` recovery, 2 process exit, 3 stop | `BASE`. Reasons 1/2 carry a closing point snapshot in `A`; reason 3 has all four accounting fields zero | `B:268–273`, `B:593`, `U:716–719`, `L6:7` |

Kind 22 may have neither 128 nor 256: a successful entry read leaves `k_pending` clear, and those bits are added only by the pending-read exit path (`B:409–415`, `B:426`, `B:437–444`). Their joint absence is not a fault and has no refusal reason or priority; a wrong known-word class or both bits together is `FIELD_COMBINATION` at priority 4.

For span kinds 20, 22, 53, 54, 61, 62, 63, 66 and 68, require `0<ts<=end`. These are field-order checks, not duration calculations.

Whenever flag 256 is present, `val` MUST be zero. Its absence does not turn kind 62's legitimate zero word into unknown data.

For kind 67, allowed syscall values are 17, 18, 232, 295, 296 and 426 (`B:368`, `B:386`, `B:447–457`).

Kind 66 with flag 1024 must close at its lifetime's kind-50 stamp. Kinds 61/68 with reason 2 must also close at that stamp. Kinds 53/54 and kinds 61/68 with reason 3 must close at the terminal's coverage-stop stamp.

An unresolved stop record is not an observed return or an upper bound on the actual return. Preserve its stamps without deriving a duration (`L15:8–9`, `D:13`).

### 5.2 Kind 60 payload

Kind 60 is one sequenced failed-read observation, not a word transition.

- `ts`: admitted hook's failure-event stamp.
- `end`: failed user address.
- `pre0`: negative helper result encoded as uint64.
- `pre1`: task `start_time` in monotonic nanoseconds when `val` bit 19 is set; otherwise a positive test eligibility ordinal.
- `slp0` bits 0–7: store ownership before the failure, 0, 1 or 2.
- `slp0` bits 8–19: stored syscall number.
- `slp0` bits 20–63: low 44 bits of the hook ordinal for hooks 1/2; zero for other emitted hooks.
- `slp1`: cached pointer at failure.
- `val` bits 0–7: hook.
- `val` bits 8–15: stage.
- `val` bit 16: zero.
- `val` bit 17: test injection.
- `val` bit 18: injected, verified zero-valued end store.
- `val` bit 19: `pre1` contains task start time.
- `val` bits 20–31: zero.

Sources for every payload field: `B:276–279`, `B:310–319`; inherited encoding: `LG:5–18`.

The current k22 call sites emit these hook/stage pairs only:

| Hook | Meaning | Stage |
|---:|---|---:|
| 1 | Epoll entry word read | 2 |
| 2 | File entry word read | 2 |
| 3 | Latch-point word read | 2 |
| 4 | After-store word read | 4 |
| 5 | Witness word read | 4 |
| 6 | Diagnostic return-address read | 6 |

Sources: `B:321–325`, `B:371`, `B:409`, `B:421`, `B:482`, `B:492`, `B:522`.

The older names for pointer-read stages do not make those stages reachable in this frozen emitter. Hooks 7/8 are exit retries and emit no second kind 60 (`B:310`, `B:391`, `B:438`).

For hooks 1–5, `end=slp1` and is nonzero. Hook 6's failed address is its attempted stack address and need not equal `slp1`.

Stored syscall is zero or one of the six syscall numbers above. Hook 1 requires 232; hooks 2/6 require one of 17, 18, 295, 296, 426. Other hooks may retain a previous syscall number; do not force that field to zero.

Bit 18 requires bit 17 and hook/stage 4/4. Bit 17 requires `pre0=18446744073709551602`, the encoding of -14, and a positive test ordinal with bit 19 clear. Bit 19 clear does not by itself mean the failure was injected: an eligible test read can fail naturally (`B:284–300`, `B:314–317`).

### 5.3 Unsequenced, test-only process records

These records require `seq=0`, never consume a lifetime sequence number and never carry flag 8.

| Kind | Fields | Flags | Sources |
|---:|---|---|---|
| 2 | Store witness: `ts` observation, `end` probe address, `val` read word; all `A` zero | Exactly 0 | `B:514–523` |
| 40 | Scheduler switch-out: `ts=end`; `val=0`; all `A` zero | 0 or 1 | `B:531–545` |
| 41 | Scheduler switch-in: `ts=end`; `val=0`; all `A` zero | Exactly 0 | `B:547–559` |
| 42 | Scheduler wake: `ts=end`; `val=0`; all `A` zero | Exactly 0 | `B:563–573` |
| 64 | Pointer-reset witness: `ts` observation, `end` actual cached address or zero, `pre0` expected local address, `pre1` task-birth token, `val` pointer state 0/1/2; `slp0=slp1=0` | Exactly 16 | `B:327–341` |

Kinds 2 and 41 have an allowed-bit mask of zero: any nonzero flag, including 16 or 8, is `RESERVED_FLAG` at priority 3, not merely `FIELD_COMBINATION`. Their emitters construct flags as zero (`B:523`, `B:559`); the general priority table still applies when another fault coexists.

Kind 64's birth token is the boot-relative task-birth value divided by `cfg.tick_ns`; it is not the nanosecond `start_time` carried by kind 60 (`B:83–88`, `B:339`). Preserve it without conversion.

These kinds are accepted as frozen test evidence, visibly retained in output. Their presence does not qualify a production run.

Kinds 51/52 belong only to the disabled-rule mutant and are invalid in this profile (`B:259–266`, `L10:22`).

## 6. Run-level records

All kinds in this section require `pid=seq=0`. Unassigned fields are zero.

| Kind | Fields and meaning | Flags | Sources |
|---:|---|---|---|
| 69 | Positive program skip delta: `ts=0`; `end` delta; `pre0` baseline; `pre1` final; `slp0/slp1` the 16 raw bytes of the program name; `val=0` | Exactly 16 | `U:182–203`, `L6:9` |
| 70 | Skip counter unavailable: `ts=end=val=0`; payload is the NUL-terminated text `skip counter unavailable` in `pre0..slp1` | Exactly 16 | `U:194–196`, `U:135–141`, `L6:10` |
| 71 | Settings text, categories below; `ts=0`; `end` chunk byte offset; `pre0..slp1` 32 raw payload bytes; `val` category | 17 start or 18 stop, subject to category rules | `U:135–145`, `L6:11` |
| 72 | Run-invalid reason text: same chunk representation as 71; `val=0` | 17 start or 18 stop | `U:160–161`, `U:189`, `U:550–553`, `U:795–813`, `L6:12` |
| 73 | Missing-wake-stamp count: `ts=val=0`, `end` count | Exactly 16 | `U:739–741`, `L6:13` |
| 77 | Ignored-thread hook hits: `ts` coverage stop; `end` hit count; `val` producer id 0–15 | Exactly 16 | `U:773–781`, `L15:13–18` |
| 78 | Terminal: `ts=end` coverage stop, or zero if never opened; `pre0` write-error count when emitted; `pre1` completion stamp; `val` native result code 0, 1 or 2 | Exactly 16 when `val=0`, otherwise exactly 48 | `U:473–553`, `U:785–787`, `U:810–824`, `L15:35–42` |
| 79 | Finalization pending: `ts=end` coverage stop; `val=0` | Exactly 16 | `U:152–158`, `L15:31–34` |

For kind 69, `end>0` and equals `(pre1-pre0) modulo 2^64`, as constructed by the unsigned subtraction in `U:192–199`. Its name has a NUL within the 16 bytes. Any such positive skip record invalidates the run; wrapped subtraction cannot yield success.

For kind 78, `pre1>=ts`. Its `slp0/slp1` are zero. Kind 79's four payload fields are zero.

Kind 77 producer ids are:

`0 epoll-entry, 1 epoll-exit, 2 file-entry, 3 file-exit, 4 retry1, 5 retry2, 6 latch, 7 after-store, 8 at-store, 9 witness, 10 pointer-assignment, 11 reset-check, 12 non-leader-exit`.

Ids 13–15 are reserved slots emitted with count zero. A nonzero count in one of those slots is invalid. These counts include foreign non-leader hook hits and are neither distinct-thread counts nor wait counts (`L15:13–21`).

Present kind-77 and kind-79 stamps must equal the terminal's stop stamp. Kind 79 is not a terminal and need not be the last record.

Kinds 74, 75, 76 and 80 are not emitted by k22 and are invalid (`L15:23–24`). Every unlisted kind, including 81–84, is invalid.

### 6.1 Text assembly

Payload bytes occupy offsets 16–47. Preserve their byte order; do not interpret each payload word as a timestamp.

A logical text message begins at offset zero. Subsequent chunks have offsets 32, 64, and so on. The first NUL ends the message, and the rest of that chunk must be zero. A message whose length is an exact multiple of 32 therefore has an additional terminating chunk (`U:135–141`).

Assemble by `(kind,val,phase)`, retaining physical order within each key. Other records may interleave. A new offset-zero chunk starts another message only after the previous message terminated. Reject missing, repeated or out-of-order offsets and unterminated messages as `FIELD_COMBINATION`.

Kind 72 may contain multiple distinct messages for the same phase. Preserve each; never overwrite an earlier invalidation reason.

### 6.2 Existing settings categories

Kind 71 categories:

- `val=1`: textual `kernel.ftrace_enabled`, formatted as a signed decimal integer (`U:143–145`).
- `val=2`: `uname -v` bytes, informational (`U:101–106`, `U:145`).
- `val=3`: live preemption model bytes (`U:109–145`).

For category 1, the complete assembled text must match the ASCII grammar `[+-]?[0-9]+`, without whitespace: an optional sign followed by one or more decimal digits. A non-integer value, including empty text, is `FIELD_COMBINATION` at priority 4, before setting-change or safety checks. The frozen loader converts its integer state to text with `%d`, using -1 for an unreadable value, so it cannot emit alphabetic or empty ftrace text (`U:101–108`, `U:143–145`). A syntactically valid ftrace setting other than the exact bytes `"1"` is `SETTING_UNSAFE` at priority 15; do not trim or numerically normalise it. A present preemption model other than `"none"` or `"voluntary"` is unsafe. Test bypasses do not establish production support (`U:550–553`, `H:43–46`).

Compare present start/stop values of categories 1 and 3. A difference invalidates the whole run even if a kind-72 record or failed terminal was omitted. A second conflicting message for the same category and phase also counts as a changed setting.

Category 2 is retained as descriptive evidence; the frozen loader's setting-change check compares ftrace availability and the preemption model, not the uname string (`U:160–161`).

The validator neither invents missing phases nor treats absence as proof that settings were safe.

### 6.3 Reader nice-value opt-in category

Reserve kind 71, `val=4`, for the authorised reader opt-in.

This is the sole addition to the frozen grammar:

- `pid=seq=ts=end=0`.
- `flags=17`: start-phase user-space evidence.
- `pre0..slp1`: ASCII `nice=-10;optin=1`, followed by NUL and zero padding to 32 bytes.
- Exactly one such record when this category is used.
- It must precede every process record and any kind 79.
- No stop-phase counterpart.
- No alternate spelling, unspecified requested value, or implicit opt-in.

It records an explicit choice to continue after failure to set requested nice -10. It does not assert an effective nice value or guarantee freedom from loss.

U5 must enforce the reader requirement to fail loudly when the requested value cannot be applied, unless the user explicitly opted in and this record is emitted (`H:55–61`). The payload and category allocation above are this contract's authorised design; k22 does not yet emit them.

Absence of category 4 in an old k22 stream does not prove that nice -10 was applied.

## 7. Run validity and deterministic refusal

Evaluate all applicable conditions and return the first applicable reason in the following priority order. This list is closed.

| Priority | Reason | Condition |
|---:|---|---|
| 1 | `MALFORMED_INPUT` | Bad framing, missing inputs, wrong types or integer widths |
| 2 | `UNKNOWN_KIND` | Any kind outside the enumerated grammar |
| 3 | `RESERVED_FLAG` | Any flag outside its kind's permitted mask, including bits 12–15 |
| 4 | `FIELD_COMBINATION` | Any other local field/flag/text restriction violated |
| 5 | `UNFINISHED` | No kind 78 |
| 6 | `TERMINAL_DUPLICATE` | More than one kind 78 |
| 7 | `TERMINAL_NOT_LAST` | The single kind 78 is not the last physical record |
| 8 | `WRITER_STATUS_UNKNOWN` | Close status unknown or write-error count unavailable |
| 9 | `WRITER_CLOSE_FAILED` | Close status is `"ERROR"` |
| 10 | `WRITE_ERROR` | External write-error count or terminal `pre0` is positive |
| 11 | `RUN_INVALID_RECORD` | Any kind 72 |
| 12 | `ADMISSION_REFUSED` | Any kind 65 |
| 13 | `PROGRAM_SKIPPED` | Any kind 69 |
| 14 | `SETTINGS_CHANGED` | Conflicting settings as defined in section 6.2 |
| 15 | `SETTING_UNSAFE` | Present setting outside the permitted values |
| 16 | `TERMINAL_FAILED` | Terminal `val` is nonzero |
| 17 | `LIFETIME_AMBIGUOUS` | Exit-stamp identity is ambiguous as described below |
| 18 | `LIFETIME_STRUCTURE` | Exit is not final in its lifetime, or a lifetime-bound field relationship fails |
| 19 | `SEQUENCE_DUPLICATE` | Duplicate positive sequence number within a lifetime |
| 20 | `SEQUENCE_REGRESSION` | Sequence order contradicts strictly ordered observation stamps |
| 21 | `SEQUENCE_GAP` | Positive sequences are not exactly 1 through N |
| 22 | `FIRST_FLAG` | A sequenced record has flag 8 without `seq=1`, or `seq=1` without flag 8 |

Violations of the equality of kinds 53/54 and reason-3 61/68 `end`, and of kinds 77/79 `ts`, with the single terminal's `ts`; violations of the category-4 count and placement rules; and a kind-71 `val` outside 1–4 are `FIELD_COMBINATION`. Violations of the exit-stamp relationships of section 8 item 6 are `LIFETIME_STRUCTURE`.

Reason assignments identify individual faults; the table still selects the earliest applicable reason when multiple faults coexist, including admission refusal and a first-flag fault.

A rule involving the single terminal or resolved lifetime is evaluated only when that dependency exists. Earlier independent faults still take priority. For example, an otherwise well-formed stream with no terminal returns `UNFINISHED`, never a successful prefix.

Kind 70 is not a zero skip count and is not independently fatal. Positive kind 73 and permitted kind-77 counts are retained facts and are not independently fatal in this raw-observation contract (`L6:10,13`, `L15:13–18`).

Native losses, refusal counts, reader errors and store-table misses cause k22 to fail its run (`U:785–787`). The validator must honour that failed terminal even when no corresponding process record survived. It must also honour an explicit invalidation, refusal or positive skip record even when a contradictory success terminal is supplied.

## 8. Lifetimes and observation order

No wire field is a lifetime id.

For each positive `pid`, gather kind-50 exit stamps and order them numerically. They delimit lifetimes indexed from zero. A process observation with `ts` equal to an exit stamp belongs to the ending lifetime; an observation with a later `ts` belongs after that exit. Equivalently, absent ambiguity, its lifetime index is the number of exit stamps strictly less than its `ts`.

Resolve the entire stream before assigning lifetimes. An exit may be physically delivered after records belonging to a reused pid. Physical append position is not the identity rule.

A final lifetime may have no exit record. Do not invent its exit from kind 53, 54, 79 or 78. Diagnostics may form a lifetime with no sequenced observations; do not invent sequence 1.

A lifetime appears in the output only if at least one process record is assigned to it; an entry with an empty `observations` list is never emitted.

`LIFETIME_AMBIGUOUS` applies exactly when, for one pid, (a) two kind-50 records have equal `ts`, or (b) a sequenced record of a kind other than 50 has `seq=1` and `ts` equal to the `ts` of a kind-50 record of that pid. Such a stream is rejected, not interpreted; no support for a successor starting on its predecessor's exit stamp is claimed.

For ordering, define an observation stamp:

- `end` for 20, 22, 53, 54, 61, 62, 63, 66 and 68.
- `ts` for every other process kind.

This does not change `ts` or `end` in output. In particular, an interval's start is not its emission-order stamp; a store's address is not an ordering stamp.

Within each lifetime:

1. Duplicate positive sequence numbers are invalid.
2. If a smaller sequence has a strictly later observation stamp than a larger sequence, there is a sequence regression.
3. Positive sequence numbers must form exactly `1,2,...,N`, without wrapping.
4. Flag 8 is present if and only if a sequenced record has sequence 1.
5. Kind 50, when present, has sequence N.
6. No span extends beyond the lifetime's exit stamp; termination and exit-reason extents satisfy section 5's exact exit-stamp relationships.

Equal observation stamps do not imply duplicate records. Order sequenced records at such ties by their sequence numbers. Separate per-CPU rings and reader batches mean physical delivery may differ from process sequence order (`B:124–134`, `U:225–240`).

For output, sort all process observations by:

`(observation stamp, sequenced-before-unsequenced, positive sequence or zero, original input position)`.

The final position component preserves distinct unsequenced observations at ties. Never deduplicate distinct records.

## 9. Validator output

For any invalid run, return exactly:

    {"status":"INVALID","reason":"<one reason from section 7>"}

No lifetime projection, provisional totals, additional reason list or salvaged data accompanies that result.

Otherwise return exactly:

    {
      "status":"VALID",
      "lifetimes":[
        {
          "pid":<uint32>,
          "lifetime_index":<nonnegative integer>,
          "exit_stamp":<uint64 or null>,
          "observations":[<full raw record objects>]
        }
      ],
      "run":{
        "writer_close_status":"OK",
        "writer_write_errors":0,
        "nice_opt_in":<boolean>,
        "test_only_kinds_present":<boolean>,
        "records":[<full raw run-level record objects>]
      }
    }

Every full raw record object has exactly these eleven keys:

`ts,end,pre0,pre1,slp0,slp1,pid,val,seq,kind,flags`.

All are unsigned integer JSON tokens with the original decoded values. No derived timing source, inferred word, synthetic close or altered flag is added.

Sort `lifetimes` by numeric `(pid,lifetime_index)`. Sort their observations as section 8 specifies. Preserve physical order for `run.records`.

`nice_opt_in` is true exactly when the valid category-4 record is present.

`test_only_kinds_present` is true exactly when a kind from `{2,40,41,42,64}` is present. It is not a complete detector of test configuration or injected faults.

The run-level raw records are the run facts: terminal and pending stamps, settings bytes, supplied counter values and other metadata. Their absence remains absence. This output computes no aggregates.

Mechanical comparison ignores JSON object-key order and whitespace only. Array order, integer values, nulls and booleans must match exactly.

## 10. Declared limits

A lost exit followed by a lost entry of the same syscall number can escape the frozen recorder's call-number mismatch test. The next matching exit can be associated with the retained earlier start. A structurally valid stream cannot prove that this did not happen (`L10:17–19`, `B:242–250`). The normaliser must not invent a missing observation or claim to detect this case.

Turning tracing off and back on wholly between the start and stop setting reads can remain undetected. Equal start/stop settings are not proof of continuous hook delivery (`L15:23–29`, `H:50–54`).

Missing sequence values detect missing emitted sequenced observations. They do not detect a hook invocation that never reached the recorder and therefore never allocated a sequence.

These are limits, not accepted omissions that may be estimated or repaired.

## 11. Scenario notation and independence

Each scenario is one JSON object with:

- `id`
- `description`
- `inputs`, containing the two writer inputs
- `records`, the ordered list of named-field records

For compact input fixtures only, omitted wire fields mean zero. `kind` must be supplied. Expansion produces all eleven wire fields before validation.

The harness serialises every expanded record into the 64-byte layout of section 3 and gives the implementation under test bytes only, never named fields.

Logical input types and widths must be checked before serialisation. A malformed fixture, such as a boolean in an integer field, cannot be faithfully represented in the wire layout: the fixture input adapter returns the section-9 invalid object with `MALFORMED_INPUT` without invoking the byte decoder. It must not coerce booleans to integers, truncate values, skip records or substitute bytes. This adapter is part of the tested scenario path; an adapter mutant tests this boundary, not the byte decoder's ability to recover a discarded JSON type.

An optional fixture-only `text` key replaces the four fields `pre0,pre1,slp0,slp1` for kinds 70/71/72. It contains at most 31 ASCII bytes with no NUL. Append a NUL and zero padding to 32 bytes, then decode four little-endian uint64 values. Supplying both `text` and any of those four fields is malformed. The `text` key never appears in validator output.

Longer messages, including exact multiples of 32 bytes, use explicit payload fields and separate chunk records following section 6.1; the `text` shorthand's limit does not restrict wire messages.

No scenario contains an expected value. Independent answer-writers receive only this contract, these scenarios and TASK.md. Source citations establish provenance; answer-writers must not open the cited sources.

No passing status is asserted by this draft. An implementation change may not edit the contract, independent answers or tolerances. A mutant counts as caught only when it builds, reaches its named case and fails the intended assertion.
