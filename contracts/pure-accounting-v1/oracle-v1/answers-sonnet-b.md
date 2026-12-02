## 31 / 0

```json
{
 "scenario": "31",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "exit",
    "window_ns": 20,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 5,
       "run_queue_ns": 2,
       "asleep_ns": 3
      },
      "total": {
       "on_cpu_ns": 5,
       "run_queue_ns": 2,
       "asleep_ns": 3
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "UNCOVERED"
      ]
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID, waits: no observations (kind 68 raw-only). Exit 30=T so b=30 exit; a=10 (kind 68 ts); envelope [10,30). Kind 73 end 0: state zero.
- Mask [10,20) -> uncovered; [20,30) outside_wait. Boundaries 10,20,30. Snapshots: kind 68 reason 1 only at end 20 (3,5); kind 50 at 30 (5,8); none at 10.
- [10,20): UNCOVERED + MISSING_SNAPSHOT (no snapshot at 10) -> unsplit. [20,30): dP=2,dS=3,len 10 -> cpu 5, rq 2, asleep 3, split. Window 1 [20,30): uncovered segment has no intersection -> zero row, no reasons.
- Window [10, 30].

## 31 / 1

```json
{
 "scenario": "31",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "exit",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 5,
       "run_queue_ns": 2,
       "asleep_ns": 3
      },
      "total": {
       "on_cpu_ns": 5,
       "run_queue_ns": 2,
       "asleep_ns": 3
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID, waits: no observations (kind 68 raw-only). Exit 30=T so b=30 exit; a=10 (kind 68 ts); envelope [10,30). Kind 73 end 0: state zero.
- Mask [10,20) -> uncovered; [20,30) outside_wait. Boundaries 10,20,30. Snapshots: kind 68 reason 1 only at end 20 (3,5); kind 50 at 30 (5,8); none at 10.
- [10,20): UNCOVERED + MISSING_SNAPSHOT (no snapshot at 10) -> unsplit. [20,30): dP=2,dS=3,len 10 -> cpu 5, rq 2, asleep 3, split. Window 1 [20,30): uncovered segment has no intersection -> zero row, no reasons.
- Window [20, 30].

## 32 / 0

```json
{
 "scenario": "32",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 5,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 15,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 5,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 5,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT"
      ]
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "UNCOVERED"
      ]
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; no exit so b=T=20, end_kind stop; a=5 (kind 1 ts); envelope [5,20). Kind 1 zero store creates no observation; kind 68 reason 3 [10,20) is the mask; no snapshot from reason 3.
- Boundaries 5,10,20. Only snapshot is the kind-1 point (0,0) at 5. [5,10): outside_wait, no snapshot at 10 -> MISSING_SNAPSHOT. [10,20): uncovered, UNCOVERED + MISSING_SNAPSHOT.
- No AFTER_STORE qualification: the kind-1 store at 5 lies outside extent [10,20).
- Window [5, 20].

## 32 / 1

```json
{
 "scenario": "32",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 5,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "UNCOVERED"
      ]
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; no exit so b=T=20, end_kind stop; a=5 (kind 1 ts); envelope [5,20). Kind 1 zero store creates no observation; kind 68 reason 3 [10,20) is the mask; no snapshot from reason 3.
- Boundaries 5,10,20. Only snapshot is the kind-1 point (0,0) at 5. [5,10): outside_wait, no snapshot at 10 -> MISSING_SNAPSHOT. [10,20): uncovered, UNCOVERED + MISSING_SNAPSHOT.
- No AFTER_STORE qualification: the kind-1 store at 5 lies outside extent [10,20).
- Window [10, 20].

## 33 / 0

```json
{
 "scenario": "33",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "exit",
    "window_ns": 20,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 5,
     "scheduler": {
      "basis": "measured",
      "split_ns": 5,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 5,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 5,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 15,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 15,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "UNCOVERED"
      ]
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; exit 30=T so exit; a=10 (kind 61 ts); envelope [10,30). Masks [10,20) union [15,25) = [10,25) uncovered; [25,30) outside_wait.
- Boundaries: 10,15,20,25,30 (mask edges, barrier stamps 10 and 15, snapshots 25 (kind 68 reason 1 zero pair) and 30 (kind 50 zero pair)). Segments are not coalesced.
- [10,15),[15,20),[20,25) have no snapshot at their start -> UNCOVERED + MISSING_SNAPSHOT. [25,30): recorded zero pairs, split, cpu 5.
- Window [10, 30].

## 33 / 1

```json
{
 "scenario": "33",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "exit",
    "window_ns": 5,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 5,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 5,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "UNCOVERED"
      ]
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; exit 30=T so exit; a=10 (kind 61 ts); envelope [10,30). Masks [10,20) union [15,25) = [10,25) uncovered; [25,30) outside_wait.
- Boundaries: 10,15,20,25,30 (mask edges, barrier stamps 10 and 15, snapshots 25 (kind 68 reason 1 zero pair) and 30 (kind 50 zero pair)). Segments are not coalesced.
- [10,15),[15,20),[20,25) have no snapshot at their start -> UNCOVERED + MISSING_SNAPSHOT. [25,30): recorded zero pairs, split, cpu 5.
- Window [15, 20].

## 33 / 2

```json
{
 "scenario": "33",
 "window_index": 2,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "exit",
    "window_ns": 5,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 5,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 5,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "UNCOVERED",
       "WINDOW_CUT"
      ]
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; exit 30=T so exit; a=10 (kind 61 ts); envelope [10,30). Masks [10,20) union [15,25) = [10,25) uncovered; [25,30) outside_wait.
- Boundaries: 10,15,20,25,30 (mask edges, barrier stamps 10 and 15, snapshots 25 (kind 68 reason 1 zero pair) and 30 (kind 50 zero pair)). Segments are not coalesced.
- [10,15),[15,20),[20,25) have no snapshot at their start -> UNCOVERED + MISSING_SNAPSHOT. [25,30): recorded zero pairs, split, cpu 5.
- Window [18, 23].

## 34 / 0

```json
{
 "scenario": "34",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 25,
    "end_kind": "stop",
    "window_ns": 15,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 5,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 5,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "OWNERSHIP_NOT_ESTABLISHED"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "ownership_conflict",
       "word": 83886081,
       "ns": 5,
       "scheduler": {
        "basis": "measured",
        "split_ns": 0,
        "not_split_ns": 5,
        "measured": {
         "on_cpu_ns": null,
         "run_queue_ns": null,
         "asleep_ns": null
        },
        "total": {
         "on_cpu_ns": null,
         "run_queue_ns": null,
         "asleep_ns": null
        },
        "reasons": [
         "MISSING_SNAPSHOT",
         "OWNERSHIP_NOT_ESTABLISHED"
        ]
       }
      }
     ]
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "UNCOVERED"
      ]
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 1
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; no exit, T=25 so b=25 stop; a=10; envelope [10,25). Call [10,20) overlaps kind-61 loss [15,25): ownership unknown -> uncertainty support, cause ownership_conflict, word 83886081.
- Mask [15,25) wins: [10,15) ownership_not_established (key ownership_conflict/83886081), [15,25) uncovered. Boundaries 10,15,20,25; snapshots at 10 (0,0), 20 (3,5), 25 (4,6); none at 15.
- [10,15): ONE + MISSING_SNAPSHOT. [15,20): UC + MISSING_SNAPSHOT. [20,25): both endpoints unique (dP1,dS1) but class uncovered -> UC only. Unknown-ownership completion intersects mask -> unattributed_completions 1 at end 20; named row 83886081 has 0 completed.
- Window [10, 26].

## 34 / 1

```json
{
 "scenario": "34",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 25,
    "end_kind": "stop",
    "window_ns": 5,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 5,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 5,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "OWNERSHIP_NOT_ESTABLISHED"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "ownership_conflict",
       "word": 83886081,
       "ns": 5,
       "scheduler": {
        "basis": "measured",
        "split_ns": 0,
        "not_split_ns": 5,
        "measured": {
         "on_cpu_ns": null,
         "run_queue_ns": null,
         "asleep_ns": null
        },
        "total": {
         "on_cpu_ns": null,
         "run_queue_ns": null,
         "asleep_ns": null
        },
        "reasons": [
         "MISSING_SNAPSHOT",
         "OWNERSHIP_NOT_ESTABLISHED"
        ]
       }
      }
     ]
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; no exit, T=25 so b=25 stop; a=10; envelope [10,25). Call [10,20) overlaps kind-61 loss [15,25): ownership unknown -> uncertainty support, cause ownership_conflict, word 83886081.
- Mask [15,25) wins: [10,15) ownership_not_established (key ownership_conflict/83886081), [15,25) uncovered. Boundaries 10,15,20,25; snapshots at 10 (0,0), 20 (3,5), 25 (4,6); none at 15.
- [10,15): ONE + MISSING_SNAPSHOT. [15,20): UC + MISSING_SNAPSHOT. [20,25): both endpoints unique (dP1,dS1) but class uncovered -> UC only. Unknown-ownership completion intersects mask -> unattributed_completions 1 at end 20; named row 83886081 has 0 completed.
- Window [10, 15].

## 34 / 2

```json
{
 "scenario": "34",
 "window_index": 2,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 25,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": [
      {
       "cause": "ownership_conflict",
       "word": 83886081,
       "ns": 0,
       "scheduler": {
        "basis": "measured",
        "split_ns": 0,
        "not_split_ns": 0,
        "measured": {
         "on_cpu_ns": 0,
         "run_queue_ns": 0,
         "asleep_ns": 0
        },
        "total": {
         "on_cpu_ns": 0,
         "run_queue_ns": 0,
         "asleep_ns": 0
        },
        "reasons": []
       }
      }
     ]
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "UNCOVERED"
      ]
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 1
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; no exit, T=25 so b=25 stop; a=10; envelope [10,25). Call [10,20) overlaps kind-61 loss [15,25): ownership unknown -> uncertainty support, cause ownership_conflict, word 83886081.
- Mask [15,25) wins: [10,15) ownership_not_established (key ownership_conflict/83886081), [15,25) uncovered. Boundaries 10,15,20,25; snapshots at 10 (0,0), 20 (3,5), 25 (4,6); none at 15.
- [10,15): ONE + MISSING_SNAPSHOT. [15,20): UC + MISSING_SNAPSHOT. [20,25): both endpoints unique (dP1,dS1) but class uncovered -> UC only. Unknown-ownership completion intersects mask -> unattributed_completions 1 at end 20; named row 83886081 has 0 completed.
- Window [15, 25].

## 35 / 0

```json
{
 "scenario": "35",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "UNCOVERED"
      ]
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 1
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; no exit, b=T=20 stop; a=10; envelope [10,20) wholly in kind-68 mask. Flag-64 stores are eligible in address loss: zero at 11, nonzero at 12, zero at 18 -> store_wait word 83886081 [12,18) ownership store (exists as named row).
- Loss has priority: whole envelope uncovered. Completion support [12,18) intersects the mask -> unattributed_completions 1 at end 18, named completed 0, named ns 0.
- Boundaries 10,11,12,18,20 (kind-1 points are zero pairs at 11,12,18). [10,11) and [18,20) lack a snapshot at one end -> MISSING_SNAPSHOT; interior segments only UNCOVERED.
- Window [10, 21].

## 35 / 1

```json
{
 "scenario": "35",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 6,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 6,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 6,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "UNCOVERED"
      ]
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; no exit, b=T=20 stop; a=10; envelope [10,20) wholly in kind-68 mask. Flag-64 stores are eligible in address loss: zero at 11, nonzero at 12, zero at 18 -> store_wait word 83886081 [12,18) ownership store (exists as named row).
- Loss has priority: whole envelope uncovered. Completion support [12,18) intersects the mask -> unattributed_completions 1 at end 18, named completed 0, named ns 0.
- Boundaries 10,11,12,18,20 (kind-1 points are zero pairs at 11,12,18). [10,11) and [18,20) lack a snapshot at one end -> MISSING_SNAPSHOT; interior segments only UNCOVERED.
- Window [12, 18].

## 35 / 2

```json
{
 "scenario": "35",
 "window_index": 2,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 1,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 1,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 1,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "UNCOVERED",
       "WINDOW_CUT"
      ]
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 1
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; no exit, b=T=20 stop; a=10; envelope [10,20) wholly in kind-68 mask. Flag-64 stores are eligible in address loss: zero at 11, nonzero at 12, zero at 18 -> store_wait word 83886081 [12,18) ownership store (exists as named row).
- Loss has priority: whole envelope uncovered. Completion support [12,18) intersects the mask -> unattributed_completions 1 at end 18, named completed 0, named ns 0.
- Boundaries 10,11,12,18,20 (kind-1 points are zero pairs at 11,12,18). [10,11) and [18,20) lack a snapshot at one end -> MISSING_SNAPSHOT; interior segments only UNCOVERED.
- Window [18, 19].

## 36 / 0

```json
{
 "scenario": "36",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [
    "AFTER_STORE_DURING_ADDRESS_LOSS"
   ],
   "classes": [
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "UNCOVERED"
      ]
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; b=T=20 stop; a=10; envelope [10,20) all mask. Kind-1 stores without flag 64 inside kind-68 loss are raw-only: no observations, no named rows.
- Qualification AFTER_STORE_DURING_ADDRESS_LOSS: kind-1 records without flag 64 at 11,12,18 lie in [10,20). Segments as in the flag-64 variant (snapshots at 11,12,18 still exist).
- Window [10, 21].

## 37 / 0

```json
{
 "scenario": "37",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 5,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 15,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "OWNERSHIP_NOT_ESTABLISHED"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "end_unobserved",
       "word": 83886081,
       "ns": 5,
       "scheduler": {
        "basis": "measured",
        "split_ns": 0,
        "not_split_ns": 5,
        "measured": {
         "on_cpu_ns": null,
         "run_queue_ns": null,
         "asleep_ns": null
        },
        "total": {
         "on_cpu_ns": null,
         "run_queue_ns": null,
         "asleep_ns": null
        },
        "reasons": [
         "OWNERSHIP_NOT_ESTABLISHED"
        ]
       }
      },
      {
       "cause": "start_unknown",
       "word": 83886081,
       "ns": 5,
       "scheduler": {
        "basis": "measured",
        "split_ns": 0,
        "not_split_ns": 5,
        "measured": {
         "on_cpu_ns": null,
         "run_queue_ns": null,
         "asleep_ns": null
        },
        "total": {
         "on_cpu_ns": null,
         "run_queue_ns": null,
         "asleep_ns": null
        },
        "reasons": [
         "OWNERSHIP_NOT_ESTABLISHED"
        ]
       }
      }
     ]
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 5,
     "scheduler": {
      "basis": "measured",
      "split_ns": 5,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 5,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 5,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 1,
     "open_at_stop": 0,
     "unattributed_completions": 1
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; b=T=20 stop; a=5; envelope [5,20). Kind-61 mask [15,15) is empty. Fragment (start 10) is interrupted by the barrier at 15: diagnostic, support [10,15), cause end_unobserved, word 83886081.
- Store at 15 (nonzero from unknown after loss) has null start; closed at 20 -> store_wait with ownership unknown, support [15,20), cause start_unknown. Segments [5,10) outside_wait (zero pairs, split), [10,15) and [15,20) ownership_not_established.
- Counts: loss-interrupted diagnostic -> ends_not_observed 1 at interrupting ts 15; unknown-start closed store -> unattributed_completions 1 at end 20; named completed 0.
- Window-specific placement uses l<=t<r and t<=b=20 (stamp 20 counts in a window starting at 20, window_ns 0 there).
- Window [5, 21].

## 37 / 1

```json
{
 "scenario": "37",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 5,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 1,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 1,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 1,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "OWNERSHIP_NOT_ESTABLISHED",
       "WINDOW_CUT"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "end_unobserved",
       "word": 83886081,
       "ns": 0,
       "scheduler": {
        "basis": "measured",
        "split_ns": 0,
        "not_split_ns": 0,
        "measured": {
         "on_cpu_ns": 0,
         "run_queue_ns": 0,
         "asleep_ns": 0
        },
        "total": {
         "on_cpu_ns": 0,
         "run_queue_ns": 0,
         "asleep_ns": 0
        },
        "reasons": []
       }
      },
      {
       "cause": "start_unknown",
       "word": 83886081,
       "ns": 1,
       "scheduler": {
        "basis": "measured",
        "split_ns": 0,
        "not_split_ns": 1,
        "measured": {
         "on_cpu_ns": null,
         "run_queue_ns": null,
         "asleep_ns": null
        },
        "total": {
         "on_cpu_ns": null,
         "run_queue_ns": null,
         "asleep_ns": null
        },
        "reasons": [
         "OWNERSHIP_NOT_ESTABLISHED",
         "WINDOW_CUT"
        ]
       }
      }
     ]
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 1,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; b=T=20 stop; a=5; envelope [5,20). Kind-61 mask [15,15) is empty. Fragment (start 10) is interrupted by the barrier at 15: diagnostic, support [10,15), cause end_unobserved, word 83886081.
- Store at 15 (nonzero from unknown after loss) has null start; closed at 20 -> store_wait with ownership unknown, support [15,20), cause start_unknown. Segments [5,10) outside_wait (zero pairs, split), [10,15) and [15,20) ownership_not_established.
- Counts: loss-interrupted diagnostic -> ends_not_observed 1 at interrupting ts 15; unknown-start closed store -> unattributed_completions 1 at end 20; named completed 0.
- Window-specific placement uses l<=t<r and t<=b=20 (stamp 20 counts in a window starting at 20, window_ns 0 there).
- Window [15, 16].

## 37 / 2

```json
{
 "scenario": "37",
 "window_index": 2,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 5,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 0,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": [
      {
       "cause": "end_unobserved",
       "word": 83886081,
       "ns": 0,
       "scheduler": {
        "basis": "measured",
        "split_ns": 0,
        "not_split_ns": 0,
        "measured": {
         "on_cpu_ns": 0,
         "run_queue_ns": 0,
         "asleep_ns": 0
        },
        "total": {
         "on_cpu_ns": 0,
         "run_queue_ns": 0,
         "asleep_ns": 0
        },
        "reasons": []
       }
      },
      {
       "cause": "start_unknown",
       "word": 83886081,
       "ns": 0,
       "scheduler": {
        "basis": "measured",
        "split_ns": 0,
        "not_split_ns": 0,
        "measured": {
         "on_cpu_ns": 0,
         "run_queue_ns": 0,
         "asleep_ns": 0
        },
        "total": {
         "on_cpu_ns": 0,
         "run_queue_ns": 0,
         "asleep_ns": 0
        },
        "reasons": []
       }
      }
     ]
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 1
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; b=T=20 stop; a=5; envelope [5,20). Kind-61 mask [15,15) is empty. Fragment (start 10) is interrupted by the barrier at 15: diagnostic, support [10,15), cause end_unobserved, word 83886081.
- Store at 15 (nonzero from unknown after loss) has null start; closed at 20 -> store_wait with ownership unknown, support [15,20), cause start_unknown. Segments [5,10) outside_wait (zero pairs, split), [10,15) and [15,20) ownership_not_established.
- Counts: loss-interrupted diagnostic -> ends_not_observed 1 at interrupting ts 15; unknown-start closed store -> unattributed_completions 1 at end 20; named completed 0.
- Window-specific placement uses l<=t<r and t<=b=20 (stamp 20 counts in a window starting at 20, window_ns 0 there).
- Window [20, 21].

## 38 / 0

```json
{
 "scenario": "38",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 5,
    "end_ns": 25,
    "end_kind": "exit",
    "window_ns": 20,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 5,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 5,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "OWNERSHIP_NOT_ESTABLISHED"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "end_unobserved",
       "word": 83886081,
       "ns": 5,
       "scheduler": {
        "basis": "measured",
        "split_ns": 0,
        "not_split_ns": 5,
        "measured": {
         "on_cpu_ns": null,
         "run_queue_ns": null,
         "asleep_ns": null
        },
        "total": {
         "on_cpu_ns": null,
         "run_queue_ns": null,
         "asleep_ns": null
        },
        "reasons": [
         "MISSING_SNAPSHOT",
         "OWNERSHIP_NOT_ESTABLISHED"
        ]
       }
      }
     ]
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 10,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 10,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 5,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 5,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "UNCOVERED"
      ]
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 1,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; exit 25=T so exit, a=5, envelope [5,25). Hook-4 failure at 15 interrupts the fragment (start 10, word 83886081): support [10,15), end_unobserved. Mask [15,t) where t=20 (eligible zero store).
- Boundaries 5,10,15,20,25. Snapshots (0,0) at 5,10,20,25 (kind 60 gives none). [5,10) and [20,25) split cpu 5; [10,15) ONE+MISSING_SNAPSHOT; [15,20) UC+MISSING_SNAPSHOT.
- ends_not_observed 1 at interrupting kind-60 ts 15.
- Window [5, 26].

## 38 / 1

```json
{
 "scenario": "38",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 5,
    "end_ns": 25,
    "end_kind": "exit",
    "window_ns": 5,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": [
      {
       "cause": "end_unobserved",
       "word": 83886081,
       "ns": 0,
       "scheduler": {
        "basis": "measured",
        "split_ns": 0,
        "not_split_ns": 0,
        "measured": {
         "on_cpu_ns": 0,
         "run_queue_ns": 0,
         "asleep_ns": 0
        },
        "total": {
         "on_cpu_ns": 0,
         "run_queue_ns": 0,
         "asleep_ns": 0
        },
        "reasons": []
       }
      }
     ]
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 5,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 5,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "UNCOVERED"
      ]
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 1,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; exit 25=T so exit, a=5, envelope [5,25). Hook-4 failure at 15 interrupts the fragment (start 10, word 83886081): support [10,15), end_unobserved. Mask [15,t) where t=20 (eligible zero store).
- Boundaries 5,10,15,20,25. Snapshots (0,0) at 5,10,20,25 (kind 60 gives none). [5,10) and [20,25) split cpu 5; [10,15) ONE+MISSING_SNAPSHOT; [15,20) UC+MISSING_SNAPSHOT.
- ends_not_observed 1 at interrupting kind-60 ts 15.
- Window [15, 20].

## 38 / 2

```json
{
 "scenario": "38",
 "window_index": 2,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 5,
    "end_ns": 25,
    "end_kind": "exit",
    "window_ns": 5,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": [
      {
       "cause": "end_unobserved",
       "word": 83886081,
       "ns": 0,
       "scheduler": {
        "basis": "measured",
        "split_ns": 0,
        "not_split_ns": 0,
        "measured": {
         "on_cpu_ns": 0,
         "run_queue_ns": 0,
         "asleep_ns": 0
        },
        "total": {
         "on_cpu_ns": 0,
         "run_queue_ns": 0,
         "asleep_ns": 0
        },
        "reasons": []
       }
      }
     ]
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 5,
     "scheduler": {
      "basis": "measured",
      "split_ns": 5,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 5,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 5,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; exit 25=T so exit, a=5, envelope [5,25). Hook-4 failure at 15 interrupts the fragment (start 10, word 83886081): support [10,15), end_unobserved. Mask [15,t) where t=20 (eligible zero store).
- Boundaries 5,10,15,20,25. Snapshots (0,0) at 5,10,20,25 (kind 60 gives none). [5,10) and [20,25) split cpu 5; [10,15) ONE+MISSING_SNAPSHOT; [15,20) UC+MISSING_SNAPSHOT.
- ends_not_observed 1 at interrupting kind-60 ts 15.
- Window [20, 25].

## 39 / 0

```json
{
 "scenario": "39",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 2,
       "run_queue_ns": 3,
       "asleep_ns": 5
      },
      "total": {
       "on_cpu_ns": 2,
       "run_queue_ns": 3,
       "asleep_ns": 5
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 1,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; b=T=20 stop; a=10 (kind 60 is not evidence; kind 20 ts 10). Flag-256 call with matched hook-1 failure -> unclassified_call, ownership kernel, no numeric word -> no named row.
- Single segment [10,20): snapshots (0,0)@10,(3,5)@20, dP=3,dS=5 <=10 -> cpu 2, rq 3, asleep 5, split. unclassified_calls 1 at end 20.
- Window [10, 21].

## 40 / 0

```json
{
 "scenario": "40",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": null,
    "end_ns": 30,
    "end_kind": "stop",
    "window_ns": 0,
    "outside_envelope_ns": 30,
    "reason": "NO_ACCOUNTING_EVIDENCE"
   },
   "qualifications": [],
   "classes": [
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; lifetime pid 7 index 0 holds only diagnostics (kinds 2,40,41,42,64): none is accounting evidence, so start_ns null, envelope empty, reason NO_ACCOUNTING_EVIDENCE.
- b=T=30 (no exit), end_kind stop; end_ns reported as 30. window_ns 0, outside_envelope_ns = r-l. All rows zero, no counts.
- Window [0, 30].

## 40 / 1

```json
{
 "scenario": "40",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": null,
    "end_ns": 30,
    "end_kind": "stop",
    "window_ns": 0,
    "outside_envelope_ns": 10,
    "reason": "NO_ACCOUNTING_EVIDENCE"
   },
   "qualifications": [],
   "classes": [
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; lifetime pid 7 index 0 holds only diagnostics (kinds 2,40,41,42,64): none is accounting evidence, so start_ns null, envelope empty, reason NO_ACCOUNTING_EVIDENCE.
- b=T=30 (no exit), end_kind stop; end_ns reported as 30. window_ns 0, outside_envelope_ns = r-l. All rows zero, no counts.
- Window [10, 20].

## 41 / 0

```json
{
 "scenario": "41",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 2,
       "run_queue_ns": 3,
       "asleep_ns": 5
      },
      "total": {
       "on_cpu_ns": 2,
       "run_queue_ns": 3,
       "asleep_ns": 5
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; b=T=20 stop; a=10. Diagnostics 40/42/41 add no boundary or snapshot. One segment [10,20) named_wait 83886081 (kernel ownership), snapshots (0,0)@10,(3,5)@20 -> cpu 2, rq 3, asleep 5.
- completed_waits 1 at end 20: counted only where l<=20<r, so window [10,20) and [11,19) count 0. Window [11,19) cuts the segment -> WINDOW_CUT, nulls.
- Window [10, 20].

## 41 / 1

```json
{
 "scenario": "41",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 8,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 8,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 8,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "WINDOW_CUT"
      ]
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; b=T=20 stop; a=10. Diagnostics 40/42/41 add no boundary or snapshot. One segment [10,20) named_wait 83886081 (kernel ownership), snapshots (0,0)@10,(3,5)@20 -> cpu 2, rq 3, asleep 5.
- completed_waits 1 at end 20: counted only where l<=20<r, so window [10,20) and [11,19) count 0. Window [11,19) cuts the segment -> WINDOW_CUT, nulls.
- Window [11, 19].

## 42 / 0

```json
{
 "scenario": "42",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "stop",
    "window_ns": 20,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 2,
       "run_queue_ns": 3,
       "asleep_ns": 5
      },
      "total": {
       "on_cpu_ns": 2,
       "run_queue_ns": 3,
       "asleep_ns": 5
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT"
      ]
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 1,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; no exit, b=T=30 stop (terminal pre1=40 irrelevant); a=10; envelope [10,30). Segments [10,20) named 83886081 (split cpu2 rq3 as5) and [20,30) outside_wait (no snapshot at 30 -> MISSING_SNAPSHOT).
- completed_waits at stamp 20 counts in windows containing 20 (even with zero named ns in [20,30)); window [22,28) cuts [20,30) -> WINDOW_CUT.
- Window [10, 30].

## 42 / 1

```json
{
 "scenario": "42",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT"
      ]
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 1,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; no exit, b=T=30 stop (terminal pre1=40 irrelevant); a=10; envelope [10,30). Segments [10,20) named 83886081 (split cpu2 rq3 as5) and [20,30) outside_wait (no snapshot at 30 -> MISSING_SNAPSHOT).
- completed_waits at stamp 20 counts in windows containing 20 (even with zero named ns in [20,30)); window [22,28) cuts [20,30) -> WINDOW_CUT.
- Window [20, 30].

## 42 / 2

```json
{
 "scenario": "42",
 "window_index": 2,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "stop",
    "window_ns": 6,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 6,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 6,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "WINDOW_CUT"
      ]
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; no exit, b=T=30 stop (terminal pre1=40 irrelevant); a=10; envelope [10,30). Segments [10,20) named 83886081 (split cpu2 rq3 as5) and [20,30) outside_wait (no snapshot at 30 -> MISSING_SNAPSHOT).
- completed_waits at stamp 20 counts in windows containing 20 (even with zero named ns in [20,30)); window [22,28) cuts [20,30) -> WINDOW_CUT.
- Window [22, 28].

## 43 / 0

```json
{
 "scenario": "43",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "exit",
    "window_ns": 20,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 20,
     "scheduler": {
      "basis": "measured",
      "split_ns": 20,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 9,
       "run_queue_ns": 5,
       "asleep_ns": 6
      },
      "total": {
       "on_cpu_ns": 9,
       "run_queue_ns": 5,
       "asleep_ns": 6
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; kinds 30/31 have no pending call -> raw-only, no observations; exit 30=T; a=10; envelope [10,30), all outside_wait. Snapshots (2,3)@10,(5,8)@20,(7,9)@30.
- [10,20): dP3,dS5 <=10 -> cpu 2,rq 3,as 5. [20,30): dP2,dS1 -> cpu 7,rq 2,as 1. No qualification, no counts.
- Window [10, 30].

## 43 / 1

```json
{
 "scenario": "43",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "exit",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 7,
       "run_queue_ns": 2,
       "asleep_ns": 1
      },
      "total": {
       "on_cpu_ns": 7,
       "run_queue_ns": 2,
       "asleep_ns": 1
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; kinds 30/31 have no pending call -> raw-only, no observations; exit 30=T; a=10; envelope [10,30), all outside_wait. Snapshots (2,3)@10,(5,8)@20,(7,9)@30.
- [10,20): dP3,dS5 <=10 -> cpu 2,rq 3,as 5. [20,30): dP2,dS1 -> cpu 7,rq 2,as 1. No qualification, no counts.
- Window [20, 30].

## 44 / 0

```json
{
 "scenario": "44",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 40,
    "end_kind": "stop",
    "window_ns": 30,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 10,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 10,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "named_wait",
     "word": 83886082,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 10,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 10,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "named_wait",
     "word": 83886083,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 10
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 10
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 3,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; b=T=40 stop; a=10. Snapshots: (0,0)@10,(0,0)@20 (two spans agree),(10,0)@30 (agree),(10,10)@40. Three named segments, ownership kernel.
- [10,20) cpu10 rq0 as0; [20,30) dP10 dS0 (sum equals length, not exceeding) cpu0 rq10; [30,40) dP0 dS10 cpu0 as10. Zero components are emitted as numbers.
- completed_waits at stamps 20,30,40 placed by l<=t<r, t<=40.
- Window [10, 41].

## 44 / 1

```json
{
 "scenario": "44",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 40,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 10,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 10,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "named_wait",
     "word": 83886082,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "named_wait",
     "word": 83886083,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; b=T=40 stop; a=10. Snapshots: (0,0)@10,(0,0)@20 (two spans agree),(10,0)@30 (agree),(10,10)@40. Three named segments, ownership kernel.
- [10,20) cpu10 rq0 as0; [20,30) dP10 dS0 (sum equals length, not exceeding) cpu0 rq10; [30,40) dP0 dS10 cpu0 as10. Zero components are emitted as numbers.
- completed_waits at stamps 20,30,40 placed by l<=t<r, t<=40.
- Window [10, 20].

## 44 / 2

```json
{
 "scenario": "44",
 "window_index": 2,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 40,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "named_wait",
     "word": 83886082,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 10,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 10,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "named_wait",
     "word": 83886083,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 1,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; b=T=40 stop; a=10. Snapshots: (0,0)@10,(0,0)@20 (two spans agree),(10,0)@30 (agree),(10,10)@40. Three named segments, ownership kernel.
- [10,20) cpu10 rq0 as0; [20,30) dP10 dS0 (sum equals length, not exceeding) cpu0 rq10; [30,40) dP0 dS10 cpu0 as10. Zero components are emitted as numbers.
- completed_waits at stamps 20,30,40 placed by l<=t<r, t<=40.
- Window [20, 30].

## 44 / 3

```json
{
 "scenario": "44",
 "window_index": 3,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 40,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "named_wait",
     "word": 83886082,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "named_wait",
     "word": 83886083,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 10
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 10
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 1,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; b=T=40 stop; a=10. Snapshots: (0,0)@10,(0,0)@20 (two spans agree),(10,0)@30 (agree),(10,10)@40. Three named segments, ownership kernel.
- [10,20) cpu10 rq0 as0; [20,30) dP10 dS0 (sum equals length, not exceeding) cpu0 rq10; [30,40) dP0 dS10 cpu0 as10. Zero components are emitted as numbers.
- completed_waits at stamps 20,30,40 placed by l<=t<r, t<=40.
- Window [30, 40].

## 45 / 0

```json
{
 "scenario": "45",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [
    "TOTAL_REGRESSION"
   ],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "TOTAL_REGRESSION"
      ]
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 1,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; b=T=20; envelope [10,20). Snapshots (5,2)@10 and (4,3)@20: P decreases -> TOTAL_REGRESSION lifetime qualification and segment reason; unsplit, nulls. completed_waits 1.
- Window [10, 21].

## 46 / 0

```json
{
 "scenario": "46",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [
    "TOTAL_REGRESSION"
   ],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "TOTAL_REGRESSION"
      ]
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 1,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; b=T=20. Snapshots (2,5)@10 and (3,4)@20: S decreases -> TOTAL_REGRESSION; named segment unsplit. completed_waits 1.
- Window [10, 21].

## 47 / 0

```json
{
 "scenario": "47",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [
    "OFFCPU_EXCEEDS_SEGMENT"
   ],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "OFFCPU_EXCEEDS_SEGMENT"
      ]
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 1,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; b=T=20. Snapshots (0,0)@10,(6,5)@20: no regression, dP+dS=11 > length 10 -> OFFCPU_EXCEEDS_SEGMENT (qualification and segment reason).
- Window [12,18) additionally cuts the segment (WINDOW_CUT); stamp 20 is outside it so completed 0; window [10,21) counts 1.
- Window [10, 21].

## 47 / 1

```json
{
 "scenario": "47",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 6,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [
    "OFFCPU_EXCEEDS_SEGMENT"
   ],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 6,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 6,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "OFFCPU_EXCEEDS_SEGMENT",
       "WINDOW_CUT"
      ]
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; b=T=20. Snapshots (0,0)@10,(6,5)@20: no regression, dP+dS=11 > length 10 -> OFFCPU_EXCEEDS_SEGMENT (qualification and segment reason).
- Window [12,18) additionally cuts the segment (WINDOW_CUT); stamp 20 is outside it so completed 0; window [10,21) counts 1.
- Window [12, 18].

## 48 / 0

```json
{
 "scenario": "48",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "exit",
    "window_ns": 20,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [
    "SNAPSHOT_CONFLICT"
   ],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "SNAPSHOT_CONFLICT"
      ]
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "SNAPSHOT_CONFLICT"
      ]
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 1,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; exit 30=T; a=10. Kind 30 annotates the call (retry); call stays kernel-owned named 83886081 [10,20). Snapshots at 20 disagree: call end (2,5) vs kind 30 (3,5) -> SNAPSHOT_CONFLICT; no unique pair, no arithmetic reasons.
- Both segments touching stamp 20 are unsplit with SNAPSHOT_CONFLICT; qualification SNAPSHOT_CONFLICT only. completed_waits 1 at 20.
- Window [10, 30].

## 48 / 1

```json
{
 "scenario": "48",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "exit",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [
    "SNAPSHOT_CONFLICT"
   ],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "SNAPSHOT_CONFLICT"
      ]
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 1,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; exit 30=T; a=10. Kind 30 annotates the call (retry); call stays kernel-owned named 83886081 [10,20). Snapshots at 20 disagree: call end (2,5) vs kind 30 (3,5) -> SNAPSHOT_CONFLICT; no unique pair, no arithmetic reasons.
- Both segments touching stamp 20 are unsplit with SNAPSHOT_CONFLICT; qualification SNAPSHOT_CONFLICT only. completed_waits 1 at 20.
- Window [20, 30].

## 49 / 0

```json
{
 "scenario": "49",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "exit",
    "window_ns": 20,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 3,
       "run_queue_ns": 2,
       "asleep_ns": 5
      },
      "total": {
       "on_cpu_ns": 3,
       "run_queue_ns": 2,
       "asleep_ns": 5
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 6,
       "run_queue_ns": 2,
       "asleep_ns": 2
      },
      "total": {
       "on_cpu_ns": 6,
       "run_queue_ns": 2,
       "asleep_ns": 2
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 1,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; exit 30=T; a=10. Snapshots at 20 agree (2,5); (0,0)@10,(4,7)@30. [10,20) named: dP2,dS5 -> cpu 3; [20,30) outside_wait: dP2,dS2 -> cpu 6. No qualifications. completed_waits 1 at 20.
- Window [10, 30].

## 49 / 1

```json
{
 "scenario": "49",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "exit",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 6,
       "run_queue_ns": 2,
       "asleep_ns": 2
      },
      "total": {
       "on_cpu_ns": 6,
       "run_queue_ns": 2,
       "asleep_ns": 2
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 1,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; exit 30=T; a=10. Snapshots at 20 agree (2,5); (0,0)@10,(4,7)@30. [10,20) named: dP2,dS5 -> cpu 3; [20,30) outside_wait: dP2,dS2 -> cpu 6. No qualifications. completed_waits 1 at 20.
- Window [20, 30].

## 50 / 0

```json
{
 "scenario": "50",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "stop",
    "window_ns": 20,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [
    "TOTAL_REGRESSION"
   ],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 20,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": 5,
       "run_queue_ns": 5,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "TOTAL_REGRESSION"
      ]
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; no exit, b=T=30 stop; a=10 (kind 20 ts 10). Kind 30 before the call is an orphan marker. Interior snapshot (5,0)@20 from kind 30 splits the call: (0,0)@10,(5,0)@20,(4,0)@30.
- [10,20): dP5 -> cpu 5, rq 5, as 0, split. [20,30): P 5->4 regression -> TOTAL_REGRESSION, unsplit. Qualification TOTAL_REGRESSION.
- completed_waits 1 at end 30: not in any of these windows (r<=30), so 0.
- Window [10, 30].

## 50 / 1

```json
{
 "scenario": "50",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [
    "TOTAL_REGRESSION"
   ],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 5,
       "run_queue_ns": 5,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 5,
       "run_queue_ns": 5,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; no exit, b=T=30 stop; a=10 (kind 20 ts 10). Kind 30 before the call is an orphan marker. Interior snapshot (5,0)@20 from kind 30 splits the call: (0,0)@10,(5,0)@20,(4,0)@30.
- [10,20): dP5 -> cpu 5, rq 5, as 0, split. [20,30): P 5->4 regression -> TOTAL_REGRESSION, unsplit. Qualification TOTAL_REGRESSION.
- completed_waits 1 at end 30: not in any of these windows (r<=30), so 0.
- Window [10, 20].

## 50 / 2

```json
{
 "scenario": "50",
 "window_index": 2,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "zero",
  "value": 0,
  "rq_direction": "not_asserted",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 30,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [
    "TOTAL_REGRESSION"
   ],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "TOTAL_REGRESSION"
      ]
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; no exit, b=T=30 stop; a=10 (kind 20 ts 10). Kind 30 before the call is an orphan marker. Interior snapshot (5,0)@20 from kind 30 splits the call: (0,0)@10,(5,0)@20,(4,0)@30.
- [10,20): dP5 -> cpu 5, rq 5, as 0, split. [20,30): P 5->4 regression -> TOTAL_REGRESSION, unsplit. Qualification TOTAL_REGRESSION.
- completed_waits 1 at end 30: not in any of these windows (r<=30), so 0.
- Window [20, 30].

## 51 / 0

```json
{
 "scenario": "51",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "absent",
  "value": null,
  "rq_direction": "not_asserted",
  "reason": "MISSING_WAKE_COUNTER"
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_WAKE_COUNTER"
      ]
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 1,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID (kind 73 optional). No kind 73: missing_wake state absent, reason MISSING_WAKE_COUNTER; every positive-length segment is unsplit with MISSING_WAKE_COUNTER. b=T=20 stop; a=10; envelope [10,20).
- Window [0,5) lies before the envelope: window_ns 0, outside_envelope_ns 5, zero rows with no reasons, count at 20 not in window.
- Window [10, 21].

## 51 / 1

```json
{
 "scenario": "51",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "absent",
  "value": null,
  "rq_direction": "not_asserted",
  "reason": "MISSING_WAKE_COUNTER"
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 0,
    "outside_envelope_ns": 5,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID (kind 73 optional). No kind 73: missing_wake state absent, reason MISSING_WAKE_COUNTER; every positive-length segment is unsplit with MISSING_WAKE_COUNTER. b=T=20 stop; a=10; envelope [10,20).
- Window [0,5) lies before the envelope: window_ns 0, outside_envelope_ns 5, zero rows with no reasons, count at 20 not in window.
- Window [0, 5].

## 52 / 0

```json
{
 "scenario": "52",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "positive",
  "value": 1,
  "rq_direction": "downward_bias",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 30,
    "end_ns": 40,
    "end_kind": "stop",
    "window_ns": 0,
    "outside_envelope_ns": 10,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886082,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  },
  {
   "pid": 9,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 40,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_WAKE"
      ]
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; two lifetimes sorted (7,0),(9,0), both no exit, b=T=40 stop. Single kind 73 end 1: state positive, value 1, downward_bias; MISSING_WAKE on every positive-length segment, no scheduler split anywhere.
- pid 7 envelope [30,40) (named 83886082); pid 9 envelope [10,40): named 83886081 [10,20), outside_wait [20,40) (no snapshot at 40 -> MISSING_SNAPSHOT). Lifetimes are windowed independently.
- Counts: pid 9 completed at 20, pid 7 completed at 40 (counts at b=40 only in window [10,41)).
- Window [10, 20].

## 52 / 1

```json
{
 "scenario": "52",
 "window_index": 1,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "positive",
  "value": 1,
  "rq_direction": "downward_bias",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 30,
    "end_ns": 40,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886082,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_WAKE"
      ]
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  },
  {
   "pid": 9,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 40,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 0,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "MISSING_WAKE",
       "WINDOW_CUT"
      ]
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 0,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; two lifetimes sorted (7,0),(9,0), both no exit, b=T=40 stop. Single kind 73 end 1: state positive, value 1, downward_bias; MISSING_WAKE on every positive-length segment, no scheduler split anywhere.
- pid 7 envelope [30,40) (named 83886082); pid 9 envelope [10,40): named 83886081 [10,20), outside_wait [20,40) (no snapshot at 40 -> MISSING_SNAPSHOT). Lifetimes are windowed independently.
- Counts: pid 9 completed at 20, pid 7 completed at 40 (counts at b=40 only in window [10,41)).
- Window [30, 40].

## 52 / 2

```json
{
 "scenario": "52",
 "window_index": 2,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "positive",
  "value": 1,
  "rq_direction": "downward_bias",
  "reason": null
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 30,
    "end_ns": 40,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 21,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886082,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_WAKE"
      ]
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 1,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  },
  {
   "pid": 9,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 40,
    "end_kind": "stop",
    "window_ns": 30,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_WAKE"
      ]
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 20,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 20,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_SNAPSHOT",
       "MISSING_WAKE"
      ]
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 1,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID; two lifetimes sorted (7,0),(9,0), both no exit, b=T=40 stop. Single kind 73 end 1: state positive, value 1, downward_bias; MISSING_WAKE on every positive-length segment, no scheduler split anywhere.
- pid 7 envelope [30,40) (named 83886082); pid 9 envelope [10,40): named 83886081 [10,20), outside_wait [20,40) (no snapshot at 40 -> MISSING_SNAPSHOT). Lifetimes are windowed independently.
- Counts: pid 9 completed at 20, pid 7 completed at 40 (counts at b=40 only in window [10,41)).
- Window [10, 41].

## 53 / 0

```json
{
 "scenario": "53",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "multiple",
  "value": null,
  "rq_direction": "downward_bias",
  "reason": "MULTIPLE_WAKE_COUNTERS"
 },
 "lifetimes": [
  {
   "pid": 7,
   "lifetime_index": 0,
   "coverage": {
    "start_ns": 10,
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 10,
      "measured": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "total": {
       "on_cpu_ns": null,
       "run_queue_ns": null,
       "asleep_ns": null
      },
      "reasons": [
       "MISSING_WAKE",
       "MULTIPLE_WAKE_COUNTERS"
      ]
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 1,
      "point_events": 0
     },
     "subrows": null
    },
    {
     "class": "unclassified_kernel_call",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "ownership_not_established",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": []
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    },
    {
     "class": "uncovered",
     "word": null,
     "ns": 0,
     "scheduler": {
      "basis": "measured",
      "split_ns": 0,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 0,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "reasons": []
     },
     "counts": null,
     "subrows": null
    }
   ],
   "counts": {
    "basis": "observed",
    "observed": {
     "completed_waits": 1,
     "point_events": 0,
     "unclassified_calls": 0,
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Stream VALID. Two kind-73 records (end 0 and end 1): state multiple, value null, downward_bias, reason MULTIPLE_WAKE_COUNTERS. Segment reasons MISSING_WAKE (a positive end) and MULTIPLE_WAKE_COUNTERS; unsplit.
- b=T=20 stop; named 83886081 [10,20); completed_waits 1.
- Window [10, 21].

## 54 / 0

```json
{
 "scenario": "54",
 "window_index": 0,
 "status": "INVALID_STREAM",
 "reason": "FIELD_COMBINATION",
 "missing_wake": null,
 "lifetimes": []
}
```

- Kind 20 with flags 8: BASE requires flag 16 (missing required bit) -> FIELD_COMBINATION (priority 4). Upstream refusal precedes window validity, so the degenerate window [20,20] is also INVALID_STREAM.
- Window [10, 21].

## 54 / 1

```json
{
 "scenario": "54",
 "window_index": 1,
 "status": "INVALID_STREAM",
 "reason": "FIELD_COMBINATION",
 "missing_wake": null,
 "lifetimes": []
}
```

- Kind 20 with flags 8: BASE requires flag 16 (missing required bit) -> FIELD_COMBINATION (priority 4). Upstream refusal precedes window validity, so the degenerate window [20,20] is also INVALID_STREAM.
- Window [20, 20].

## 55 / 0

```json
{
 "scenario": "55",
 "window_index": 0,
 "status": "INVALID_STREAM",
 "reason": "UNFINISHED",
 "missing_wake": null,
 "lifetimes": []
}
```

- No kind 78 and no earlier fault -> UNFINISHED; upstream refusal precedes window handling, so window [20,20] is INVALID_STREAM too.
- Window [10, 21].

## 55 / 1

```json
{
 "scenario": "55",
 "window_index": 1,
 "status": "INVALID_STREAM",
 "reason": "UNFINISHED",
 "missing_wake": null,
 "lifetimes": []
}
```

- No kind 78 and no earlier fault -> UNFINISHED; upstream refusal precedes window handling, so window [20,20] is INVALID_STREAM too.
- Window [20, 20].

## 56 / 0

```json
{
 "scenario": "56",
 "window_index": 0,
 "status": "INVALID_STREAM",
 "reason": "WRITER_CLOSE_FAILED",
 "missing_wake": null,
 "lifetimes": []
}
```

- writer_close_status ERROR, write errors available (0), terminal present -> WRITER_CLOSE_FAILED (priority 9).
- Window [10, 21].

## 57 / 0

```json
{
 "scenario": "57",
 "window_index": 0,
 "status": "INVALID_STREAM",
 "reason": "MALFORMED_INPUT",
 "missing_wake": null,
 "lifetimes": []
}
```

- writer_write_errors key is absent (not null): missing mandatory input -> MALFORMED_INPUT (priority 1).
- Window [0, 10].

## 58 / 0

```json
{
 "scenario": "58",
 "window_index": 0,
 "status": "INVALID_WINDOW",
 "reason": "INVALID_WINDOW",
 "missing_wake": null,
 "lifetimes": []
}
```

- Stream VALID (only a kind-78 terminal with ts=0, no lifetimes), so the window check applies; this window is not two integers in range, hence INVALID_WINDOW.
- Window index 0 of scenario 58.

## 58 / 1

```json
{
 "scenario": "58",
 "window_index": 1,
 "status": "INVALID_WINDOW",
 "reason": "INVALID_WINDOW",
 "missing_wake": null,
 "lifetimes": []
}
```

- Stream VALID (only a kind-78 terminal with ts=0, no lifetimes), so the window check applies; this window is not two integers in range, hence INVALID_WINDOW.
- Window index 1 of scenario 58.

## 58 / 2

```json
{
 "scenario": "58",
 "window_index": 2,
 "status": "INVALID_WINDOW",
 "reason": "INVALID_WINDOW",
 "missing_wake": null,
 "lifetimes": []
}
```

- Stream VALID (only a kind-78 terminal with ts=0, no lifetimes), so the window check applies; this window is not two integers in range, hence INVALID_WINDOW.
- Window index 2 of scenario 58.

## 58 / 3

```json
{
 "scenario": "58",
 "window_index": 3,
 "status": "INVALID_WINDOW",
 "reason": "INVALID_WINDOW",
 "missing_wake": null,
 "lifetimes": []
}
```

- Stream VALID (only a kind-78 terminal with ts=0, no lifetimes), so the window check applies; this window is not two integers in range, hence INVALID_WINDOW.
- Window index 3 of scenario 58.

## 58 / 4

```json
{
 "scenario": "58",
 "window_index": 4,
 "status": "INVALID_WINDOW",
 "reason": "INVALID_WINDOW",
 "missing_wake": null,
 "lifetimes": []
}
```

- Stream VALID (only a kind-78 terminal with ts=0, no lifetimes), so the window check applies; this window is not two integers in range, hence INVALID_WINDOW.
- Window index 4 of scenario 58.

## 58 / 5

```json
{
 "scenario": "58",
 "window_index": 5,
 "status": "INVALID_WINDOW",
 "reason": "INVALID_WINDOW",
 "missing_wake": null,
 "lifetimes": []
}
```

- Stream VALID (only a kind-78 terminal with ts=0, no lifetimes), so the window check applies; this window is not two integers in range, hence INVALID_WINDOW.
- Window index 5 of scenario 58.

## 58 / 6

```json
{
 "scenario": "58",
 "window_index": 6,
 "status": "INVALID_WINDOW",
 "reason": "INVALID_WINDOW",
 "missing_wake": null,
 "lifetimes": []
}
```

- Stream VALID (only a kind-78 terminal with ts=0, no lifetimes), so the window check applies; this window is not two integers in range, hence INVALID_WINDOW.
- Window index 6 of scenario 58.

## 58 / 7

```json
{
 "scenario": "58",
 "window_index": 7,
 "status": "INVALID_WINDOW",
 "reason": "INVALID_WINDOW",
 "missing_wake": null,
 "lifetimes": []
}
```

- Stream VALID (only a kind-78 terminal with ts=0, no lifetimes), so the window check applies; this window is not two integers in range, hence INVALID_WINDOW.
- Window index 7 of scenario 58.

## 59 / 0

```json
{
 "scenario": "59",
 "window_index": 0,
 "status": "INVALID_WINDOW",
 "reason": "INVALID_WINDOW",
 "missing_wake": null,
 "lifetimes": []
}
```

- Stream VALID; window needs l<r, here l=r -> INVALID_WINDOW.
- Window [10, 10].

## 59 / 1

```json
{
 "scenario": "59",
 "window_index": 1,
 "status": "INVALID_WINDOW",
 "reason": "INVALID_WINDOW",
 "missing_wake": null,
 "lifetimes": []
}
```

- Stream VALID; window needs l<r, here l=r -> INVALID_WINDOW.
- Window [20, 20].

## 60 / 0

```json
{
 "scenario": "60",
 "window_index": 0,
 "status": "INVALID_WINDOW",
 "reason": "INVALID_WINDOW",
 "missing_wake": null,
 "lifetimes": []
}
```

- Stream VALID; window has l>r -> INVALID_WINDOW.
- Window [20, 10].

## Ambiguities

none
