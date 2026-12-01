## 122-text-unterminated

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

A full 32-byte non-NUL chunk has no terminating chunk (6.1); priority 4 beats the writer/terminal rules, terminal is present.

## 123-text-padding

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

pre0 bytes are 41 00 42 00: after the first NUL the rest of the chunk must be zero, but B follows.

## 124-text-phase

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Flags 19 = start+stop+16: kind 71 allows exactly 17 or 18; every bit is in the mask so this is not RESERVED_FLAG.

## 125-ftrace-unsafe

```json
{
 "status": "INVALID",
 "reason": "SETTING_UNSAFE"
}
```

'-1' matches [+-]?[0-9]+ (no priority-4 fault) but is not exactly '1'; no change/refusal faults.

## 126-ftrace-change

```json
{
 "status": "INVALID",
 "reason": "SETTINGS_CHANGED"
}
```

Start '0' and stop '1' differ (priority 14) ahead of the unsafe check (15) that '0' would also trigger.

## 127-same-phase-change

```json
{
 "status": "INVALID",
 "reason": "SETTINGS_CHANGED"
}
```

Two conflicting messages for category 3, same phase, count as a changed setting (6.2).

## 128-optin-after-process

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Category-4 record must precede every process record; kind 2 pid 7 precedes it (priority 4).

## 129-optin-after-pending

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Category-4 record must precede any kind 79; kind 79 precedes it.

## 130-optin-stop-phase

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Category 4 requires flags exactly 17 (start); 18 is a stop-phase counterpart, not allowed.

## 131-optin-spelling

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Payload must be exactly 'nice=-10;optin=1'; any alternate spelling is a local text violation.

## 132-tied-lifetime-order

```json
{
 "status": "VALID",
 "lifetimes": [
  {
   "pid": 3,
   "lifetime_index": 0,
   "exit_stamp": null,
   "observations": [
    {
     "ts": 2,
     "end": 0,
     "pre0": 0,
     "pre1": 123,
     "slp0": 0,
     "slp1": 0,
     "pid": 3,
     "val": 0,
     "seq": 0,
     "kind": 64,
     "flags": 16
    }
   ]
  },
  {
   "pid": 7,
   "lifetime_index": 0,
   "exit_stamp": 20,
   "observations": [
    {
     "ts": 5,
     "end": 5,
     "pre0": 0,
     "pre1": 0,
     "slp0": 0,
     "slp1": 0,
     "pid": 7,
     "val": 0,
     "seq": 1,
     "kind": 30,
     "flags": 24
    },
    {
     "ts": 6,
     "end": 20,
     "pre0": 0,
     "pre1": 0,
     "slp0": 0,
     "slp1": 0,
     "pid": 7,
     "val": 1,
     "seq": 2,
     "kind": 20,
     "flags": 16
    },
    {
     "ts": 20,
     "end": 20,
     "pre0": 0,
     "pre1": 0,
     "slp0": 0,
     "slp1": 0,
     "pid": 7,
     "val": 0,
     "seq": 3,
     "kind": 32,
     "flags": 16
    },
    {
     "ts": 20,
     "end": 20,
     "pre0": 0,
     "pre1": 0,
     "slp0": 0,
     "slp1": 0,
     "pid": 7,
     "val": 0,
     "seq": 4,
     "kind": 50,
     "flags": 16
    },
    {
     "ts": 20,
     "end": 8192,
     "pre0": 0,
     "pre1": 0,
     "slp0": 0,
     "slp1": 0,
     "pid": 7,
     "val": 2,
     "seq": 0,
     "kind": 2,
     "flags": 0
    },
    {
     "ts": 20,
     "end": 4096,
     "pre0": 0,
     "pre1": 0,
     "slp0": 0,
     "slp1": 0,
     "pid": 7,
     "val": 1,
     "seq": 0,
     "kind": 2,
     "flags": 0
    }
   ]
  },
  {
   "pid": 8,
   "lifetime_index": 0,
   "exit_stamp": null,
   "observations": [
    {
     "ts": 20,
     "end": 20,
     "pre0": 0,
     "pre1": 0,
     "slp0": 0,
     "slp1": 0,
     "pid": 8,
     "val": 0,
     "seq": 1,
     "kind": 32,
     "flags": 24
    }
   ]
  }
 ],
 "run": {
  "writer_close_status": "OK",
  "writer_write_errors": 0,
  "nice_opt_in": false,
  "test_only_kinds_present": true,
  "records": [
   {
    "ts": 100,
    "end": 100,
    "pre0": 0,
    "pre1": 110,
    "slp0": 0,
    "slp1": 0,
    "pid": 0,
    "val": 0,
    "seq": 0,
    "kind": 78,
    "flags": 16
   }
  ]
 }
}
```

Kind 2/64 diagnostics are unsequenced; pid 7 has one exit stamp 20 so all its records are lifetime 0 incl. ts-tied ones. Order: stamp, sequenced first, seq, input position; kind 20 sorts by end=20. pid 8 seq 1 at ts 20 is not ambiguous (pid 8 has no exit).

## 133-exit-not-final

```json
{
 "status": "INVALID",
 "reason": "LIFETIME_STRUCTURE"
}
```

Exit seq 2 is not the last sequence (seq 3 exists in same lifetime, ts 20 equals exit stamp so belongs to it).

## 134-span-crosses-exit

```json
{
 "status": "INVALID",
 "reason": "LIFETIME_STRUCTURE"
}
```

Kind 20 ts=10 belongs to lifetime 0 (ts<=exit 20) but end=21 extends beyond exit stamp 20.

## 135-span-order-regression

```json
{
 "status": "INVALID",
 "reason": "SEQUENCE_REGRESSION"
}
```

Observation stamp of kind 20 is end=30; seq 1 (30) is later than seq 2 (20).

## 136-refusal-missing-first

```json
{
 "status": "INVALID",
 "reason": "ADMISSION_REFUSED"
}
```

Any kind 65 yields priority 12; the FIRST_FLAG fault (22) is later and loses.

## 137-dependency-no-terminal

```json
{
 "status": "INVALID",
 "reason": "UNFINISHED"
}
```

No kind 78; otherwise well-formed (flags 2104 valid for kind 53); terminal-dependent rules not evaluated.

## 138-failure-high-payload

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

val=0x180201: bit 20 set; bits 20-31 must be zero.

## 139-failure-file-syscall

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Hook 6 (val low byte 6) with stored syscall 232 (slp0 bits 8-19 = 0xE8); hook 6 requires 17,18,295,296 or 426.

## 140-failure-zero-address

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Hook 1 requires end=slp1 nonzero; both are zero.

## 141-diagnostic-mode-missing

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 64 requires flags exactly 16; 0 is within the mask but lacks the required bit.

## 142-disabled-kind

```json
{
 "status": "INVALID",
 "reason": "UNKNOWN_KIND"
}
```

Kind 51 is a disabled-mutant kind, invalid in this profile; unknown kind is priority 2.

## 143-removed-kind

```json
{
 "status": "INVALID",
 "reason": "UNKNOWN_KIND"
}
```

Kind 74 is not emitted by k22 and is outside the enumerated grammar.

## 144-text-stamp

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 71 requires ts=0.

## 145-invalid-text-category

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 72 requires val=0; priority 4 beats RUN_INVALID_RECORD (11).

## 146-pending-payload

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 79 payload fields must be zero; pre1=1.

## 147-empty-recording

```json
{
 "status": "VALID",
 "lifetimes": [],
 "run": {
  "writer_close_status": "OK",
  "writer_write_errors": 0,
  "nice_opt_in": false,
  "test_only_kinds_present": false,
  "records": [
   {
    "ts": 0,
    "end": 0,
    "pre0": 0,
    "pre1": 0,
    "slp0": 0,
    "slp1": 0,
    "pid": 0,
    "val": 0,
    "seq": 0,
    "kind": 78,
    "flags": 16
   }
  ]
 }
}
```

Only a terminal with ts=0 (never opened) and zero writer inputs: VALID with no lifetimes; run.records holds the kind 78 record unchanged.

## 148-priority-malformed-kind

```json
{
 "status": "INVALID",
 "reason": "MALFORMED_INPUT"
}
```

Boolean seq is a malformed fixture at the adapter boundary (priority 1).

## 149-priority-kind-flag

```json
{
 "status": "INVALID",
 "reason": "UNKNOWN_KIND"
}
```

Kind 81 (priority 2) beats the reserved bit 2 on kind 30 (priority 3).

## 150-priority-flag-field

```json
{
 "status": "INVALID",
 "reason": "RESERVED_FLAG"
}
```

Bit 2 is outside kind 30's mask (3), beating pre1!=pre0 field combination (4).

## 151-priority-field-unfinished

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 69 needs end>0; that priority-4 fault beats UNFINISHED (5).

## 152-priority-duplicate-writer

```json
{
 "status": "INVALID",
 "reason": "TERMINAL_DUPLICATE"
}
```

Two kind 78 (6) beats unknown writer status (8).

## 153-priority-position-writer

```json
{
 "status": "INVALID",
 "reason": "TERMINAL_NOT_LAST"
}
```

Single kind 78 followed by kind 73 (7) beats unknown writer status (8).

## 154-priority-unknown-close

```json
{
 "status": "INVALID",
 "reason": "WRITER_STATUS_UNKNOWN"
}
```

Null write-error count is unavailable (8), ahead of ERROR close (9).

## 155-priority-close-write

```json
{
 "status": "INVALID",
 "reason": "WRITER_CLOSE_FAILED"
}
```

Close ERROR (9) beats positive write errors (10).

## 156-priority-write-invalid

```json
{
 "status": "INVALID",
 "reason": "WRITE_ERROR"
}
```

External write-error count 1 (10) beats the kind-72 record (11).

## 157-priority-refusal-skip

```json
{
 "status": "INVALID",
 "reason": "ADMISSION_REFUSED"
}
```

Kind 65 (12) beats positive skip kind 69 (13); both records are locally well formed.

## 158-priority-skip-settings

```json
{
 "status": "INVALID",
 "reason": "PROGRAM_SKIPPED"
}
```

Positive kind 69 (13) beats changed model none->voluntary (14).

## 159-priority-unsafe-terminal

```json
{
 "status": "INVALID",
 "reason": "SETTING_UNSAFE"
}
```

Model 'full' unsafe (15) beats failed terminal val=2 (16).

## 160-priority-terminal-ambiguity

```json
{
 "status": "INVALID",
 "reason": "TERMINAL_FAILED"
}
```

Failed terminal (16) beats equal same-pid exit stamps (17).

## 161-priority-ambiguity-structure

```json
{
 "status": "INVALID",
 "reason": "LIFETIME_AMBIGUOUS"
}
```

pid 1 has equal exit stamps (17), beating pid 2's nonfinal exit (18).

## 162-priority-structure-duplicate

```json
{
 "status": "INVALID",
 "reason": "LIFETIME_STRUCTURE"
}
```

Nonfinal exit (18) beats duplicate seq 3 (19).

## 163-priority-duplicate-regression

```json
{
 "status": "INVALID",
 "reason": "SEQUENCE_DUPLICATE"
}
```

Duplicate seq 2 (19) beats regression of seq 2 (30) vs seq 3 (20) (20).

## 164-priority-regression-gap

```json
{
 "status": "INVALID",
 "reason": "SEQUENCE_REGRESSION"
}
```

seq 1 stamp 30 later than seq 3 stamp 20 (20) beats gap (21).

## 165-priority-gap-first

```json
{
 "status": "INVALID",
 "reason": "SEQUENCE_GAP"
}
```

Sequence is {2}, not 1..N (21), beating the first-flag fault (22).

## 166-stop-caller-flag

```json
{
 "status": "INVALID",
 "reason": "RESERVED_FLAG"
}
```

Kind 54 mask lacks flag 4 (not copied by the loader path); out-of-mask bit is RESERVED_FLAG.

## 167-epoll-nonwait-exit-flag

```json
{
 "status": "INVALID",
 "reason": "RESERVED_FLAG"
}
```

Kind 62 is BASE only; flag 128 is outside its mask.

## 168-file-nonwait-owner-flag

```json
{
 "status": "INVALID",
 "reason": "RESERVED_FLAG"
}
```

Kind 63 is BASE only; flag 512 is outside its mask.

## 169-unresolved-exit-read

```json
{
 "status": "INVALID",
 "reason": "RESERVED_FLAG"
}
```

Kind 66 does not generate flag 128; outside its mask.

## 170-failure-exit-retry

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

val=0x80207: hook 7 stage 2 is not an emitted hook/stage pair (hooks 1-6 only).

## 171-text-repeated-offset

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Offsets 0,32 (full chunks) then 32 again: repeated/out-of-order offset (expected 64).

## 172-text-phase-interleaving

```json
{
 "status": "VALID",
 "lifetimes": [],
 "run": {
  "writer_close_status": "OK",
  "writer_write_errors": 0,
  "nice_opt_in": false,
  "test_only_kinds_present": false,
  "records": [
   {
    "ts": 0,
    "end": 0,
    "pre0": 4702111234474983745,
    "pre1": 4702111234474983745,
    "slp0": 4702111234474983745,
    "slp1": 4702111234474983745,
    "pid": 0,
    "val": 2,
    "seq": 0,
    "kind": 71,
    "flags": 17
   },
   {
    "ts": 0,
    "end": 0,
    "pre0": 4702111234474983745,
    "pre1": 4702111234474983745,
    "slp0": 4702111234474983745,
    "slp1": 4702111234474983745,
    "pid": 0,
    "val": 2,
    "seq": 0,
    "kind": 71,
    "flags": 18
   },
   {
    "ts": 0,
    "end": 32,
    "pre0": 66,
    "pre1": 0,
    "slp0": 0,
    "slp1": 0,
    "pid": 0,
    "val": 2,
    "seq": 0,
    "kind": 71,
    "flags": 17
   },
   {
    "ts": 0,
    "end": 32,
    "pre0": 67,
    "pre1": 0,
    "slp0": 0,
    "slp1": 0,
    "pid": 0,
    "val": 2,
    "seq": 0,
    "kind": 71,
    "flags": 18
   },
   {
    "ts": 100,
    "end": 100,
    "pre0": 0,
    "pre1": 110,
    "slp0": 0,
    "slp1": 0,
    "pid": 0,
    "val": 0,
    "seq": 0,
    "kind": 78,
    "flags": 16
   }
  ]
 }
}
```

Start and stop messages are keyed separately by phase, so interleaving is legal: each is full chunk + terminating 'B'/'C' chunk. Category 2 is descriptive only; VALID with all five records in physical order.

## 173-multiple-invalid-messages

```json
{
 "status": "INVALID",
 "reason": "RUN_INVALID_RECORD"
}
```

Two complete distinct kind-72 messages are each preserved; any kind 72 gives priority 11, all earlier checks clean.

## 174-ftrace-plus-one

```json
{
 "status": "INVALID",
 "reason": "SETTING_UNSAFE"
}
```

'+1' matches the integer grammar but is not exactly the bytes '1'; no trimming/normalising.

## 175-priority-unfinished-writer

```json
{
 "status": "INVALID",
 "reason": "UNFINISHED"
}
```

No kind 78 (5) beats unknown close status (8).

## 176-dependency-two-terminals

```json
{
 "status": "INVALID",
 "reason": "TERMINAL_DUPLICATE"
}
```

Two kind 78 (6); the single-terminal equality rule for kind 53 is not evaluated.

## 177-terminal-result-two

```json
{
 "status": "INVALID",
 "reason": "TERMINAL_FAILED"
}
```

Terminal val=2 (16); writer inputs are clean.

## 178-second-lifetime-first

```json
{
 "status": "INVALID",
 "reason": "FIRST_FLAG"
}
```

Lifetime 1 (ts 20 > exit 10) has seq 1 without flag 8; no ts tie, so no ambiguity.

## Ambiguities

none
