# pure-accounting-v1 r2 answers, scenarios 01-30 (sonnet-a)

## 01 / 0

```json
{
 "scenario": "01",
 "window_index": 0,
 "status": "OK",
 "reason": null,
 "missing_wake": {
  "state": "absent",
  "value": null,
  "rq_direction": "not_asserted",
  "reason": "MISSING_WAKE_COUNTER"
 },
 "lifetimes": []
}
```

- Only kind 78: VALID, no lifetimes, so lifetimes=[]. No kind 73: missing_wake absent, reason MISSING_WAKE_COUNTER, rq_direction not_asserted.
- Window [0,10).

## 02 / 0

```json
{
 "scenario": "02",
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

- Kind 20 word 83886081: completed call, ownership kernel; envelope [10,20) stop; snapshots (0,0)@10,(3,5)@20 so dP=3,dS=5, on-CPU 2.
- Kind 73 end 0: state zero. Count stamp is end 20: counted only if l<=20<r. Window [10,20).

## 02 / 1

```json
{
 "scenario": "02",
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

- Kind 20 word 83886081: completed call, ownership kernel; envelope [10,20) stop; snapshots (0,0)@10,(3,5)@20 so dP=3,dS=5, on-CPU 2.
- Kind 73 end 0: state zero. Count stamp is end 20: counted only if l<=20<r. Window [20,21).

## 02 / 2

```json
{
 "scenario": "02",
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
    "window_ns": 6,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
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

- Kind 20 word 83886081: completed call, ownership kernel; envelope [10,20) stop; snapshots (0,0)@10,(3,5)@20 so dP=3,dS=5, on-CPU 2.
- Kind 73 end 0: state zero. Count stamp is end 20: counted only if l<=20<r. Window [12,18).

## 02 / 3

```json
{
 "scenario": "02",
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
    "end_ns": 20,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 20,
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

- Kind 20 word 83886081: completed call, ownership kernel; envelope [10,20) stop; snapshots (0,0)@10,(3,5)@20 so dP=3,dS=5, on-CPU 2.
- Kind 73 end 0: state zero. Count stamp is end 20: counted only if l<=20<r. Window [0,30).

## 03 / 0

```json
{
 "scenario": "03",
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
     "word": 167772161,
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

- Kind 22 file word 167772161; snapshots (2,4)@10,(5,9)@20: dP=3,dS=5, 10-8=2 on-CPU. Envelope [10,20) stop; completion count at 20. Window [10,21).

## 04 / 0

```json
{
 "scenario": "04",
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
     "class": "named_wait",
     "word": 83886082,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 2,
       "run_queue_ns": 1,
       "asleep_ns": 7
      },
      "total": {
       "on_cpu_ns": 2,
       "run_queue_ns": 1,
       "asleep_ns": 7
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
       "on_cpu_ns": 5,
       "run_queue_ns": 4,
       "asleep_ns": 1
      },
      "total": {
       "on_cpu_ns": 5,
       "run_queue_ns": 4,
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
     "completed_waits": 2,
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

- Calls [10,20) word ...081 (dP2,dS5) and [30,40) word ...082 (dP1,dS7); gap [20,30) outside_wait with (2,5)->(6,6): dP4,dS1. Segments are not coalesced.
- Completed counts at 20 and 40 (40=b allowed). A cut segment gets WINDOW_CUT and nulls. Window [10,41).

## 04 / 1

```json
{
 "scenario": "04",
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
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 5,
       "run_queue_ns": 4,
       "asleep_ns": 1
      },
      "total": {
       "on_cpu_ns": 5,
       "run_queue_ns": 4,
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

- Calls [10,20) word ...081 (dP2,dS5) and [30,40) word ...082 (dP1,dS7); gap [20,30) outside_wait with (2,5)->(6,6): dP4,dS1. Segments are not coalesced.
- Completed counts at 20 and 40 (40=b allowed). A cut segment gets WINDOW_CUT and nulls. Window [20,30).

## 04 / 2

```json
{
 "scenario": "04",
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
    "window_ns": 8,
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

- Calls [10,20) word ...081 (dP2,dS5) and [30,40) word ...082 (dP1,dS7); gap [20,30) outside_wait with (2,5)->(6,6): dP4,dS1. Segments are not coalesced.
- Completed counts at 20 and 40 (40=b allowed). A cut segment gets WINDOW_CUT and nulls. Window [21,29).

## 05 / 0

```json
{
 "scenario": "05",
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
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 2,
       "run_queue_ns": 2,
       "asleep_ns": 6
      },
      "total": {
       "on_cpu_ns": 2,
       "run_queue_ns": 2,
       "asleep_ns": 6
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
     "ns": 5,
     "scheduler": {
      "basis": "measured",
      "split_ns": 5,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 4,
       "run_queue_ns": 1,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 4,
       "run_queue_ns": 1,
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

- Zero store@5 establishes zero; nonzero@10 starts observed fragment; zero@20 closes: store_wait ownership store, duration 10, named. Envelope [5,20); segments [5,10) outside (dP1) and [10,20) named (dP2,dS6).
- Completion counted at closing store stamp 20. Window [5,21).

## 05 / 1

```json
{
 "scenario": "05",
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
     "class": "named_wait",
     "word": 83886081,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 2,
       "run_queue_ns": 2,
       "asleep_ns": 6
      },
      "total": {
       "on_cpu_ns": 2,
       "run_queue_ns": 2,
       "asleep_ns": 6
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

- Zero store@5 establishes zero; nonzero@10 starts observed fragment; zero@20 closes: store_wait ownership store, duration 10, named. Envelope [5,20); segments [5,10) outside (dP1) and [10,20) named (dP2,dS6).
- Completion counted at closing store stamp 20. Window [10,20).

## 05 / 2

```json
{
 "scenario": "05",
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

- Zero store@5 establishes zero; nonzero@10 starts observed fragment; zero@20 closes: store_wait ownership store, duration 10, named. Envelope [5,20); segments [5,10) outside (dP1) and [10,20) named (dP2,dS6).
- Completion counted at closing store stamp 20. Window [20,21).

## 06 / 0

```json
{
 "scenario": "06",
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
    "outside_envelope_ns": 11,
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
       "cause": "start_unknown",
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
     "unattributed_completions": 1
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- First nonzero store with no anchor: s=null (owner-switch sentence), store_wait ownership unknown, support [10,20) uncertainty cause start_unknown word 83886081; envelope [10,20).
- Whole segment unsplit (OWNERSHIP_NOT_ESTABLISHED); named row has ns 0; closed unknown-start store counts as unattributed completion at 20. Window [0,21).

## 06 / 1

```json
{
 "scenario": "06",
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
       "cause": "start_unknown",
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

- First nonzero store with no anchor: s=null (owner-switch sentence), store_wait ownership unknown, support [10,20) uncertainty cause start_unknown word 83886081; envelope [10,20).
- Whole segment unsplit (OWNERSHIP_NOT_ESTABLISHED); named row has ns 0; closed unknown-start store counts as unattributed completion at 20. Window [10,20).

## 07 / 0

```json
{
 "scenario": "07",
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
    "end_ns": 30,
    "end_kind": "stop",
    "window_ns": 25,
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
       "on_cpu_ns": 7,
       "run_queue_ns": 3,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 7,
       "run_queue_ns": 3,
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
       "on_cpu_ns": 8,
       "run_queue_ns": 2,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 8,
       "run_queue_ns": 2,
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
     "completed_waits": 2,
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

- Zero@5, nonzero 82@10, 81@20, zero@30: two store_waits (word ...082 [10,20), word ...081 [20,30)), both owned. Segments [5,10) outside, [10,20), [20,30); snapshots 5(0,0),10(0,0),20(2,0),30(5,0).
- Completions at 20 (082) and 30 (081, =b allowed). Window [5,31).

## 07 / 1

```json
{
 "scenario": "07",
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
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 7,
       "run_queue_ns": 3,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 7,
       "run_queue_ns": 3,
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

- Zero@5, nonzero 82@10, 81@20, zero@30: two store_waits (word ...082 [10,20), word ...081 [20,30)), both owned. Segments [5,10) outside, [10,20), [20,30); snapshots 5(0,0),10(0,0),20(2,0),30(5,0).
- Completions at 20 (082) and 30 (081, =b allowed). Window [20,30).

## 07 / 2

```json
{
 "scenario": "07",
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
    "end_ns": 30,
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
      "completed_waits": 1,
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

- Zero@5, nonzero 82@10, 81@20, zero@30: two store_waits (word ...082 [10,20), word ...081 [20,30)), both owned. Segments [5,10) outside, [10,20), [20,30); snapshots 5(0,0),10(0,0),20(2,0),30(5,0).
- Completions at 20 (082) and 30 (081, =b allowed). Window [30,31).

## 08 / 0

```json
{
 "scenario": "08",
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
       "on_cpu_ns": 4,
       "run_queue_ns": 2,
       "asleep_ns": 4
      },
      "total": {
       "on_cpu_ns": 4,
       "run_queue_ns": 2,
       "asleep_ns": 4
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

- Repeated same-word store@15 appends provenance but is a snapshot boundary: segments [5,10),[10,15),[15,20) not coalesced; named dP1,dS2 each half.
- One completion at 20; cut segment [10,15) in window [14,20) gives WINDOW_CUT, split_ns only the [15,20) part. Window [10,20).

## 08 / 1

```json
{
 "scenario": "08",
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
    "window_ns": 5,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 5,
     "scheduler": {
      "basis": "measured",
      "split_ns": 5,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 2,
       "run_queue_ns": 1,
       "asleep_ns": 2
      },
      "total": {
       "on_cpu_ns": 2,
       "run_queue_ns": 1,
       "asleep_ns": 2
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

- Repeated same-word store@15 appends provenance but is a snapshot boundary: segments [5,10),[10,15),[15,20) not coalesced; named dP1,dS2 each half.
- One completion at 20; cut segment [10,15) in window [14,20) gives WINDOW_CUT, split_ns only the [15,20) part. Window [15,20).

## 08 / 2

```json
{
 "scenario": "08",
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
    "window_ns": 6,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 6,
     "scheduler": {
      "basis": "measured",
      "split_ns": 5,
      "not_split_ns": 1,
      "measured": {
       "on_cpu_ns": 2,
       "run_queue_ns": 1,
       "asleep_ns": 2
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

- Repeated same-word store@15 appends provenance but is a snapshot boundary: segments [5,10),[10,15),[15,20) not coalesced; named dP1,dS2 each half.
- One completion at 20; cut segment [10,15) in window [14,20) gives WINDOW_CUT, split_ns only the [15,20) part. Window [14,20).

## 09 / 0

```json
{
 "scenario": "09",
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
    "end_kind": "exit",
    "window_ns": 15,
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
       "cause": "end_bounded",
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

- Exit@20 <= T=30: end_kind exit, b=20, envelope [5,20). Active fragment at exit: end_status unobserved_bounded, support [10,20), cause end_bounded word ...081; unsplit.
- ends_not_observed counted at end_upper 20 (<=b); outside [5,10) split with zero deltas. Window [5,20).

## 09 / 1

```json
{
 "scenario": "09",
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
    "end_kind": "exit",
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
       "cause": "end_bounded",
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

- Exit@20 <= T=30: end_kind exit, b=20, envelope [5,20). Active fragment at exit: end_status unobserved_bounded, support [10,20), cause end_bounded word ...081; unsplit.
- ends_not_observed counted at end_upper 20 (<=b); outside [5,10) split with zero deltas. Window [20,21).

## 09 / 2

```json
{
 "scenario": "09",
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
    "end_kind": "exit",
    "window_ns": 0,
    "outside_envelope_ns": 10,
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
       "cause": "end_bounded",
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

- Exit@20 <= T=30: end_kind exit, b=20, envelope [5,20). Active fragment at exit: end_status unobserved_bounded, support [10,20), cause end_bounded word ...081; unsplit.
- ends_not_observed counted at end_upper 20 (<=b); outside [5,10) split with zero deltas. Window [20,30).

## 10 / 0

```json
{
 "scenario": "10",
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
       "MISSING_SNAPSHOT",
       "OWNERSHIP_NOT_ESTABLISHED"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "open_at_stop",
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

- No exit: stop b=20, fragment active at stop: open_at_stop support [10,20), cause open_at_stop; kind 78 gives no snapshot so endpoint 20 has MISSING_SNAPSHOT.
- [5,10) outside split (0,0)->(0,0). open_at_stop counted at T=20 only if l<=20<r. Window [5,20).

## 10 / 1

```json
{
 "scenario": "10",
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
       "cause": "open_at_stop",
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
     "open_at_stop": 1,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- No exit: stop b=20, fragment active at stop: open_at_stop support [10,20), cause open_at_stop; kind 78 gives no snapshot so endpoint 20 has MISSING_SNAPSHOT.
- [5,10) outside split (0,0)->(0,0). open_at_stop counted at T=20 only if l<=20<r. Window [20,21).

## 10 / 2

```json
{
 "scenario": "10",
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
       "OWNERSHIP_NOT_ESTABLISHED",
       "WINDOW_CUT"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "open_at_stop",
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
         "MISSING_SNAPSHOT",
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

- No exit: stop b=20, fragment active at stop: open_at_stop support [10,20), cause open_at_stop; kind 78 gives no snapshot so endpoint 20 has MISSING_SNAPSHOT.
- [5,10) outside split (0,0)->(0,0). open_at_stop counted at T=20 only if l<=20<r. Window [12,18).

## 11 / 0

```json
{
 "scenario": "11",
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
     "class": "named_wait",
     "word": 83886082,
     "ns": 10,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 2,
       "run_queue_ns": 1,
       "asleep_ns": 7
      },
      "total": {
       "on_cpu_ns": 2,
       "run_queue_ns": 1,
       "asleep_ns": 7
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
       "cause": "end_bounded",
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
     "completed_waits": 1,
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

- Kind 66 support [10,20) end_bounded word ...081 (unsplit); kind 20 [20,30) word ...082 named, dP1,dS7; snapshots at 20 agree (2,5).
- ends_not_observed at end_upper 20; completed ...082 at 30. Supports touch, no overlap. Window [10,31).

## 11 / 1

```json
{
 "scenario": "11",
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
       "cause": "end_bounded",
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

- Kind 66 support [10,20) end_bounded word ...081 (unsplit); kind 20 [20,30) word ...082 named, dP1,dS7; snapshots at 20 agree (2,5).
- ends_not_observed at end_upper 20; completed ...082 at 30. Supports touch, no overlap. Window [10,20).

## 11 / 2

```json
{
 "scenario": "11",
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
     "class": "named_wait",
     "word": 83886082,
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
     "subrows": [
      {
       "cause": "end_bounded",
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

- Kind 66 support [10,20) end_bounded word ...081 (unsplit); kind 20 [20,30) word ...082 named, dP1,dS7; snapshots at 20 agree (2,5).
- ends_not_observed at end_upper 20; completed ...082 at 30. Supports touch, no overlap. Window [20,21).

## 12 / 0

```json
{
 "scenario": "12",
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
       "cause": "end_bounded",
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

- Kind 66 flag 1024 closes at exit stamp 20; exit<=T so end_kind exit, b=20, envelope [10,20). Support [10,20) cause end_bounded word ...081 unsplit.
- ends_not_observed at 20 = b, counted in windows containing 20. Window [10,20).

## 12 / 1

```json
{
 "scenario": "12",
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
    "end_kind": "exit",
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
       "cause": "end_bounded",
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

- Kind 66 flag 1024 closes at exit stamp 20; exit<=T so end_kind exit, b=20, envelope [10,20). Support [10,20) cause end_bounded word ...081 unsplit.
- ends_not_observed at 20 = b, counted in windows containing 20. Window [20,21).

## 13 / 0

```json
{
 "scenario": "13",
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
    "outside_envelope_ns": 10,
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
       "cause": "open_at_stop",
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

- Kind 53 sole record: open_at_stop call, support [10,T=20), cause open_at_stop word ...081; snapshots (0,0)@10,(3,5)@20 present but class forces OWNERSHIP_NOT_ESTABLISHED.
- open_at_stop counted at T=20. Window [0,20).

## 13 / 1

```json
{
 "scenario": "13",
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
       "cause": "open_at_stop",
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
     "open_at_stop": 1,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Kind 53 sole record: open_at_stop call, support [10,T=20), cause open_at_stop word ...081; snapshots (0,0)@10,(3,5)@20 present but class forces OWNERSHIP_NOT_ESTABLISHED.
- open_at_stop counted at T=20. Window [20,21).

## 13 / 2

```json
{
 "scenario": "13",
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
       "cause": "open_at_stop",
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
     "open_at_stop": 1,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Kind 53 sole record: open_at_stop call, support [10,T=20), cause open_at_stop word ...081; snapshots (0,0)@10,(3,5)@20 present but class forces OWNERSHIP_NOT_ESTABLISHED.
- open_at_stop counted at T=20. Window [10,21).

## 14 / 0

```json
{
 "scenario": "14",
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
     "word": 167772161,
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
       "cause": "open_at_stop",
       "word": 167772161,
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
     "open_at_stop": 1,
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Kind 54 file word 167772161: same as kind 53 case; open_at_stop support [10,20), unsplit; count at T=20. Window [10,21).

## 14 / 1

```json
{
 "scenario": "14",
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
     "word": 167772161,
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
       "OWNERSHIP_NOT_ESTABLISHED",
       "WINDOW_CUT"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "open_at_stop",
       "word": 167772161,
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

- Kind 54 file word 167772161: same as kind 53 case; open_at_stop support [10,20), unsplit; count at T=20. Window [12,18).

## 15 / 0

```json
{
 "scenario": "15",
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
       "cause": "ownership_conflict",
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
     "unattributed_completions": 1
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Flag 512: ownership unknown, completed call is an uncertainty support, cause ownership_conflict word ...081; unsplit.
- Candidate completion fails R17 (ownership not kernel): unattributed_completions at end 20; named row has zero counts. Window [10,21).

## 15 / 1

```json
{
 "scenario": "15",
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

- Flag 512: ownership unknown, completed call is an uncertainty support, cause ownership_conflict word ...081; unsplit.
- Candidate completion fails R17 (ownership not kernel): unattributed_completions at end 20; named row has zero counts. Window [20,21).

## 16 / 0

```json
{
 "scenario": "16",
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

- Flag 256 alone: unclassified_call, ownership kernel -> class unclassified_kernel_call [10,20), no named rows (word unknown). Snapshots dP3,dS5: split.
- unclassified_calls counted at end 20 (R19). Window [10,21).

## 16 / 1

```json
{
 "scenario": "16",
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
    "window_ns": 0,
    "outside_envelope_ns": 1,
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

- Flag 256 alone: unclassified_call, ownership kernel -> class unclassified_kernel_call [10,20), no named rows (word unknown). Snapshots dP3,dS5: split.
- unclassified_calls counted at end 20 (R19). Window [20,21).

## 17 / 0

```json
{
 "scenario": "17",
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
       "cause": "ownership_conflict",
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

- Flags 256+512: unclassified_call with ownership unknown: uncertainty cause ownership_conflict, word null (W word unknown); unsplit.
- unclassified_calls counted at 20; not an unattributed completion. Window [10,21).

## 18 / 0

```json
{
 "scenario": "18",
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

- Flag 128 does not change ownership: kernel completed call word ...081, named_wait, dP3,dS5, on-CPU 2; completion counted at 20. Window [10,21).

## 19 / 0

```json
{
 "scenario": "19",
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
       "on_cpu_ns": 2,
       "run_queue_ns": 2,
       "asleep_ns": 6
      },
      "total": {
       "on_cpu_ns": 2,
       "run_queue_ns": 2,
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

- Kind 62 is raw-only: no W observation, no named rows, no counts; no conflict so no uncertainty support. Envelope [10,20) from kind 62 ts; segment outside_wait, snapshots (0,0)->(2,6): dP2,dS6. Window [10,21).

## 19 / 1

```json
{
 "scenario": "19",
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

- Kind 62 is raw-only: no W observation, no named rows, no counts; no conflict so no uncertainty support. Envelope [10,20) from kind 62 ts; segment outside_wait, snapshots (0,0)->(2,6): dP2,dS6. Window [12,18).

## 20 / 0

```json
{
 "scenario": "20",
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
       "on_cpu_ns": 2,
       "run_queue_ns": 2,
       "asleep_ns": 6
      },
      "total": {
       "on_cpu_ns": 2,
       "run_queue_ns": 2,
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

- Kind 63 raw-only like kind 62: outside_wait [10,20), dP2,dS6, no named rows, no counts. Window [10,21).

## 21 / 0

```json
{
 "scenario": "21",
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
    "end_kind": "exit",
    "window_ns": 0,
    "outside_envelope_ns": 10,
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

- Nonzero kind 32 without retry: point word ...081 at 10 (empty support); exit@20 so b=20, end_kind exit; envelope [10,20); outside_wait dP3,dS2.
- point_events counted at stamp 10 if l<=10<r. Window [0,10).

## 21 / 1

```json
{
 "scenario": "21",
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
    "end_kind": "exit",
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
      "point_events": 1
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
     "point_events": 1,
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

- Nonzero kind 32 without retry: point word ...081 at 10 (empty support); exit@20 so b=20, end_kind exit; envelope [10,20); outside_wait dP3,dS2.
- point_events counted at stamp 10 if l<=10<r. Window [10,11).

## 21 / 2

```json
{
 "scenario": "21",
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
      "completed_waits": 0,
      "point_events": 1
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
       "on_cpu_ns": 5,
       "run_queue_ns": 3,
       "asleep_ns": 2
      },
      "total": {
       "on_cpu_ns": 5,
       "run_queue_ns": 3,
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
     "completed_waits": 0,
     "point_events": 1,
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

- Nonzero kind 32 without retry: point word ...081 at 10 (empty support); exit@20 so b=20, end_kind exit; envelope [10,20); outside_wait dP3,dS2.
- point_events counted at stamp 10 if l<=10<r. Window [10,20).

## 21 / 3

```json
{
 "scenario": "21",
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
    "end_ns": 20,
    "end_kind": "exit",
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

- Nonzero kind 32 without retry: point word ...081 at 10 (empty support); exit@20 so b=20, end_kind exit; envelope [10,20); outside_wait dP3,dS2.
- point_events counted at stamp 10 if l<=10<r. Window [20,21).

## 22 / 0

```json
{
 "scenario": "22",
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
    "end_kind": "exit",
    "window_ns": 10,
    "outside_envelope_ns": 1,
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
       "run_queue_ns": 3,
       "asleep_ns": 2
      },
      "total": {
       "on_cpu_ns": 5,
       "run_queue_ns": 3,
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

- Zero latch creates no observation; evidence kind 32 sets a=10; exit@20; outside_wait [10,20) split dP3,dS2; no named rows or counts. Window [10,21).

## 23 / 0

```json
{
 "scenario": "23",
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
    "end_ns": 35,
    "end_kind": "stop",
    "window_ns": 25,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [],
   "classes": [
    {
     "class": "named_wait",
     "word": 83886081,
     "ns": 20,
     "scheduler": {
      "basis": "measured",
      "split_ns": 20,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 6,
       "run_queue_ns": 4,
       "asleep_ns": 10
      },
      "total": {
       "on_cpu_ns": 6,
       "run_queue_ns": 4,
       "asleep_ns": 10
      },
      "reasons": []
     },
     "counts": {
      "basis": "observed",
      "completed_waits": 2,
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
     "ns": 5,
     "scheduler": {
      "basis": "measured",
      "split_ns": 5,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 4,
       "run_queue_ns": 1,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 4,
       "run_queue_ns": 1,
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
     "completed_waits": 2,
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

- Retry between same-word calls joins episode only; both calls named: [10,20) dP2,dS5, gap [20,25) dP1, [25,35) dP2,dS5. Two completions (20, 35) counted separately. Window [10,36).

## 23 / 1

```json
{
 "scenario": "23",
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
    "end_ns": 35,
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
     "ns": 5,
     "scheduler": {
      "basis": "measured",
      "split_ns": 5,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 4,
       "run_queue_ns": 1,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 4,
       "run_queue_ns": 1,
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

- Retry between same-word calls joins episode only; both calls named: [10,20) dP2,dS5, gap [20,25) dP1, [25,35) dP2,dS5. Two completions (20, 35) counted separately. Window [20,25).

## 24 / 0

```json
{
 "scenario": "24",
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
    "end_ns": 22,
    "end_kind": "stop",
    "window_ns": 12,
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
     "ns": 2,
     "scheduler": {
      "basis": "measured",
      "split_ns": 2,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 2,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 2,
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

- Retry then latch (different word) attaches latch_completion to the call: no point. Envelope [10,22), segments [10,20) named, [20,21), [21,22) outside (not coalesced).
- One completion at 20; point_events 0. Window [10,23).

## 24 / 1

```json
{
 "scenario": "24",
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
    "end_ns": 22,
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

- Retry then latch (different word) attaches latch_completion to the call: no point. Envelope [10,22), segments [10,20) named, [20,21), [21,22) outside (not coalesced).
- One completion at 20; point_events 0. Window [22,23).

## 25 / 0

```json
{
 "scenario": "25",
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
      "point_events": 1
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
       "on_cpu_ns": 3,
       "run_queue_ns": 3,
       "asleep_ns": 4
      },
      "total": {
       "on_cpu_ns": 3,
       "run_queue_ns": 3,
       "asleep_ns": 4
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
     "point_events": 1,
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

- Orphan retry creates nothing; following nonzero kind 32 is a point (no_kernel_wait false) word ...081 at 20. Envelope [10,20), outside_wait dP3,dS4. point counted at 20. Window [10,21).

## 25 / 1

```json
{
 "scenario": "25",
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
      "point_events": 1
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
     "point_events": 1,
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

- Orphan retry creates nothing; following nonzero kind 32 is a point (no_kernel_wait false) word ...081 at 20. Envelope [10,20), outside_wait dP3,dS4. point counted at 20. Window [20,21).

## 26 / 0

```json
{
 "scenario": "26",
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
    "end_ns": 21,
    "end_kind": "stop",
    "window_ns": 11,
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
       "cause": "end_bounded",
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
         "OWNERSHIP_NOT_ESTABLISHED"
        ]
       }
      }
     ]
    },
    {
     "class": "outside_wait",
     "word": null,
     "ns": 1,
     "scheduler": {
      "basis": "measured",
      "split_ns": 1,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 1,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 1,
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

- Exact R14 triple consumed into the kind-66 observation: no point. Support [10,20) end_bounded word ...081 unsplit; [20,21) outside_wait split (3,5)->(3,5).
- ends_not_observed at 20; envelope [10,21). Window [10,22).

## 26 / 1

```json
{
 "scenario": "26",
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
    "end_ns": 21,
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
     "subrows": [
      {
       "cause": "end_bounded",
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
     "ns": 1,
     "scheduler": {
      "basis": "measured",
      "split_ns": 1,
      "not_split_ns": 0,
      "measured": {
       "on_cpu_ns": 1,
       "run_queue_ns": 0,
       "asleep_ns": 0
      },
      "total": {
       "on_cpu_ns": 1,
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

- Exact R14 triple consumed into the kind-66 observation: no point. Support [10,20) end_bounded word ...081 unsplit; [20,21) outside_wait split (3,5)->(3,5).
- ends_not_observed at 20; envelope [10,21). Window [20,21).

## 26 / 2

```json
{
 "scenario": "26",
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
    "end_ns": 21,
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
       "cause": "end_bounded",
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
     "unattributed_completions": 0
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Exact R14 triple consumed into the kind-66 observation: no point. Support [10,20) end_bounded word ...081 unsplit; [20,21) outside_wait split (3,5)->(3,5).
- ends_not_observed at 20; envelope [10,21). Window [21,22).

## 27 / 0

```json
{
 "scenario": "27",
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
   "qualifications": [
    "CALL_OVERLAP"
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
       "OWNERSHIP_NOT_ESTABLISHED"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "ownership_conflict",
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
         "OWNERSHIP_NOT_ESTABLISHED"
        ]
       }
      },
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
         "OWNERSHIP_NOT_ESTABLISHED"
        ]
       }
      },
      {
       "cause": "ownership_conflict",
       "word": 83886082,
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
     "unattributed_completions": 2
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Calls [10,20) and [15,25) overlap: CALL_OVERLAP, both ownership unknown. Segments [10,15) key (oc,...081), [15,20) both supports different words -> (oc,null), [20,25) (oc,...082); boundaries from snapshots 10,15,20,25.
- Both completions unattributed (stamps 20, 25). Window [10,26).

## 27 / 1

```json
{
 "scenario": "27",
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
   "qualifications": [
    "CALL_OVERLAP"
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
       "OWNERSHIP_NOT_ESTABLISHED"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "ownership_conflict",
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
       }
      },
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
         "OWNERSHIP_NOT_ESTABLISHED"
        ]
       }
      },
      {
       "cause": "ownership_conflict",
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

- Calls [10,20) and [15,25) overlap: CALL_OVERLAP, both ownership unknown. Segments [10,15) key (oc,...081), [15,20) both supports different words -> (oc,null), [20,25) (oc,...082); boundaries from snapshots 10,15,20,25.
- Both completions unattributed (stamps 20, 25). Window [10,15).

## 27 / 2

```json
{
 "scenario": "27",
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
    "window_ns": 5,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [
    "CALL_OVERLAP"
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
       "OWNERSHIP_NOT_ESTABLISHED"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "ownership_conflict",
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
         "OWNERSHIP_NOT_ESTABLISHED"
        ]
       }
      },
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
      },
      {
       "cause": "ownership_conflict",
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

- Calls [10,20) and [15,25) overlap: CALL_OVERLAP, both ownership unknown. Segments [10,15) key (oc,...081), [15,20) both supports different words -> (oc,null), [20,25) (oc,...082); boundaries from snapshots 10,15,20,25.
- Both completions unattributed (stamps 20, 25). Window [15,20).

## 27 / 3

```json
{
 "scenario": "27",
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
    "end_ns": 25,
    "end_kind": "stop",
    "window_ns": 5,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [
    "CALL_OVERLAP"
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
       "OWNERSHIP_NOT_ESTABLISHED"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "ownership_conflict",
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
       }
      },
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
      },
      {
       "cause": "ownership_conflict",
       "word": 83886082,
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

- Calls [10,20) and [15,25) overlap: CALL_OVERLAP, both ownership unknown. Segments [10,15) key (oc,...081), [15,20) both supports different words -> (oc,null), [20,25) (oc,...082); boundaries from snapshots 10,15,20,25.
- Both completions unattributed (stamps 20, 25). Window [20,25).

## 28 / 0

```json
{
 "scenario": "28",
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
    "end_ns": 30,
    "end_kind": "stop",
    "window_ns": 25,
    "outside_envelope_ns": 1,
    "reason": null
   },
   "qualifications": [
    "STORE_CALL_OVERLAP"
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
       "OWNERSHIP_NOT_ESTABLISHED"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "ownership_conflict",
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
         "OWNERSHIP_NOT_ESTABLISHED"
        ]
       }
      },
      {
       "cause": "ownership_conflict",
       "word": 83886081,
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
     "ends_not_observed": 0,
     "open_at_stop": 0,
     "unattributed_completions": 2
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Fragment [10,30) overlaps call [15,20): STORE_CALL_OVERLAP, both ownership unknown. Segments [5,10) outside split, [10,15) (oc,...081), [15,20) (oc,null), [20,30) (oc,...081).
- Call completion (20) and store completion (30) both unattributed; named rows ...081 and ...082 have zero counts. Window [5,31).

## 28 / 1

```json
{
 "scenario": "28",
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
    "end_ns": 30,
    "end_kind": "stop",
    "window_ns": 5,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [
    "STORE_CALL_OVERLAP"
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
       "OWNERSHIP_NOT_ESTABLISHED"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "ownership_conflict",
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
       }
      },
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

- Fragment [10,30) overlaps call [15,20): STORE_CALL_OVERLAP, both ownership unknown. Segments [5,10) outside split, [10,15) (oc,...081), [15,20) (oc,null), [20,30) (oc,...081).
- Call completion (20) and store completion (30) both unattributed; named rows ...081 and ...082 have zero counts. Window [10,15).

## 28 / 2

```json
{
 "scenario": "28",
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
    "end_ns": 30,
    "end_kind": "stop",
    "window_ns": 10,
    "outside_envelope_ns": 0,
    "reason": null
   },
   "qualifications": [
    "STORE_CALL_OVERLAP"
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
       "cause": "ownership_conflict",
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
       }
      },
      {
       "cause": "ownership_conflict",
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
     "unattributed_completions": 1
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Fragment [10,30) overlaps call [15,20): STORE_CALL_OVERLAP, both ownership unknown. Segments [5,10) outside split, [10,15) (oc,...081), [15,20) (oc,null), [20,30) (oc,...081).
- Call completion (20) and store completion (30) both unattributed; named rows ...081 and ...082 have zero counts. Window [20,30).

## 29 / 0

```json
{
 "scenario": "29",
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
   "qualifications": [
    "CALL_OVERLAP"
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
       "OWNERSHIP_NOT_ESTABLISHED"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "ownership_conflict",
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
       }
      },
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
     "unattributed_completions": 1
    },
    "population_totals": null,
    "reason": "POPULATION_NOT_CERTIFIED"
   }
  }
 ]
}
```

- Kind 62 support [15,25) overlaps call [10,20): call gets call_overlap, ownership unknown; raw 62 becomes uncertainty support (word null). CALL_OVERLAP qualification.
- Segments [10,15) (oc,...081), [15,20) (oc,null) mixed words, [20,25) (oc,null); unattributed completion at 20. Window [10,26).

## 29 / 1

```json
{
 "scenario": "29",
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
   "qualifications": [
    "CALL_OVERLAP"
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
       "OWNERSHIP_NOT_ESTABLISHED"
      ]
     },
     "counts": null,
     "subrows": [
      {
       "cause": "ownership_conflict",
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
         "OWNERSHIP_NOT_ESTABLISHED"
        ]
       }
      },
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

- Kind 62 support [15,25) overlaps call [10,20): call gets call_overlap, ownership unknown; raw 62 becomes uncertainty support (word null). CALL_OVERLAP qualification.
- Segments [10,15) (oc,...081), [15,20) (oc,null) mixed words, [20,25) (oc,null); unattributed completion at 20. Window [20,25).

## 30 / 0

```json
{
 "scenario": "30",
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
    "end_ns": 30,
    "end_kind": "exit",
    "window_ns": 25,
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
     "ns": 15,
     "scheduler": {
      "basis": "measured",
      "split_ns": 10,
      "not_split_ns": 5,
      "measured": {
       "on_cpu_ns": 5,
       "run_queue_ns": 2,
       "asleep_ns": 3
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

- Kind 61 mask [10,20) -> uncovered; stores raw zero@5 and @20 create no observations. Exit@30 (=T): end_kind exit, envelope [5,30).
- Kind 61 gives no snapshot: [5,10) outside has MISSING_SNAPSHOT, [10,20) uncovered has UNCOVERED+MISSING_SNAPSHOT; [20,30) split (3,5)->(5,8): dP2,dS3. No counts. Window [5,30).

## 30 / 1

```json
{
 "scenario": "30",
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

- Kind 61 mask [10,20) -> uncovered; stores raw zero@5 and @20 create no observations. Exit@30 (=T): end_kind exit, envelope [5,30).
- Kind 61 gives no snapshot: [5,10) outside has MISSING_SNAPSHOT, [10,20) uncovered has UNCOVERED+MISSING_SNAPSHOT; [20,30) split (3,5)->(5,8): dP2,dS3. No counts. Window [10,20).

## 30 / 2

```json
{
 "scenario": "30",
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

- Kind 61 mask [10,20) -> uncovered; stores raw zero@5 and @20 create no observations. Exit@30 (=T): end_kind exit, envelope [5,30).
- Kind 61 gives no snapshot: [5,10) outside has MISSING_SNAPSHOT, [10,20) uncovered has UNCOVERED+MISSING_SNAPSHOT; [20,30) split (3,5)->(5,8): dP2,dS3. No counts. Window [20,30).

## Ambiguities

none
