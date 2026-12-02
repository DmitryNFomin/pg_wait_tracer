## 01-empty

```json
{
 "status": "VALID",
 "lifetimes": []
}
```

No process records; no lifetime emitted (stream 8).

## 02-epoll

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

Kind 20 no flags: column C; epoll 232 default; duration 20-10=10.

## 03-file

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

Kind 22: file, syscall null; duration 10.

## 04-zero-call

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
     "end": 10,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": 0,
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

Zero-length call: duration 0, still a call.

## 05-unequal-order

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
     "word": 83886082,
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
     "kind": "completed_kernel_call",
     "word": 83886081,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "epoll",
     "syscall": 232,
     "observed_at": 20,
     "start": 20,
     "start_status": "observed",
     "end": 30,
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
     "notes": []
    }
   ]
  }
 ]
}
```

Words differ and no retry: no join (R12). Supports [10,20),[20,30) touch, no overlap.

## 06-equal-without-retry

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
     "episode": 2,
     "call_seq": 2,
     "no_kernel_wait": false,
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

Equal words but armed false (no kind 30): no join.

## 07-retry-timeout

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
     "episode": 1,
     "call_seq": 3,
     "no_kernel_wait": false,
     "source_seqs": [
      3,
      4
     ],
     "notes": [
      "timeout_completion"
     ]
    }
   ]
  }
 ]
}
```

Seq2 retry annotates call1, arms. Call 3 equal known kernel words: joins episode 1. Seq4 timeout annotates call 3 only.

## 08-retry-latch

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

Kind 32's predecessor is kind 30 that annotated pending call 1 (R13): attach seq 3 + latch_completion; no point.

## 09-latch-without-retry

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
     "word": 83886081,
     "word_status": "latch",
     "timing_source": "point",
     "call_family": "none",
     "syscall": null,
     "observed_at": 30,
     "start": 30,
     "start_status": "observed",
     "end": 30,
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

Predecessor of 32 is kind 20, RP false: standalone point, no_kernel_wait true, sources [2].

## 10-point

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
     "kind": "point",
     "word": 83886081,
     "word_status": "latch",
     "timing_source": "point",
     "call_family": "none",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": 10,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "none",
     "episode": 1,
     "call_seq": null,
     "no_kernel_wait": true,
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

Lone nonzero kind 32, RP false: point, no_kernel_wait true.

## 11-zero-point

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

Zero latch with no attachment creates no observation; lifetime still present (has a process record).

## 12-orphan-markers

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
     "kind": "point",
     "word": 83886081,
     "word_status": "latch",
     "timing_source": "point",
     "call_family": "none",
     "syscall": null,
     "observed_at": 30,
     "start": 30,
     "start_status": "observed",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "none",
     "episode": 3,
     "call_seq": null,
     "no_kernel_wait": true,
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

30 and 31 with no pending call create nothing. Kind 32's predecessor is kind 31 (not 30): RP false, point with no_kernel_wait true.

## 13-bounded-next-call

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
     "end_upper": 30,
     "duration_ns": null,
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
     "episode": 2,
     "call_seq": 2,
     "no_kernel_wait": false,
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

66 without flag 4, known word high byte 5: epoll 232. Supports [10,30),[30,40) touch. No R14 triple so call 2 has own episode.

## 14-zero-bound-store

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
     "end_upper": 10,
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
  }
 ]
}
```

Zero store creates no fragment; 66 support [10,10) is empty so no overlap; 66 kernel, end_upper 10, duration null.

## 15-terminated-call

```json
{
 "status": "VALID",
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "exit_stamp": 40,
   "observations": [
    {
     "id": 1,
     "kind": "end_not_observed",
     "word": 167772161,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "file",
     "syscall": null,
     "observed_at": 10,
     "start": 10,
     "start_status": "observed",
     "end": null,
     "end_status": "unobserved_bounded",
     "end_upper": 40,
     "duration_ns": null,
     "ownership": "kernel",
     "episode": 1,
     "call_seq": 1,
     "no_kernel_wait": false,
     "source_seqs": [
      1
     ],
     "notes": [
      "terminated"
     ]
    }
   ]
  }
 ]
}
```

66 flag 4 -> file, null; flag 1024 adds terminated. exit_stamp 40 from kind 50.

## 16-first-stop-epoll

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
     "kind": "open_at_stop",
     "word": 83886081,
     "word_status": "entry",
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
      "may_still_be_open"
     ]
    }
   ]
  }
 ]
}
```

Kind 53: open_at_stop, end null/unknown_at_stop, note may_still_be_open; exit_stamp null.

## 17-first-stop-file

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
     "kind": "open_at_stop",
     "word": 167772161,
     "word_status": "entry",
     "timing_source": "kernel_call",
     "call_family": "file",
     "syscall": null,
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
      "may_still_be_open"
     ]
    }
   ]
  }
 ]
}
```

Kind 54: file, syscall null; otherwise as 16.

## 18-bounded-continuation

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

R14 triple 66(flags 56,high byte 5),30(ts=end=20=66.end),32(same word,30>=20) recognised; unsequenced kind 2 does not interrupt.

## 19-continuation-wrong-word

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
    },
    {
     "id": 3,
     "kind": "point",
     "word": 83886082,
     "word_status": "latch",
     "timing_source": "point",
     "call_family": "none",
     "syscall": null,
     "observed_at": 30,
     "start": 30,
     "start_status": "observed",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "none",
     "episode": 3,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3
     ],
     "notes": [
      "retry_without_observed_call"
     ]
    }
   ]
  }
 ]
}
```

Word of 32 differs: no R14. 66 clears pending so kind 30 annotates nothing; 32 has RP true but no annotated call: point, no_kernel_wait false, sources [2,3].

## 20-continuation-wrong-bound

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
    },
    {
     "id": 3,
     "kind": "point",
     "word": 83886081,
     "word_status": "latch",
     "timing_source": "point",
     "call_family": "none",
     "syscall": null,
     "observed_at": 30,
     "start": 30,
     "start_status": "observed",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "none",
     "episode": 3,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3
     ],
     "notes": [
      "retry_without_observed_call"
     ]
    }
   ]
  }
 ]
}
```

Kind 30 ts 21 != 66.end 20: not R14. Orphan retry then point as in 19.

## 21-continuation-ownership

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
    },
    {
     "id": 3,
     "kind": "point",
     "word": 83886081,
     "word_status": "latch",
     "timing_source": "point",
     "call_family": "none",
     "syscall": null,
     "observed_at": 30,
     "start": 30,
     "start_status": "observed",
     "end": 30,
     "end_status": "observed",
     "end_upper": null,
     "duration_ns": null,
     "ownership": "none",
     "episode": 3,
     "call_seq": null,
     "no_kernel_wait": false,
     "source_seqs": [
      2,
      3
     ],
     "notes": [
      "retry_without_observed_call"
     ]
    }
   ]
  }
 ]
}
```

Flag 512 outside {8,16,32}: no R14; R20 flag 512 -> ownership unknown + ownership_unknown. Then orphan retry + point as in 19.

## 22-unknown-epoll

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

Hook1 stage2 failure ts10 seq1<2 uniquely matches kind 20: epoll, slp0>>8&4095=232, source 1 added. Flag 256: column U, word_unknown; ownership stays kernel.

## 23-unknown-pread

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

Hook2 failure matches kind 22 uniquely; syscall (slp0>>8)&4095=17; file; column U, word_unknown, sources [1,2].

## 24-unknown-preadv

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
     "syscall": 295,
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

Hook2 failure matches kind 22 uniquely; syscall (slp0>>8)&4095=295; file; column U, word_unknown, sources [1,2].

## 25-unknown-pwrite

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
     "syscall": 18,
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

Hook2 failure matches kind 22 uniquely; syscall (slp0>>8)&4095=18; file; column U, word_unknown, sources [1,2].

## 26-unknown-pwritev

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
     "syscall": 296,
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

Hook2 failure matches kind 22 uniquely; syscall (slp0>>8)&4095=296; file; column U, word_unknown, sources [1,2].

## 27-unknown-uring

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
     "syscall": 426,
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

Hook2 failure matches kind 22 uniquely; syscall (slp0>>8)&4095=426; file; column U, word_unknown, sources [1,2].

## 28-exit-word-epoll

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
     "word": 83886081,
     "word_status": "exit",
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
      2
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

Flag 128 exceptional; hook1 match: epoll 232, sources [1,2]; word_status exit, note word_read_at_exit; column C.

## 29-exit-word-file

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
    }
   ]
  }
 ]
}
```

Flag 128, hook2 match, syscall (1052928>>8)&4095=17; file; word_status exit.

## 30-exit-nonwait-epoll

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

Kind 62 creates no wait observation; kind 60 raw-only.

## 31-exit-nonio-file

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

Kind 63 creates no wait observation.

## 32-missing-entry-failure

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
  }
 ]
}
```

Flag 256 exceptional, no candidate failure: missing_entry_failure; family epoll 232 from kind 20; ownership kernel.

## Ambiguities

none
