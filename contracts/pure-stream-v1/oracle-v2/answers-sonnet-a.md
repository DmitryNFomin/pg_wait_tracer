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

Lifetime index = number of pid-7 exit stamps strictly below the record's ts: exit 20 closes lifetime 0, exit 40 closes lifetime 1; kind 20 sorts by end (18).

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

Exit records physically follow the successor's first record; lifetime index counts strictly smaller exit stamps (ts 10 and exit 20 -> 0; ts 30 and exit 40 -> 1). No equal-stamp ambiguity.

## 03-sequence-gap

```json
{
 "status": "INVALID",
 "reason": "SEQUENCE_GAP"
}
```

Sequences 1,3 in one lifetime: not exactly 1..N, stamps ascend so no regression, no duplicate -> SEQUENCE_GAP.

## 04-sequence-duplicate

```json
{
 "status": "INVALID",
 "reason": "SEQUENCE_DUPLICATE"
}
```

Duplicate seq 2 (priority 19) precedes the gap check (21); equal stamps are not a regression.

## 05-first-flag-missing

```json
{
 "status": "INVALID",
 "reason": "FIRST_FLAG"
}
```

seq=1 without flag 8 is FIRST_FLAG; no earlier fault.

## 06-first-flag-misplaced

```json
{
 "status": "INVALID",
 "reason": "FIRST_FLAG"
}
```

Flag 8 on seq 2 is FIRST_FLAG; flag 8 allowed on kind 30 so no reserved-flag fault.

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

Kind 53 (flags 2048+32+16+8) is the lifetime's only record, end 30 equals terminal ts 30 as does kind 79; no exit invented, exit_stamp null.

## 08-terminal-missing

```json
{
 "status": "INVALID",
 "reason": "UNFINISHED"
}
```

No kind 78 -> UNFINISHED (priority 5); the kind 79 does not stand in for a terminal.

## 09-terminal-not-last

```json
{
 "status": "INVALID",
 "reason": "TERMINAL_NOT_LAST"
}
```

Single kind 78 is followed by kind 73 -> TERMINAL_NOT_LAST.

## 10-terminal-duplicated

```json
{
 "status": "INVALID",
 "reason": "TERMINAL_DUPLICATE"
}
```

Two kind 78 records -> TERMINAL_DUPLICATE (6), before not-last (7).

## 11-terminal-nonzero

```json
{
 "status": "INVALID",
 "reason": "TERMINAL_FAILED"
}
```

Terminal val=1 (flags 48) with no reason record -> TERMINAL_FAILED; no earlier fault.

## 12-writer-close-failure

```json
{
 "status": "INVALID",
 "reason": "WRITER_CLOSE_FAILED"
}
```

Writer close status ERROR -> WRITER_CLOSE_FAILED despite the success terminal.

## 13-unknown-kind

```json
{
 "status": "INVALID",
 "reason": "UNKNOWN_KIND"
}
```

Kind 81 is outside the grammar -> UNKNOWN_KIND.

## 14-kind-scoped-reserved-flag

```json
{
 "status": "INVALID",
 "reason": "RESERVED_FLAG"
}
```

Flag 2 is outside kind 30's mask (BASE + 8 only) -> RESERVED_FLAG (3), checked before anything else.

## 15-high-flag-bit

```json
{
 "status": "INVALID",
 "reason": "RESERVED_FLAG"
}
```

Flag bit 12 (4096) is always reserved -> RESERVED_FLAG.

## 16-refusal-and-failed-run

```json
{
 "status": "INVALID",
 "reason": "RUN_INVALID_RECORD"
}
```

Kind 72 (priority 11) outranks admission refusal (12) and failed terminal (16); text 'state refused' is well formed.

## 17-refusal-and-success-terminal

```json
{
 "status": "INVALID",
 "reason": "ADMISSION_REFUSED"
}
```

Kind 65 forces the run invalid even with a success terminal: ADMISSION_REFUSED (12). Record itself is well formed (seq 1, flags 24).

## 18-positive-skip-counter

```json
{
 "status": "INVALID",
 "reason": "PROGRAM_SKIPPED"
}
```

Kind 69 well formed: end 2 = 6-4, program name 'f'+NULs, flags 16 -> PROGRAM_SKIPPED (13) despite success terminal.

## 19-settings-changed

```json
{
 "status": "INVALID",
 "reason": "SETTINGS_CHANGED"
}
```

Category 3 'none' at start vs 'voluntary' at stop: both safe, differ -> SETTINGS_CHANGED (14).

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

Category 4 record exactly once, flags 17, precedes the process record and kind 79 -> nice_opt_in true. Kinds 70/73/79, settings and terminal retained in physical order; equal settings, nothing else fatal.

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

Kind 77 ts equals terminal ts 20 and ids 13-15 have count zero; positive counts are retained facts, not fatal. Not process records, no sequence consumed.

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

Test kinds 2/40/41/42/64 carry pid 7 and are assigned to lifetime 0 by ts; sorted by (stamp, sequenced-first, seq, input position), so the two identical kind 2 stay in input order; test_only true.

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

All records satisfy their kind rules; every pid 7 observation stamp (end for 20/22/61/62/63/66/68, ts otherwise) is nondecreasing in seq, kind 66/1024 closes at exit 80, kinds 54 and reason-3 68 close at terminal 100.

## 24-sequence-regression

```json
{
 "status": "INVALID",
 "reason": "SEQUENCE_REGRESSION"
}
```

Seq 3 has stamp 20 while seq 2 has stamp 30: smaller sequence later -> SEQUENCE_REGRESSION (20); no gap or duplicate.

## 25-post-terminal-write-error

```json
{
 "status": "INVALID",
 "reason": "WRITE_ERROR"
}
```

Writer input write_errors=1 is positive -> WRITE_ERROR (10) although the terminal pre0 is zero.

## 26-equal-exit-stamps

```json
{
 "status": "INVALID",
 "reason": "LIFETIME_AMBIGUOUS"
}
```

Two kind 50 with equal ts for one pid -> LIFETIME_AMBIGUOUS (17), before the duplicate sequence (19).

## 27-first-on-exit-stamp

```json
{
 "status": "INVALID",
 "reason": "LIFETIME_AMBIGUOUS"
}
```

Sequenced non-50 record with seq=1 has ts equal to the pid's kind-50 ts -> LIFETIME_AMBIGUOUS (17); rejected, not interpreted.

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

Physical order differs but lifetime index and sort key (stamp, seq) give the same output as scenario 01 (kind 20 stamp = end 18).

## 29-unknown-word-nonzero

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Flag 256 requires val=0; val=5 is a local field/flag restriction -> FIELD_COMBINATION.

## 30-termination-bound-mismatch

```json
{
 "status": "INVALID",
 "reason": "LIFETIME_STRUCTURE"
}
```

Kind 66 with flag 1024 must end at its lifetime's kind-50 stamp (20); end 19 -> LIFETIME_STRUCTURE (18).

## 31-writer-status-unknown

```json
{
 "status": "INVALID",
 "reason": "WRITER_STATUS_UNKNOWN"
}
```

writer_write_errors null -> WRITER_STATUS_UNKNOWN (8); null is a permitted value, not malformed.

## 32-malformed-sequence-boolean

```json
{
 "status": "INVALID",
 "reason": "MALFORMED_INPUT"
}
```

seq is a JSON boolean: rejected at the fixture adapter, MALFORMED_INPUT (1), no coercion to 1.

## 33-exact-chunk-invalid-text

```json
{
 "status": "INVALID",
 "reason": "RUN_INVALID_RECORD"
}
```

Chunk 0 bytes are exactly 'ftrace disabled or model changed' (32 bytes, no NUL) and the zero chunk at offset 32 terminates it: a valid kind 72 -> RUN_INVALID_RECORD (11) before TERMINAL_FAILED (16).

## 34-unsafe-preemption

```json
{
 "status": "INVALID",
 "reason": "SETTING_UNSAFE"
}
```

Preemption model 'full' is neither 'none' nor 'voluntary' -> SETTING_UNSAFE; equal in both phases so no change.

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

Known word followed by a flag-256 placeholder (val 0) is legal; nothing forbids it. Kind 20 sorted by end 20.

## 36-ftrace-noninteger

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Category 1 text 'abc' fails [+-]?[0-9]+ -> FIELD_COMBINATION (4), before any safety check.

## 37-ftrace-empty

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Empty category 1 text fails [+-]?[0-9]+ (one or more digits) -> FIELD_COMBINATION.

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

Kind 22 with neither 128 nor 256 is legal when val>>24=10 (167772161 = 0x0A000001); BASE+8 on seq 1.

## 39-witness-wake-flag

```json
{
 "status": "INVALID",
 "reason": "RESERVED_FLAG"
}
```

Kind 2 allowed-flag mask is zero; flag 16 -> RESERVED_FLAG.

## 40-switchin-wake-flag

```json
{
 "status": "INVALID",
 "reason": "RESERVED_FLAG"
}
```

Kind 41 allowed-flag mask is zero; flag 16 -> RESERVED_FLAG.

## 41-witness-other-flag

```json
{
 "status": "INVALID",
 "reason": "RESERVED_FLAG"
}
```

Kind 2 mask is zero; flag 1 -> RESERVED_FLAG.

## 42-switchin-other-flag

```json
{
 "status": "INVALID",
 "reason": "RESERVED_FLAG"
}
```

Kind 41 mask is zero; flag 8 -> RESERVED_FLAG.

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

All six hook/stage pairs (1/2,2/2,3/2,4/4,5/4,6/6) valid; pid 4 is injected end-store (bits 17,18, pre0 -14, ordinal 1), pid 5 a natural eligible failure (-5), pid 6 hook 6 with end != slp1 allowed.

## 44-failure-pair

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Hook 1 with stage 4 (val 0x401, bit 19) is not an emitted pair -> FIELD_COMBINATION.

## 45-failure-end-store-pair

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Bit 18 requires hook/stage 4/4; here hook 5 -> FIELD_COMBINATION.

## 46-failure-end-store-injection

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Bit 18 set without bit 17 -> FIELD_COMBINATION.

## 47-failure-reserved-payload

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

val bit 16 must be zero -> FIELD_COMBINATION.

## 48-failure-positive-helper

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

pre0 must be a negative helper result encoded as uint64; 14 is positive -> FIELD_COMBINATION.

## 49-failure-owner-state

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Store ownership (slp0 bits 0-7) is 3, only 0,1,2 allowed -> FIELD_COMBINATION.

## 50-failure-syscall

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Stored syscall 999 (slp0 bits 8-19) is not zero or one of the six numbers -> FIELD_COMBINATION.

## 51-failure-hook-syscall

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Hook 1 requires stored syscall 232; slp0 holds 17 -> FIELD_COMBINATION.

## 52-failure-ordinal

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Hook 3 requires zero hook-ordinal bits (slp0 bits 20+); here 1 -> FIELD_COMBINATION.

## 53-failure-address

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

For hooks 1-5 end must equal slp1 (nonzero); 8192 != 4096 -> FIELD_COMBINATION.

## 54-failure-test-ordinal

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Bit 19 clear means pre1 is a positive test ordinal; pre1=0 -> FIELD_COMBINATION.

## 55-failure-injected-errno

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Bit 17 requires pre0 = 18446744073709551602 (-14); here -5 -> FIELD_COMBINATION.

## 56-failure-injected-birth

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Bit 17 requires bit 19 clear; both set -> FIELD_COMBINATION.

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

Reason-2 extents 61/68 close at their pid's kind-50 stamp 20; reason-3 61 closes at terminal 100; kind 64 states 0 and 2 with zero/nonzero end retained opaquely. Lifetime by ts (10 -> 0). test_only true (kind 64).

## 58-store-extent-reason

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 61 reason must be 1, 2 or 3; 4 -> FIELD_COMBINATION.

## 59-store-extent-unused

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 61 slp1 must be zero; 1 -> FIELD_COMBINATION.

## 60-address-extent-reason

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 68 reason must be 1, 2 or 3; 4 -> FIELD_COMBINATION.

## 61-address-extent-point

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Reason 1 requires a point snapshot (pre0=pre1, slp0=slp1); pre0=0, pre1=1 -> FIELD_COMBINATION.

## 62-address-extent-stop-payload

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Reason 3 requires all four accounting fields zero; pre0=pre1=1 -> FIELD_COMBINATION.

## 63-pointer-state

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 64 pointer state must be 0, 1 or 2; 3 -> FIELD_COMBINATION.

## 64-pointer-unused

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 64 requires slp0=slp1=0; slp0=1 -> FIELD_COMBINATION.

## 65-skip-zero

```json
{
 "status": "INVALID",
 "reason": "FIELD_COMBINATION"
}
```

Kind 69 requires end>0; end=0 (delta zero) is a local violation -> FIELD_COMBINATION (4), not PROGRAM_SKIPPED (13).

## Ambiguities

none
