## 01-two-lifetimes

```json
{
  "status": "VALID",
  "lifetimes": [
    {
      "pid": 7,
      "lifetime_index": 0,
      "exit_stamp": 20,
      "observations": [
        {
          "ts": 10,
          "end": 4096,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 1,
          "seq": 1,
          "kind": 1,
          "flags": 24
        },
        {
          "ts": 11,
          "end": 4100,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 2,
          "kind": 1,
          "flags": 16
        },
        {
          "ts": 12,
          "end": 18,
          "pre0": 0,
          "pre1": 2,
          "slp0": 0,
          "slp1": 3,
          "pid": 7,
          "val": 2,
          "seq": 3,
          "kind": 20,
          "flags": 16
        },
        {
          "ts": 20,
          "end": 20,
          "pre0": 2,
          "pre1": 2,
          "slp0": 3,
          "slp1": 3,
          "pid": 7,
          "val": 0,
          "seq": 4,
          "kind": 50,
          "flags": 16
        }
      ]
    },
    {
      "pid": 7,
      "lifetime_index": 1,
      "exit_stamp": 40,
      "observations": [
        {
          "ts": 30,
          "end": 30,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 3,
          "seq": 1,
          "kind": 32,
          "flags": 24
        },
        {
          "ts": 40,
          "end": 40,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 2,
          "kind": 50,
          "flags": 16
        }
      ]
    }
  ],
  "run": {
    "writer_close_status": "OK",
    "writer_write_errors": 0,
    "nice_opt_in": false,
    "test_only_kinds_present": false,
    "records": [
      {
        "ts": 50,
        "end": 50,
        "pre0": 0,
        "pre1": 60,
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

Pid 7 has lifetimes 0 and 1 ending at 20 and 40. Raw words, addresses, flags and accounting snapshots remain unchanged.

## 02-reuse-delayed-exit

```json
{
  "status": "VALID",
  "lifetimes": [
    {
      "pid": 7,
      "lifetime_index": 0,
      "exit_stamp": 20,
      "observations": [
        {
          "ts": 10,
          "end": 10,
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
          "ts": 20,
          "end": 20,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 2,
          "kind": 50,
          "flags": 16
        }
      ]
    },
    {
      "pid": 7,
      "lifetime_index": 1,
      "exit_stamp": 40,
      "observations": [
        {
          "ts": 30,
          "end": 30,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 9,
          "seq": 1,
          "kind": 32,
          "flags": 24
        },
        {
          "ts": 40,
          "end": 40,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 2,
          "kind": 50,
          "flags": 16
        }
      ]
    }
  ],
  "run": {
    "writer_close_status": "OK",
    "writer_write_errors": 0,
    "nice_opt_in": false,
    "test_only_kinds_present": false,
    "records": [
      {
        "ts": 50,
        "end": 50,
        "pre0": 0,
        "pre1": 60,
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

Pid 7 has lifetimes ending at 20 and 40. Assignment uses ts against all exit stamps, so delayed physical delivery of the first exit does not merge the lifetimes.

## 03-sequence-gap

```json
{
  "status": "INVALID",
  "reason": "SEQUENCE_GAP"
}
```

Positive sequences are 1 and 3, so they are not exactly 1 through N.

## 04-sequence-duplicate

```json
{
  "status": "INVALID",
  "reason": "SEQUENCE_DUPLICATE"
}
```

Two distinct records in the same lifetime carry positive sequence 2; identical stamps do not permit deduplication.

## 05-first-flag-missing

```json
{
  "status": "INVALID",
  "reason": "FIRST_FLAG"
}
```

Sequence 1 requires flag 8, which is absent.

## 06-first-flag-misplaced

```json
{
  "status": "INVALID",
  "reason": "FIRST_FLAG"
}
```

Flag 8 is forbidden on sequence 2.

## 07-only-stop-observation

```json
{
  "status": "VALID",
  "lifetimes": [
    {
      "pid": 7,
      "lifetime_index": 0,
      "exit_stamp": null,
      "observations": [
        {
          "ts": 10,
          "end": 30,
          "pre0": 0,
          "pre1": 2,
          "slp0": 0,
          "slp1": 5,
          "pid": 7,
          "val": 1,
          "seq": 1,
          "kind": 53,
          "flags": 2104
        }
      ]
    }
  ],
  "run": {
    "writer_close_status": "OK",
    "writer_write_errors": 0,
    "nice_opt_in": false,
    "test_only_kinds_present": false,
    "records": [
      {
        "ts": 30,
        "end": 30,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 0,
        "seq": 0,
        "kind": 79,
        "flags": 16
      },
      {
        "ts": 30,
        "end": 30,
        "pre0": 0,
        "pre1": 40,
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

Pid 7 has one open lifetime with only kind 53, sequence 1 and flag 8. Its end and the pending stamp equal terminal stop 30; no process exit is inferred.

## 08-terminal-missing

```json
{
  "status": "INVALID",
  "reason": "UNFINISHED"
}
```

Kind 79 is pending evidence, not the required kind-78 terminal. Terminal-dependent stamp checks are not evaluated without a single terminal.

## 09-terminal-not-last

```json
{
  "status": "INVALID",
  "reason": "TERMINAL_NOT_LAST"
}
```

The single terminal is followed by a physical counter record.

## 10-terminal-duplicated

```json
{
  "status": "INVALID",
  "reason": "TERMINAL_DUPLICATE"
}
```

Two physical kind-78 records violate the unique-terminal requirement. Priority 6 precedes terminal-position checks, which require a single terminal.

## 100-diagnostic-accounting

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-2 store witnesses require all four accounting fields to be zero.

## 101-scheduler-word

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-42 scheduler wake evidence requires val=0.

## 102-scheduler-stamps

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-40 switch-out evidence requires ts=end.

## 103-stop-53-stamp

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

With a single terminal present, kind-53 end must equal terminal stop 100; its end is 99. Section 7 assigns this boundary mismatch to FIELD_COMBINATION.

## 104-stop-54-stamp

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

With a single terminal present, kind-54 end must equal terminal stop 100; its end is 99. Section 7 assigns this boundary mismatch to FIELD_COMBINATION.

## 105-stop-61-stamp

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-61 reason 3 must close at terminal stop 100, but closes at 99; this stop-boundary mismatch is FIELD_COMBINATION.

## 106-stop-68-stamp

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-68 reason 3 must close at terminal stop 100, but closes at 99; this stop-boundary mismatch is FIELD_COMBINATION.

## 107-exit-61-stamp

```json
{
  "status": "INVALID",
  "reason": "LIFETIME_STRUCTURE"
}
```

Kind-61 reason 2 must close exactly at its lifetime's exit stamp 20, but its end is 19.

## 108-exit-68-stamp

```json
{
  "status": "INVALID",
  "reason": "LIFETIME_STRUCTURE"
}
```

Kind-68 reason 2 must close exactly at its lifetime's exit stamp 20, but its end is 19.

## 109-thread-stop-stamp

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-77 ts must equal the single terminal's stop stamp; 99 differs from 100.

## 11-terminal-nonzero

```json
{
  "status": "INVALID",
  "reason": "TERMINAL_FAILED"
}
```

The well-formed terminal declares native result 1 with flags 48; no accompanying invalidation record is required.

## 110-pending-stop-stamp

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-79 ts must equal the single terminal's stop stamp; 99 differs from 100.

## 111-unused-run-payload

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-73 accounting payload fields are unassigned and must be zero; pre0 is nonzero.

## 112-terminal-stamps

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 78 requires ts=end; the terminal has 100 and 99.

## 113-terminal-completion

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-78 completion stamp pre1 must be at least ts; 99 precedes stop 100.

## 114-terminal-result-domain

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-78 native result is restricted to 0, 1 or 2. Result 3 is a priority-4 grammar fault before terminal failure at 16.

## 115-terminal-result-flags

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

A nonzero kind-78 result requires flags exactly 48. Missing failed flag 32 is a priority-4 combination fault before terminal failure at 16.

## 116-terminal-write-count

```json
{
  "status": "INVALID",
  "reason": "WRITE_ERROR"
}
```

Terminal pre0 reports a positive write-error count; an external count of zero does not override it.

## 117-close-unknown

```json
{
  "status": "INVALID",
  "reason": "WRITER_STATUS_UNKNOWN"
}
```

The supplied close status is UNKNOWN, even though the final write-error count is available and zero.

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

There are no process lifetimes. Text assembly is independent by kind, category and phase; interleaved uname chunks complete, changed uname bytes are informational, and identical repeated ftrace settings do not conflict.

## 119-text-orphan

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

A text message must start at byte offset zero; offset 32 is an orphan continuation.

## 12-writer-close-failure

```json
{
  "status": "INVALID",
  "reason": "WRITER_CLOSE_FAILED"
}
```

External close status ERROR invalidates the run despite a success terminal.

## 120-text-skip

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

A full offset-zero text chunk requires the next same-key offset to be 32, not 64.

## 121-text-restart

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

An offset-zero chunk cannot restart a message whose prior full chunk has not terminated.

## 122-text-unterminated

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

The full 32-byte text chunk contains no NUL and has no subsequent terminating chunk.

## 123-text-padding

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

After the first NUL in a text chunk, every remaining byte must be zero; the later B violates padding.

## 124-text-phase

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Text flags must be exactly 17 or 18. Both phase bits together are a forbidden combination within the permitted mask.

## 125-ftrace-unsafe

```json
{
  "status": "INVALID",
  "reason": "SETTING_UNSAFE"
}
```

The text -1 satisfies the decimal grammar, but ftrace safety requires the exact bytes 1.

## 126-ftrace-change

```json
{
  "status": "INVALID",
  "reason": "SETTINGS_CHANGED"
}
```

Ftrace changes from 0 to 1. Setting change at priority 14 precedes the unsafe start value at 15.

## 127-same-phase-change

```json
{
  "status": "INVALID",
  "reason": "SETTINGS_CHANGED"
}
```

Two completed start-phase category-3 messages conflict, even though both values are individually permitted.

## 128-optin-after-process

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Category-4 opt-in must precede every process record; the earlier kind-2 witness violates placement.

## 129-optin-after-pending

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Category-4 opt-in must precede every kind-79 pending record; it occurs afterward.

## 13-unknown-kind

```json
{
  "status": "INVALID",
  "reason": "UNKNOWN_KIND"
}
```

Kind 81 is outside the enumerated grammar.

## 130-optin-stop-phase

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Category 4 permits only start phase with flags 17; no stop-phase counterpart is permitted.

## 131-optin-spelling

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Category 4 requires the exact bytes nice=-10;optin=1; a requested nice value of -5 is not accepted.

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

Pid 3 has a diagnostic-only open lifetime, pid 7 ends at 20, and pid 8 has an open lifetime. Tied sequenced observations precede witnesses and sort by sequence; tied witnesses retain physical order, and another pid at 20 is unambiguous.

## 133-exit-not-final

```json
{
  "status": "INVALID",
  "reason": "LIFETIME_STRUCTURE"
}
```

The kind-50 exit has sequence 2, but its lifetime also contains sequence 3 at the same stamp. Exit must be the final sequenced record.

## 134-span-crosses-exit

```json
{
  "status": "INVALID",
  "reason": "LIFETIME_STRUCTURE"
}
```

The span is assigned by start ts=10 to the lifetime ending at 20, but extends to 21. Lifetime structure at priority 18 precedes the resulting sequence regression at 20.

## 135-span-order-regression

```json
{
  "status": "INVALID",
  "reason": "SEQUENCE_REGRESSION"
}
```

Span ordering uses end=30, so sequence 1 has a strictly later observation stamp than sequence 2 at 20.

## 136-refusal-missing-first

```json
{
  "status": "INVALID",
  "reason": "ADMISSION_REFUSED"
}
```

Missing flag 8 on a seq=1 refusal is individually FIRST_FLAG, not FIELD_COMBINATION. The kind-65 admission refusal at priority 12 precedes FIRST_FLAG at 22.

## 137-dependency-no-terminal

```json
{
  "status": "INVALID",
  "reason": "UNFINISHED"
}
```

There is no kind-78 terminal. The kind-53 stop equality is not evaluated because its single-terminal dependency does not exist.

## 138-failure-high-payload

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-60 val bits 20 through 31 must be zero; bit 20 is set. This payload fault is FIELD_COMBINATION.

## 139-failure-file-syscall

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-60 return-address hook 6 requires one of the five file syscalls, not epoll syscall 232.

## 14-kind-scoped-reserved-flag

```json
{
  "status": "INVALID",
  "reason": "RESERVED_FLAG"
}
```

Flag 2 is outside kind 30's allowed BASE mask; phase bits are kind-scoped.

## 140-failure-zero-address

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-60 hooks 1 through 5 require end=slp1 and a nonzero address; equal zero addresses still violate the rule.

## 141-diagnostic-mode-missing

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-64 pointer witnesses require flags exactly 16; a missing required bit is FIELD_COMBINATION.

## 142-disabled-kind

```json
{
  "status": "INVALID",
  "reason": "UNKNOWN_KIND"
}
```

Kind 51 belongs only to a disabled mutant and is outside this profile's grammar.

## 143-removed-kind

```json
{
  "status": "INVALID",
  "reason": "UNKNOWN_KIND"
}
```

Removed run kind 74 is outside the enumerated grammar.

## 144-text-stamp

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-71 text chunks require ts=0; the timestamp is nonzero.

## 145-invalid-text-category

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-72 invalidation text requires val=0. Its local category fault at priority 4 precedes RUN_INVALID_RECORD at 11.

## 146-pending-payload

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 79 requires all four payload fields to be zero; pre1 is nonzero.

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

There are no process lifetimes. A zero-stop success terminal is sufficient for VALID under this profile; it does not prove that recording occurred or authorize a computed number.

## 148-priority-malformed-kind

```json
{
  "status": "INVALID",
  "reason": "MALFORMED_INPUT"
}
```

The boolean seq is malformed at the section-11 fixture adapter; no bytes are invented for it. Priority 1 precedes the coexisting unknown kind at 2.

## 149-priority-kind-flag

```json
{
  "status": "INVALID",
  "reason": "UNKNOWN_KIND"
}
```

Kind 81 is unknown at priority 2, preceding the kind-30 reserved flag at 3.

## 15-high-flag-bit

```json
{
  "status": "INVALID",
  "reason": "RESERVED_FLAG"
}
```

Flag bit 12 is reserved for every kind.

## 150-priority-flag-field

```json
{
  "status": "INVALID",
  "reason": "RESERVED_FLAG"
}
```

Kind 30 carries disallowed flag 2. Priority 3 precedes the unequal point-snapshot fields at 4.

## 151-priority-field-unfinished

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 69 requires end>0; the zero delta violates local grammar. Priority 4 precedes the missing terminal at 5 and skip refusal at 13.

## 152-priority-duplicate-writer

```json
{
  "status": "INVALID",
  "reason": "TERMINAL_DUPLICATE"
}
```

Two terminals violate priority 6, before unknown writer status at 8. Single-terminal-dependent checks are not evaluated.

## 153-priority-position-writer

```json
{
  "status": "INVALID",
  "reason": "TERMINAL_NOT_LAST"
}
```

A counter physically follows the sole terminal. Priority 7 precedes unknown writer status at 8.

## 154-priority-unknown-close

```json
{
  "status": "INVALID",
  "reason": "WRITER_STATUS_UNKNOWN"
}
```

The final error count is null. Priority 8 for unavailable writer evidence precedes close failure at 9.

## 155-priority-close-write

```json
{
  "status": "INVALID",
  "reason": "WRITER_CLOSE_FAILED"
}
```

Close status ERROR is priority 9, preceding the positive write-error count at 10.

## 156-priority-write-invalid

```json
{
  "status": "INVALID",
  "reason": "WRITE_ERROR"
}
```

The positive external write-error count is priority 10, preceding the explicit kind-72 invalidation at 11.

## 157-priority-refusal-skip

```json
{
  "status": "INVALID",
  "reason": "ADMISSION_REFUSED"
}
```

The well-formed kind-65 refusal is priority 12, preceding the positive program skip at 13.

## 158-priority-skip-settings

```json
{
  "status": "INVALID",
  "reason": "PROGRAM_SKIPPED"
}
```

The positive kind-69 delta is priority 13, preceding changed settings at 14.

## 159-priority-unsafe-terminal

```json
{
  "status": "INVALID",
  "reason": "SETTING_UNSAFE"
}
```

Preemption model full is unsafe at priority 15, preceding terminal result 2 failure at 16.

## 16-refusal-and-failed-run

```json
{
  "status": "INVALID",
  "reason": "RUN_INVALID_RECORD"
}
```

Kind 72 is present. Its priority 11 precedes admission refusal at 12 and terminal failure at 16.

## 160-priority-terminal-ambiguity

```json
{
  "status": "INVALID",
  "reason": "TERMINAL_FAILED"
}
```

The terminal declares failure at priority 16, preceding equal same-pid exit-stamp ambiguity at 17.

## 161-priority-ambiguity-structure

```json
{
  "status": "INVALID",
  "reason": "LIFETIME_AMBIGUOUS"
}
```

Pid 1 has equal exit stamps, satisfying priority 17. This precedes pid 2's nonfinal exit sequence at priority 18.

## 162-priority-structure-duplicate

```json
{
  "status": "INVALID",
  "reason": "LIFETIME_STRUCTURE"
}
```

The exit has sequence 2 while later sequence 3 remains in the same lifetime. Priority 18 precedes duplicated sequence 3 at 19.

## 163-priority-duplicate-regression

```json
{
  "status": "INVALID",
  "reason": "SEQUENCE_DUPLICATE"
}
```

Sequence 2 occurs twice. Duplicate detection at priority 19 precedes its observation-stamp regression against sequence 3 at 20.

## 164-priority-regression-gap

```json
{
  "status": "INVALID",
  "reason": "SEQUENCE_REGRESSION"
}
```

Sequence 1 is later than sequence 3 by observation stamp. Priority 20 precedes the missing sequence 2 at 21.

## 165-priority-gap-first

```json
{
  "status": "INVALID",
  "reason": "SEQUENCE_GAP"
}
```

The only positive sequence is 2, so the sequence set does not begin at 1. Priority 21 precedes misplaced first flag 8 at 22.

## 166-stop-caller-flag

```json
{
  "status": "INVALID",
  "reason": "RESERVED_FLAG"
}
```

Kind 54 does not permit caller-match flag 4; the stop loader path omits it.

## 167-epoll-nonwait-exit-flag

```json
{
  "status": "INVALID",
  "reason": "RESERVED_FLAG"
}
```

Kind 62 permits BASE only; exit-read flag 128 is outside its mask.

## 168-file-nonwait-owner-flag

```json
{
  "status": "INVALID",
  "reason": "RESERVED_FLAG"
}
```

Kind 63 permits BASE only; ownership-unknown flag 512 is outside its mask.

## 169-unresolved-exit-read

```json
{
  "status": "INVALID",
  "reason": "RESERVED_FLAG"
}
```

Kind 66 does not permit exit-read flag 128 on the unresolved path.

## 17-refusal-and-success-terminal

```json
{
  "status": "INVALID",
  "reason": "ADMISSION_REFUSED"
}
```

A well-formed kind-65 pointer-admission refusal invalidates the run even with a success terminal.

## 170-failure-exit-retry

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 60 permits only the six listed hook/stage pairs. Exit-retry hook 7 emits no second kind-60 failure.

## 171-text-repeated-offset

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

After full chunks at offsets 0 and 32, the next offset must be 64; repeating 32 violates text assembly.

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

There are no process lifetimes. Start and stop uname messages assemble independently by phase and both terminate at offset 32; their different informational contents do not invalidate the run.

## 173-multiple-invalid-messages

```json
{
  "status": "INVALID",
  "reason": "RUN_INVALID_RECORD"
}
```

Both same-phase messages terminate correctly and are preserved as distinct invalidations. Any kind 72 independently invalidates the whole run at priority 11.

## 174-ftrace-plus-one

```json
{
  "status": "INVALID",
  "reason": "SETTING_UNSAFE"
}
```

Ftrace +1 is syntactically a signed decimal integer, but safety requires exact bytes 1, without numerical normalization.

## 175-priority-unfinished-writer

```json
{
  "status": "INVALID",
  "reason": "UNFINISHED"
}
```

No terminal is present. Priority 5 precedes unknown writer close status at 8.

## 176-dependency-two-terminals

```json
{
  "status": "INVALID",
  "reason": "TERMINAL_DUPLICATE"
}
```

Two terminals trigger priority 6. The retained stop span is not compared with either stop because its equality rule requires a single terminal, so no priority-4 boundary fault is inferred.

## 177-terminal-result-two

```json
{
  "status": "INVALID",
  "reason": "TERMINAL_FAILED"
}
```

Native result 2 with flags 48 is a well-formed failed terminal, which invalidates the run even without other evidence.

## 178-second-lifetime-first

```json
{
  "status": "INVALID",
  "reason": "FIRST_FLAG"
}
```

Pid 7's first lifetime ends at 10. Its open successor starts at ts=20 with seq=1 and therefore independently requires flag 8.

## 18-positive-skip-counter

```json
{
  "status": "INVALID",
  "reason": "PROGRAM_SKIPPED"
}
```

Kind 69 declares the valid positive skip delta 6 minus 4, which invalidates the whole run.

## 19-settings-changed

```json
{
  "status": "INVALID",
  "reason": "SETTINGS_CHANGED"
}
```

Category 3 changes from none to voluntary between phases. Both values are individually safe, but the change invalidates the run.

## 20-nice-opt-in-and-diagnostics

```json
{
  "status": "VALID",
  "lifetimes": [
    {
      "pid": 7,
      "lifetime_index": 0,
      "exit_stamp": null,
      "observations": [
        {
          "ts": 10,
          "end": 10,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 1,
          "kind": 30,
          "flags": 24
        }
      ]
    }
  ],
  "run": {
    "writer_close_status": "OK",
    "writer_write_errors": 0,
    "nice_opt_in": true,
    "test_only_kinds_present": false,
    "records": [
      {
        "ts": 0,
        "end": 0,
        "pre0": 3472606529396631918,
        "pre1": 3548113480641965883,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 4,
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
        "pre0": 8243112480108406132,
        "pre1": 7103854,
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
        "pre0": 1701736302,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 3,
        "seq": 0,
        "kind": 71,
        "flags": 17
      },
      {
        "ts": 20,
        "end": 20,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 0,
        "seq": 0,
        "kind": 79,
        "flags": 16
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
        "flags": 18
      },
      {
        "ts": 0,
        "end": 0,
        "pre0": 8243112480108406132,
        "pre1": 7103854,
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
        "pre0": 1701736302,
        "pre1": 0,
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
        "end": 0,
        "pre0": 8462091215828511603,
        "pre1": 7020677651335836782,
        "slp0": 7308324465885667702,
        "slp1": 0,
        "pid": 0,
        "val": 0,
        "seq": 0,
        "kind": 70,
        "flags": 16
      },
      {
        "ts": 0,
        "end": 3,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 0,
        "seq": 0,
        "kind": 73,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 20,
        "pre0": 0,
        "pre1": 30,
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

The opt-in precedes all process and pending records, and endpoint settings agree. Pid 7 has one open lifetime; unavailable skip evidence and positive missing-wake evidence are retained without inferred counters or totals.

## 21-thread-counters

```json
{
  "status": "VALID",
  "lifetimes": [
    {
      "pid": 7,
      "lifetime_index": 0,
      "exit_stamp": null,
      "observations": [
        {
          "ts": 10,
          "end": 10,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 1,
          "kind": 30,
          "flags": 24
        }
      ]
    }
  ],
  "run": {
    "writer_close_status": "OK",
    "writer_write_errors": 0,
    "nice_opt_in": false,
    "test_only_kinds_present": false,
    "records": [
      {
        "ts": 20,
        "end": 5,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 0,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 4,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 1,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 0,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 2,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 0,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 3,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 0,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 4,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 0,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 5,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 0,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 6,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 0,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 7,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 0,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 8,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 0,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 9,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 0,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 10,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 0,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 11,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 2,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 12,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 0,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 13,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 0,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 14,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 0,
        "pre0": 0,
        "pre1": 0,
        "slp0": 0,
        "slp1": 0,
        "pid": 0,
        "val": 15,
        "seq": 0,
        "kind": 77,
        "flags": 16
      },
      {
        "ts": 20,
        "end": 20,
        "pre0": 0,
        "pre1": 30,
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

Pid 7 has one open lifetime with sequence 1. Kind-77 records stay in physical run order, match terminal stop 20, and do not consume process sequences; reserved producer slots have zero counts.

## 22-test-only-kinds

```json
{
  "status": "VALID",
  "lifetimes": [
    {
      "pid": 7,
      "lifetime_index": 0,
      "exit_stamp": 20,
      "observations": [
        {
          "ts": 10,
          "end": 10,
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
          "ts": 11,
          "end": 8192,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 5,
          "seq": 0,
          "kind": 2,
          "flags": 0
        },
        {
          "ts": 11,
          "end": 8192,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 5,
          "seq": 0,
          "kind": 2,
          "flags": 0
        },
        {
          "ts": 12,
          "end": 12,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 0,
          "kind": 40,
          "flags": 1
        },
        {
          "ts": 13,
          "end": 13,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 0,
          "kind": 41,
          "flags": 0
        },
        {
          "ts": 14,
          "end": 14,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 0,
          "kind": 40,
          "flags": 0
        },
        {
          "ts": 15,
          "end": 15,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 0,
          "kind": 42,
          "flags": 0
        },
        {
          "ts": 16,
          "end": 16,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 0,
          "kind": 41,
          "flags": 0
        },
        {
          "ts": 17,
          "end": 4096,
          "pre0": 4096,
          "pre1": 123,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 1,
          "seq": 0,
          "kind": 64,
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
          "seq": 2,
          "kind": 50,
          "flags": 16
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
        "ts": 30,
        "end": 30,
        "pre0": 0,
        "pre1": 40,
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

Pid 7 has one lifetime ending at 20. All five test-only kinds retain their own flags and payloads, and both identical witnesses remain distinct; test_only_kinds_present is true.

## 23-raw-field-roles

```json
{
  "status": "VALID",
  "lifetimes": [
    {
      "pid": 7,
      "lifetime_index": 0,
      "exit_stamp": 80,
      "observations": [
        {
          "ts": 10,
          "end": 4096,
          "pre0": 18446744073709551602,
          "pre1": 1,
          "slp0": 1107968,
          "slp1": 4096,
          "pid": 7,
          "val": 524801,
          "seq": 1,
          "kind": 60,
          "flags": 24
        },
        {
          "ts": 10,
          "end": 20,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 2,
          "kind": 20,
          "flags": 272
        },
        {
          "ts": 25,
          "end": 4096,
          "pre0": 18446744073709551602,
          "pre1": 1,
          "slp0": 1052928,
          "slp1": 4096,
          "pid": 7,
          "val": 524802,
          "seq": 3,
          "kind": 60,
          "flags": 16
        },
        {
          "ts": 25,
          "end": 30,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 167772161,
          "seq": 4,
          "kind": 22,
          "flags": 148
        },
        {
          "ts": 35,
          "end": 40,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 2,
          "seq": 5,
          "kind": 66,
          "flags": 560
        },
        {
          "ts": 40,
          "end": 40,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 6,
          "kind": 30,
          "flags": 16
        },
        {
          "ts": 45,
          "end": 45,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 7,
          "kind": 31,
          "flags": 16
        },
        {
          "ts": 46,
          "end": 47,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 8,
          "kind": 62,
          "flags": 16
        },
        {
          "ts": 48,
          "end": 49,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 16909060,
          "seq": 9,
          "kind": 63,
          "flags": 16
        },
        {
          "ts": 50,
          "end": 4096,
          "pre0": 18446744073709551602,
          "pre1": 1,
          "slp0": 4352,
          "slp1": 4096,
          "pid": 7,
          "val": 525316,
          "seq": 10,
          "kind": 60,
          "flags": 16
        },
        {
          "ts": 50,
          "end": 60,
          "pre0": 3,
          "pre1": 1,
          "slp0": 1,
          "slp1": 0,
          "pid": 7,
          "val": 1,
          "seq": 11,
          "kind": 61,
          "flags": 16
        },
        {
          "ts": 60,
          "end": 8192,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 1,
          "seq": 12,
          "kind": 1,
          "flags": 80
        },
        {
          "ts": 61,
          "end": 65,
          "pre0": 2,
          "pre1": 2,
          "slp0": 3,
          "slp1": 3,
          "pid": 7,
          "val": 1,
          "seq": 13,
          "kind": 68,
          "flags": 16
        },
        {
          "ts": 70,
          "end": 70,
          "pre0": 2,
          "pre1": 2,
          "slp0": 3,
          "slp1": 3,
          "pid": 7,
          "val": 295,
          "seq": 14,
          "kind": 67,
          "flags": 16
        },
        {
          "ts": 75,
          "end": 80,
          "pre0": 2,
          "pre1": 2,
          "slp0": 3,
          "slp1": 3,
          "pid": 7,
          "val": 1,
          "seq": 15,
          "kind": 66,
          "flags": 1072
        },
        {
          "ts": 80,
          "end": 80,
          "pre0": 2,
          "pre1": 2,
          "slp0": 3,
          "slp1": 3,
          "pid": 7,
          "val": 0,
          "seq": 16,
          "kind": 50,
          "flags": 16
        }
      ]
    },
    {
      "pid": 8,
      "lifetime_index": 0,
      "exit_stamp": null,
      "observations": [
        {
          "ts": 90,
          "end": 100,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 8,
          "val": 167772162,
          "seq": 1,
          "kind": 54,
          "flags": 2104
        }
      ]
    },
    {
      "pid": 9,
      "lifetime_index": 0,
      "exit_stamp": null,
      "observations": [
        {
          "ts": 95,
          "end": 100,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 9,
          "val": 3,
          "seq": 1,
          "kind": 68,
          "flags": 24
        }
      ]
    }
  ],
  "run": {
    "writer_close_status": "OK",
    "writer_write_errors": 0,
    "nice_opt_in": false,
    "test_only_kinds_present": false,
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

Pid 7 ends at 80; pids 8 and 9 have open lifetimes. Spans order by end, addresses and failure payloads stay raw, termination closes at 80, and stop observations close at 100; no call-state reconstruction is required.

## 24-sequence-regression

```json
{
  "status": "INVALID",
  "reason": "SEQUENCE_REGRESSION"
}
```

Sequence 2 has observation stamp 30, later than sequence 3's stamp 20.

## 25-post-terminal-write-error

```json
{
  "status": "INVALID",
  "reason": "WRITE_ERROR"
}
```

The final external writer-error count is positive even though terminal pre0 is zero.

## 26-equal-exit-stamps

```json
{
  "status": "INVALID",
  "reason": "LIFETIME_AMBIGUOUS"
}
```

Two kind-50 records for pid 7 have equal ts. The mechanical ambiguity rule takes priority 17 over duplicate sequences at 19; no lifetime interpretation is attempted.

## 27-first-on-exit-stamp

```json
{
  "status": "INVALID",
  "reason": "LIFETIME_AMBIGUOUS"
}
```

A non-exit sequenced record has seq=1 and ts equal to the same pid's exit stamp. Priority 17 rejects this identity ambiguity before sequence duplication at 19.

## 28-reordered-within-lifetime

```json
{
  "status": "VALID",
  "lifetimes": [
    {
      "pid": 7,
      "lifetime_index": 0,
      "exit_stamp": 20,
      "observations": [
        {
          "ts": 10,
          "end": 4096,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 1,
          "seq": 1,
          "kind": 1,
          "flags": 24
        },
        {
          "ts": 11,
          "end": 4100,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 2,
          "kind": 1,
          "flags": 16
        },
        {
          "ts": 12,
          "end": 18,
          "pre0": 0,
          "pre1": 2,
          "slp0": 0,
          "slp1": 3,
          "pid": 7,
          "val": 2,
          "seq": 3,
          "kind": 20,
          "flags": 16
        },
        {
          "ts": 20,
          "end": 20,
          "pre0": 2,
          "pre1": 2,
          "slp0": 3,
          "slp1": 3,
          "pid": 7,
          "val": 0,
          "seq": 4,
          "kind": 50,
          "flags": 16
        }
      ]
    },
    {
      "pid": 7,
      "lifetime_index": 1,
      "exit_stamp": 40,
      "observations": [
        {
          "ts": 30,
          "end": 30,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 3,
          "seq": 1,
          "kind": 32,
          "flags": 24
        },
        {
          "ts": 40,
          "end": 40,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 2,
          "kind": 50,
          "flags": 16
        }
      ]
    }
  ],
  "run": {
    "writer_close_status": "OK",
    "writer_write_errors": 0,
    "nice_opt_in": false,
    "test_only_kinds_present": false,
    "records": [
      {
        "ts": 50,
        "end": 50,
        "pre0": 0,
        "pre1": 60,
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

Pid 7 has lifetimes ending at 20 and 40. Observation stamps restore sequence order despite the exchanged physical records; raw addresses are not ordering stamps.

## 29-unknown-word-nonzero

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Flag 256 requires val=0, but the epoll record carries val=5.

## 30-termination-bound-mismatch

```json
{
  "status": "INVALID",
  "reason": "LIFETIME_STRUCTURE"
}
```

Kind 66 with flag 1024 must close exactly at its lifetime's exit stamp 20; its end is 19.

## 31-writer-status-unknown

```json
{
  "status": "INVALID",
  "reason": "WRITER_STATUS_UNKNOWN"
}
```

The external final write-error count is null; terminal evidence cannot replace it.

## 32-malformed-sequence-boolean

```json
{
  "status": "INVALID",
  "reason": "MALFORMED_INPUT"
}
```

The fixture uses JSON true for seq. Section 11 rejects the logical type at the input adapter before serialisation, without coercing it to integer 1.

## 33-exact-chunk-invalid-text

```json
{
  "status": "INVALID",
  "reason": "RUN_INVALID_RECORD"
}
```

The full 32-byte kind-72 message is properly terminated by its offset-32 zero chunk. Its explicit invalidation at priority 11 precedes the failed terminal at 16.

## 34-unsafe-preemption

```json
{
  "status": "INVALID",
  "reason": "SETTING_UNSAFE"
}
```

The present preemption model full is outside none and voluntary, even though its endpoint values agree.

## 35-known-before-unknown-word

```json
{
  "status": "VALID",
  "lifetimes": [
    {
      "pid": 7,
      "lifetime_index": 0,
      "exit_stamp": null,
      "observations": [
        {
          "ts": 5,
          "end": 4096,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 5,
          "seq": 1,
          "kind": 1,
          "flags": 24
        },
        {
          "ts": 10,
          "end": 20,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 0,
          "seq": 2,
          "kind": 20,
          "flags": 272
        }
      ]
    }
  ],
  "run": {
    "writer_close_status": "OK",
    "writer_write_errors": 0,
    "nice_opt_in": false,
    "test_only_kinds_present": false,
    "records": [
      {
        "ts": 30,
        "end": 30,
        "pre0": 0,
        "pre1": 40,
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

Pid 7 has one open lifetime. The later flag-256 word remains the zero placeholder even though an earlier store supplied a known word.

## 36-ftrace-noninteger

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Category-1 text abc fails the complete signed-decimal ASCII grammar. Priority 4 applies before any setting safety check at 15.

## 37-ftrace-empty

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Empty category-1 text lacks the required decimal digits. Priority 4 applies before any setting safety check at 15.

## 38-file-entry-word

```json
{
  "status": "VALID",
  "lifetimes": [
    {
      "pid": 7,
      "lifetime_index": 0,
      "exit_stamp": null,
      "observations": [
        {
          "ts": 10,
          "end": 20,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 7,
          "val": 167772161,
          "seq": 1,
          "kind": 22,
          "flags": 24
        }
      ]
    }
  ],
  "run": {
    "writer_close_status": "OK",
    "writer_write_errors": 0,
    "nice_opt_in": false,
    "test_only_kinds_present": false,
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

Pid 7 has one open lifetime. Kind 22 has a valid known I/O word from entry; neither flag 128 nor flag 256 is required.

## 39-witness-wake-flag

```json
{
  "status": "INVALID",
  "reason": "RESERVED_FLAG"
}
```

Kind 2 has an allowed flag mask of zero, so flag 16 is reserved at priority 3, rather than a missing-bit or combination fault.

## 40-switchin-wake-flag

```json
{
  "status": "INVALID",
  "reason": "RESERVED_FLAG"
}
```

Kind 41 has an allowed flag mask of zero, so flag 16 is reserved at priority 3, rather than a missing-bit or combination fault.

## 41-witness-other-flag

```json
{
  "status": "INVALID",
  "reason": "RESERVED_FLAG"
}
```

Kind 2 has an allowed flag mask of zero, so flag 1 is reserved at priority 3, rather than a missing-bit or combination fault.

## 42-switchin-other-flag

```json
{
  "status": "INVALID",
  "reason": "RESERVED_FLAG"
}
```

Kind 41 has an allowed flag mask of zero, so flag 8 is reserved at priority 3, rather than a missing-bit or combination fault.

## 43-failure-pairs

```json
{
  "status": "VALID",
  "lifetimes": [
    {
      "pid": 1,
      "lifetime_index": 0,
      "exit_stamp": null,
      "observations": [
        {
          "ts": 10,
          "end": 4096,
          "pre0": 18446744073709551602,
          "pre1": 1,
          "slp0": 1107970,
          "slp1": 4096,
          "pid": 1,
          "val": 524801,
          "seq": 1,
          "kind": 60,
          "flags": 24
        }
      ]
    },
    {
      "pid": 2,
      "lifetime_index": 0,
      "exit_stamp": null,
      "observations": [
        {
          "ts": 10,
          "end": 4096,
          "pre0": 18446744073709551602,
          "pre1": 1,
          "slp0": 1052929,
          "slp1": 4096,
          "pid": 2,
          "val": 524802,
          "seq": 1,
          "kind": 60,
          "flags": 24
        }
      ]
    },
    {
      "pid": 3,
      "lifetime_index": 0,
      "exit_stamp": null,
      "observations": [
        {
          "ts": 10,
          "end": 4096,
          "pre0": 18446744073709551602,
          "pre1": 1,
          "slp0": 4608,
          "slp1": 4096,
          "pid": 3,
          "val": 524803,
          "seq": 1,
          "kind": 60,
          "flags": 24
        }
      ]
    },
    {
      "pid": 4,
      "lifetime_index": 0,
      "exit_stamp": null,
      "observations": [
        {
          "ts": 10,
          "end": 4096,
          "pre0": 18446744073709551602,
          "pre1": 1,
          "slp0": 75521,
          "slp1": 4096,
          "pid": 4,
          "val": 394244,
          "seq": 1,
          "kind": 60,
          "flags": 24
        }
      ]
    },
    {
      "pid": 5,
      "lifetime_index": 0,
      "exit_stamp": null,
      "observations": [
        {
          "ts": 10,
          "end": 4096,
          "pre0": 18446744073709551611,
          "pre1": 9,
          "slp0": 109058,
          "slp1": 4096,
          "pid": 5,
          "val": 1029,
          "seq": 1,
          "kind": 60,
          "flags": 24
        }
      ]
    },
    {
      "pid": 6,
      "lifetime_index": 0,
      "exit_stamp": null,
      "observations": [
        {
          "ts": 10,
          "end": 8192,
          "pre0": 18446744073709551602,
          "pre1": 1,
          "slp0": 75776,
          "slp1": 4096,
          "pid": 6,
          "val": 525830,
          "seq": 1,
          "kind": 60,
          "flags": 24
        }
      ]
    }
  ],
  "run": {
    "writer_close_status": "OK",
    "writer_write_errors": 0,
    "nice_opt_in": false,
    "test_only_kinds_present": false,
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

Each pid 1 through 6 has one open lifetime containing sequence 1. All six hook/stage pairs and diagnostic payloads satisfy section 5.2; natural eligible failure and hook-6 stack-address mismatch are permitted.

## 44-failure-pair

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 60 hook 1 must use stage 2, not stage 4.

## 45-failure-end-store-pair

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-60 bit 18 requires hook/stage 4/4; this record uses hook 5/stage 4.

## 46-failure-end-store-injection

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-60 bit 18 requires bit 17, which is absent.

## 47-failure-reserved-payload

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-60 val bit 16 must be zero. This is a payload restriction, not a reserved wire-flag fault.

## 48-failure-positive-helper

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-60 pre0 must encode a negative signed helper result; the positive value 14 does not.

## 49-failure-owner-state

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

The kind-60 ownership state in slp0 bits 0 through 7 is 3, outside 0, 1 and 2.

## 50-failure-syscall

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-60 stored syscall 999 is outside zero and the six permitted syscall numbers.

## 51-failure-hook-syscall

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-60 hook 1 requires stored syscall 232, but this record retains 17.

## 52-failure-ordinal

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Only kind-60 hooks 1 and 2 may have nonzero hook ordinal bits; hook 3 must have zero in slp0 bits 20 through 63.

## 53-failure-address

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-60 hooks 1 through 5 require equal nonzero failed and cached addresses; 8192 differs from 4096.

## 54-failure-test-ordinal

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

With kind-60 bit 19 clear, pre1 is a positive test eligibility ordinal; zero is forbidden.

## 55-failure-injected-errno

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

An injected kind-60 failure requires the uint64 encoding of -14; this payload instead encodes -5.

## 56-failure-injected-birth

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-60 injection bit 17 requires task-birth bit 19 to be clear.

## 57-extent-and-pointer-variants

```json
{
  "status": "VALID",
  "lifetimes": [
    {
      "pid": 1,
      "lifetime_index": 0,
      "exit_stamp": 20,
      "observations": [
        {
          "ts": 10,
          "end": 20,
          "pre0": 9,
          "pre1": 4,
          "slp0": 3,
          "slp1": 0,
          "pid": 1,
          "val": 2,
          "seq": 1,
          "kind": 61,
          "flags": 24
        },
        {
          "ts": 20,
          "end": 20,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 1,
          "val": 2,
          "seq": 2,
          "kind": 50,
          "flags": 16
        }
      ]
    },
    {
      "pid": 2,
      "lifetime_index": 0,
      "exit_stamp": 20,
      "observations": [
        {
          "ts": 10,
          "end": 20,
          "pre0": 2,
          "pre1": 2,
          "slp0": 3,
          "slp1": 3,
          "pid": 2,
          "val": 2,
          "seq": 1,
          "kind": 68,
          "flags": 24
        },
        {
          "ts": 20,
          "end": 20,
          "pre0": 0,
          "pre1": 0,
          "slp0": 0,
          "slp1": 0,
          "pid": 2,
          "val": 1,
          "seq": 2,
          "kind": 50,
          "flags": 16
        }
      ]
    },
    {
      "pid": 3,
      "lifetime_index": 0,
      "exit_stamp": null,
      "observations": [
        {
          "ts": 10,
          "end": 100,
          "pre0": 9,
          "pre1": 4,
          "slp0": 3,
          "slp1": 0,
          "pid": 3,
          "val": 3,
          "seq": 1,
          "kind": 61,
          "flags": 24
        }
      ]
    },
    {
      "pid": 4,
      "lifetime_index": 0,
      "exit_stamp": null,
      "observations": [
        {
          "ts": 10,
          "end": 0,
          "pre0": 4096,
          "pre1": 123,
          "slp0": 0,
          "slp1": 0,
          "pid": 4,
          "val": 0,
          "seq": 0,
          "kind": 64,
          "flags": 16
        },
        {
          "ts": 11,
          "end": 8192,
          "pre0": 4096,
          "pre1": 123,
          "slp0": 0,
          "slp1": 0,
          "pid": 4,
          "val": 2,
          "seq": 0,
          "kind": 64,
          "flags": 16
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

Pids 1 and 2 end at 20; pids 3 and 4 have open lifetimes. Exit extents close at 20 and the stop extent at 100; pid 4 contains only unsequenced pointer witnesses, so no sequence is invented.

## 58-store-extent-reason

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-61 reason must be 1, 2 or 3; reason 4 is forbidden.

## 59-store-extent-unused

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-61 slp1 is an unused field and must be zero.

## 60-address-extent-reason

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-68 reason must be 1, 2 or 3; reason 4 is forbidden.

## 61-address-extent-point

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-68 recovery requires a closing point snapshot, including pre0=pre1; those fields differ.

## 62-address-extent-stop-payload

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-68 reason 3 requires all four accounting fields to be zero.

## 63-pointer-state

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-64 pointer state must be 0, 1 or 2; state 3 is forbidden.

## 64-pointer-unused

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-64 slp0 and slp1 must both be zero; slp0 is nonzero.

## 65-skip-zero

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 69 requires a strictly positive delta. Its zero delta is a local grammar fault at priority 4, before PROGRAM_SKIPPED at 13.

## 66-skip-wrap

```json
{
  "status": "INVALID",
  "reason": "PROGRAM_SKIPPED"
}
```

The uint64 subtraction wraps from maximum to zero, yielding the correctly declared positive delta 1. Wrapped subtraction still invalidates the run.

## 67-skip-delta

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-69 end must equal (pre1-pre0) modulo 2^64; the declared 3 differs from 6 minus 4. Priority 4 precedes positive-skip refusal at 13.

## 68-skip-name

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-69 program name has no NUL in its 16 raw bytes. Priority 4 precedes the positive-skip refusal at 13.

## 69-unavailable-text

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 70 requires exactly the NUL-terminated message skip counter unavailable; unavailable is a different payload.

## 70-thread-reserved-count

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-77 reserved producer slots 13 through 15 require zero counts; slot 13 has count 1.

## 71-thread-id

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-77 producer id 16 is outside the permitted range 0 through 15.

## 72-setting-category

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-71 category 5 is outside the closed range 1 through 4.

## 73-optin-duplicate

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

When category 4 is used, exactly one opt-in record is permitted; two identical records still violate the count rule.

## 74-process-pid

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Every process record requires a positive pid; kind 30 has pid=0.

## 75-positive-sequence

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Ordinary sequenced records require seq>=1. Sequence zero is a local grammar fault at priority 4.

## 76-diagnostic-sequence

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

The unsequenced kind-2 witness requires seq=0, but carries sequence 1.

## 77-run-identity

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Run-level kind 73 requires pid=0.

## 78-run-sequence

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Run-level kind 73 requires seq=0.

## 79-ordinary-mode-bit

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 30 requires BASE flag 16; the first flag 8 does not replace that required mode bit.

## 80-point-pre

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 1 is a point snapshot, so pre0 must equal pre1; here they differ.

## 81-point-sleep

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 32 is a point snapshot, so slp0 must equal slp1; here they differ.

## 82-point-stamps

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 30 requires ts=end; 10 differs from 11.

## 83-marker-word

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-31 timeout markers require val=0.

## 84-exit-state

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-50 retained store state must be 0, 1 or 2; state 3 is forbidden.

## 85-span-zero-start

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Span kinds require 0<ts<=end; this epoll span has ts=0.

## 86-span-reversed

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Span kinds require 0<ts<=end; this epoll span has end<ts.

## 87-known-epoll-zero

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

A known kind-20 word must be nonzero; val=0 is permitted only with flag 256.

## 88-known-file-class

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

A known kind-22 word must have high byte 10; val=1 has high byte zero.

## 89-both-word-flags

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 20 forbids simultaneous exit-read flag 128 and unknown-word flag 256.

## 90-stop-end-flag

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 53 requires end-unobserved flag 32 as well as BASE and boundary flag 2048.

## 91-stop-boundary-flag

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 54 requires coverage-boundary flag 2048 as well as BASE and flag 32.

## 92-unresolved-end-flag

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 66 requires end-unobserved flag 32.

## 93-unresolved-caller-word

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

A known kind-66 word with caller-match flag 4 must have high byte 10; val=1 does not.

## 94-nonwait-epoll-word

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 62 requires val=0; a nonzero nonmatching epoll word is not retained here.

## 95-nonwait-file-word

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 63 requires val>>24!=10; this word is in the I/O class.

## 96-entry-missing-syscall

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-67 syscall 999 is outside 17, 18, 232, 295, 296 and 426.

## 97-refusal-sequence

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 65 requires seq=1; seq=2 is explicitly FIELD_COMBINATION. Priority 4 precedes admission refusal at 12 and the sequence gap at 21.

## 98-refusal-reason

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind 65 permits only refusal reasons 1 and 2. Invalid reason 3 is a priority-4 grammar fault before admission refusal at 12.

## 99-refusal-unused

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Kind-65 end must be zero. This priority-4 field fault precedes admission refusal at 12.

## Ambiguities

none
