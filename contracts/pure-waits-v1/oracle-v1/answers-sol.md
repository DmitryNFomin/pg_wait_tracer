## 01-empty

R04 and R22: the terminal supplies no process lifetime or wait observation.

```json
{
  "status": "VALID",
  "lifetimes": []
}
```

## 02-epoll

R06–R07: the known epoll call owns its recorded interval; 20 - 10 = 10 ns.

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

## 03-file

R06–R07: kind 22 proves file family but no syscall number; 20 - 10 = 10 ns.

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

## 04-zero-call

R06: a zero-length call remains a completed call; 10 - 10 = 0 ns.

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

## 05-unequal-order

R06 and R11: retain two calls in sequence order and separate episodes; durations are 20 - 10 = 10 and 30 - 20 = 10 ns.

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

## 06-equal-without-retry

R11–R12: equal words without an intervening retry do not join episodes; durations are 20 - 10 = 10 and 40 - 30 = 10 ns.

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

## 07-retry-timeout

R12: retry 2 annotates call 1 and arms the join of call 3; timeout 4 annotates call 3. Both durations are 10 ns.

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

## 08-retry-latch

R12–R13: retry 2 annotates call 1; latch 3 attaches to that call and creates no point. The duration is 20 - 10 = 10 ns.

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

## 09-latch-without-retry

R13: latch 2 lacks a preceding retry and becomes a standalone point with no_kernel_wait true. Call duration is 20 - 10 = 10 ns.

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

## 10-point

R13: the nonzero latch is a standalone point with no_kernel_wait true; a point has no duration.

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

## 11-zero-point

R04 and R13: the unattached zero latch creates no observation; retain its lifetime.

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

## 12-orphan-markers

R12–R13: orphan retry and timeout create nothing; timeout is the latch predecessor, so latch 3 has no_kernel_wait true.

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

## 13-bounded-next-call

R09 and R11: the first call has only upper bound 30 and keeps its episode. The second call duration is 40 - 30 = 10 ns.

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

## 14-zero-bound-store

R09 and R19: the bounded call has unknown end even when its support is empty; a zero store creates no fragment or overlap.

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

## 15-terminated-call

R07 and R09: flag 4 proves file family; termination bounds the unobserved end at 40. The later exit is not added as a call source.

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

## 16-first-stop-epoll

R10: the sole first-flagged epoll start remains open at stop; its raw coverage end is neither a return nor an end bound.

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

## 17-first-stop-file

R07 and R10: kind 54 proves file family, with syscall null; stop does not supply a return or process exit.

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

## 18-bounded-continuation

R14: the exact bounded-call/retry/latch triple attaches sources 2 and 3. The unsequenced witness is transparent; end remains unobserved.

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

## 19-continuation-wrong-word

R14 fails because the latch word differs. R13 therefore emits latch 3 with retry source 2 and no_kernel_wait false.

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

## 20-continuation-wrong-bound

R14 fails because retry stamp 21 differs from bound 20. R13 emits a point with retry provenance and no_kernel_wait false.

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

## 21-continuation-ownership

R20 makes call ownership unknown. Flag 512 also prevents R14 recognition; R13 emits the retry-following point independently.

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

## 22-unknown-epoll

R07 uniquely matches hook-1 failure 1 to outcome 2, proving epoll/232. R06 retains unknown word and duration 20 - 10 = 10 ns.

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

## 23-unknown-pread

R07 uniquely matches hook-2 failure 1, proving file/17. R06 retains unknown word and duration 20 - 10 = 10 ns.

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

## 24-unknown-preadv

R07 uniquely matches hook-2 failure 1, proving file/295. R06 retains unknown word and duration 20 - 10 = 10 ns.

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

## 25-unknown-pwrite

R07 uniquely matches hook-2 failure 1, proving file/18. R06 retains unknown word and duration 20 - 10 = 10 ns.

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

## 26-unknown-pwritev

R07 uniquely matches hook-2 failure 1, proving file/296. R06 retains unknown word and duration 20 - 10 = 10 ns.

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

## 27-unknown-uring

R07 uniquely matches hook-2 failure 1, proving file/426. R06 retains unknown word and duration 20 - 10 = 10 ns.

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

## 28-exit-word-epoll

R07–R08: failure 1 uniquely supplies epoll/232; flag 128 marks the known word as read at exit. Duration is 20 - 10 = 10 ns.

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

## 29-exit-word-file

R07–R08: failure 1 uniquely supplies file/17; flag 128 marks the known word as read at exit. Duration is 20 - 10 = 10 ns.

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

## 30-exit-nonwait-epoll

R08: kind 62 is a raw-only non-wait outcome, so neither it nor its entry failure creates a wait observation.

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

## 31-exit-nonio-file

R08: kind 63 is a raw-only non-I/O outcome, so neither it nor its entry failure creates a wait observation.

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

## 32-missing-entry-failure

R07: no entry-failure candidate exists; retain epoll/232 from kind 20 and add missing_entry_failure. Duration is 20 - 10 = 10 ns.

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

## 33-ambiguous-entry-failure

R07: two candidate entry failures prevent a unique match; neither candidate enters sources, and the file syscall stays null. Duration is 10 ns.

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

## 34-intervening-ra-failure

R07: the hook-6 failure is not an entry-failure candidate. Only hook-2 failure 1 matches, proving file/17; duration is 20 - 10 = 10 ns.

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

## 35-wrong-failure-stamp

R07: failure stamp 9 cannot match call start 10. Add missing_entry_failure and retain epoll/232; duration is 20 - 10 = 10 ns.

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

## 36-noncall-failures

R18 and R21: failures create no calls; the hook-4 barrier has no active store fragment to interrupt.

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

## 37-unknown-stop

R03, R07 and R10: open-at-stop classification takes precedence over word uncertainty; the matched failure proves file/426.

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

## 38-unknown-bound

R03, R07 and R09: the unknown-word call remains bounded at 30; the unique matched failure proves epoll/232.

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

## 39-ownership-unknown

R20: flag 512 withholds ownership while preserving the known entry word and completed interval; 20 - 10 = 10 ns.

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

## 40-word-and-ownership-unknown

R07 and R20: matched failure proves file/17; flags 256 and 512 independently qualify word and ownership. Duration is 20 - 10 = 10 ns.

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

## 41-store-interval

R15–R16: zero establishes store state; store 2 opens and store 3 closes the fragment. Probe addresses are not times; 30 - 10 = 20 ns.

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

## 42-store-word-change

R15–R16: the changed-word store closes one fragment and opens another, contributing to both source sets. Durations are 20 - 10 = 10 and 30 - 20 = 10 ns.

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

## 43-redundant-store

R15: the redundant same-word store adds source 3 without restarting the fragment; duration is 30 - 10 = 20 ns.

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

## 44-first-nonzero-store

R15–R16: the first nonzero store has no transition anchor, so start and duration remain null; the redundant store adds provenance.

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

## 45-first-zero-store

R15–R16: the zero store at timestamp zero establishes zero normally. The following fragment duration is 20 - 10 = 10 ns.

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

## 46-on-store

R15–R16 and R18: flag 64 is eligible store evidence; the zero-to-nonzero-to-zero fragment duration is 20 - 10 = 10 ns.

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

## 47-trailing-store-exit

R17: both active fragments become exit-bounded diagnostics with exit source 3 and ownership none. The exit-only lifetime remains empty.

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

## 48-trailing-store-stop

R17: the active store fragment remains open at stop with unknown ownership; stop supplies neither an observed end nor an end bound.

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

## 49-store-contains-call

R19: store support [10,40) overlaps call support [20,30). Both lose ownership and share conflict sources; only the call retains duration 30 - 20 = 10 ns.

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

## 50-missing-zero-before-call

R17 and R19: the exit-bounded store overlaps call [30,40), making both ownerships unknown and adding sources symmetrically. Call duration remains 10 ns.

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

## 51-store-loss-recovery

R18: hook-4 failure and extent coalesce at 20, interrupting the first fragment with sources 3 and 4. Post-loss fragment 5 has unknown start and sources [5,6].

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

## 52-address-loss

R18: the address barrier interrupts fragment 2; the ordinary store inside [20,30) is raw-only. Fragment 5 starts from unknown state after recovery.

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

## 53-loss-extents-only

R18 and R21: loss extents alone create no observations. R04 retains both the exited and the unexited lifetime.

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

## 54-test-diagnostics

R21: witnesses, scheduler records and pointer diagnostics are raw-only. Duplicate unsequenced witnesses remain distinct upstream evidence.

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

## 55-unmatched-exits

R21: unmatched syscall exits create no synthetic entry, wait or duration; retain the raw-only lifetime.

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

## 56-run-facts

R22: optional counters, settings and finalization evidence do not change the call. R06 gives 20 - 10 = 10 ns.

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

## 57-optional-facts-absent

R02 and R22: absent optional run facts introduce no defaults or extra observations. The recorded call duration is 20 - 10 = 10 ns.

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

## 58-pid-reuse

STREAM-CONTRACT section 8 and R23: exit 30 separates the reused pid despite delayed delivery. Both calls have duration 10 ns in independent lifetimes.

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

## 59-equal-stamp-order

STREAM-CONTRACT section 8 orders the tied sequenced records by sequence. R13 makes the latch a separate point; call duration is 20 - 10 = 10 ns.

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

## 60-thread-counters

STREAM-CONTRACT section 7 accepts permitted nonzero thread counters. R22 creates no waits or process lifetimes from them.

```json
{
  "status": "VALID",
  "lifetimes": []
}
```

## 61-double-loss-indistinguishable

R06 and STREAM-CONTRACT section 10: supplied evidence supports exactly one recorded call; undetectable missing hooks cannot be invented. Duration is 20 - 10 = 10 ns.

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

## 62-unfinished

R01 preserves UNFINISHED: STREAM-CONTRACT section 7 priority 5 requires kind 78; kind 79 cannot substitute for a terminal.

```json
{
  "status": "INVALID",
  "reason": "UNFINISHED"
}
```

## 63-close-failed

R01 preserves WRITER_CLOSE_FAILED: STREAM-CONTRACT section 7 priority 9 honors external close failure despite the successful terminal.

```json
{
  "status": "INVALID",
  "reason": "WRITER_CLOSE_FAILED"
}
```

## 64-refusal

R01 preserves ADMISSION_REFUSED: STREAM-CONTRACT section 7 priority 12 rejects kind 65 even with a success terminal.

```json
{
  "status": "INVALID",
  "reason": "ADMISSION_REFUSED"
}
```

## 65-program-skip

R01 preserves PROGRAM_SKIPPED: STREAM-CONTRACT section 7 priority 13 rejects the positive skip delta, 1 - 0 = 1.

```json
{
  "status": "INVALID",
  "reason": "PROGRAM_SKIPPED"
}
```

## 66-invalid-priority

R01 preserves RUN_INVALID_RECORD: STREAM-CONTRACT section 7 priority 11 precedes ADMISSION_REFUSED at priority 12.

```json
{
  "status": "INVALID",
  "reason": "RUN_INVALID_RECORD"
}
```

## 67-overlapping-calls

R20: [10,30) and [20,40) overlap, so both calls gain call_overlap and each other's sequence. Recorded durations remain 20 ns each.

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

## 68-call-in-loss

R07 uniquely matches failure 2. R20 cumulatively retains word_unknown, ownership_unknown and store_coverage_lost from extent 4; duration remains 30 - 20 = 10 ns.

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

## 69-orphan-entry-failure

R17 and R21: an orphan entry failure followed by process exit proves no call or wait; retain the exited lifetime with no observations.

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

## 70-retry-open-stop

R12: retry 2 arms equal-word open call 3 to join episode 1. Each call retains only its own sources; first-call duration is 20 - 10 = 10 ns.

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

## 71-zero-loss-same-word

R18: a zero-length extent is still a barrier and precedes the tied store. It interrupts fragment 2; fragment 4 has unknown start despite the repeated word.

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

## 72-retry-word-change

R12: retry annotates call 1, but unequal words prevent episode joining. The two recorded durations are 10 ns each.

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

## 73-exit-word-ownership

R07–R08 and R20: the exit word and file/17 identity are known, while ownership remains unknown under flag 512. Duration remains 20 - 10 = 10 ns.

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

## 74-missing-writer-input

R01 preserves MALFORMED_INPUT: STREAM-CONTRACT sections 2 and 7 require both writer inputs, including writer_write_errors.

```json
{
  "status": "INVALID",
  "reason": "MALFORMED_INPUT"
}
```

## 75-stop-before-store

R15 and R17: the unanchored store begins after stop zero, giving a diagnostic with null start/end/duration and stop_precedes_observation.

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

## 76-retry-latch-at-lifetime-start

R13: orphan retry 1 gives point 2 no_kernel_wait false. R15 uses that latch read as the first-store transition anchor; 30 - 20 = 10 ns.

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

## 77-unknown-word-call-retry-latch

R13 attaches the latch after an annotated retry even when the call word is unknown. Matched failure and both markers enter sources; duration is 20 - 10 = 10 ns.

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

## 78-nonjoining-call-then-latch

R12: unequal words prevent the second call from joining. R13 sees a call, rather than retry, immediately before latch 4 and creates a separate point. Both calls last 10 ns.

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

## 79-triple-inside-armed-episode

R14: the bounded triple clears the armed episode and keeps its own episode while consuming both markers. The later call starts episode 6; completed calls each last 10 ns.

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

## 80-on-store-inside-address-loss

R18: address loss resets zero state; flag-64 stores inside the interval remain eligible. The first nonzero store has unknown start, and the later zero closes it.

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

## 81-call-bound-touches-store-start

R19: bounded-call support [10,20) only touches store support [20,30), preserving both ownerships. R16 gives store duration 30 - 20 = 10 ns.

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

## 82-pid-reuse-store-state

R23: pid reuse resets store state. The successor's first nonzero store has no anchor, so start and duration are null; the predecessor lifetime remains empty.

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

## 83-retry-latch-read-failure-next-call

R12: a hook-3 failure clears pending state, so the later equal-word call starts its own episode. Retry 2 remains on call 1; both calls last 10 ns.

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

## 84-retry-entry-failure-exit-word-next-call

R12: hook-1 failure is transparent, allowing the equal known exit-word call to join episode 1. R07 adds only failure 3 to that call; both durations are 10 ns.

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

## 85-retry-zero-store-next-call

R12: the intervening zero store clears pending state, so the next equal-word call has its own episode. Both calls last 10 ns.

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

## 86-retry-latch-unequal

R13: an annotated retry attaches the following latch despite its different word. The call keeps its original word and duration 20 - 10 = 10 ns.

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

## 87-retry-latch-zero

R13: an annotated retry attaches the following zero latch; no point is emitted. The call duration stays 20 - 10 = 10 ns.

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

## 88-loss-start-store

R18: the barrier precedes stores at timestamp 20, making the tied ordinary store raw-only. Recovery at 30 supplies a new fragment with unknown start.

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

## 89-first-store-read-anchors

R15: the latest differing reads anchor the first stores; exit reads anchor at end, and the kind-2 witness contributes no sequence. Calls last 5 ns; each store fragment lasts 30 - 20 = 10 ns.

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

## 90-first-store-barriers

R15: unknown-word call evidence, loss extents and hook-3 failure independently disqualify the four first-store anchors. All store starts are null; the unknown-word call lasts 15 - 12 = 3 ns.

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

## 91-first-store-later-same-word

R15 selects the latest read at 15, which equals the stored word, so the earlier zero cannot anchor the store. R13 emits the nonzero latch point independently.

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

## 92-call-family-evidence

R07: class-10 bounded family is unknown; non-class-10 bounded family is epoll/232. Unmatched unknown-word calls gain missing_entry_failure; kind 53 still proves epoll/232.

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

## 93-on-store-zero-in-address-loss

R18: flag-64 zero inside address loss reestablishes zero; the following eligible stores open and close a known-start fragment. Duration is 40 - 30 = 10 ns.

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

## 94-repeated-retry

R12–R13: both retries annotate the same pending call, and the latch attaches through the nearest retry. Sources are [1,2,3,4]; duration is 20 - 10 = 10 ns.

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

## 95-failure-two-outcomes

R07: one failure candidate for two outcomes is ambiguous on both sides, so failure 1 enters neither source set. R20 also qualifies overlapping supports; completed duration is 20 - 10 = 10 ns.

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

## Ambiguities

none
