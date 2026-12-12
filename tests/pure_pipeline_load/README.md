# Kept-recording replay diagnostics

Build and run with `replay.py`; its module docstring describes the commands.
The engine observes the normalizer and sorter's existing syscall test seams.
Production core sources and metric semantics are unchanged.

The engine captures the first failed scratch syscall before cleanup, for example:

```text
ENGINE_OUTCOME outcome=ERROR execution=IO rc=-3 framing=none operation=sort.write errno=28 error=ENOSPC normalize_phase=2 disk_free_at_error=...
```

`normalize_phase` is 1 for the scan/facts sort, 2 for lifetime assignment,
3 for canonicalization, and 4 for exceptional sequence checks. `sort.write`
is the call in `src/core/pure_sort.c:129`, which returns -3 at line 130.
`normalize.pwrite` is the call in `src/core/pure_normalize.c:280`, returning
-3 at line 281. A failure from another public engine operation names that
operation; `error=none` means no syscall errno was captured. Do not infer a
disk error from a bare return code or a stale errno.

Cleanup cannot replace a captured syscall operation/error. `CELL` lines forward
the operation, return code, symbolic/numeric errno and sampled free space.
Free space uses `statvfs` on the actual scratch directory. `ENGINE_COST`
reports `disk_free_start`, `disk_free_min_sampled`, and `disk_free_end` in bytes.
An unsuccessful free-space probe is `unknown`. These are samples, not a
reservation against other disk users.

The old disk peak sampled input ingestion, then sampled again after a failed
normalizer build had deleted its files. It could report only the scan spool
and miss the much larger sort tapes. The driver now also samples scratch
writes and samples before close, truncate and unlink. Disk peak remains a
sampled logical file-size metric, rather than allocated filesystem blocks.
The added syscall/phase hooks make these instrumented timings;
`io_diagnostics=normalizer_sorter` identifies them in `ENGINE_COST`.
Unused visit/comparison counters are inline no-ops.

`replay.py --self-test` includes two small ENOSPC regressions using linked
syscall shims, one for sorter `write`, one for normalizer `pwrite`. A transient
EACCES during cleanup checks that the original ENOSPC survives. Both require
zero remaining scratch files and zero charged bytes. An injected EIO from
`statvfs` checks that unavailable free space is `unknown`. A separate unfinished
1,024-record fixture requires the peak to include both merge tapes. These
checks use a two-entry sort buffer; normal replay retains its 8 MiB buffer.

## Capacity calculation for the kept hour-long recordings

The kept `tables/summary.json` and `tables/kinds.jsonl` supply these counts.
Their raw hash and byte totals agree with `capture.stream.archive.json` and
the lead's identity-checked full replay. The kind counts are supplied evidence,
not an additional independent scan of the full archives during this task.

`entry` occupies 104 bytes; each sorter record adds an 8-byte stable ordinal.
During `assign`, the spool is truncated only **after** `pgwt_sort_finish`
(`pure_normalize.c:534`). At the end of a merge, the spool and both complete
sort tapes coexist (`pure_sort.c:309–313`). This gives the following lower
bounds, excluding tape headers, exits, the run tape and other small files:

| Recording | Ordinary records | Process records | Spool bytes | One process tape | Spool + two tapes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 07-baseline | 1,424,358,275 | 1,424,358,248 | 148,133,260,600 | 159,528,123,776 | 467,189,508,152 |
| 09-injected | 1,369,113,173 | 1,369,113,146 | 142,387,769,992 | 153,340,672,352 | 449,069,114,696 |

These requirements exceed the approximately 213 GB free on this volume at
task start, before reserving the required 30 GB floor. Even a single complete
process tape plus the retained spool requires approximately 308/296 GB.
The reported 1.62x full-run peak therefore understates the required scratch
capacity. A sorter spill `write` during `assign` is the predicted failing call;
the six original logs did not capture its errno or free space at failure.
The precise original call/errno remains unverified. A larger scratch volume
and a diagnostic full replay are lead work under the brief's exclusion.

## Validation record (2026-12-12)

Base: `3b17dde1645a4e690710d2e4e2d30d70ff30ccbf`, branch `agent/1007-p6-replay-io`.
Brief gate: `scripts/lead/check-brief.sh /private/tmp/pgwt-codex/agent%2F1007-p6-replay-io.lock/checked.8VUdBf` → `CHECK BRIEF: covered #1007`.

The growing prefixes used the original engine with scratch-only IO/phase diagnostics, allowance 268435456 and finished mode. The 1 GiB prefix used the repository `replay.py --make-prefix-evidence`; larger prefixes used a scratch copy of the same script with streaming prefix creation to avoid holding many GiB in memory. The bounded copy was checked against the original 1 GiB identities for both recordings.

```console
scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/pure_pipeline_load/replay.py --make-prefix-evidence /Users/dmitryfomin/pgwt-cache/long-recording-20261202/a1 --prefix-bytes 1073741824 --output-dir /private/tmp/p6io-20261212/prefix --recordings 07-baseline,09-injected
scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B /private/tmp/p6io-20261212/grow.py
```

| Prefix limit, bytes | 07-baseline | 09-injected |
| ---: | --- | --- |
| 1,073,741,824 | REFUSED UNFINISHED | REFUSED UNFINISHED |
| 4,294,967,296 | REFUSED UNFINISHED | REFUSED UNFINISHED |
| 8,589,934,592 | REFUSED UNFINISHED | REFUSED UNFINISHED |
| 17,179,869,184 | REFUSED UNFINISHED | REFUSED UNFINISHED |
| 34,359,738,368 | STOP: capacity admission | STOP: capacity admission |

Free-space admission used a conservative reserve of two raw-sized prefixes plus a spool and two sorter tapes (`7.125 × prefix bytes`). The 32 GiB step failed that admission while preserving the 30,000,000,000-byte floor. It was not executed. The smallest naturally failing prefix and its original errno remain unverified.

```text
Before 1 GiB: df -k /private/tmp → Available 208997016 KiB
DISK_CHECK prefix_bytes=4294967296 free=212604891136 bound=30601641984 remaining=182003249152 floor=30000000000
DISK_CHECK prefix_bytes=8589934592 free=212758478848 bound=61203283968 remaining=151555194880 floor=30000000000
DISK_CHECK prefix_bytes=17179869184 free=212474150912 bound=122406567936 remaining=90067582976 floor=30000000000
DISK_CHECK prefix_bytes=34359738368 free=211799896064 bound=244813135872 remaining=-33013239808 floor=30000000000
STOP disk floor
```

Final 16 GiB cell lines (before the diagnostic change):

```text
CELL recording=07-baseline allowance=268435456 mode=finished outcome=REFUSED verdict=UNFINISHED peak_charged=8792552 peak_rss=10125312 disk_peak=27910406144 disk_amplification=1.6247 build_s=720.697 query_s=0.000 finish_s=0.000 b_count=0 b_reasons=finished_rebuild:0 records_reread=0 wall_s=720.919
CELL recording=09-injected allowance=268435456 mode=finished outcome=REFUSED verdict=UNFINISHED peak_charged=8792552 peak_rss=10502144 disk_peak=27910406144 disk_amplification=1.6247 build_s=741.410 query_s=0.000 finish_s=0.000 b_count=0 b_reasons=finished_rebuild:0 records_reread=0 wall_s=741.421
REPLAY inputs=2 identity=PASS cells=2/2 outcomes=REFUSED:2 cross_allowance=not_compared elapsed_s=1561.852
```

Diagnostic engine rerun, 1 GiB (unchanged identity and refusal, sort peaks now included):

```text
PREFIX_EQUIVALENCE PASS recording=07-baseline raw_sha256=7c718bd8b65ab40b6326e78f12f24589fae395b0e3d39af8dd916b38c3b36ffc
PREFIX_EQUIVALENCE PASS recording=09-injected raw_sha256=6cd3cce9e563897baf5a25a1fb657a17f1387c1b36864cdd02c41536a4f3b3da
CELL recording=07-baseline allowance=268435456 mode=finished outcome=REFUSED verdict=UNFINISHED peak_charged=8792632 peak_rss=18497536 disk_peak=5502649450 disk_amplification=5.1250 disk_free_start=211429380096 disk_free_min_sampled=205920604160 disk_free_end=211424055296 build_s=39.137 query_s=0.000 finish_s=0.000 b_count=0 b_reasons=finished_rebuild:0 records_reread=0 wall_s=39.277
CELL recording=09-injected allowance=268435456 mode=finished outcome=REFUSED verdict=UNFINISHED peak_charged=8792632 peak_rss=10436608 disk_peak=5502658306 disk_amplification=5.1250 disk_free_start=211424055296 disk_free_min_sampled=204871839744 disk_free_end=210352271360 build_s=38.941 query_s=0.000 finish_s=0.000 b_count=0 b_reasons=finished_rebuild:0 records_reread=0 wall_s=38.948
REPLAY inputs=2 identity=PASS cells=2/2 outcomes=REFUSED:2 cross_allowance=not_compared elapsed_s=86.452
```

For the two 1 GiB cells, the old build times were 38.450/35.615 seconds; the new cell lines above give the instrumented times. These separate runs are observations, not a controlled performance bound.

The following group ran under `scripts/check-lock.sh bash /private/tmp/p6io-20261212/checks.sh`, using Python `/Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3`. The default mode used ordinary flags; the three step-31 commands used `CFLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer"`.

```console
/Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/test_pipeline_p6.py
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 NOT_RUN mode=default (run --step1 for the git-history baseline)
RANGE_EQUIVALENCE anchors_and_generated=PASS
TIMING elapsed_seconds=168.577 load_start=(5.12255859375, 5.30078125, 5.4853515625) load_end=(12.4033203125, 9.0146484375, 7.01123046875)
```

```console
/Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/test_pipeline_p6.py --self-test
SELF_OLD_NEW_WORKERS start=forkserver jobs=4 worker_requests=4 exact_original=28111 result_hashes=equal PASS
CONTROL-OLD-NEW-drop-worker-capture start=forkserver jobs=4 executed=4 parent_capture=28107 expected=28111 actual=28107 gate=OLD_NEW_CAPTURE_INVENTORY red=KILLED
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
TIMING elapsed_seconds=2.421 load_start=(12.4033203125, 9.0146484375, 7.01123046875) load_end=(12.29052734375, 9.04736328125, 7.0341796875)
```

```console
/Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/test_pipeline_p6.py --step1 --seed 202612026 --generated 4096 --jobs 4
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f
RANGE_EQUIVALENCE anchors_and_generated=PASS
TIMING elapsed_seconds=253.106 load_start=(12.29052734375, 9.04736328125, 7.0341796875) load_end=(13.37158203125, 11.41943359375, 8.576171875)
```

```console
/Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/pure_pipeline_load/replay.py --self-test
REPLAY_ANSWER PASS scenario=62-pid-reuse-state records=7 kind90_at=3 stop=40 window=0,40 lifetimes=2 ordinal_fields_mapped=0 differences=0 reference=pure-accounting-v1/evaluate expected_json=equal
CELL recording=contract-62 allowance=1073741824 mode=finished outcome=COMPLETED verdict=VALID lifetimes=2 evaluated=2 output_bytes=3946 output_fnv=83b49d352424c666 peak_charged=8793102 peak_rss=28262400 disk_peak=1240 disk_amplification=3.2292 disk_free_start=211733950464 disk_free_min_sampled=211733921792 disk_free_end=211733942272 build_s=0.001 query_s=0.010 finish_s=0.001 b_count=2 b_reasons=finished_rebuild:2 records_reread=0 wall_s=0.210
REPLAY_ANSWER_CONTROL RED edit=query_window_right_stop+1 engine=COMPLETED differences=3 first=$.lifetimes[0].coverage.outside_envelope_ns
REPLAY_SELF_TEST PASS green=identity_PASS,LIMIT,COMPLETED,NOT_IMPLEMENTED red=identity_FAIL_refused answer=reference_equal answer_control=RED io=ENOSPC_first_error_preserved disk_peak=merge_tapes
```

Observed step-31 command stdout spans (log modification minus creation time): self-test=2.530s, step1=253.206s, replay=32.147s; sum=287.883s. These are observations, not timing assertions.

RED/GREEN used the exact pre-change engine and hooks from HEAD, with only the test sort buffer reduced to 224 bytes. The RED IO run reached `execution=IO rc=-3` and failed the named-operation assertion. The RED peak run reached REFUSED UNFINISHED and failed with peak 0. The updated engine passes both assertions; the replay self-test also witnesses the cleanup EACCES injection.

```text
regression-red.log:
CELL recording=syn-valid allowance=268435456 mode=finished outcome=ERROR execution=IO rc=-3 peak_charged=404298 peak_rss=1458176 disk_peak=0 disk_amplification=0.0000 build_s=0.001 query_s=0.000 finish_s=0.000 b_count=0 b_reasons=finished_rebuild:0 records_reread=0 wall_s=0.151 problems=["engine exit 2 outcome ERROR"]
AssertionError: {'outcome': 'ERROR', 'execution': 'IO', 'rc': '-3', 'framing': 'none'}
regression-green.log:
CELL recording=syn-valid allowance=268435456 mode=finished outcome=ERROR execution=IO rc=-3 operation=sort.write errno=28 error=ENOSPC normalize_phase=2 disk_free_at_error=unknown peak_charged=404318 peak_rss=1474560 disk_peak=1040 disk_amplification=2.3214 disk_free_start=unknown disk_free_min_sampled=unknown disk_free_end=unknown build_s=0.001 query_s=0.000 finish_s=0.000 b_count=0 b_reasons=finished_rebuild:0 records_reread=0 wall_s=0.123 problems=["engine exit 2 outcome ERROR"]
REGRESSION GREEN named_ENOSPC cleanup=0
peak-red.log:
CELL recording=syn-peak allowance=268435456 mode=finished outcome=REFUSED verdict=UNFINISHED peak_charged=404248 peak_rss=1622016 disk_peak=0 disk_amplification=0.0000 build_s=0.011 query_s=0.000 finish_s=0.000 b_count=0 b_reasons=finished_rebuild:0 records_reread=0 wall_s=0.131
AssertionError: disk peak missed the merge tapes: 0
peak-green.log:
CELL recording=syn-peak allowance=268435456 mode=finished outcome=REFUSED verdict=UNFINISHED peak_charged=404268 peak_rss=1753088 disk_peak=340224 disk_amplification=5.1914 disk_free_start=211798163456 disk_free_min_sampled=211798024192 disk_free_end=211798147072 build_s=0.016 query_s=0.000 finish_s=0.000 b_count=0 b_reasons=finished_rebuild:0 records_reread=0 wall_s=0.138
REPLAY_DISK_PEAK PASS bytes=340224 merge_tapes=observed cleanup=0
Green injected-error engine log:
INJECTED_CLEANUP error=EACCES
ENGINE_INPUT raw_bytes=576 records=8 checkpoints=1 checkpoint_bytes=128 ordinary_records=7 container=legacy-k22sync-kind90
ENGINE_COST peak_charged=404318 residual_charged=0 peak_rss=1474560 disk_peak=1040 disk_amplification=2.3214 disk_free_start=unknown disk_free_min_sampled=unknown disk_free_end=unknown io_diagnostics=normalizer_sorter build_s=0.001 query_s=0.000 finish_s=0.000
ENGINE_B count=0 reasons=finished_rebuild:0 records_delivered=0 records_reread=0 rewinds=0
ENGINE_OUTCOME outcome=ERROR execution=IO rc=-3 framing=none operation=sort.write errno=28 error=ENOSPC normalize_phase=2 disk_free_at_error=unknown

REPLAY_IO PASS operation=sort.write error=ENOSPC rc=-3 first_error=preserved free_probe=unknown cleanup=0
REPLAY_IO PASS operation=normalize.pwrite error=ENOSPC rc=-3 first_error=preserved free_probe=unknown cleanup=0
REPLAY_DISK_PEAK PASS bytes=340224 merge_tapes=observed cleanup=0
ENGINE_BUILT path=/private/tmp/p6io-20261212/engine-gcc compiler=gcc-16
LAYOUT entry=104 ordinal=8 catalog=48 process_sort_stride=112
CHECK default exit=0
CHECK self-test exit=0
CHECK step1 exit=0
CHECK replay exit=0
RED_SIGNATURES PASS original_engine_reached_IO_and_missed_merge_peak
ORIGIN_CONFIRMED injected_ENOSPC operation=write file=src/core/pure_sort.c call_line=129 return_line=130 cleanup=0
```

Scratch debug trace of the injected call (not a trace of the original full recording):

```text
IO_ORIGIN file=src/core/pure_sort.c line=130 errno=28
ORIGIN_CONFIRMED injected_ENOSPC operation=write file=src/core/pure_sort.c call_line=129 return_line=130 cleanup=0
```

A capped local scratch-volume probe, `hdiutil create -size 256m -type SPARSE -fs APFS -volname p6io-scratch /private/tmp/p6io-20261212/capped`, returned `hdiutil: create failed - Device not configured`. The ENOSPC regressions therefore use explicit injected errors and do not fill the host filesystem.

SEARCHED: ENGINE_OUTCOME lines in the six lead full-replay engine logs, plus this task's 1/4/8/16 GiB prefix cells.
NOT SEARCHED: an original-run syscall trace or failure-time free-space snapshot; the full replay is excluded from this task.

Evidence listing hash format: sorted relative file paths, each line `size<TAB>path<LF>`.

```text
before: cfcb2a83fc6da213435b4f0413d803cba588f1a404058813b039575ff341f6ff
after: cfcb2a83fc6da213435b4f0413d803cba588f1a404058813b039575ff341f6ff
```
