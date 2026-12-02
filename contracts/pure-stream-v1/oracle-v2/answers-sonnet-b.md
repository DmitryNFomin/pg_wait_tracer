## 66-skip-wrap

```json
{
 "status": "INVALID",
 "reason": "PROGRAM_SKIPPED"
}
```

Kind 69: end=1 equals (0-(2^64-1)) mod 2^64 and the name has a NUL, so it is well formed; any positive skip record invalidates the run (priority 13).

## 67-skip-delta

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 69 end=3 but (pre1-pre0) mod 2^64 = 2; the end/delta equality violation is a local field fault (priority 4), ahead of PROGRAM_SKIPPED (13).

## 68-skip-name

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 69 name bytes are all 0x01 with no NUL within 16 bytes: local fault (4) beats PROGRAM_SKIPPED (13).

## 69-unavailable-text

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 70 payload must be exactly the text 'skip counter unavailable'; 'unavailable' differs.

## 70-thread-reserved-count

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 77 producer id 13 is a reserved slot and must carry count zero; end=1 violates it.

## 71-thread-id

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 77 producer id must be 0-15; 16 is outside the domain (field restriction, not an unknown kind).

## 72-setting-category

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 71 val outside 1-4 is explicitly FIELD_COMBINATION.

## 73-optin-duplicate

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Category 4 must occur exactly once; two records violate the category-4 count rule.

## 74-process-pid

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Process records (kind 30 here) require positive pid; pid=0 is a local fault.

## 75-positive-sequence

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 30 is a sequenced kind requiring seq>=1; seq=0 is a local fault (FIRST_FLAG, priority 22, does not apply).

## 76-diagnostic-sequence

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 2 is unsequenced and requires seq=0; seq=1 is a local fault (its flags 0 are allowed).

## 77-run-identity

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Run-level kind 73 requires pid=0; pid=7 violates it.

## 78-run-sequence

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Run-level kind 73 requires seq=0; seq=1 violates it.

## 79-ordinary-mode-bit

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 30 allows flag 8 but requires BASE flag 16; missing 16 is FIELD_COMBINATION (priority 4), which beats FIRST_FLAG.

## 80-point-pre

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 1 is a point snapshot requiring pre0=pre1; pre0=0, pre1=1.

## 81-point-sleep

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 32 is a point snapshot requiring slp0=slp1; slp0=0, slp1=1.

## 82-point-stamps

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 30 requires ts=end; 10 != 11.

## 83-marker-word

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 31 requires val=0; val=1.

## 84-exit-state

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 50 val (retained store state) must be 0, 1 or 2; 3 is invalid.

## 85-span-zero-start

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Span kind 20 requires 0<ts<=end; ts=0.

## 86-span-reversed

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Span kind 20 requires ts<=end; 10>9.

## 87-known-epoll-zero

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 20 without flag 256 requires a nonzero word; val=0.

## 88-known-file-class

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 22 without flag 256 requires val>>24=10; val=1 (flag 128 present, 256 absent).

## 89-both-word-flags

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 20 flags 128 and 256 together are forbidden (both within the allowed mask, so FIELD_COMBINATION).

## 90-stop-end-flag

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 53 requires flags 32 and 2048 plus BASE; 32 is missing (2072 = 2048+16+8).

## 91-stop-boundary-flag

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 54 requires flags 32 and 2048 plus BASE; 2048 is missing (56 = 32+16+8).

## 92-unresolved-end-flag

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 66 requires flag 32 plus BASE; flags 24 lack it.

## 93-unresolved-caller-word

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 66 with flag 4 and a known word needs val>>24=10; val=1 (flags 60 = 32+16+8+4).

## 94-nonwait-epoll-word

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 62 requires val=0; val=1.

## 95-nonwait-file-word

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 63 requires val>>24 != 10; 167772161 = 0x0A000001 has high byte 10.

## 96-entry-missing-syscall

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 67 syscall must be 17, 18, 232, 295, 296 or 426; 999 is not.

## 97-refusal-sequence

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 65 requires seq=1 and flags exactly 24; seq 2 is FIELD_COMBINATION (flags 16 also lack 8); ADMISSION_REFUSED (12) ranks later.

## 98-refusal-reason

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 65 val must be 1 or 2; 3 is a local fault ranking above ADMISSION_REFUSED.

## 99-refusal-unused

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 65 requires end=0; end=1 is a local fault ranking above ADMISSION_REFUSED.

## 100-diagnostic-accounting

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 2 requires all accounting fields zero; pre0=1.

## 101-scheduler-word

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 42 requires val=0; val=1.

## 102-scheduler-stamps

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 40 requires ts=end; 10 != 11.

## 103-stop-53-stamp

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 53 end must equal the terminal ts; end=99, terminal ts=100 (explicitly FIELD_COMBINATION, not LIFETIME_STRUCTURE).

## 104-stop-54-stamp

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 54 end must equal the terminal ts; end=99, terminal ts=100.

## 105-stop-61-stamp

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 61 reason 3 must close at the terminal stop stamp; end=99 != 100.

## 106-stop-68-stamp

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 68 reason 3 must close at the terminal stop stamp; end=99 != 100.

## 107-exit-61-stamp

```json
{
 "status": "INVALID",
 "reason": "LIFETIME_STRUCTURE"
}
```

Kind 61 reason 2 ends at 19 (observation stamp 19 < exit 20, so lifetime 0) but must close at the kind-50 stamp 20; section 7 makes exit-stamp relationship violations LIFETIME_STRUCTURE (18).

## 108-exit-68-stamp

```json
{
 "status": "INVALID",
 "reason": "LIFETIME_STRUCTURE"
}
```

Kind 68 reason 2 ends at 19 but must close at its lifetime's kind-50 stamp 20; LIFETIME_STRUCTURE (18).

## 109-thread-stop-stamp

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 77 ts must equal the terminal ts; 99 != 100 (explicit FIELD_COMBINATION).

## 110-pending-stop-stamp

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 79 ts must equal the terminal ts; 99 != 100.

## 111-unused-run-payload

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 73 requires pre0 zero; pre0=1.

## 112-terminal-stamps

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 78 requires ts=end; 100 != 99.

## 113-terminal-completion

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 78 requires pre1>=ts; 99<100.

## 114-terminal-result-domain

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 78 val must be 0, 1 or 2; 3 is outside the domain (flags 48 are otherwise consistent).

## 115-terminal-result-flags

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 78 with nonzero val requires flags exactly 48; flags 16 lack the failed bit 32, which is within the mask, so FIELD_COMBINATION not RESERVED_FLAG.

## 116-terminal-write-count

```json
{
 "status": "INVALID",
 "reason": "WRITE_ERROR"
}
```

Terminal is otherwise valid; terminal pre0=1 is a positive write-error count (priority 10) although the external count is 0.

## 117-close-unknown

```json
{
 "status": "INVALID",
 "reason": "WRITER_STATUS_UNKNOWN"
}
```

Close status UNKNOWN is priority 8 regardless of the zero count.

## 118-text-interleaving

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
    "pre0": 49,
    "pre1": 0,
    "slp0": 0,
    "slp1": 0,
    "pid": 0,
    "val": 1,
    "seq": 0,
    "kind": 71,
    "flags": 17
   },
   {
    "ts": 0,
    "end": 0,
    "pre0": 8241996810829983606,
    "pre1": 121,
    "slp0": 0,
    "slp1": 0,
    "pid": 0,
    "val": 3,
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
    "end": 0,
    "pre0": 7954890096655100260,
    "pre1": 116,
    "slp0": 0,
    "slp1": 0,
    "pid": 0,
    "val": 2,
    "seq": 0,
    "kind": 71,
    "flags": 18
   },
   {
    "ts": 0,
    "end": 0,
    "pre0": 49,
    "pre1": 0,
    "slp0": 0,
    "slp1": 0,
    "pid": 0,
    "val": 1,
    "seq": 0,
    "kind": 71,
    "flags": 17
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

Category 2 uname message is 32 'A' chunk plus offset-32 chunk 'B' (33 bytes, terminated); interleaving across keys is allowed.  
Stop uname 'different' is descriptive only; repeated identical ftrace '1' start is not conflicting; ftrace '1' and preemption 'voluntary' are safe.  
No process records so lifetimes is empty; run.records keeps physical order including terminal.

## 119-text-orphan

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 71 val 2 message begins at offset 32 with no offset-zero chunk: missing offset.

## 120-text-skip

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

A full 32-byte chunk at offset 0 needs offset 32 next; offset 64 skips it and the message never terminates.

## 121-text-restart

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

A full non-NUL chunk leaves the message unterminated; a new offset-zero chunk with the same key restarts it, which is rejected.

## Ambiguities

none
