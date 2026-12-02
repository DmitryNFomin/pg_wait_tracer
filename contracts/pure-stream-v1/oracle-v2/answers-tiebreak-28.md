## 28-reordered-within-lifetime

```json
{
  "status":"VALID",
  "lifetimes":[
    {
      "pid":7,
      "lifetime_index":0,
      "exit_stamp":20,
      "observations":[
        {"ts":10,"end":4096,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":1,"seq":1,"kind":1,"flags":24},
        {"ts":11,"end":4100,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":2,"kind":1,"flags":16},
        {"ts":12,"end":18,"pre0":0,"pre1":2,"slp0":0,"slp1":3,"pid":7,"val":2,"seq":3,"kind":20,"flags":16},
        {"ts":20,"end":20,"pre0":2,"pre1":2,"slp0":3,"slp1":3,"pid":7,"val":0,"seq":4,"kind":50,"flags":16}
      ]
    },
    {
      "pid":7,
      "lifetime_index":1,
      "exit_stamp":40,
      "observations":[
        {"ts":30,"end":30,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":3,"seq":1,"kind":32,"flags":24},
        {"ts":40,"end":40,"pre0":0,"pre1":0,"slp0":0,"slp1":0,"pid":7,"val":0,"seq":2,"kind":50,"flags":16}
      ]
    }
  ],
  "run":{
    "writer_close_status":"OK",
    "writer_write_errors":0,
    "nice_opt_in":false,
    "test_only_kinds_present":false,
    "records":[
      {"ts":50,"end":50,"pre0":0,"pre1":60,"slp0":0,"slp1":0,"pid":0,"val":0,"seq":0,"kind":78,"flags":16}
    ]
  }
}
```

All 7 records are well formed and pass kind grammar (kind 20 span 0<ts=12<=end=18; kind 50 point snapshots pre0=pre1, slp0=slp1; kind 78 pre1=60>=ts=50, flags 16). Exit stamps for pid 7 are 20 and 40, so lifetime index = count of exit stamps strictly less than the observation stamp: stamps 10,11,18,20 -> 0 (20 is not < 20); 30,40 -> 1. No ambiguity (no equal exit stamps; seq-1 non-50 ts 10 and 30 differ from 20 and 40).
Ordering key (observation stamp, sequenced-before-unsequenced, seq, position): kind 20 uses end=18, kind 1 uses ts, so lifetime 0 order is ts10(seq1), ts11(seq2), end18(seq3), ts20(seq4); the physical swap of seq2/seq3 is undone by stamp. No regression, no gap, flag 8 exactly on seq 1, kind 50 is last (seq N) in both lifetimes.

## Ambiguities

none
