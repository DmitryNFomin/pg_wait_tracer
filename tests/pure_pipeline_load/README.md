# Kept-recording replay diagnostics

Build and run with `replay.py`; its module docstring describes the commands.
The engine observes the normalizer and sorter's existing syscall test seams
and wraps session-file libc calls in the replay build only.
The normalizer releases its spool after the last read in both assignment and
canonicalization, before finishing the corresponding sort. Metric semantics
are unchanged. Both truncations use the existing checked path and failure cleanup.

The engine captures the first failed scratch syscall before cleanup, for example:

```text
ENGINE_OUTCOME outcome=ERROR execution=DISK rc=-3 framing=none operation=sort.write errno=28 error=ENOSPC normalize_phase=2 disk_free_at_error=...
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
An unsuccessful diagnostic free-space probe is `unknown`. An unsuccessful
admission probe stops with `ERROR operation=scratch.statvfs` (the runner reports
`ERROR operation=scratch.statvfs` and removes its empty scratch directory). These are samples, not a reservation against other disk users.

The old disk peak sampled input ingestion, then sampled again after a failed
normalizer build had deleted its files. It could report only the scan spool
and miss the much larger sort tapes. The driver now also samples scratch
writes and samples before close, truncate and unlink. P6 session files are
sampled every lifetime before closing its machines (previously every 1,024
lifetimes), as well as at the end. Disk peak remains a
sampled logical file-size metric, rather than allocated filesystem blocks.
The added syscall/phase hooks make these instrumented timings;
`io_diagnostics=normalizer_sorter_session` identifies them in `ENGINE_COST`.
Unused visit/comparison counters are inline no-ops.

`replay.py --self-test` includes two small ENOSPC regressions using linked
syscall shims, one for sorter `write`, one for normalizer `pwrite`. A transient
EACCES during cleanup checks that the original ENOSPC survives. Both require
zero remaining scratch files and zero charged bytes. An injected EIO from
`statvfs` checks that unavailable free space is `unknown`. A separate unfinished
1,024-record fixture requires the peak to include both merge tapes and be no
larger than those two tapes plus their exact count headers (P6 session files
are zero for this unfinished input). This detects retaining the spool in either
assignment or canonicalization. A linked `statvfs` shim returning only 64 MiB free
checks refusal before input consumption, normalizer allocation or dump creation;
a Python probe hook checks refusal before execution launch after planning, and the engine
shim also checks a lower free-space result after Python admission. Exact-fit
free space admits a complete fixture in both the runner and engine. An actual
CLI run checks the separate DISK_INSUFFICIENT summary bucket and exit 2. A third
ENOSPC shim fails a P6 session `fwrite` after the build, checking the same named
DISK classification, first-error preservation and cleanup. A completed
two-lifetime fixture checks that session files are actually sampled. The
spool and ENOSPC checks use a two-entry sort buffer; normal replay retains its
8 MiB buffer.

Cleanup-fault evidence goes directly to stderr through `writev`, called via a
volatile function pointer. It bypasses stdio and every interposed interface
(`write`, `pwrite`, `fwrite`, `remove`, `unlink`, `statvfs`); the indirect call
prevents compiler libc-call rewriting. Linux glibc's
[`writev` implementation](https://github.com/bminor/glibc/blob/master/sysdeps/unix/sysv/linux/writev.c)
invokes the vector syscall, and macOS has a separate
[`writev` syscall/stub](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/kern/syscalls.master).
Neither routes the report through the public functions the shim replaces.
Short writes advance the buffer, EINTR retries, and other report errors or zero
progress terminate with exit 97. The cleanup hook sets EACCES after reporting.
The assertion still requires exactly one complete line naming `remove` for
`life.fwrite`, or `unlink` for the other variants.

The self-test also builds a `life.fwrite` mutant with only its cleanup report
suppressed. It must build and pass the ENOSPC, first-error and scratch-cleanup
assertions, then fail with exactly `('cleanup fault was not reached via remove', [])`.
An unrelated failure or an unexpected pass fails the self-test. This control
detects missing evidence on macOS; it would **not** have caught Linux's
compiler-specific `fputs` rewrite on macOS, where the original report survived.

## Normalizer tapes for the kept hour-long recordings

The kept `tables/summary.json` and `tables/kinds.jsonl` supply these counts.
Their raw hash and byte totals agree with `capture.stream.archive.json` and
the lead's identity-checked full replay. The kind counts are supplied evidence,
not an additional independent scan of the full archives during this task.

`entry` occupies 104 bytes; each sorter record adds an 8-byte stable ordinal.
The spool is now truncated before `pgwt_sort_finish` in both `assign` and
`canonicalize`. The old simultaneous spool + two tapes required 5.125× raw;
with the spool released, the process-sort peak is two 112-byte tape records
per 64-byte input record (3.5×), plus manifest headers and other session files.

| Recording | Ordinary records | Process records | Old spool + two tapes | Two process tapes |
| --- | ---: | ---: | ---: | ---: |
| 07-baseline | 1,424,358,275 | 1,424,358,248 | 467,189,508,152 | 319,056,247,552 |
| 09-injected | 1,369,113,173 | 1,369,113,146 | 449,069,114,696 | 306,681,344,704 |

These are normalizer tape sizes, not whole-replay disk requirements. Sampling
every lifetime exposed substantially larger P6 session files: the short
`10-no-barrier` cell sampled 775,570,642 logical bytes (38.5535× ordinary
input bytes). A scratch-only probe also measured 775,622,656 allocated bytes
(`st_blocks * 512`), confirming this is not sparse-file length. These remain
sampled lower bounds on peak use. The former 1,024-lifetime cadence never
sampled the P6 sessions in these completed cells, which have 12–14 lifetimes.

## Scratch admission and explicit build modes

Build with `replay.py --build-engine PATH --macro 0|1`. The default explicitly
selects macro 0. The builder owns `PGWT_P6_EXTERNAL_BUILD`, rejects competing
compiler definitions, and links `pure_life_build.c` for macro 1. The unqualified
`--self-test` runs both modes, including the existing answer and failure checks.

`scratch_policy.h` is the single arithmetic and mapping authority. The engine's
no-input `--plan --raw-bytes N --allowance BYTES` prints every term and the
configuration. Optional `--available-bytes BYTES` labels a planning scenario;
execution always probes the real scratch filesystem. The runner consumes the
plan and checks the flushed execution acknowledgement before feeding input.
Identity validation of the archive still happens before planning.

Without a declaration, admission remains **BUILD_STAGE_MINIMUM**:
`224 * ceil(raw_bytes / 64) + 67,108,864` bytes. Raw slots include the full
legacy checkpoint blocks. The whole-run estimate assumes L=N and is printed
for information only; neither its value nor informational overflow can refuse
an undeclared run. A larger measured peak is permitted in this scope.

To opt into **WHOLE_RUN_ESTIMATE**, supply the largest lifetime's record count:
engine `--largest-lifetime-records L`, or runner
`--largest-lifetime-records NAME=L[,NAME=L...]`. This is labelled `SUPPLIED`;
no declaration is inferred from recording tables. The policy uses:

```text
N = ceil(raw_bytes / 64)
build = 224N; retained = 104N
W = 936L; indexes = 5376L; A = 4680L
COW = 6720L; projection = 6720L; provenance = 160L
stage = max(W, indexes, A, COW, projection) + provenance
whole_run_estimate = 67,108,864 + max(build, retained + stage)
```

The cursor enforces L separately on each pass and refuses before delivering
record L+1. `LIFETIME_DECLARATION_EXCEEDED` and `ESTIMATE_EXCEEDED` discard
provisional dumps and return runner resource exit 2. Arithmetic overflow also
refuses admission, except when it affects only the undeclared information.
Real accountant and disk errors keep their own outcomes and first-error details.

This estimate **can be exceeded**: provenance memberships can grow quadratically.
The retained normalization proxy does not bound every catalog, run, text or
header file; residual files draw on the fixed 64 MiB reserve. Neither admission
scope reserves space or promises completion. Keep input archives and optional answer dumps outside the scratch directory;
their capacity is reported separately from scratch.

The measured quantity is `disk_peak`, a sampled maximum of summed scratch-file
logical sizes (`st_size`), not allocated blocks or an exact continuous peak.
`ENGINE_STAGE` reports entries (begin hooks seen), operations, live_samples and
stage peak during normalization, W, indexes, A preparation/sweep/tail, COW and
projection/retirement. Operations count attempts at each wrapped scratch-file
call, including failed calls and empty-file housekeeping, and each buffered
logical `PGWT_LIFE_IO` event. Physical and buffered observations are both counted,
so this is a seam-event count, not a count of distinct syscalls. Counting depends
only on the stage being entered, independently of sampling, file lengths and
stat results. Receipts split operations into create, open, seek, read, write
(including truncate), flush, close, remove, buffer configuration and the eight
buffered operation kinds. Phase callbacks and observation walks are not I/O events.

A stage is exercised when its operations count is positive. Every exercised
lifetime stage must have a live sample; conversely a live sample requires a
positive operation count. Every lifetime stage must be entered when lifetimes
exist. The dense 1,024-call witness requires all eight stages to be exercised in
both modes; normalization keeps its unconditional live-sample requirement.
The witness uses undeclared admission so its quadratic material can exceed the
informational estimate while completing. Executed sampler-removal,
operation-counter-removal and stage-entry-removal controls protect these rules.

A live sample comes from an operation on that stage's scratch material while the
stage is in progress: the file must still exist, with positive physical size or
(at the buffered lifetime I/O seam) positive logical length. Buffered pages need
not yet have reached disk; the walk still measures only `st_size`. Stage peak is
the maximum whole-scratch sum observed by live samples, and prints `peak=none`
when there are no live samples. Stage begin/end walks and post-cleanup walks
contribute only to the whole-run peak, never to the live count or stage peak.
The buffered I/O seam supplies samples even when a small stage makes no stdio call.

Each zero-operation entry prints an `ENGINE_STAGE_BOUNDARY` receipt with its
stage, entry ordinal, nesting depth, `boundary_begin`, `boundary_end` (both sums
of scratch-file `st_size`) and `boundary_equal`, decided for that entry.
Its begin and end totals must be equal. The stage summary reports
`zero_operation_entries` and `boundary_mismatches`; these totals and receipts
are boundary observations, never live samples or a stage peak.
`ENGINE_LIFETIME` reports
post-close residue against retained pre-loop bytes, observations and source
memberships. Failed walks or overflowing sums invalidate measurement. Every
ordinary declared qualification must complete with sampled peak at most the
unchanged estimate; the dense exceed witness is reported separately.

Macro 0 retains lifetime buffer **65,536**, fan-in **8** at every allowance.
Only macro 1 maps the cap: refuse below **17,170,432** bytes; otherwise select
the greatest power of two at most `min((allowance - 16,777,216) / 96, 16,777,216)`
and use fan-in **16**. Thus 256 MiB selects **2 MiB/16** and 1 GiB selects
**8 MiB/16**. This configures the external route; it does not promise that a run
fits. The actual memory accountant remains authoritative and the normalizer
configuration stays at 8 MiB/16.

`scratch_admission.py` provides D0–D6 and scalar DH qualification, with fresh
external output directories, frozen vectors, executed mutants and bounded
scratch/log retention. Invoke it through `scripts/check-lock.sh`. Its ceilings
are 12 GiB transient scratch, 64 MiB retained evidence, 1 MiB per log, and 3,600
seconds per invocation. D0's unset mode is compatibility compilation only.


## Round 3 validation record (2026-12-13)

Base `914dcffd5aabcac9674c1ee21cc95ff8b31f83fc`, branch
`agent/1007-p6-replay-io`; the initial porcelain status was empty. Exact brief:

```console
scripts/lead/check-brief.sh /Users/dmitryfomin/work/git/pg_wait_tracer/tests/results/pure-mvp/impl/BRIEF-P6-replay-io-3.md
CHECK BRIEF: covered #1007
```

CONTROLLING SCOPE DECISION: #1007 comment 7675893203
"check up front only for the deterministic build/sort-tape minimum".
The live comment's decision (d) also requires a separate DISK_INSUFFICIENT
summary bucket. The owner's full-replay/session-disk tasks stay outside this
round's scope. One implementation round; only replay test-driver files changed.

Raw logs, replay JSON and before/after listings are retained outside the checkout
at `/Users/dmitryfomin/Library/Caches/pgwt-p6-replay-r3-20261213`.
The scratch sources and binaries are removed after validation.

Commands ran serially through the machine lock; Python throughout was
`/Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B`, with `CC=clang`:

```console
scripts/check-lock.sh bash /private/tmp/p6io-r3-20261213/suites.sh
scripts/check-lock.sh bash /private/tmp/p6io-r3-20261213/answers.sh
scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B /private/tmp/p6io-r3-20261213/controls.py
```

`suites.sh` ran these selections, stopping on any unexpected failure:

```console
CFLAGS='' python3 -B tests/pure_pipeline_load/replay.py --self-test
CFLAGS='' python3 -B tests/test_pipeline_p6.py
CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p6.py --self-test
CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p6.py --step1 --seed 202612026 --generated 4096 --jobs 4
CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/pure_pipeline_load/replay.py --self-test
```

Final lines (all five commands exited 0):

replay-default:

```text
REPLAY_ANSWER_CONTROL RED edit=query_window_right_stop+1 engine=COMPLETED differences=3 first=$.lifetimes[0].coverage.outside_envelope_ns
REPLAY_SELF_TEST PASS green=identity_PASS,LIMIT,COMPLETED,NOT_IMPLEMENTED red=identity_FAIL_refused answer=reference_equal answer_control=RED io=ENOSPC_first_error_preserved disk_peak=merge_tapes
```

p6-default:

```text
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 NOT_RUN mode=default (run --step1 for the git-history baseline)
RANGE_EQUIVALENCE anchors_and_generated=PASS
TIMING elapsed_seconds=131.891 load_start=(5.22412109375, 4.67626953125, 4.35888671875) load_end=(8.30029296875, 6.154296875, 4.9970703125)
```

p6-self-test:

```text
SELF_OLD_NEW_WORKERS start=forkserver jobs=4 worker_requests=4 exact_original=28111 result_hashes=equal PASS
CONTROL-OLD-NEW-drop-worker-capture start=forkserver jobs=4 executed=4 parent_capture=28107 expected=28111 actual=28107 gate=OLD_NEW_CAPTURE_INVENTORY red=KILLED
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
TIMING elapsed_seconds=1.312 load_start=(8.30029296875, 6.154296875, 4.9970703125) load_end=(8.30029296875, 6.154296875, 4.9970703125)
```

p6-step1:

```text
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f
RANGE_EQUIVALENCE anchors_and_generated=PASS
TIMING elapsed_seconds=199.252 load_start=(8.30029296875, 6.154296875, 4.9970703125) load_end=(9.9697265625, 7.9462890625, 5.98486328125)
```

replay-sanitized:

```text
REPLAY_ANSWER_CONTROL RED edit=query_window_right_stop+1 engine=COMPLETED differences=3 first=$.lifetimes[0].coverage.outside_envelope_ns
REPLAY_SELF_TEST PASS green=identity_PASS,LIMIT,COMPLETED,NOT_IMPLEMENTED red=identity_FAIL_refused answer=reference_equal answer_control=RED io=ENOSPC_first_error_preserved disk_peak=merge_tapes
```

The low-space control removes only the C admission branch, builds, consumes
the fixture and produces COMPLETED instead of refusing. The exact-fit control
builds the prior HEAD driver: its 3078-byte coefficient refuses 67,110,880 free
bytes even though that is exactly the new build-stage minimum. The session
control builds the current driver with only DISK classification removed and
reaches `life.fwrite` ENOSPC, then fails the intended execution-label assertion.
The summary control restores the old REFUSED aggregation and successful exit;
the actual CLI prints REFUSED:1/exit 0 instead of DISK_INSUFFICIENT:1/exit 2.
All controls are scratch-only; production sources and frozen answers stay intact.

```text
EXPECTED RED low-space-gate-removed: engine=COMPLETED input_raw_bytes=576
EXPECTED RED old-3078-over-refuses-exact-build-fit: scratch_need=67136566 scratch_free=67110880
EXPECTED RED session-ENOSPC-reported-as-IO: execution=IO operation=life.fwrite errno=28 error=ENOSPC
EXPECTED RED old-summary actual=REFUSED:1/exit0 required=DISK_INSUFFICIENT:1/exit2
RED_CONTROLS PASS compiled=4 intended_failures=4
```

GREEN lines from the sanitized replay self-test (also pass with default flags):

```text
REPLAY_SESSION_DISK PASS peak=24064 build=1040 lifetimes=2 cleanup=0
REPLAY_DISK_REFUSAL PASS engine=before_build runner=before_launch race=REFUSED cleanup=0
REPLAY_BUILD_ADMISSION PASS scratch_need=67110880 scratch_free=67110880 engine=COMPLETED runner=COMPLETED
REPLAY_DISK_SUMMARY PASS DISK_INSUFFICIENT=1 product_REFUSED=0 exit=2
REPLAY_IO PASS operation=sort.write error=ENOSPC rc=-3 first_error=preserved free_probe=unknown cleanup=0
REPLAY_IO PASS operation=normalize.pwrite error=ENOSPC rc=-3 first_error=preserved free_probe=unknown cleanup=0
REPLAY_IO PASS operation=life.fwrite error=ENOSPC rc=-3 first_error=preserved free_probe=unknown cleanup=0
REPLAY_DISK_PEAK PASS bytes=233728 merge_tapes=observed cleanup=0
```

The named runtime failure is `outcome=ERROR execution=DISK rc=-3
operation=life.fwrite errno=28 error=ENOSPC`; cleanup's injected EACCES cannot
replace it, and residual scratch/charged bytes are zero. Admission shortage
is the separate DISK_INSUFFICIENT summary bucket, with runner exit **2**.

The seven-recording command below ran once with master's engine and its runner
from the existing read-only `replay-master` worktree, then with this branch's
engine and runner. Both drivers were built using their respective
`replay.py --build-engine`. Master was `3b17dde1645a4e690710d2e4e2d30d70ff30ccbf`,
matching `origin/master` and the live GitHub `master` commit query this turn.
`OUTPUT` and `ENGINE` were separate external paths for the two runs:

```console
python3 -B tests/pure_pipeline_load/replay.py --evidence-dir /Users/dmitryfomin/pgwt-cache/long-recording-20261202/a1 --recordings 03-barrier-audit,04-frozen-validation,05-checkpoint-validation,06-injection-control,10-no-barrier,12-delivery-loss,13-sigkill --allowances 268435456 --modes finished --engine-command ENGINE --output-dir OUTPUT
```

| Recording | Master outcome/verdict | Master output_fnv | Branch outcome/verdict | Branch output_fnv |
| --- | --- | --- | --- | --- |
| 03-barrier-audit | COMPLETED VALID | a58f25070d67493d | COMPLETED VALID | a58f25070d67493d |
| 04-frozen-validation | COMPLETED VALID | abc620f72355f5a8 | COMPLETED VALID | abc620f72355f5a8 |
| 05-checkpoint-validation | COMPLETED VALID | 5a2bd6eff1c0d12e | COMPLETED VALID | 5a2bd6eff1c0d12e |
| 06-injection-control | COMPLETED VALID | 332019767e4a610c | COMPLETED VALID | 332019767e4a610c |
| 10-no-barrier | COMPLETED VALID | 9b3b6e34cedb0233 | COMPLETED VALID | 9b3b6e34cedb0233 |
| 12-delivery-loss | REFUSED SEQUENCE_GAP | not emitted | REFUSED SEQUENCE_GAP | not emitted |
| 13-sigkill | REFUSED UNFINISHED | not emitted | REFUSED UNFINISHED | not emitted |

```text
REPLAY inputs=7 identity=PASS cells=7/7 outcomes=COMPLETED:5,REFUSED:2 cross_allowance=not_compared elapsed_s=5.162
REPLAY inputs=7 identity=PASS cells=7/7 outcomes=COMPLETED:5,REFUSED:2 cross_allowance=not_compared elapsed_s=4.510
ANSWERS_UNCHANGED cells=7
```

These are migration checks, not independent metric truth. Both refused cells
emit no output digest. The new `10-no-barrier` run still samples 775,570,642
bytes total versus its 137,692,832-byte BUILD-STAGE MINIMUM; it completes with
its original digest, demonstrating that session growth above the minimum no
longer becomes a false runner ERROR.

Evidence listing uses sorted relative file paths, each line
`size<TAB>path<LF>` from `Path.rglob`, `is_file()` and `stat().st_size`;
SHA256 covers that UTF-8 listing. Both contain 460 files; `cmp` exited 0:

```text
before: cfcb2a83fc6da213435b4f0413d803cba588f1a404058813b039575ff341f6ff
after:  cfcb2a83fc6da213435b4f0413d803cba588f1a404058813b039575ff341f6ff
```

Additional guards:

```console
scripts/check-test-registration.sh
OK: test-registration guard (base 3b17dde1645a4e690710d2e4e2d30d70ff30ccbf) — append-only invariant holds
scripts/check-runner-registration.sh
OK: runner-registration guard -- every tests/ci_smoke.sh invocation (5) is also invoked by tests/run_all.sh (254 invocations total, including tests/unit_tests.list entries); every candidate test file on disk (234 scanned: tests/test_*.{py,sh} plus tests/web_unit/*.test.mjs) is invoked by a runner or covered by a glob; or is a documented exemption (2 listed, 2 currently invoke no runner).
git diff --check
(exit 0, no output)
```

The required report-audit command was attempted on the progress draft:
`scripts/lead/audit-report.sh /private/tmp/p6io-r3-20261213/progress.md`.
It returned `AUDIT INCONCLUSIVE (auditor exit 1)`; the nested process failed
with `failed to initialize in-process app-server client: Operation not permitted
(os error 1)`. It did not issue SEND. The audit command output is separate from the
passing workload checks and is retained in `progress-audit.log`.

## Round 2 validation record (2026-12-12; historical, admission policy superseded)

Task base `1dad6f42c9db016856fac7685bfa168c66dbfd12`, branch
`agent/1007-p6-replay-io`. Exact dispatch brief gate:

```console
scripts/lead/check-brief.sh /private/tmp/pgwt-codex/agent%2F1007-p6-replay-io.lock/brief.dGRSUv
CHECK BRIEF: covered #1007
```

Owner controlling scope: issue 1007, comment 7647623192,
"Yes, fix the spool (Recommended)" and "Refuse up front (Recommended)";
the full VM replay is "Not now". One implementation round, no VM/box hours.
Raw validation logs and the two replay JSON results are retained outside the
checkout at `/Users/dmitryfomin/Library/Caches/pgwt-p6-replay-r2-20261212-075140`. The build binaries and scratch sources are removed.

The initial P4/P5/P6 group ran sequentially under
`scripts/check-lock.sh bash /private/tmp/p6io-r2-20261212/checks.sh`.
Python throughout: `/Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B`.
P4/P5 used `CC=clang CFLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer"`.
The P4 helper copies/builds the existing driver with `sources`/`build`, then
calls the existing `resources(binary)` and `scales(binary)` from
`tests/test_pipeline_p4.py`; no sweep or bound was edited. P5 commands:

```console
python3 -B tests/test_pipeline_p5.py --resources-only
python3 -B tests/test_pipeline_p5.py --scales-only
```

Failure sweeps and counter final lines:

```text
p4:
RESOURCE allocations=69 io_calls=246 exceptional_allocations=13 exact_fit=532727 wide_origins=PASS
RESOURCE PASS
SCALE_COUNTERS PASS
p5-resources:
RESOURCE allocations=194 io_calls=116 exact_fit=491146
RESOURCE PASS
p5-scales:
SCALE interleaved N=1000 C=1000 crc=560654<=1009380 decodes=1000<=4000 index=8032<=1280640 samples=18018<=48000 own_calls=4258 normalize_calls=20042 sort_calls=0 total_calls=24300<=50406 normalizations=1001 replay=1500500 output=1998 p4_visits=504501 p4_comparisons=35166 p4_sorted=2000 peak=9034314
NORMALIZER_COST shape=interleaved pre_B_records_sum=499500 calls=1001 visits=504501 comparisons=35166 sorted=2000 source_replay=1500500 normalizer_io=20042 sort_io=0
SCALE interleaved N=10000 C=10000 crc=5600654<=10081380 decodes=10000<=40000 index=113696<=17920896 samples=180018<=480000 own_calls=389618 normalize_calls=200182 sort_calls=0 total_calls=589800<=5.00176e+06 normalizations=10001 replay=150005000 output=19998 p4_visits=50045001 p4_comparisons=488920 p4_sorted=20000 peak=11369034
NORMALIZER_COST shape=interleaved pre_B_records_sum=49995000 calls=10001 visits=50045001 comparisons=488920 sorted=20000 source_replay=150005000 normalizer_io=200182 sort_io=0
SCALE_COUNTERS PASS
```

The P4 scale suite also covers reverse, diagnostics, dense, late exit, duplicate
regression, and 3-/10-record regressing lifetimes at 100k and 1M records,
including multipass ties and long settings. The P5 suite retains its framing,
index, descriptor, normalization-cache, replay and normalizer-work bounds.
A separate locked old-source/branch count comparison used the same existing
failure sweeps (plus the P4 100k reverse counter case):

```text
P4_COUNT_CONTROL HEAD
RESOURCE allocations=69 io_calls=245 exceptional_allocations=13 exact_fit=532748 wide_origins=PASS
RESOURCE PASS
SCALE shape=reverse records=100001 payloads=100000 visits=500003 comparisons=5812396 sorted=200000 sort_calls=214 own_calls=2251 descriptor_calls=2465 exceptional_lifetimes=0 peak=8792776 seconds=0.601742 bounds_visits=1600048 bounds_comparisons=108801088 bounds_descriptor_calls=10256.1 bounds_sorted=400004 bounds_peak=10000000 load_average=4.531250 sorted_per_input=1.999980 descriptor_calls_per_input=0.024650
P4_COUNT_CONTROL branch
RESOURCE allocations=69 io_calls=246 exceptional_allocations=13 exact_fit=532762 wide_origins=PASS
RESOURCE PASS
SCALE shape=reverse records=100001 payloads=100000 visits=500003 comparisons=5812396 sorted=200000 sort_calls=214 own_calls=2252 descriptor_calls=2466 exceptional_lifetimes=0 peak=8792796 seconds=0.62655 bounds_visits=1600048 bounds_comparisons=108801088 bounds_descriptor_calls=10256.1 bounds_sorted=400004 bounds_peak=10000000 load_average=4.156738 sorted_per_input=1.999980 descriptor_calls_per_input=0.024660
P5_COUNT_CONTROL HEAD
RESOURCE allocations=194 io_calls=113 exact_fit=491122
RESOURCE PASS
```

```text
P5_TRUNCATE_COUNT HEAD normalizations=3 normalizer_truncates=3
P5_TRUNCATE_COUNT branch normalizations=3 normalizer_truncates=6
```

Assignment's existing truncation moves ahead of the merge; canonicalization
adds one truncation. Thus each completed normalizer build has one additional
normalizer descriptor operation. Sweep totals follow the actual reached calls;
no frozen expected answer, syscall bound, work bound or tolerance changed.
The P4 sweep adds one IO case (245 to 246), and the P5 witness adds three
(113 to 116): it performs three normalizations, whose truncate counts rise
from 3 to 6. The new call is swept through the existing truncate injection.
Cleanup and
first-failure checks remain active. The ENOSPC regression's first `statvfs`
probe now succeeds for admission; subsequent probes still inject EIO and must
report `unknown`, so the original ENOSPC/cleanup-EACCES test remains reachable.

The upper-bound RED uses the exact old normalizer with the new diagnostic
engine and a two-entry sort buffer. The low-space RED uses the exact old driver
with a linked low-space shim. Additional single-path retention controls build
and fail the intended upper assertion in assignment and canonicalization:

```text
EXPECTED RED disk-bound: spool retained past last read: 340224 > 233728
EXPECTED RED retained-assign: spool retained past last read: 340224 > 233728
EXPECTED RED retained-canonical: spool retained past last read: 340224 > 233728
EXPECTED RED disk-refusal: ENGINE_INPUT raw_bytes=576 records=8 checkpoints=1 checkpoint_bytes=128 ordinary_records=7 container=legacy-k22sync-kind90
ENGINE_OUTCOME outcome=COMPLETED verdict=VALID lifetimes=2 evaluated=2 stop=50 output_bytes=4758 output_fnv=b2a73e1fcfeb70b5
REPLAY_SESSION_DISK PASS peak=24064 build=1040 lifetimes=2 cleanup=0
ENGINE_OUTCOME outcome=REFUSED verdict=DISK_INSUFFICIENT scratch_need=67130410 scratch_free=67108864
REPLAY_DISK_REFUSAL PASS engine=before_build runner=before_launch race=REFUSED cleanup=0
REPLAY_SESSION_ADMISSION PASS scratch_need=1037008210 scratch_free=536870912 before_build=true
REPLAY_DISK_PEAK PASS bytes=233728 merge_tapes=observed cleanup=0
```

```text
EXPECTED RED session-estimate: old 280-byte slope admitted 512MiB and entered build
ENGINE_OUTCOME outcome=ERROR execution=IO rc=-3 framing=fewer ordinary records than declared operation=input.framing errno=0 error=none normalize_phase=1 disk_free_at_error=536870912
EXPECTED RED old-cadence: session files missed: peak=1040 build=1040
```

The upper assertion is 229,376 bytes of tape records + 4,352 bytes of exact
run count headers = 233,728 bytes; its lower assertion is 229,376 bytes.
This unfinished fixture opens zero P6 sessions, so its session-file allowance
is zero. A missing sampler still fails the lower assertion. Low-space checks
also cover Python refusing before engine launch, a failed Python capacity
probe cleaning its directory, and the engine refusing after Python admission.

After the calibration and estimate-consistency guard, the affected replay self-tests were repeated under `scripts/check-lock.sh bash /private/tmp/p6io-r2-20261212/verified-replay.sh`, and the final branch engine re-ran all seven recordings under `scripts/check-lock.sh bash /private/tmp/p6io-r2-20261212/admission-checks.sh`. The P4/P5 and P6 programs and their dependent core sources did not change after their runs.

For each of `CC=clang` and `CC=gcc-16`, the default ran with empty `CFLAGS`;
the step-31 group used address/undefined sanitizers and frame pointers:

```console
python3 -B tests/test_pipeline_p6.py
python3 -B tests/test_pipeline_p6.py --self-test
python3 -B tests/test_pipeline_p6.py --step1 --seed 202612026 --generated 4096 --jobs 4
python3 -B tests/pure_pipeline_load/replay.py --self-test
```

Final lines (all exit 0):

```text
p6-clang-default:
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 NOT_RUN mode=default (run --step1 for the git-history baseline)
RANGE_EQUIVALENCE anchors_and_generated=PASS
TIMING elapsed_seconds=128.952 load_start=(3.84814453125, 3.49560546875, 3.6142578125) load_end=(7.7822265625, 5.1337890625, 4.24755859375)
p6-clang-self-test:
SELF_OLD_NEW_WORKERS start=forkserver jobs=4 worker_requests=4 exact_original=28111 result_hashes=equal PASS
CONTROL-OLD-NEW-drop-worker-capture start=forkserver jobs=4 executed=4 parent_capture=28107 expected=28111 actual=28107 gate=OLD_NEW_CAPTURE_INVENTORY red=KILLED
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
TIMING elapsed_seconds=1.371 load_start=(7.7822265625, 5.1337890625, 4.24755859375) load_end=(7.63916015625, 5.14794921875, 4.2578125)
p6-clang-step1:
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f
RANGE_EQUIVALENCE anchors_and_generated=PASS
TIMING elapsed_seconds=193.205 load_start=(7.63916015625, 5.14794921875, 4.2578125) load_end=(8.56787109375, 6.71337890625, 5.09130859375)
replay-clang:
REPLAY_SELF_TEST PASS green=identity_PASS,LIMIT,COMPLETED,NOT_IMPLEMENTED red=identity_FAIL_refused answer=reference_equal answer_control=RED io=ENOSPC_first_error_preserved disk_peak=merge_tapes
p6-gcc-16-default:
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 NOT_RUN mode=default (run --step1 for the git-history baseline)
RANGE_EQUIVALENCE anchors_and_generated=PASS
TIMING elapsed_seconds=139.142 load_start=(6.490234375, 6.38818359375, 5.0283203125) load_end=(8.7763671875, 7.20849609375, 5.55126953125)
p6-gcc-16-self-test:
SELF_OLD_NEW_WORKERS start=forkserver jobs=4 worker_requests=4 exact_original=28111 result_hashes=equal PASS
CONTROL-OLD-NEW-drop-worker-capture start=forkserver jobs=4 executed=4 parent_capture=28107 expected=28111 actual=28107 gate=OLD_NEW_CAPTURE_INVENTORY red=KILLED
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
TIMING elapsed_seconds=1.671 load_start=(8.7763671875, 7.20849609375, 5.55126953125) load_end=(8.7763671875, 7.20849609375, 5.55126953125)
p6-gcc-16-step1:
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f
RANGE_EQUIVALENCE anchors_and_generated=PASS
TIMING elapsed_seconds=212.537 load_start=(8.7763671875, 7.20849609375, 5.55126953125) load_end=(8.43359375, 7.79833984375, 6.1552734375)
replay-gcc-16:
REPLAY_SELF_TEST PASS green=identity_PASS,LIMIT,COMPLETED,NOT_IMPLEMENTED red=identity_FAIL_refused answer=reference_equal answer_control=RED io=ENOSPC_first_error_preserved disk_peak=merge_tapes
```

The capture inventory and input pins are retained; both compiler runs keep
the same LIFE_REBUILD and OLD_NEW digests. Byte comparison against HEAD of
the P6 suite/fixtures plus all contracts gives:

```text
PINNED_INPUTS files=1791 unchanged=YES sha256=26722d52ee8e17170c9a0ab2b880d1a7be686221996010e6c85e5f5c59c50526
```

Kept short-recording replay used the adviser command with
`--recordings 03-barrier-audit,04-frozen-validation,05-checkpoint-validation,06-injection-control,10-no-barrier,12-delivery-loss,13-sigkill --allowances 268435456 --modes finished`
and `--evidence-dir /Users/dmitryfomin/pgwt-cache/long-recording-20261202/a1`.
It ran under the same lock once with master's engine/runner at `3b17dde1`
(the review's master), once with the branch engine/runner. The master core
sources equal the task-base core; its engine used the original route-only
hooks, while the branch used its diagnostic hooks. Engine outcome fields
(including output bytes, stop and lifetime counts) match exactly in all cells:

| Recording | Master outcome | Master output_fnv | Branch outcome | Branch output_fnv |
| --- | --- | --- | --- | --- |
| 03-barrier-audit | COMPLETED | a58f25070d67493d | COMPLETED | a58f25070d67493d |
| 04-frozen-validation | COMPLETED | abc620f72355f5a8 | COMPLETED | abc620f72355f5a8 |
| 05-checkpoint-validation | COMPLETED | 5a2bd6eff1c0d12e | COMPLETED | 5a2bd6eff1c0d12e |
| 06-injection-control | COMPLETED | 332019767e4a610c | COMPLETED | 332019767e4a610c |
| 10-no-barrier | COMPLETED | 9b3b6e34cedb0233 | COMPLETED | 9b3b6e34cedb0233 |
| 12-delivery-loss | REFUSED SEQUENCE_GAP | not emitted | REFUSED SEQUENCE_GAP | not emitted |
| 13-sigkill | REFUSED UNFINISHED | not emitted | REFUSED UNFINISHED | not emitted |

```text
REPLAY inputs=7 identity=PASS cells=7/7 outcomes=COMPLETED:5,REFUSED:2 cross_allowance=not_compared elapsed_s=5.135
REPLAY inputs=7 identity=PASS cells=7/7 outcomes=COMPLETED:5,REFUSED:2 cross_allowance=not_compared elapsed_s=5.070
```

The cadence fix exposed a capacity discrepancy. The following table uses
raw bytes (including checkpoints) for nominal records and the sampled total
logical peak for calibration. The engine now also reports the separate build
peak. The earlier 280-byte slope plus 64 MiB would have admitted the known
10-no-barrier cell with only 155,338,824 bytes, below its sampled 775,570,642-byte
total. A separate locked scratch-driver run added st_blocks accounting:

```text
ALLOCATION logical=775570642 allocated=775622656
ALLOCATED_PEAK bytes=775622656
```

This confirms the large files were allocated, while each observation is still
a sample rather than a proven maximum. No full-size adequacy is inferred.

| Recording | Raw bytes | Build peak | Sampled total peak | Ceil bytes/nominal record | Admission estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| 03-barrier-audit | 6737728 | 21770490 | 72817834 | 692 | 391151470 |
| 04-frozen-validation | 2195200 | 3570018 | 25996762 | 758 | 172684264 |
| 05-checkpoint-validation | 2230464 | 3599242 | 26000666 | 747 | 174380242 |
| 06-injection-control | 6118784 | 21231202 | 69615290 | 729 | 361384132 |
| 10-no-barrier | 20166848 | 70405394 | 775570642 | 2462 | 1037008210 |
| 12-delivery-loss | 16574592 | 57832698 | 57832698 | 224 | 864243148 |
| 13-sigkill | 4681216 | 7568450 | 7568450 | 104 | 292246096 |

Fresh Astra and Fable consultations agreed that the former whole-run wording
was invalid. Fable recommended a build-only gate and deferring P6 admission;
Astra recommended calibrating the empirical coefficient from these seven
observations. The implementation uses Astra's interpretation because the
brief explicitly authorizes a measured estimate plus a stated margin, rather
than an all-input capacity guarantee. It covers the observed session cost and
retains up-front admission for the whole replay. This is a conservative
empirical policy, including for recordings that fail before reaching P6.
The known-size 512 MiB regression is RED on the 280-byte slope and GREEN on
3078; the completed-session sampling regression is RED at the old cadence
(peak=build=1040) and GREEN (peak=24064, build=1040).
Adviser records are retained in astra-adviser.log (summary) and fable-adviser.log (verbatim). Advice is
not a review approval of this src round; the lead owns the subsequent review.

Read-only evidence listing: sorted relative file paths, each line
`size<TAB>path<LF>`, 460 files; command uses `Path.rglob`, `stat().st_size` and
SHA256 of that listing before the first replay and after the last replay:

```text
before: cfcb2a83fc6da213435b4f0413d803cba588f1a404058813b039575ff341f6ff
after:  cfcb2a83fc6da213435b4f0413d803cba588f1a404058813b039575ff341f6ff
```

The requested cadence nit is addressed by sampling every lifetime before
closing its machines, rather than every 1,024; the fallback label is now
`unknown`. Session sampling is still a sampled logical-size metric.
The report-audit command was attempted; its nested Codex process failed to
initialize with `Operation not permitted`, yielding `AUDIT INCONCLUSIVE
(auditor exit 1)`. It did not issue SEND. This is report-audit infrastructure
failure, separate from the passing validation commands above.

## Round 1 validation record (2026-12-12; historical, before spool release)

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

## Cleanup-report channel validation (round 6, 2026-12-14)

Base HEAD was `478c8a433e393b6194e8e0b2a08b3994ae4c3360` and initial
`git status --porcelain` output was empty. Exact supplied brief gate:

```text
scripts/lead/check-brief.sh /private/tmp/pgwt-codex/agent%2F1007-p6-replay-io.lock/brief.gTSDVJ
CHECK BRIEF: covered #1007
```

Platform: Darwin arm64, Apple clang 17.0.0. These are macOS results only;
Linux validation remains with the lead. One implementation round.
Logs are outside the checkout at
`/Users/dmitryfomin/Library/Caches/pgwt-p6-replay-r6-20261214`.

The focused RED/GREEN runner was stored temporarily outside the checkout as
`/private/tmp/p6io-r6-20261214/cleanup-report-control.py`:

```python
import runpy
import sys
import tempfile
from pathlib import Path

replay = runpy.run_path('tests/pure_pipeline_load/replay.py')
reported = sys.argv[1] == 'reported'
with tempfile.TemporaryDirectory(prefix='pgwt-cleanup-control-') as name:
    work = Path(name)
    engine = replay['build_enospc_engine'](work, 'life.fwrite', report_cleanup=reported)
    replay['io_failure_case'](work, engine, 'life.fwrite')
print('REPLAY_CLEANUP_REPORT GREEN operation=life.fwrite cleanup_call=remove count=1')
```

Commands ran sequentially through the machine-wide lock:

```sh
scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B /private/tmp/p6io-r6-20261214/cleanup-report-control.py suppressed
scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B /private/tmp/p6io-r6-20261214/cleanup-report-control.py reported
scripts/check-lock.sh env CFLAGS='' /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/pure_pipeline_load/replay.py --self-test
scripts/check-lock.sh env CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/pure_pipeline_load/replay.py --self-test
```

Focused RED (exit 1, `control-red.log`) and GREEN (exit 0, `control-green.log`):

```text
AssertionError: ('cleanup fault was not reached via remove', [])
REPLAY_CLEANUP_REPORT GREEN operation=life.fwrite cleanup_call=remove count=1
```

Both full self-tests exited 0 (`replay-default.log`, `replay-sanitized.log`).
Each includes the following control witnesses:

```text
REPLAY_IO PASS operation=sort.write error=ENOSPC rc=-3 first_error=preserved free_probe=unknown cleanup=0 cleanup_call=unlink
REPLAY_IO PASS operation=normalize.pwrite error=ENOSPC rc=-3 first_error=preserved free_probe=unknown cleanup=0 cleanup_call=unlink
REPLAY_IO PASS operation=life.fwrite error=ENOSPC rc=-3 first_error=preserved free_probe=unknown cleanup=0 cleanup_call=remove
REPLAY_CLEANUP_REPORT_CONTROL RED operation=life.fwrite cleanup_call=remove report=suppressed assertion=missing_report cleanup=0
```

Final lines, default then sanitized:

```text
REPLAY_SELF_TEST PASS green=identity_PASS,LIMIT,COMPLETED,NOT_IMPLEMENTED red=identity_FAIL_refused answer=reference_equal answer_control=RED io=ENOSPC_first_error_preserved cleanup_report_control=RED disk_peak=merge_tapes
REPLAY_SELF_TEST PASS green=identity_PASS,LIMIT,COMPLETED,NOT_IMPLEMENTED red=identity_FAIL_refused answer=reference_equal answer_control=RED io=ENOSPC_first_error_preserved cleanup_report_control=RED disk_peak=merge_tapes
```

An additional locked Python check generated each shim outside the checkout,
compiled it alone with `clang -std=c11 -O2 -Wall -Wextra -Werror -pedantic -c`,
and inspected `nm -u` and `otool -tvV` (`shim-symbols.log`, exit 0).
For all three variants the unresolved symbols were exactly `___error`,
`__exit`, `_unlinkat`, `_writev`; the report call remained an indirect `blr x8`.

The early-read control binds its observer at the engine's `fread` call sites
before compilation, so libc symbol selection (including fortified variants)
cannot bypass it. Readable input and an open unwritten pipe both require an
observer receipt for the late-read mutant. The accountant observer is inserted
with a checked mutant anchor; an executed early-allocation control proves the
same early-refusal assertion detects product allocation.
