## 33-ambiguous-entry-failure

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
     "id": 3,
     "kind": "unclassified_call",
     "word": "unknown",
     "word_status": "unknown",
     "timing_source": "kernel_call",
     "call_family": "file",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 20,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "kernel",
     "episode": 3,
     "call_seq": 3,
     "no_kernel_wait": false,
     "source_seqs": [
      3
     ],
     "notes": [
      "ambiguous_entry_failure",
      "word_unknown"
     ]
    }
   ]
  }
 ]
}
```

Kind 22 flag 256 is exceptional; hook-2 failures seq 1,2 at ts 10 are both candidates, so no unique match: ambiguous_entry_failure, no failure seq in sources. Family file (kind 22), syscall null. Duration 20-10=10.

## 34-intervening-ra-failure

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
     "id": 3,
     "kind": "unclassified_call",
     "word": "unknown",
     "word_status": "unknown",
     "timing_source": "kernel_call",
     "call_family": "file",
     "syscall": 17,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 20,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "kernel",
     "episode": 3,
     "call_seq": 3,
     "no_kernel_wait": false,
     "source_seqs": [
      1,
      3
     ],
     "notes": [
      "word_unknown"
     ]
    }
   ]
  }
 ]
}
```

Hook-6 failure (stage 6) is not a candidate; hook-2 stage-2 seq 1 is the unique candidate and matches. Syscall (1052928>>8)&4095=17, family file, sources [1,3]. Duration 10.

## 35-wrong-failure-stamp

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
     "id": 2,
     "kind": "unclassified_call",
     "word": "unknown",
     "word_status": "unknown",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 20,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "kernel",
     "episode": 2,
     "call_seq": 2,
     "no_kernel_wait": false,
     "source_seqs": [
      2
     ],
     "notes": [
      "missing_entry_failure",
      "word_unknown"
     ]
    }
   ]
  }
 ]
}
```

Failure ts 9 != call ts 10, so zero candidates: missing_entry_failure. Kind 20 still gives epoll/232. Sources [2] only.

## 36-noncall-failures

```json
{
 "status": "VALID",
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "exit_stamp": null,
   "observations": []
  }
 ]
}
```

Hooks 3,5,4 failures create no calls; hook-4 barrier at 30 has no active fragment so no observation. Lifetime retained empty.

## 37-unknown-stop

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
     "id": 2,
     "kind": "open_at_stop",
     "word": "unknown",
     "word_status": "unknown",
     "timing_source": "kernel_call",
     "call_family": "file",
     "syscall": 426,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": null,
     "end_status": "unknown_at_stop",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "kernel",
     "episode": 2,
     "call_seq": 2,
     "no_kernel_wait": false,
     "source_seqs": [
      1,
      2
     ],
     "notes": [
      "may_still_be_open",
      "word_unknown"
     ]
    }
   ]
  }
 ]
}
```

Kind 54 flags 2352=2048+256+32+16: open call with unknown word; hook-2 failure seq 1 matches, syscall (1157632>>8)&4095=426. Column O: end null, end_status unknown_at_stop, notes add may_still_be_open.

## 38-unknown-bound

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
     "id": 2,
     "kind": "end_not_observed",
     "word": "unknown",
     "word_status": "unknown",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": null,
     "end_status": "unobserved_bounded",
     "end_upper": 30,
     "duration_ns": null,
     "ownership": "kernel",
     "episode": 2,
     "call_seq": 2,
     "no_kernel_wait": false,
     "source_seqs": [
      1,
      2
     ],
     "notes": [
      "word_unknown"
     ]
    }
   ]
  }
 ]
}
```

Kind 66 flag 256 (flags 304); hook-1 failure at ts 10 is the unique candidate (66 accepts either hook), matches: epoll, syscall (1107968>>8)&4095=232. end null, end_upper 30, duration null. No 1024 so no terminated.

## 39-ownership-unknown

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
     "id": 1,
     "kind": "completed_kernel_call",
     "word": 167772161,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "file",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 20,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "unknown",
     "episode": 1,
     "call_seq": 1,
     "no_kernel_wait": false,
     "source_seqs": [
      1
     ],
     "notes": [
      "ownership_unknown"
     ]
    }
   ]
  }
 ]
}
```

Kind 22 flags 536=512+16+8: flag 512 gives ownership unknown + ownership_unknown. Known word 167772161, entry; no failure needed (not exceptional). Duration 10.

## 40-word-and-ownership-unknown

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
     "id": 2,
     "kind": "unclassified_call",
     "word": "unknown",
     "word_status": "unknown",
     "timing_source": "kernel_call",
     "call_family": "file",
     "syscall": 17,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 20,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "unknown",
     "episode": 2,
     "call_seq": 2,
     "no_kernel_wait": false,
     "source_seqs": [
      1,
      2
     ],
     "notes": [
      "ownership_unknown",
      "word_unknown"
     ]
    }
   ]
  }
 ]
}
```

Flags 784=512+256+16: unknown word and unknown ownership, independent. Hook-2 failure seq 1 unique match, syscall (1052930>>8)&4095=17. Duration 10.

## 41-store-interval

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
     "id": 2,
     "kind": "store_wait",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 20,
     "ownership": "store",
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

Zero at 1 establishes zero, no observation; nonzero at 10 starts observed fragment; zero at 30 closes: duration 30-10=20, sources [2,3].

## 42-store-word-change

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
     "id": 2,
     "kind": "store_wait",
     "word": 50331650,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 20,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "store",
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3
     ],
     "notes": []
    },
    {
     "id": 3,
     "kind": "store_wait",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 20,
     "start": 20,
     "start_status": "observed",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "store",
     "episode": 3,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      3,
      4
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

Changed word at 20 closes first fragment (10..20, dur 10) and opens second (20..30, dur 10); seq 3 belongs to both source sets.

## 43-redundant-store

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
     "id": 2,
     "kind": "store_wait",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 20,
     "ownership": "store",
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3,
      4
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

Same-word store at 20 appends provenance (seq 3) without restarting; one fragment 10..30, dur 20, sources [2,3,4].

## 44-first-nonzero-store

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
     "id": 1,
     "kind": "store_wait",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 10,
     "start": null,
     "start_status": "unobserved",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "unknown",
     "episode": 1,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      1,
      2,
      3
     ],
     "notes": [
      "first_store_start_unknown"
     ]
    }
   ]
  }
 ]
}
```

First kind-1 is nonzero with no earlier read: owner-switch sentence gives s=null. Redundant store seq 2, zero closes at 30; duration null because start unknown; SO=unknown.

## 45-first-zero-store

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
     "id": 2,
     "kind": "store_wait",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 20,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "store",
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

Seq 1 ts 0 val 0 establishes zero (no observation). Seq 3 has omitted val so is zero at 20. Fragment 10..20, dur 10, sources [2,3].

## 46-on-store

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
     "id": 2,
     "kind": "store_wait",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 20,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "store",
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

Flag 64 store at 10 is eligible (no loss interval) and starts an observed fragment after zero; zero at 20 closes it, dur 10.

## 47-trailing-store-exit

```json
{
 "status": "VALID",
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "exit_stamp": 30,
   "observations": [
    {
     "id": 2,
     "kind": "diagnostic",
     "word": 83886081,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": null,
     "end_status": "unobserved_bounded",
     "end_upper": 30,
     "duration_ns": null,
     "ownership": "none",
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3
     ],
     "notes": [
      "terminated",
      "trailing_store_at_exit"
     ]
    }
   ]
  },
  {
   "pid": 8,
   "lifetime_index": 0,
   "exit_stamp": 30,
   "observations": [
    {
     "id": 2,
     "kind": "diagnostic",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": null,
     "end_status": "unobserved_bounded",
     "end_upper": 30,
     "duration_ns": null,
     "ownership": "none",
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3
     ],
     "notes": [
      "terminated",
      "trailing_store_at_exit"
     ]
    }
   ]
  },
  {
   "pid": 9,
   "lifetime_index": 0,
   "exit_stamp": 30,
   "observations": []
  }
 ]
}
```

pid 7 and 8: zero at 1 then nonzero at 10, active at kind-50 exit 30: column X, end_upper 30, sources [2,3] (opening + exit), XO none. pid 9: exit only, empty observations, exit_stamp 30.

## 48-trailing-store-stop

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
     "id": 2,
     "kind": "open_at_stop",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": null,
     "end_status": "unknown_at_stop",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "unknown",
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      2
     ],
     "notes": [
      "may_still_be_open"
     ]
    }
   ]
  }
 ]
}
```

No exit; stop 100 >= first observation 10: column T, end_status unknown_at_stop, ownership unknown, no run-record sequence in sources.

## 49-store-contains-call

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
     "id": 2,
     "kind": "store_wait",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 40,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "unknown",
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3,
      4
     ],
     "notes": [
      "store_call_overlap"
     ]
    },
    {
     "id": 3,
     "kind": "completed_kernel_call",
     "word": 167772161,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "file",
     "syscall": null,
     "observed_at": 20,
     "start": 20,
     "start_status": "observed",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "unknown",
     "episode": 3,
     "call_seq": 3,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3,
      4
     ],
     "notes": [
      "store_call_overlap"
     ]
    }
   ]
  }
 ]
}
```

Fragment support [10,40), call support [20,30): max(10,20)=20 < min(40,30)=30 overlap. Fragment: duration null, ownership unknown, sources add call 3. Call keeps endpoints/duration 10, ownership unknown, adds base sources [2,4].

## 50-missing-zero-before-call

```json
{
 "status": "VALID",
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "exit_stamp": 60,
   "observations": [
    {
     "id": 2,
     "kind": "diagnostic",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": null,
     "end_status": "unobserved_bounded",
     "end_upper": 60,
     "duration_ns": null,
     "ownership": "unknown",
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3,
      4
     ],
     "notes": [
      "store_call_overlap",
      "terminated",
      "trailing_store_at_exit"
     ]
    },
    {
     "id": 3,
     "kind": "completed_kernel_call",
     "word": 83886081,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 30,
     "start": 30,
     "start_status": "observed",
     "end": 40,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "unknown",
     "episode": 3,
     "call_seq": 3,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3,
      4
     ],
     "notes": [
      "store_call_overlap"
     ]
    }
   ]
  }
 ]
}
```

Active fragment at exit 60: support [10,60) overlaps call [30,40): 30<40. Fragment X with XO=unknown, base sources [2,4] plus call 3. Call ownership unknown, sources [2,3,4], duration 10.

## 51-store-loss-recovery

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
     "id": 2,
     "kind": "diagnostic",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": null,
     "end_status": "unobserved",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "unknown",
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3,
      4
     ],
     "notes": [
      "store_coverage_lost"
     ]
    },
    {
     "id": 5,
     "kind": "store_wait",
     "word": 50331650,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 30,
     "start": null,
     "start_status": "unobserved",
     "end": 40,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "unknown",
     "episode": 5,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      5,
      6
     ],
     "notes": [
      "first_store_start_unknown"
     ]
    }
   ]
  }
 ]
}
```

Hook-4 (seq 3) and kind 61 (seq 4, [20,30)) coalesce at 20; they interrupt fragment seq 2: column L, sources [2,3,4], note store_coverage_lost. Store at 30 is outside [20,30), from unknown state so start null; closed by zero at 40, sources [5,6].

## 52-address-loss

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
     "id": 2,
     "kind": "diagnostic",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": null,
     "end_status": "unobserved",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "unknown",
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      4
     ],
     "notes": [
      "address_coverage_lost"
     ]
    },
    {
     "id": 5,
     "kind": "store_wait",
     "word": 50331650,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 30,
     "start": null,
     "start_status": "unobserved",
     "end": 40,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "unknown",
     "episode": 5,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      5,
      6
     ],
     "notes": [
      "first_store_start_unknown"
     ]
    }
   ]
  }
 ]
}
```

Kind 68 barrier at 20 interrupts fragment seq 2 (L, sources [2,4], address_coverage_lost). Seq 3 at 25 is inside [20,30) without flag 64: raw-only. Seq 5 at 30 starts null-start fragment, closed by seq 6 at 40.

## 53-loss-extents-only

```json
{
 "status": "VALID",
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "exit_stamp": 40,
   "observations": []
  },
  {
   "pid": 8,
   "lifetime_index": 0,
   "exit_stamp": null,
   "observations": []
  }
 ]
}
```

Loss extents only, no calls or active fragments: no observations. pid 7 exit_stamp 40, pid 8 null.

## 54-test-diagnostics

```json
{
 "status": "VALID",
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "exit_stamp": null,
   "observations": []
  }
 ]
}
```

Kinds 2,40,41,42,64 are raw-only; no kind 1 so no store state. Lifetime retained empty.

## 55-unmatched-exits

```json
{
 "status": "VALID",
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "exit_stamp": null,
   "observations": []
  }
 ]
}
```

Kind 67 unmatched exits are raw-only: no observations.

## 56-run-facts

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
     "id": 1,
     "kind": "completed_kernel_call",
     "word": 83886081,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 20,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "kernel",
     "episode": 1,
     "call_seq": 1,
     "no_kernel_wait": false,
     "source_seqs": [
      1
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

Run records are not in the answer; kind 20 known word 83886081 (flags 24), epoll/232, duration 10, no notes.

## 57-optional-facts-absent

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
     "id": 1,
     "kind": "completed_kernel_call",
     "word": 83886081,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 20,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "kernel",
     "episode": 1,
     "call_seq": 1,
     "no_kernel_wait": false,
     "source_seqs": [
      1
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

One completed call; absent optional facts add nothing.

## 58-pid-reuse

```json
{
 "status": "VALID",
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "exit_stamp": 30,
   "observations": [
    {
     "id": 1,
     "kind": "completed_kernel_call",
     "word": 83886081,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 20,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "kernel",
     "episode": 1,
     "call_seq": 1,
     "no_kernel_wait": false,
     "source_seqs": [
      1
     ],
     "notes": []
    }
   ]
  },
  {
   "pid": 7,
   "lifetime_index": 1,
   "exit_stamp": null,
   "observations": [
    {
     "id": 1,
     "kind": "completed_kernel_call",
     "word": 83886081,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 40,
     "start": 40,
     "start_status": "observed",
     "end": 50,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "kernel",
     "episode": 1,
     "call_seq": 1,
     "no_kernel_wait": false,
     "source_seqs": [
      1
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

Exit stamp 30: call ts 10 has 0 exit stamps below it (lifetime 0), call ts 40 has 1 (lifetime 1). Each lifetime is isolated; both ids 1.

## 59-equal-stamp-order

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
     "id": 1,
     "kind": "completed_kernel_call",
     "word": 83886081,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 20,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "kernel",
     "episode": 1,
     "call_seq": 1,
     "no_kernel_wait": false,
     "source_seqs": [
      1
     ],
     "notes": []
    },
    {
     "id": 2,
     "kind": "point",
     "word": 83886082,
     "word_status": "latch",
     "timing_source": "point",
     "call_family": "none",
     "syscall": null,
     "observed_at": 20,
     "start": 20,
     "start_status": "observed",
     "end": 20,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "none",
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": true,
     "source_seqs": [
      2
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

Scan by sequence: kind 20 (seq 1) then kind 32 (seq 2); predecessor is kind 20, not 30, so RP false; nonzero latch makes a point with no_kernel_wait true, no attachment although words are adjacent. Kind 2 is raw-only.

## 60-thread-counters

```json
{
 "status": "VALID",
 "lifetimes": []
}
```

Only run records (77) and terminal: no process records, so lifetimes is empty.

## 61-double-loss-indistinguishable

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
     "id": 1,
     "kind": "completed_kernel_call",
     "word": 83886081,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 20,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "kernel",
     "episode": 1,
     "call_seq": 1,
     "no_kernel_wait": false,
     "source_seqs": [
      1
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

Identical to scenario 57's execution input: one completed call, preserved as delivered (R26).

## 62-unfinished

```json
{
 "status": "INVALID",
 "reason": "UNFINISHED"
}
```

No kind 78 (kind 79 is not a terminal): UNFINISHED priority 5; no earlier fault.

## 63-close-failed

```json
{
 "status": "INVALID",
 "reason": "WRITER_CLOSE_FAILED"
}
```

Records valid, terminal present and last, status known, close status ERROR: priority 9.

## 64-refusal

```json
{
 "status": "INVALID",
 "reason": "ADMISSION_REFUSED"
}
```

Kind 65 seq 1 flags 24 val 1 is grammatical; priority 12 ADMISSION_REFUSED; nothing earlier applies.

## Ambiguities

none
