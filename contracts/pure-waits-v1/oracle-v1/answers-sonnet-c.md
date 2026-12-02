## 65-program-skip

```json
{
 "status": "INVALID",
 "reason": "PROGRAM_SKIPPED"
}
```

Kind 69 is well formed (end=1=pre1-pre0, flags 16, pid=seq=0), terminal OK; first applicable priority is 13 PROGRAM_SKIPPED.

## 66-invalid-priority

```json
{
 "status": "INVALID",
 "reason": "RUN_INVALID_RECORD"
}
```

Kinds 65 and 72 both present; priority 11 (kind 72) precedes 12 (kind 65).

## 67-overlapping-calls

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
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 20,
     "ownership": "unknown",
     "episode": 1,
     "call_seq": 1,
     "no_kernel_wait": false,
     "source_seqs": [
      1,
      2
     ],
     "notes": [
      "call_overlap"
     ]
    },
    {
     "id": 2,
     "kind": "completed_kernel_call",
     "word": 167772161,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "file",
     "syscall": null,
     "observed_at": 20,
     "start": 20,
     "start_status": "observed",
     "end": 40,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 20,
     "ownership": "unknown",
     "episode": 2,
     "call_seq": 2,
     "no_kernel_wait": false,
     "source_seqs": [
      1,
      2
     ],
     "notes": [
      "call_overlap"
     ]
    }
   ]
  }
 ]
}
```

Supports [10,30) and [20,40): max start 20 < min end 30, overlap, symmetric: unknown ownership, call_overlap, other sequence added.
Kind 22 is not epoll-retry/episode participant; durations kept (20, 20).

## 68-call-in-loss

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
      "ownership_unknown",
      "store_coverage_lost",
      "word_unknown"
     ]
    }
   ]
  }
 ]
}
```

Kind 22 flags 784=256+512+16 -> column U, word unknown. Hook-2 failure seq2 (ts20, stage 2) is the unique match: file, syscall (1052930>>8)&4095=17, CP adds 2.
Flag 512 adds ownership_unknown; support [20,30) inside kind-61 [10,40) adds seq 4 and store_coverage_lost; ownership unknown, duration 10.
Hook-4 barrier (ts10) and kind-61 barrier have no active fragment; zero store at 40 is outside [10,40) and just establishes zero: no store observation.

## 69-orphan-entry-failure

```json
{
 "status": "VALID",
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "exit_stamp": 30,
   "observations": []
  }
 ]
}
```

Orphan entry failure creates no call; no stores; exit stamp 30 copied.

## 70-retry-open-stop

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
      1,
      2
     ],
     "notes": [
      "retry"
     ]
    },
    {
     "id": 3,
     "kind": "open_at_stop",
     "word": 83886081,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 30,
     "start": 30,
     "start_status": "observed",
     "end": null,
     "end_status": "unknown_at_stop",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "kernel",
     "episode": 1,
     "call_seq": 3,
     "no_kernel_wait": false,
     "source_seqs": [
      3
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

Kind 30 annotates pending kind-20 call (armed); kind 53 with equal known words and both kernel joins episode 1.
Open call: end null, unknown_at_stop; 53 support [30,100) does not overlap [10,20).

## 71-zero-loss-same-word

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
      3
     ],
     "notes": [
      "store_coverage_lost"
     ]
    },
    {
     "id": 4,
     "kind": "store_wait",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 20,
     "start": null,
     "start_status": "unobserved",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "unknown",
     "episode": 4,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      4,
      5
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

Barrier at 20 (zero-length) precedes the store at 20; fragment opened at 10 becomes L with sources [2,3], start 10 observed.
Store 4 at 20 (empty interval does not cover it) starts fragment from unknown state: s=null; closed by zero at 30: duration null, ownership unknown, sources [4,5].

## 72-retry-word-change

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
      1,
      2
     ],
     "notes": [
      "retry"
     ]
    },
    {
     "id": 3,
     "kind": "completed_kernel_call",
     "word": 83886082,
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
     "ownership": "kernel",
     "episode": 3,
     "call_seq": 3,
     "no_kernel_wait": false,
     "source_seqs": [
      3
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

Armed but words differ: no join; second call keeps episode 3.

## 73-exit-word-ownership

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
     "kind": "completed_kernel_call",
     "word": 167772161,
     "word_status": "exit",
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
      "word_read_at_exit"
     ]
    }
   ]
  }
 ]
}
```

Flags 656=512+128+16: exceptional; hook-2 failure seq1 same ts matches: file, syscall 17, CP [1,2].
Flag 128: word_status exit, word_read_at_exit; flag 512: ownership unknown, ownership_unknown. Duration 10 kept.

## 74-missing-writer-input

```json
{
 "status": "INVALID",
 "reason": "MALFORMED_INPUT"
}
```

writer_write_errors is missing: missing mandatory input, priority 1.

## 75-stop-before-store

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
     "kind": "diagnostic",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 10,
     "start": null,
     "start_status": "unobserved",
     "end": null,
     "end_status": "unobserved",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "none",
     "episode": 1,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      1
     ],
     "notes": [
      "first_store_start_unknown",
      "stop_precedes_observation"
     ]
    }
   ]
  }
 ]
}
```

Terminal ts=0 is VALID; stop=0. First nonzero store is the lifetime's first word evidence: s=null (owner-switch sentence).
Active trailing fragment, no exit, stop 0 < first observation 10: column Z, ownership XO=none.

## 76-retry-latch-at-lifetime-start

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
     "kind": "point",
     "word": 83886084,
     "word_status": "latch",
     "timing_source": "point",
     "call_family": "none",
     "syscall": null,
     "observed_at": 12,
     "start": 12,
     "start_status": "observed",
     "end": 12,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "none",
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      1,
      2
     ],
     "notes": [
      "retry_without_observed_call"
     ]
    },
    {
     "id": 3,
     "kind": "store_wait",
     "word": 134217738,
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

Kind 30 with no pending call annotates nothing; kind 32 follows it (RP true) but nothing was annotated, so nonzero point with no_kernel_wait=false, sources [1,2], retry_without_observed_call.
First store seq3: latest earlier read is kind 32 at 12 (word differs), no disqualifier in [12,20]: s=20, anchor seq2 added; closed at 30: duration 10, store.

## 77-unknown-word-call-retry-latch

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
      1,
      2,
      3,
      4
     ],
     "notes": [
      "latch_completion",
      "retry",
      "word_unknown"
     ]
    }
   ]
  }
 ]
}
```

Hook-1 failure seq1 uniquely matches flag-256 kind 20: epoll, syscall (1107968>>8)&4095=232. 256 alone keeps ownership kernel.
Kind 30 annotates pending call; kind 32 follows that retry, so it attaches (no point) even with unknown word; sources 1,2,3,4.

## 78-nonjoining-call-then-latch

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
      1,
      2
     ],
     "notes": [
      "retry"
     ]
    },
    {
     "id": 3,
     "kind": "completed_kernel_call",
     "word": 83886082,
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
     "ownership": "kernel",
     "episode": 3,
     "call_seq": 3,
     "no_kernel_wait": false,
     "source_seqs": [
      3
     ],
     "notes": []
    },
    {
     "id": 4,
     "kind": "point",
     "word": 83886082,
     "word_status": "latch",
     "timing_source": "point",
     "call_family": "none",
     "syscall": null,
     "observed_at": 45,
     "start": 45,
     "start_status": "observed",
     "end": 45,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "none",
     "episode": 4,
     "call_seq": null,
     "no_kernel_wait": true,
     "source_seqs": [
      4
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

Words differ: no join. Kind 32's predecessor is kind 20, not 30: RP false, nonzero -> point with no_kernel_wait=true, sources [4], no attachment despite equal word.

## 79-triple-inside-armed-episode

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
      1,
      2
     ],
     "notes": [
      "retry"
     ]
    },
    {
     "id": 3,
     "kind": "end_not_observed",
     "word": 83886081,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 30,
     "start": 30,
     "start_status": "observed",
     "end": null,
     "end_status": "unobserved_bounded",
     "end_upper": 40,
     "duration_ns": null,
     "ownership": "kernel",
     "episode": 3,
     "call_seq": 3,
     "no_kernel_wait": false,
     "source_seqs": [
      3,
      4,
      5
     ],
     "notes": [
      "latch_completion",
      "retry"
     ]
    },
    {
     "id": 6,
     "kind": "completed_kernel_call",
     "word": 83886081,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 50,
     "start": 50,
     "start_status": "observed",
     "end": 60,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "kernel",
     "episode": 6,
     "call_seq": 6,
     "no_kernel_wait": false,
     "source_seqs": [
      6
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

Triple 3,4,5 recognised (class 5, flag 32, flags {16,32}; 30 ts=end=40; 32 ts=end=45>=40 same word): kind 66 absorbs 4,5 and notes retry, latch_completion, clears pending/armed.
Hence kind 20 seq6 does not join; kind 66 bound end_upper 40, duration null, family epoll 232 (class 5).

## 80-on-store-inside-address-loss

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
     "observed_at": 30,
     "start": null,
     "start_status": "unobserved",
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

Barrier at 20 resets state to unknown (no fragment). Flag-64 stores inside kind-68 are eligible: nonzero from unknown state, not the first kind-1: s=null; zero at 40 closes it.
Sources [2,3] (no barrier); duration null, ownership unknown.

## 81-call-bound-touches-store-start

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
     "word": 83886081,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": null,
     "end_status": "unobserved_bounded",
     "end_upper": 20,
     "duration_ns": null,
     "ownership": "kernel",
     "episode": 2,
     "call_seq": 2,
     "no_kernel_wait": false,
     "source_seqs": [
      2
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

Call support [10,20) and fragment support [20,30): max start 20 < min end 20 false, touching, no overlap.
Store after zero at 5: s=20, c=30, duration 10, store ownership.

## 82-pid-reuse-store-state

```json
{
 "status": "VALID",
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "exit_stamp": 10,
   "observations": []
  },
  {
   "pid": 7,
   "lifetime_index": 1,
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
     "observed_at": 20,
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
      2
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

Exit stamp 10: ts5,10 -> lifetime 0 (zero store, no observation); ts20,30 -> lifetime 1.
Lifetime 1 first nonzero store with no earlier word evidence: s=null; closed at 30, duration null, ownership unknown.

## 83-retry-latch-read-failure-next-call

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
      1,
      2
     ],
     "notes": [
      "retry"
     ]
    },
    {
     "id": 4,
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
     "ownership": "kernel",
     "episode": 4,
     "call_seq": 4,
     "no_kernel_wait": false,
     "source_seqs": [
      4
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

Hook-3 failure clears pending and armed (only hooks 1,2,5,6 are transparent): no join for seq4.

## 84-retry-entry-failure-exit-word-next-call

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
      1,
      2
     ],
     "notes": [
      "retry"
     ]
    },
    {
     "id": 4,
     "kind": "completed_kernel_call",
     "word": 83886081,
     "word_status": "exit",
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
     "ownership": "kernel",
     "episode": 1,
     "call_seq": 4,
     "no_kernel_wait": false,
     "source_seqs": [
      3,
      4
     ],
     "notes": [
      "word_read_at_exit"
     ]
    }
   ]
  }
 ]
}
```

Hook-1 failure seq3 (ts30) uniquely matches flag-128 kind 20 seq4: epoll 232, CP [3,4], word_status exit.
Hook-1 failure is transparent; pending armed, words known and equal, both kernel: seq4 joins episode 1.

## 85-retry-zero-store-next-call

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
      1,
      2
     ],
     "notes": [
      "retry"
     ]
    },
    {
     "id": 4,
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
     "ownership": "kernel",
     "episode": 4,
     "call_seq": 4,
     "no_kernel_wait": false,
     "source_seqs": [
      4
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

Store record (kind 1) clears pending/armed: no join. Zero store from unknown state establishes zero, no observation.

## 86-retry-latch-unequal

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
      1,
      2,
      3
     ],
     "notes": [
      "latch_completion",
      "retry"
     ]
    }
   ]
  }
 ]
}
```

Kind 32 follows retry that annotated pending call: attaches regardless of differing word; no point.

## 87-retry-latch-zero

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
      1,
      2,
      3
     ],
     "notes": [
      "latch_completion",
      "retry"
     ]
    }
   ]
  }
 ]
}
```

Zero latch after annotating retry still attaches; no point; word not transferred.

## 88-loss-start-store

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

Barrier at 20 precedes store seq3 at 20, interrupts fragment 2 (L, sources [2,4]); seq3 lies in [20,30) so raw-only.
Store seq5 at 30 (interval end excluded) starts from unknown: s=null; zero at 40 closes, duration null.

## 89-first-store-read-anchors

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
     "observed_at": 5,
     "start": 5,
     "start_status": "observed",
     "end": 10,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 5,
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
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      1,
      2,
      3
     ],
     "notes": []
    }
   ]
  },
  {
   "pid": 8,
   "lifetime_index": 0,
   "exit_stamp": null,
   "observations": [
    {
     "id": 2,
     "kind": "completed_kernel_call",
     "word": 83886081,
     "word_status": "exit",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 5,
     "start": 5,
     "start_status": "observed",
     "end": 10,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 5,
     "ownership": "kernel",
     "episode": 2,
     "call_seq": 2,
     "no_kernel_wait": false,
     "source_seqs": [
      1,
      2
     ],
     "notes": [
      "word_read_at_exit"
     ]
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
      2,
      3,
      4
     ],
     "notes": []
    }
   ]
  },
  {
   "pid": 9,
   "lifetime_index": 0,
   "exit_stamp": null,
   "observations": [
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
      2,
      3,
      4
     ],
     "notes": []
    }
   ]
  },
  {
   "pid": 10,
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
     "observed_at": 20,
     "start": 20,
     "start_status": "observed",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "store",
     "episode": 2,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      1,
      2,
      3
     ],
     "notes": []
    }
   ]
  },
  {
   "pid": 11,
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
     "observed_at": 20,
     "start": 20,
     "start_status": "observed",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 10,
     "ownership": "store",
     "episode": 1,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      1,
      2
     ],
     "notes": []
    }
   ]
  }
 ]
}
```

Anchors: pid7 kind20 read at ts5; pid8 flag-128 read at end10 (failure at 5 outside [10,20]); pid9 kind62 at end10 (zero, matched failure, no call); pid10 kind32 zero at 10; pid11 kind2 zero at 10 (no sequence).
Each anchor word differs from 50331649 with no disqualifier: s=20, c=30, duration 10, anchor seqs added to sources.
pid8 call: hook-1 failure seq1 matches, CP [1,2]; pid9 kind 62 yields no observation.

## 90-first-store-barriers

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
     "observed_at": 12,
     "start": 12,
     "start_status": "observed",
     "end": 15,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 3,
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
     "start": null,
     "start_status": "unobserved",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "unknown",
     "episode": 3,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      3,
      4
     ],
     "notes": [
      "first_store_start_unknown"
     ]
    }
   ]
  },
  {
   "pid": 8,
   "lifetime_index": 0,
   "exit_stamp": null,
   "observations": [
    {
     "id": 3,
     "kind": "store_wait",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 20,
     "start": null,
     "start_status": "unobserved",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "unknown",
     "episode": 3,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      3,
      4
     ],
     "notes": [
      "first_store_start_unknown"
     ]
    }
   ]
  },
  {
   "pid": 9,
   "lifetime_index": 0,
   "exit_stamp": null,
   "observations": [
    {
     "id": 3,
     "kind": "store_wait",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 20,
     "start": null,
     "start_status": "unobserved",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "unknown",
     "episode": 3,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      3,
      4
     ],
     "notes": [
      "first_store_start_unknown"
     ]
    }
   ]
  },
  {
   "pid": 10,
   "lifetime_index": 0,
   "exit_stamp": null,
   "observations": [
    {
     "id": 3,
     "kind": "store_wait",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 20,
     "start": null,
     "start_status": "unobserved",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "unknown",
     "episode": 3,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      3,
      4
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

Each lifetime's anchor is the zero kind-32 read at 10, disqualified inside [10,20] by: flag-256 call at 12 (pid7), kind-61 [12,15) (pid8), hook-3 failure at 15 (pid9), kind-68 [12,15) (pid10). So s=null everywhere.
pid7 flag-256 kind 20 has no failure candidate: missing_entry_failure, family epoll 232, ownership kernel.

## 91-first-store-later-same-word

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
     "kind": "point",
     "word": 50331649,
     "word_status": "latch",
     "timing_source": "point",
     "call_family": "none",
     "syscall": null,
     "observed_at": 15,
     "start": 15,
     "start_status": "observed",
     "end": 15,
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
     "start": null,
     "start_status": "unobserved",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "unknown",
     "episode": 3,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      3,
      4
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

Latest read at 15 has the same word as the store: anchor fails, no earlier read overrides; s=null.
Kind 32 seq2 follows kind 32, RP false: nonzero point with no_kernel_wait=true; zero seq1 creates nothing.

## 92-call-family-evidence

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
     "kind": "end_not_observed",
     "word": 167772161,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "unknown",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": null,
     "end_status": "unobserved_bounded",
     "end_upper": 20,
     "duration_ns": null,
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
   "pid": 8,
   "lifetime_index": 0,
   "exit_stamp": null,
   "observations": [
    {
     "id": 1,
     "kind": "end_not_observed",
     "word": 83886081,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": null,
     "end_status": "unobserved_bounded",
     "end_upper": 20,
     "duration_ns": null,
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
   "pid": 9,
   "lifetime_index": 0,
   "exit_stamp": null,
   "observations": [
    {
     "id": 1,
     "kind": "end_not_observed",
     "word": "unknown",
     "word_status": "unknown",
     "timing_source": "kernel_call",
     "call_family": "unknown",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": null,
     "end_status": "unobserved_bounded",
     "end_upper": 20,
     "duration_ns": null,
     "ownership": "kernel",
     "episode": 1,
     "call_seq": 1,
     "no_kernel_wait": false,
     "source_seqs": [
      1
     ],
     "notes": [
      "missing_entry_failure",
      "word_unknown"
     ]
    }
   ]
  },
  {
   "pid": 10,
   "lifetime_index": 0,
   "exit_stamp": null,
   "observations": [
    {
     "id": 1,
     "kind": "open_at_stop",
     "word": "unknown",
     "word_status": "unknown",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": null,
     "end_status": "unknown_at_stop",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "kernel",
     "episode": 1,
     "call_seq": 1,
     "no_kernel_wait": false,
     "source_seqs": [
      1
     ],
     "notes": [
      "may_still_be_open",
      "missing_entry_failure",
      "word_unknown"
     ]
    }
   ]
  }
 ]
}
```

Kind 66 without flag 4: class-10 word -> unknown/null; class-5 word -> epoll 232; unknown word -> unknown/null with missing_entry_failure (exceptional, no candidate).
Kind 53 flag 256: epoll 232 from kind, word unknown, missing_entry_failure, may_still_be_open.

## 93-on-store-zero-in-address-loss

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
     "kind": "store_wait",
     "word": 50331649,
     "word_status": "store",
     "timing_source": "store_probe",
     "call_family": "none",
     "syscall": null,
     "observed_at": 30,
     "start": 30,
     "start_status": "observed",
     "end": 40,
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

Barrier at 10 resets state; flag-64 zero at 20 inside kind-68 establishes zero (no observation); nonzero at 30 after zero starts at 30; zero at 40 closes: duration 10, sources [3,4].

## 94-repeated-retry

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
      1,
      2,
      3,
      4
     ],
     "notes": [
      "latch_completion",
      "retry"
     ]
    }
   ]
  }
 ]
}
```

Both kind-30 records annotate same pending call; kind 32 follows the second, which annotated: attaches seq4.

## 95-failure-two-outcomes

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
     "ownership": "unknown",
     "episode": 2,
     "call_seq": 2,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3
     ],
     "notes": [
      "ambiguous_entry_failure",
      "call_overlap",
      "word_unknown"
     ]
    },
    {
     "id": 3,
     "kind": "open_at_stop",
     "word": "unknown",
     "word_status": "unknown",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": null,
     "end_status": "unknown_at_stop",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "unknown",
     "episode": 3,
     "call_seq": 3,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3
     ],
     "notes": [
      "ambiguous_entry_failure",
      "call_overlap",
      "may_still_be_open",
      "word_unknown"
     ]
    }
   ]
  }
 ]
}
```

Failure seq1 is candidate for both outcomes, so no unique match: ambiguous_entry_failure, no failure source added; identity from kinds 20/53: epoll 232.
Supports [10,20) and [10,100) overlap: unknown ownership, call_overlap, each adds the other's sequence.

## Ambiguities

none
