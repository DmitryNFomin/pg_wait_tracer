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

Pid 7 has lifetimes 0 and 1 ending at 20 and 40. Their sequences are contiguous, and all raw words, addresses and snapshots remain unchanged.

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

Exit stamps 20 and 40 delimit pid 7 lifetimes 0 and 1. Assignment uses the complete stream and observation ts, so the physically delayed exit at 20 still closes lifetime 0.

## 03-sequence-gap

```json
{
  "status": "INVALID",
  "reason": "SEQUENCE_GAP"
}
```

The only lifetime has sequences 1 and 3, so sequence 2 is missing.

## 04-sequence-duplicate

```json
{
  "status": "INVALID",
  "reason": "SEQUENCE_DUPLICATE"
}
```

Two distinct records have sequence 2 in the same lifetime. Equal stamps do not permit deduplication.

## 05-first-flag-missing

```json
{
  "status": "INVALID",
  "reason": "FIRST_FLAG"
}
```

A sequenced record with seq=1 must carry flag 8; flags=16 omits it.

## 06-first-flag-misplaced

```json
{
  "status": "INVALID",
  "reason": "FIRST_FLAG"
}
```

Flag 8 is forbidden when seq is not 1; the sequence-2 record carries it.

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

The sole process observation starts lifetime 0 with sequence 1 and flag 8. Kind 53 ends at the terminal coverage stop, but supplies no process exit; exit_stamp is null.

## 08-terminal-missing

```json
{
  "status": "INVALID",
  "reason": "UNFINISHED"
}
```

Kind 79 is finalization-pending evidence, not the required kind-78 terminal. No terminal-dependent equality check is evaluated without a terminal.

## 09-terminal-not-last

```json
{
  "status": "INVALID",
  "reason": "TERMINAL_NOT_LAST"
}
```

The single terminal is followed by kind 73, violating the last-physical-record requirement.

## 10-terminal-duplicated

```json
{
  "status": "INVALID",
  "reason": "TERMINAL_DUPLICATE"
}
```

There are two physical kind-78 records. TERMINAL_DUPLICATE applies before any terminal-position reasoning; identical records are not deduplicated.

## 11-terminal-nonzero

```json
{
  "status": "INVALID",
  "reason": "TERMINAL_FAILED"
}
```

The terminal has native result code 1 and the required failed-terminal flags. A reason record is not required for TERMINAL_FAILED.

## 12-writer-close-failure

```json
{
  "status": "INVALID",
  "reason": "WRITER_CLOSE_FAILED"
}
```

The supplied close status is ERROR. A success terminal cannot override writer close evidence.

## 13-unknown-kind

```json
{
  "status": "INVALID",
  "reason": "UNKNOWN_KIND"
}
```

Kind 81 is outside the closed grammar. UNKNOWN_KIND has priority over any potential field or flag restrictions.

## 14-kind-scoped-reserved-flag

```json
{
  "status": "INVALID",
  "reason": "RESERVED_FLAG"
}
```

Flag 2 is outside kind 30's allowed mask; its text-phase meaning does not apply to a retry marker.

## 15-high-flag-bit

```json
{
  "status": "INVALID",
  "reason": "RESERVED_FLAG"
}
```

Flags=4120 includes reserved bit 12 (4096). RESERVED_FLAG has priority over lower-ranked faults.

## 16-refusal-and-failed-run

```json
{
  "status": "INVALID",
  "reason": "RUN_INVALID_RECORD"
}
```

Kind 72 explicitly invalidates the run. RUN_INVALID_RECORD has priority over ADMISSION_REFUSED and TERMINAL_FAILED.

## 17-refusal-and-success-terminal

```json
{
  "status": "INVALID",
  "reason": "ADMISSION_REFUSED"
}
```

Kind 65 with val=2 is a well-formed admission refusal. ADMISSION_REFUSED applies even though the terminal claims success.

## 18-positive-skip-counter

```json
{
  "status": "INVALID",
  "reason": "PROGRAM_SKIPPED"
}
```

Kind 69 has positive delta 2, matching final 6 minus baseline 4, and a NUL-terminated name. PROGRAM_SKIPPED overrides the contradictory success terminal.

## 19-settings-changed

```json
{
  "status": "INVALID",
  "reason": "SETTINGS_CHANGED"
}
```

Category 3 changes from none to voluntary between start and stop. Both values are individually safe, but their difference requires SETTINGS_CHANGED.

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

Pid 7 has one unclosed lifetime with sequence 1. Category 4 establishes nice_opt_in; matching settings, kind 70 and positive kind 73 remain raw evidence and do not invalidate the run.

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

Pid 7 has one unclosed lifetime with sequence 1. Kind-77 counters are run-level records, do not consume sequences, and match the terminal stop; reserved slots 13–15 have zero counts.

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

All process records belong to pid 7 lifetime 0 ending at 20. Test diagnostics consume no sequence; both identical witnesses remain distinct, and test_only_kinds_present is true.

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

Pid 7 lifetime 0 ends at 80; pids 8 and 9 each have an unclosed lifetime. Span ordering uses end, equal stamps use sequence, and termination/stop bounds match their exit/terminal stamps. Unsigned helper results and all kind-scoped flags remain raw.

## 24-sequence-regression

```json
{
  "status": "INVALID",
  "reason": "SEQUENCE_REGRESSION"
}
```

Sequence 2 has observation stamp 30, later than sequence 3's stamp 20. This is SEQUENCE_REGRESSION despite physical delivery order and a complete sequence set.

## 25-post-terminal-write-error

```json
{
  "status": "INVALID",
  "reason": "WRITE_ERROR"
}
```

The final writer count is 1, so WRITE_ERROR applies even though the terminal's earlier pre0 count is zero.

## 26-equal-exit-stamps

```json
{
  "status": "INVALID",
  "reason": "LIFETIME_AMBIGUOUS"
}
```

Equal kind-50 exit stamps for pid 7 satisfy the mechanical ambiguity test. LIFETIME_AMBIGUOUS has priority over any duplicate-sequence fault.

## 27-first-on-exit-stamp

```json
{
  "status": "INVALID",
  "reason": "LIFETIME_AMBIGUOUS"
}
```

The non-exit sequence-1 record has ts equal to pid 7's exit stamp. The mechanical ambiguity rule rejects it before lifetime structure or sequence faults; no equal-stamp successor is inferred.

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

Pid 7 lifetimes end at 20 and 40, as in scenario 01. The first lifetime's physically reordered records sort by observation stamp into sequences 1, 2, 3, 4.

## 29-unknown-word-nonzero

```json
{
  "status": "INVALID",
  "reason": "FIELD_COMBINATION"
}
```

Flag 256 requires val=0, but the kind-20 record has val=5. This local violation is FIELD_COMBINATION.

## 30-termination-bound-mismatch

```json
{
  "status": "INVALID",
  "reason": "LIFETIME_STRUCTURE"
}
```

Kind 66 carries termination flag 1024, but end=19 differs from its lifetime exit stamp 20. This lifetime-bound relationship is LIFETIME_STRUCTURE.

## 31-writer-status-unknown

```json
{
  "status": "INVALID",
  "reason": "WRITER_STATUS_UNKNOWN"
}
```

The final write-error count is unavailable (null). WRITER_STATUS_UNKNOWN applies even with close status OK and a success terminal.

## 32-malformed-sequence-boolean

```json
{
  "status": "INVALID",
  "reason": "MALFORMED_INPUT"
}
```

The JSON boolean true is not an integer sequence. The fixture adapter returns MALFORMED_INPUT before serialization; it must not substitute integer 1.

## 33-exact-chunk-invalid-text

```json
{
  "status": "INVALID",
  "reason": "RUN_INVALID_RECORD"
}
```

The full 32-byte text chunk is completed by its explicit all-zero chunk at offset 32. The assembled kind-72 message requires RUN_INVALID_RECORD, which outranks TERMINAL_FAILED.

## 34-unsafe-preemption

```json
{
  "status": "INVALID",
  "reason": "SETTING_UNSAFE"
}
```

The present preemption model full is outside the permitted values none and voluntary. Equal endpoints avoid SETTINGS_CHANGED but still require SETTING_UNSAFE.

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

Pid 7 has one unclosed lifetime with sequences 1 and 2. Flag 256 marks the second word unknown with raw val=0; the earlier known store word does not replace that placeholder.

## Ambiguities

none
