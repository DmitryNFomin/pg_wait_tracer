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

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 6 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 20 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,40); partition occupation 30 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,40); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,40); partition occupation 8 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 15 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 11 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,30); partition occupation 25 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,30); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 6 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 15 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 0 ns; exterior 10 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 15 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 6 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 20 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 1 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 10 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 6 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 6 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 0 ns; exterior 10 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 1 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,35); partition occupation 25 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,35); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,22); partition occupation 12 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,22); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,21); partition occupation 11 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,21); partition occupation 1 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,21); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,25); partition occupation 15 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,25); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,25); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,25); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,30); partition occupation 25 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,30); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,25); partition occupation 15 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,25); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,30); partition occupation 25 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 20 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 15 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 20 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,25); partition occupation 15 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,25); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,25); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 6 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 1 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 15 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 1 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,20); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,25); partition occupation 20 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,25); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [5,25); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope empty; partition occupation 0 ns; exterior 30 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope empty; partition occupation 0 ns; exterior 10 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 8 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 20 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 6 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 20 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,40); partition occupation 30 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,40); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,40); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,40); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 6 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 20 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 20 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 20 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 0 ns; exterior 5 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [30,40); partition occupation 0 ns; exterior 10 ns.

R05–R10: pid 9/0 envelope [10,40); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [30,40); partition occupation 10 ns; exterior 0 ns.

R05–R10: pid 9/0 envelope [10,40); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [30,40); partition occupation 10 ns; exterior 21 ns.

R05–R10: pid 9/0 envelope [10,40); partition occupation 30 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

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

R01–R03: FIELD_COMBINATION determines the closed refusal object.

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

R01–R03: FIELD_COMBINATION determines the closed refusal object.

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

R01–R03: UNFINISHED determines the closed refusal object.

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

R01–R03: UNFINISHED determines the closed refusal object.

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

R01–R03: WRITER_CLOSE_FAILED determines the closed refusal object.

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

R01–R03: MALFORMED_INPUT determines the closed refusal object.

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

R01–R03: INVALID_WINDOW determines the closed refusal object.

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

R01–R03: INVALID_WINDOW determines the closed refusal object.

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

R01–R03: INVALID_WINDOW determines the closed refusal object.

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

R01–R03: INVALID_WINDOW determines the closed refusal object.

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

R01–R03: INVALID_WINDOW determines the closed refusal object.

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

R01–R03: INVALID_WINDOW determines the closed refusal object.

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

R01–R03: INVALID_WINDOW determines the closed refusal object.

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

R01–R03: INVALID_WINDOW determines the closed refusal object.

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

R01–R03: INVALID_WINDOW determines the closed refusal object.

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

R01–R03: INVALID_WINDOW determines the closed refusal object.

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

R01–R03: INVALID_WINDOW determines the closed refusal object.

## 61 / 0

```json
{
  "scenario": "61",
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
        "outside_envelope_ns": 21,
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
              "on_cpu_ns": 3,
              "run_queue_ns": 2,
              "asleep_ns": 0
            },
            "total": {
              "on_cpu_ns": 3,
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
    },
    {
      "pid": 7,
      "lifetime_index": 1,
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 21 ns.

R05–R10: pid 7/1 envelope [30,40); partition occupation 10 ns; exterior 21 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 61 / 1

```json
{
  "scenario": "61",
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
    },
    {
      "pid": 7,
      "lifetime_index": 1,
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
    }
  ]
}
```

R05–R10: pid 7/0 envelope [10,20); partition occupation 0 ns; exterior 10 ns.

R05–R10: pid 7/1 envelope [30,40); partition occupation 0 ns; exterior 10 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 61 / 2

```json
{
  "scenario": "61",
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
        "window_ns": 5,
        "outside_envelope_ns": 15,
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
    },
    {
      "pid": 7,
      "lifetime_index": 1,
      "coverage": {
        "start_ns": 30,
        "end_ns": 40,
        "end_kind": "stop",
        "window_ns": 5,
        "outside_envelope_ns": 15,
        "reason": null
      },
      "qualifications": [],
      "classes": [
        {
          "class": "named_wait",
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 5 ns; exterior 15 ns.

R05–R10: pid 7/1 envelope [30,40); partition occupation 5 ns; exterior 15 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 62 / 0

```json
{
  "scenario": "62",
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
        "window_ns": 5,
        "outside_envelope_ns": 21,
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
    },
    {
      "pid": 7,
      "lifetime_index": 1,
      "coverage": {
        "start_ns": 30,
        "end_ns": 40,
        "end_kind": "stop",
        "window_ns": 10,
        "outside_envelope_ns": 16,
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 5 ns; exterior 21 ns.

R05–R10: pid 7/1 envelope [30,40); partition occupation 10 ns; exterior 16 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 62 / 1

```json
{
  "scenario": "62",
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
        "outside_envelope_ns": 10,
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
      "pid": 7,
      "lifetime_index": 1,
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
          "unattributed_completions": 0
        },
        "population_totals": null,
        "reason": "POPULATION_NOT_CERTIFIED"
      }
    }
  ]
}
```

R05–R10: pid 7/0 envelope [10,20); partition occupation 0 ns; exterior 10 ns.

R05–R10: pid 7/1 envelope [30,40); partition occupation 0 ns; exterior 10 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 62 / 2

```json
{
  "scenario": "62",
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
        "window_ns": 0,
        "outside_envelope_ns": 11,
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
      "pid": 7,
      "lifetime_index": 1,
      "coverage": {
        "start_ns": 30,
        "end_ns": 40,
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 0 ns; exterior 11 ns.

R05–R10: pid 7/1 envelope [30,40); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 63 / 0

```json
{
  "scenario": "63",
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 64 / 0

```json
{
  "scenario": "64",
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
        "start_ns": 18446744073709551604,
        "end_ns": 18446744073709551614,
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

R05–R10: pid 7/0 envelope [18446744073709551604,18446744073709551614); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 64 / 1

```json
{
  "scenario": "64",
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
        "start_ns": 18446744073709551604,
        "end_ns": 18446744073709551614,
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

R05–R10: pid 7/0 envelope [18446744073709551604,18446744073709551614); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 65 / 0

```json
{
  "scenario": "65",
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
        "start_ns": 20,
        "end_ns": 20,
        "end_kind": "exit",
        "window_ns": 0,
        "outside_envelope_ns": 30,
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

R05–R10: pid 7/0 envelope [20,20); partition occupation 0 ns; exterior 30 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 65 / 1

```json
{
  "scenario": "65",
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
        "start_ns": 20,
        "end_ns": 20,
        "end_kind": "exit",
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

R05–R10: pid 7/0 envelope [20,20); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 66 / 0

```json
{
  "scenario": "66",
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
        "end_ns": 10,
        "end_kind": "stop",
        "window_ns": 0,
        "outside_envelope_ns": 30,
        "reason": "NO_ACCOUNTING_EVIDENCE"
      },
      "qualifications": [
        "EVIDENCE_AFTER_BOUNDARY"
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
          "ns": 0,
          "scheduler": {
            "basis": "measured",
            "split_ns": 0,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 0,
              "run_queue_ns": 0,
              "asleep_ns": 0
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

R05–R10: pid 7/0 envelope empty; partition occupation 0 ns; exterior 30 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 66 / 1

```json
{
  "scenario": "66",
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
        "end_ns": 10,
        "end_kind": "stop",
        "window_ns": 0,
        "outside_envelope_ns": 1,
        "reason": "NO_ACCOUNTING_EVIDENCE"
      },
      "qualifications": [
        "EVIDENCE_AFTER_BOUNDARY"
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
          "ns": 0,
          "scheduler": {
            "basis": "measured",
            "split_ns": 0,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 0,
              "run_queue_ns": 0,
              "asleep_ns": 0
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

R05–R10: pid 7/0 envelope empty; partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 67 / 0

```json
{
  "scenario": "67",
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
        "start_ns": 20,
        "end_ns": 20,
        "end_kind": "stop",
        "window_ns": 0,
        "outside_envelope_ns": 20,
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

R05–R10: pid 7/0 envelope [20,20); partition occupation 0 ns; exterior 20 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 67 / 1

```json
{
  "scenario": "67",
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
        "start_ns": 20,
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

R05–R10: pid 7/0 envelope [20,20); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 68 / 0

```json
{
  "scenario": "68",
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

R05–R10: pid 7/0 envelope [10,30); partition occupation 20 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 68 / 1

```json
{
  "scenario": "68",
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

R05–R10: pid 7/0 envelope [10,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 68 / 2

```json
{
  "scenario": "68",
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
        "window_ns": 15,
        "outside_envelope_ns": 0,
        "reason": null
      },
      "qualifications": [],
      "classes": [
        {
          "class": "named_wait",
          "word": 83886081,
          "ns": 15,
          "scheduler": {
            "basis": "measured",
            "split_ns": 10,
            "not_split_ns": 5,
            "measured": {
              "on_cpu_ns": 3,
              "run_queue_ns": 2,
              "asleep_ns": 5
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

R05–R10: pid 7/0 envelope [10,30); partition occupation 15 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 68 / 3

```json
{
  "scenario": "68",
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

R05–R10: pid 7/0 envelope [10,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 69 / 0

```json
{
  "scenario": "69",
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
        "start_ns": 10,
        "end_ns": 25,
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
          "ns": 3,
          "scheduler": {
            "basis": "measured",
            "split_ns": 0,
            "not_split_ns": 3,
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
              "OWNERSHIP_NOT_ESTABLISHED",
              "WINDOW_CUT"
            ]
          },
          "counts": null,
          "subrows": [
            {
              "cause": "ownership_conflict",
              "word": 83886081,
              "ns": 3,
              "scheduler": {
                "basis": "measured",
                "split_ns": 0,
                "not_split_ns": 3,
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
          "ns": 3,
          "scheduler": {
            "basis": "measured",
            "split_ns": 0,
            "not_split_ns": 3,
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

R05–R10: pid 7/0 envelope [10,25); partition occupation 6 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 69 / 1

```json
{
  "scenario": "69",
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
              "MISSING_WAKE",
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
                  "MISSING_WAKE",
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
              "MISSING_WAKE",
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

R05–R10: pid 7/0 envelope [10,25); partition occupation 15 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 70 / 0

```json
{
  "scenario": "70",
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
        "outside_envelope_ns": 11,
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 11 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 70 / 1

```json
{
  "scenario": "70",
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 71 / 0

```json
{
  "scenario": "71",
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 71 / 1

```json
{
  "scenario": "71",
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 0 ns; exterior 10 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 72 / 0

```json
{
  "scenario": "72",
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 72 / 1

```json
{
  "scenario": "72",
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 72 / 2

```json
{
  "scenario": "72",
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 6 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 72 / 3

```json
{
  "scenario": "72",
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 20 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 73 / 0

```json
{
  "scenario": "73",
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
        "window_ns": 2,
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
              "MISSING_SNAPSHOT",
              "OWNERSHIP_NOT_ESTABLISHED",
              "WINDOW_CUT"
            ]
          },
          "counts": null,
          "subrows": [
            {
              "cause": "end_unobserved",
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

R05–R10: pid 7/0 envelope [5,30); partition occupation 2 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 73 / 1

```json
{
  "scenario": "73",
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
        "window_ns": 2,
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
              "WINDOW_CUT"
            ]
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
          "unattributed_completions": 0
        },
        "population_totals": null,
        "reason": "POPULATION_NOT_CERTIFIED"
      }
    }
  ]
}
```

R05–R10: pid 7/0 envelope [5,30); partition occupation 2 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 73 / 2

```json
{
  "scenario": "73",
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
        "window_ns": 25,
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
            "split_ns": 5,
            "not_split_ns": 5,
            "measured": {
              "on_cpu_ns": 4,
              "run_queue_ns": 1,
              "asleep_ns": 0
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

R05–R10: pid 7/0 envelope [5,30); partition occupation 25 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 74 / 0

```json
{
  "scenario": "74",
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

R05–R10: pid 7/0 envelope [10,30); partition occupation 20 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 75 / 0

```json
{
  "scenario": "75",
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
        "outside_envelope_ns": 1,
        "reason": null
      },
      "qualifications": [
        "SNAPSHOT_CONFLICT"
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

R05–R10: pid 7/0 envelope [10,30); partition occupation 20 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 76 / 0

```json
{
  "scenario": "76",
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
        "end_ns": 50,
        "end_kind": "stop",
        "window_ns": 11,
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

R05–R10: pid 7/0 envelope [10,50); partition occupation 11 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 76 / 1

```json
{
  "scenario": "76",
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
        "end_ns": 50,
        "end_kind": "stop",
        "window_ns": 31,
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
              "on_cpu_ns": 10,
              "run_queue_ns": 0,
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
          "ns": 11,
          "scheduler": {
            "basis": "measured",
            "split_ns": 10,
            "not_split_ns": 1,
            "measured": {
              "on_cpu_ns": 10,
              "run_queue_ns": 0,
              "asleep_ns": 0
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

R05–R10: pid 7/0 envelope [10,50); partition occupation 31 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 77 / 0

```json
{
  "scenario": "77",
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
              "on_cpu_ns": 9,
              "run_queue_ns": 1,
              "asleep_ns": 0
            },
            "total": {
              "on_cpu_ns": 9,
              "run_queue_ns": 1,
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

R05–R10: pid 7/0 envelope [10,30); partition occupation 20 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 78 / 0

```json
{
  "scenario": "78",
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

R05–R10: pid 7/0 envelope [10,30); partition occupation 20 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 79 / 0

```json
{
  "scenario": "79",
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
        "end_ns": 1000,
        "end_kind": "stop",
        "window_ns": 990,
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
              "on_cpu_ns": 1,
              "run_queue_ns": 0,
              "asleep_ns": 9
            },
            "total": {
              "on_cpu_ns": 1,
              "run_queue_ns": 0,
              "asleep_ns": 9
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
          "ns": 970,
          "scheduler": {
            "basis": "measured",
            "split_ns": 0,
            "not_split_ns": 970,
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
              "ns": 970,
              "scheduler": {
                "basis": "measured",
                "split_ns": 0,
                "not_split_ns": 970,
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
          "ns": 0,
          "scheduler": {
            "basis": "measured",
            "split_ns": 0,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 0,
              "run_queue_ns": 0,
              "asleep_ns": 0
            },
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

R05–R10: pid 7/0 envelope [10,1000); partition occupation 990 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 79 / 1

```json
{
  "scenario": "79",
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
        "end_ns": 1000,
        "end_kind": "stop",
        "window_ns": 970,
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
          "ns": 970,
          "scheduler": {
            "basis": "measured",
            "split_ns": 0,
            "not_split_ns": 970,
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
              "ns": 970,
              "scheduler": {
                "basis": "measured",
                "split_ns": 0,
                "not_split_ns": 970,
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

R05–R10: pid 7/0 envelope [10,1000); partition occupation 970 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 80 / 0

```json
{
  "scenario": "80",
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
    }
  ]
}
```

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 81 / 0

```json
{
  "scenario": "81",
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
              "cause": "start_unknown",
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
          "ns": 10,
          "scheduler": {
            "basis": "measured",
            "split_ns": 10,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 8,
              "run_queue_ns": 1,
              "asleep_ns": 1
            },
            "total": {
              "on_cpu_ns": 8,
              "run_queue_ns": 1,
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

R05–R10: pid 7/0 envelope [10,30); partition occupation 20 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 81 / 1

```json
{
  "scenario": "81",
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

R05–R10: pid 7/0 envelope [10,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 81 / 2

```json
{
  "scenario": "81",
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
              "OWNERSHIP_NOT_ESTABLISHED",
              "WINDOW_CUT"
            ]
          },
          "counts": null,
          "subrows": [
            {
              "cause": "start_unknown",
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

R05–R10: pid 7/0 envelope [10,30); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 81 / 3

```json
{
  "scenario": "81",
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
          "subrows": [
            {
              "cause": "start_unknown",
              "word": null,
              "ns": 0,
              "scheduler": {
                "basis": "measured",
                "split_ns": 0,
                "not_split_ns": 0,
                "measured": {
                  "on_cpu_ns": 0,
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
          "ns": 10,
          "scheduler": {
            "basis": "measured",
            "split_ns": 10,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 8,
              "run_queue_ns": 1,
              "asleep_ns": 1
            },
            "total": {
              "on_cpu_ns": 8,
              "run_queue_ns": 1,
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

R05–R10: pid 7/0 envelope [10,30); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 82 / 0

```json
{
  "scenario": "82",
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
          "ns": 0,
          "scheduler": {
            "basis": "measured",
            "split_ns": 0,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 0,
              "run_queue_ns": 0,
              "asleep_ns": 0
            },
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

R05–R10: pid 7/0 envelope [5,20); partition occupation 15 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 82 / 1

```json
{
  "scenario": "82",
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

R05–R10: pid 7/0 envelope [5,20); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 82 / 2

```json
{
  "scenario": "82",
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

R05–R10: pid 7/0 envelope [5,20); partition occupation 1 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 82 / 3

```json
{
  "scenario": "82",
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
        "start_ns": 5,
        "end_ns": 20,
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

R05–R10: pid 7/0 envelope [5,20); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 83 / 0

```json
{
  "scenario": "83",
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
        "outside_envelope_ns": 11,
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
              "cause": "open_at_stop",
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
    },
    {
      "pid": 8,
      "lifetime_index": 0,
      "coverage": {
        "start_ns": 20,
        "end_ns": 30,
        "end_kind": "stop",
        "window_ns": 10,
        "outside_envelope_ns": 21,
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

R05–R10: pid 7/0 envelope [10,30); partition occupation 20 ns; exterior 11 ns.

R05–R10: pid 8/0 envelope [20,30); partition occupation 10 ns; exterior 21 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 83 / 1

```json
{
  "scenario": "83",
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
          "subrows": [
            {
              "cause": "open_at_stop",
              "word": null,
              "ns": 0,
              "scheduler": {
                "basis": "measured",
                "split_ns": 0,
                "not_split_ns": 0,
                "measured": {
                  "on_cpu_ns": 0,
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
    },
    {
      "pid": 8,
      "lifetime_index": 0,
      "coverage": {
        "start_ns": 20,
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

R05–R10: pid 7/0 envelope [10,30); partition occupation 0 ns; exterior 1 ns.

R05–R10: pid 8/0 envelope [20,30); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 84 / 0

```json
{
  "scenario": "84",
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
          "ns": 0,
          "scheduler": {
            "basis": "measured",
            "split_ns": 0,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 0,
              "run_queue_ns": 0,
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 84 / 1

```json
{
  "scenario": "84",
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 85 / 0

```json
{
  "scenario": "85",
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
        "end_ns": 31,
        "end_kind": "stop",
        "window_ns": 21,
        "outside_envelope_ns": 1,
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
            "split_ns": 8,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 8,
              "run_queue_ns": 0,
              "asleep_ns": 0
            },
            "total": {
              "on_cpu_ns": 8,
              "run_queue_ns": 0,
              "asleep_ns": 0
            },
            "reasons": []
          },
          "counts": {
            "basis": "observed",
            "completed_waits": 2,
            "point_events": 1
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
          "ns": 3,
          "scheduler": {
            "basis": "measured",
            "split_ns": 3,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 3,
              "run_queue_ns": 0,
              "asleep_ns": 0
            },
            "total": {
              "on_cpu_ns": 3,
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
          "point_events": 2,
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

R05–R10: pid 7/0 envelope [10,31); partition occupation 21 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 85 / 1

```json
{
  "scenario": "85",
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
        "end_ns": 31,
        "end_kind": "stop",
        "window_ns": 2,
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

R05–R10: pid 7/0 envelope [10,31); partition occupation 2 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 85 / 2

```json
{
  "scenario": "85",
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
        "end_ns": 31,
        "end_kind": "stop",
        "window_ns": 1,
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
            "completed_waits": 2,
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
          "completed_waits": 2,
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

R05–R10: pid 7/0 envelope [10,31); partition occupation 1 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 85 / 3

```json
{
  "scenario": "85",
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
        "end_ns": 31,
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
          "completed_waits": 1,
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

R05–R10: pid 7/0 envelope [10,31); partition occupation 0 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 86 / 0

```json
{
  "scenario": "86",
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 10 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 86 / 1

```json
{
  "scenario": "86",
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

R05–R10: pid 7/0 envelope [10,20); partition occupation 1 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 87 / 0

```json
{
  "scenario": "87",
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
          "ns": 0,
          "scheduler": {
            "basis": "measured",
            "split_ns": 0,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 0,
              "run_queue_ns": 0,
              "asleep_ns": 0
            },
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

R05–R10: pid 7/0 envelope [10,25); partition occupation 15 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 87 / 1

```json
{
  "scenario": "87",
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

R05–R10: pid 7/0 envelope [10,25); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 87 / 2

```json
{
  "scenario": "87",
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

R05–R10: pid 7/0 envelope [10,25); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 87 / 3

```json
{
  "scenario": "87",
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

R05–R10: pid 7/0 envelope [10,25); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 88 / 0

```json
{
  "scenario": "88",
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
        "end_kind": "exit",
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
          "ns": 10,
          "scheduler": {
            "basis": "measured",
            "split_ns": 10,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 8,
              "run_queue_ns": 1,
              "asleep_ns": 1
            },
            "total": {
              "on_cpu_ns": 8,
              "run_queue_ns": 1,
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

R05–R10: pid 7/0 envelope [10,40); partition occupation 30 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 88 / 1

```json
{
  "scenario": "88",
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
              "cause": "start_unknown",
              "word": null,
              "ns": 0,
              "scheduler": {
                "basis": "measured",
                "split_ns": 0,
                "not_split_ns": 0,
                "measured": {
                  "on_cpu_ns": 0,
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

R05–R10: pid 7/0 envelope [10,40); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 88 / 2

```json
{
  "scenario": "88",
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

R05–R10: pid 7/0 envelope [10,40); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 88 / 3

```json
{
  "scenario": "88",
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
          "ns": 0,
          "scheduler": {
            "basis": "measured",
            "split_ns": 0,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 0,
              "run_queue_ns": 0,
              "asleep_ns": 0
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
              "cause": "start_unknown",
              "word": null,
              "ns": 0,
              "scheduler": {
                "basis": "measured",
                "split_ns": 0,
                "not_split_ns": 0,
                "measured": {
                  "on_cpu_ns": 0,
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
          "ns": 10,
          "scheduler": {
            "basis": "measured",
            "split_ns": 10,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 8,
              "run_queue_ns": 1,
              "asleep_ns": 1
            },
            "total": {
              "on_cpu_ns": 8,
              "run_queue_ns": 1,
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

R05–R10: pid 7/0 envelope [10,40); partition occupation 10 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 89 / 0

```json
{
  "scenario": "89",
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
          "ns": 0,
          "scheduler": {
            "basis": "measured",
            "split_ns": 0,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 0,
              "run_queue_ns": 0,
              "asleep_ns": 0
            },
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
          "ends_not_observed": 2,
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

R05–R10: pid 7/0 envelope [10,25); partition occupation 15 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 89 / 1

```json
{
  "scenario": "89",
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

R05–R10: pid 7/0 envelope [10,25); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 89 / 2

```json
{
  "scenario": "89",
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
          "ends_not_observed": 2,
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

R05–R10: pid 7/0 envelope [10,25); partition occupation 5 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 90 / 0

```json
{
  "scenario": "90",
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
          "ns": 0,
          "scheduler": {
            "basis": "measured",
            "split_ns": 0,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 0,
              "run_queue_ns": 0,
              "asleep_ns": 0
            },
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

R05–R10: pid 7/0 envelope [10,25); partition occupation 15 ns; exterior 1 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 90 / 1

```json
{
  "scenario": "90",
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
          "ns": 0,
          "scheduler": {
            "basis": "measured",
            "split_ns": 0,
            "not_split_ns": 0,
            "measured": {
              "on_cpu_ns": 0,
              "run_queue_ns": 0,
              "asleep_ns": 0
            },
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

R05–R10: pid 7/0 envelope [10,25); partition occupation 5 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## 90 / 2

```json
{
  "scenario": "90",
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

R05–R10: pid 7/0 envelope [10,25); partition occupation 1 ns; exterior 0 ns.

R14–R21: whole-segment endpoint differences determine published splits; observed counts use half-open stamp selection, including the boundary when selected.

## Ambiguities

none
